import json

from fastmcp import FastMCP

from app.storage import storage


def register_resources(mcp: FastMCP) -> None:

    @mcp.resource("notes://all")
    def list_all_notes() -> str:
        """All notes in the system."""
        notes = storage.list_all(limit=200)
        return json.dumps([n.model_dump() for n in notes], indent=2, ensure_ascii=False)

    @mcp.resource("notes://tag/{tag}")
    def notes_by_tag(tag: str) -> str:
        """Notes filtered by tag."""
        notes = storage.list_all(tag=tag, limit=200)
        return json.dumps([n.model_dump() for n in notes], indent=2, ensure_ascii=False)

    @mcp.resource("notes://topic/{topic}")
    def notes_by_topic(topic: str) -> str:
        """Notes filtered by topic."""
        notes = storage.list_all(topic=topic, limit=200)
        return json.dumps([n.model_dump() for n in notes], indent=2, ensure_ascii=False)

    @mcp.resource("notes://{note_id}")
    def get_note_resource(note_id: str) -> str:
        """A specific note by ID."""
        note = storage.get(note_id)
        if note is None:
            return json.dumps({"error": f"Note {note_id} not found"})
        return json.dumps(note.model_dump(), indent=2, ensure_ascii=False)
