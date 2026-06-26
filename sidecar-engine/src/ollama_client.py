from typing import Any

import httpx


class OllamaClient:
    def __init__(self, base_url: str, timeout: float = 45.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def list_models(self) -> list[str]:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            payload = response.json()
            return [item["name"] for item in payload.get("models", []) if "name" in item]

    async def health_for(self, required: list[str]) -> tuple[str, dict[str, str], list[str]]:
        try:
            available = set(await self.list_models())
        except Exception as exc:
            return "unavailable", {name: "unknown" for name in required}, [f"Ollama is not reachable: {exc}"]
        states = {name: ("available" if name in available else "missing") for name in required}
        warnings = [f"Model is not installed: {name}" for name, state in states.items() if state == "missing"]
        return "available", states, warnings

    async def embed(self, model: str, text: str) -> list[float]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(f"{self.base_url}/api/embed", json={"model": model, "input": text})
            response.raise_for_status()
            payload = response.json()
            embeddings = payload.get("embeddings") or []
            if not embeddings:
                raise RuntimeError("Ollama did not return an embedding")
            return [float(value) for value in embeddings[0]]

    async def chat(self, model: str, messages: list[dict[str, str]]) -> str:
        payload: dict[str, Any] = {"model": model, "messages": messages, "stream": False}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            return str(data.get("message", {}).get("content", "")).strip()
