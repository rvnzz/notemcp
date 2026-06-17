import chromadb
from pydantic import BaseModel

from app.config import config
from app.embeddings import embedding_client


class SearchResult(BaseModel):
    id: str
    content: str
    score: float
    metadata: dict


class VectorStore:
    def __init__(self):
        self._client = None
        self._collection = None

    def _ensure_connected(self):
        if self._client is None:
            self._client = chromadb.HttpClient(
                host=config.CHROMA_HOST,
                port=config.CHROMA_PORT,
            )
            self._collection = self._client.get_or_create_collection(
                name=config.CHROMA_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )

    async def add(self, note_id: str, content: str, metadata: dict) -> None:
        self._ensure_connected()
        embedding = await embedding_client.embed(content)
        self._collection.upsert(
            ids=[note_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata],
        )

    async def search(self, query: str, top_k: int = 5, where: dict | None = None) -> list[SearchResult]:
        self._ensure_connected()
        query_embedding = await embedding_client.embed(query)
        kwargs: dict = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            kwargs["where"] = where
        results = self._collection.query(**kwargs)
        search_results = []
        if results and results["ids"] and results["ids"][0]:
            for i, note_id in enumerate(results["ids"][0]):
                search_results.append(SearchResult(
                    id=note_id,
                    content=results["documents"][0][i],
                    score=1.0 - results["distances"][0][i],
                    metadata=results["metadatas"][0][i],
                ))
        return search_results

    def delete(self, note_id: str) -> None:
        self._ensure_connected()
        try:
            self._collection.delete(ids=[note_id])
        except Exception:
            pass

    def count(self) -> int:
        self._ensure_connected()
        return self._collection.count()


vectorstore = VectorStore()
