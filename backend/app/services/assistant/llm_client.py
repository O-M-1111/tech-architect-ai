"""
Minimal LLM client. Optional. Never fakes a response.

If provider is "none" or the API key is missing, complete() returns None
and the caller falls back to a factual template.
"""
import logging

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def provider(self) -> str:
        return (self.settings.llm_provider or "none").strip().lower()

    @property
    def is_configured(self) -> bool:
        return self.provider in {"openai"} and bool(self.settings.llm_api_key)

    def complete(self, system: str, user: str) -> tuple[str | None, str | None]:
        if self.provider == "none":
            return None, "LLM provider is 'none' (set LLM_PROVIDER=openai to enable)."
        if not self.settings.llm_api_key:
            return None, f"LLM provider '{self.provider}' selected but LLM_API_KEY is empty."
        if self.provider == "openai":
            return self._openai(system, user)
        return None, f"Unknown LLM provider: {self.provider!r}"

    def _openai(self, system: str, user: str) -> tuple[str | None, str | None]:
        try:
            import httpx
        except ImportError:
            return None, "httpx is not installed."

        payload = {
            "model": self.settings.llm_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
            "max_tokens": self.settings.llm_max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.llm_api_key}",
            "Content-Type": "application/json",
        }
        try:
            with httpx.Client(timeout=self.settings.llm_timeout_seconds) as client:
                r = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers, json=payload,
                )
            if r.status_code >= 400:
                return None, f"OpenAI API returned status {r.status_code}."
            body = r.json()
            answer = body["choices"][0]["message"]["content"].strip()
            return answer, None
        except httpx.TimeoutException:
            return None, "OpenAI API timed out."
        except Exception as exc:
            logger.exception("LLM call failed: %s", exc)
            return None, f"LLM call failed: {type(exc).__name__}"


client = LLMClient()
