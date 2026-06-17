from typing import Optional

from fastmcp import FastMCP

from app.storage import Note, storage
from app.vectorstore import vectorstore


def register_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def create_note(
        content: str,
        tags: list[str] = [],
        topic: str = "",
        source: str = "",
    ) -> dict:
        """Create a new note with content and optional metadata. The note will be indexed for semantic search."""
        note = Note(content=content, tags=tags, topic=topic, source=source)
        storage.create(note)
        await vectorstore.add(
            note_id=note.id,
            content=note.content,
            metadata={"tags": ",".join(note.tags), "topic": note.topic, "source": note.source},
        )
        return {"id": note.id, "status": "created", "note": note.model_dump()}

    @mcp.tool()
    async def search_notes(
        query: str,
        top_k: int = 5,
        tag: Optional[str] = None,
        topic: Optional[str] = None,
    ) -> list[dict]:
        """Search notes using semantic similarity (RAG). Returns the most relevant notes for the given query."""
        where = {}
        if tag:
            where["tags"] = {"$contains": tag}
        if topic:
            where["topic"] = topic
        results = await vectorstore.search(query=query, top_k=top_k, where=where if where else None)
        enriched = []
        for r in results:
            note = storage.get(r.id)
            enriched.append({
                "id": r.id,
                "content": r.content,
                "score": round(r.score, 4),
                "tags": note.tags if note else [],
                "topic": note.topic if note else "",
                "source": note.source if note else "",
                "created_at": note.created_at if note else "",
            })
        return enriched

    @mcp.tool()
    def list_notes(
        tag: Optional[str] = None,
        topic: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        """List notes with optional filtering by tag or topic."""
        notes = storage.list_all(tag=tag, topic=topic, limit=limit, offset=offset)
        return [note.model_dump() for note in notes]

    @mcp.tool()
    def get_note(note_id: str) -> dict:
        """Get a specific note by its ID."""
        note = storage.get(note_id)
        if note is None:
            return {"error": f"Note {note_id} not found"}
        return note.model_dump()

    @mcp.tool()
    async def update_note(
        note_id: str,
        content: Optional[str] = None,
        tags: Optional[list[str]] = None,
        topic: Optional[str] = None,
        source: Optional[str] = None,
    ) -> dict:
        """Update an existing note's content and/or metadata. Re-indexes the note for search."""
        fields = {}
        if content is not None:
            fields["content"] = content
        if tags is not None:
            fields["tags"] = tags
        if topic is not None:
            fields["topic"] = topic
        if source is not None:
            fields["source"] = source
        if not fields:
            return {"error": "No fields to update"}
        note = storage.update(note_id, **fields)
        if note is None:
            return {"error": f"Note {note_id} not found"}
        await vectorstore.add(
            note_id=note.id,
            content=note.content,
            metadata={"tags": ",".join(note.tags), "topic": note.topic, "source": note.source},
        )
        return {"id": note.id, "status": "updated", "note": note.model_dump()}

    @mcp.tool()
    def delete_note(note_id: str) -> dict:
        """Delete a note by its ID."""
        deleted = storage.delete(note_id)
        if not deleted:
            return {"error": f"Note {note_id} not found"}
        vectorstore.delete(note_id)
        return {"id": note_id, "status": "deleted"}
