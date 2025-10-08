from __future__ import annotations

from typing import Optional

try:  # pragma: no cover
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .summarizer import LLMClient


class OpenAIClient(LLMClient):
    """Lightweight OpenAI API wrapper."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        base_url: str = "https://api.openai.com/v1",
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._base_url = base_url
        if httpx is None:  # pragma: no cover
            raise RuntimeError("httpx must be installed to use OpenAIClient")
        self._session = httpx.Client(timeout=60.0)

    def complete(self, prompt: str) -> str:
        response = self._session.post(
            f"{self._base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": "You condense helpdesk conversations."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]

