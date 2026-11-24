import os
import time
from typing import Any

import requests
from openai import OpenAI


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected ({code})")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiGateway:
    def __init__(self, api_key: str | None = None):
        key = api_key or os.environ.get("INFRAI_API_KEY")
        if not key:
            raise ValueError("INFRAI_API_KEY is required")
        self.key = key
        self.base_url = "https://api.infrai.cc"
        self.openai = OpenAI(api_key=key, base_url="https://api.infrai.cc/v1")

    def embed(self, text: str) -> list[float]:
        response = self.openai.embeddings.create(model="text-embedding-3-small", input=text)
        return list(response.data[0].embedding)

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(3):
            response = requests.request("POST", self.base_url + path, json=payload, headers=headers, timeout=20)
            envelope = response.json()
            if response.status_code == 429:
                delay = response.headers.get("Retry-After")
                if attempt < 2:
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
                raise InfraiError("RATE_LIMITED", envelope.get("error", {}), 429)
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
            return envelope["data"]
        raise InfraiError("RATE_LIMITED", {}, 429)

    def query(self, embedding: list[float], top_k: int = 8) -> list[dict[str, Any]]:
        data = self._post("/v1/vector/query", {"collection": "legal-faq", "embedding": embedding, "top_k": top_k, "filter": {}, "include_metadata": True})
        return data.get("matches", data.get("vectors", []))

    def rerank(self, query: str, candidates: list[str], top_k: int = 3) -> list[dict[str, Any]]:
        return self._post("/v1/ai/rerank", {"query": query, "candidates": candidates, "top_k": top_k, "model": "auto", "vendor": "qwen"}).get("results", [])
