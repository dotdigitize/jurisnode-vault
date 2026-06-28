from __future__ import annotations

import httpx

from .config import settings


class OllamaClient:
    def __init__(self, base_url: str | None = None, timeout: float = 20.0) -> None:
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.timeout = timeout

    async def health(self) -> dict:
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                return {"available": True, "models": self._model_names(response.json())}
        except Exception as exc:  # Ollama is optional for tests and first boot.
            return {"available": False, "models": [], "error": str(exc)}

    async def list_models(self) -> list[str]:
        status = await self.health()
        configured = [settings.chat_model, settings.worker_model, settings.embed_model]
        discovered = status.get("models", [])
        return sorted(dict.fromkeys([*configured, *discovered]))

    async def generate(self, prompt: str) -> str:
        payload = {"model": settings.chat_model, "prompt": prompt, "stream": False}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()

    @staticmethod
    def _model_names(payload: dict) -> list[str]:
        return [item.get("name", "") for item in payload.get("models", []) if item.get("name")]

