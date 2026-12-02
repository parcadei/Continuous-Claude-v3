"""Mock-transport check: queries send input_type "query", stored texts "document"."""

import asyncio
import json
import os

import httpx

from scripts.core.db.embedding_service import EmbeddingService


def test_query_vs_document_input_type():
    sent = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content)["input_type"])
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [0.0] * 1024}]})

    async def run():
        os.environ.setdefault("ASSETFEED_API_KEY", "test")
        svc = EmbeddingService(provider="assetfeed")
        svc._provider._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        await svc.embed_query("q")
        await svc.embed("d")
        await svc.aclose()

        mock = EmbeddingService(provider="mock")  # no embed_query: falls back to embed
        assert await mock.embed_query("x") == await mock.embed("x")

    asyncio.run(run())
    assert sent == ["query", "document"]


if __name__ == "__main__":
    test_query_vs_document_input_type()
    print("ok")
