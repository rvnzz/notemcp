import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from app.config import config


class Note(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    tags: list[str] = Field(default_factory=list)
    topic: str = ""
    source: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class Storage:
    def __init__(self):
        self._path = str(config.sqlite_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '[]',
                    topic TEXT NOT NULL DEFAULT '',
                    source TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

    def create(self, note: Note) -> Note:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO notes (id, content, tags, topic, source, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (note.id, note.content, json.dumps(note.tags), note.topic, note.source, note.created_at, note.updated_at),
            )
        return note

    def get(self, note_id: str) -> Optional[Note]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        if row is None:
            return None
        return self._row_to_note(row)

    def update(self, note_id: str, **fields) -> Optional[Note]:
        note = self.get(note_id)
        if note is None:
            return None
        for key, value in fields.items():
            if hasattr(note, key):
                setattr(note, key, value)
        note.updated_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "UPDATE notes SET content = ?, tags = ?, topic = ?, source = ?, updated_at = ? WHERE id = ?",
                (note.content, json.dumps(note.tags), note.topic, note.source, note.updated_at, note_id),
            )
        return note

    def delete(self, note_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cursor.rowcount > 0

    def list_all(self, tag: Optional[str] = None, topic: Optional[str] = None, limit: int = 100, offset: int = 0) -> list[Note]:
        query = "SELECT * FROM notes WHERE 1=1"
        params: list = []
        if tag:
            query += " AND tags LIKE ?"
            params.append(f'%"{tag}"%')
        if topic:
            query += " AND topic = ?"
            params.append(topic)
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_note(row) for row in rows]

    def get_all_ids(self) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id FROM notes").fetchall()
        return [row["id"] for row in rows]

    @staticmethod
    def _row_to_note(row: sqlite3.Row) -> Note:
        return Note(
            id=row["id"],
            content=row["content"],
            tags=json.loads(row["tags"]),
            topic=row["topic"],
            source=row["source"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )


storage = Storage()
