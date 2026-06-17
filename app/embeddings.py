import httpx

from app.config import config


class EmbeddingClient:
    def __init__(self):
        self._client = httpx.AsyncClient(
            base_url=config.OPENROUTER_BASE_URL,
            headers={
                "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )
        self._model = config.EMBEDDING_MODEL

    async def embed(self, text: str) -> list[float]:
        return (await self.embed_batch([text]))[0]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        resp = await self._client.post(
            "/embeddings",
            json={"model": self._model, "input": texts},
        )
        resp.raise_for_status()
        data = resp.json()["data"]
        data.sort(key=lambda x: x["index"])
        return [item["embedding"] for item in data]

    async def close(self):
        await self._client.aclose()


embedding_client = EmbeddingClient()
