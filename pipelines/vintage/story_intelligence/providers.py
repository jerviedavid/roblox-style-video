"""Configurable AI provider adapters for Vintage Story Intelligence."""

import json
import logging
import os
import time
import urllib.request
from dataclasses import dataclass
from typing import Iterable, Optional


LOGGER = logging.getLogger(__name__)


class ProviderError(RuntimeError):
    pass


@dataclass
class AIResult:
    provider: str
    model: str
    content: str
    data: Optional[dict] = None
    usage: Optional[dict] = None


class AIProvider:
    name = "base"

    def generate_json(self, prompt: str, schema: dict = None, system: str = None) -> AIResult:
        raise NotImplementedError

    def embed(self, texts: Iterable[str]) -> list[list[float]]:
        raise NotImplementedError


class OpenAICompatibleProvider(AIProvider):
    """OpenAI-compatible Chat Completions provider using only the Python standard library."""

    name = "openai-compatible"

    def __init__(self, api_key=None, base_url=None, model=None, timeout=60, retries=2,
                 organization=None):
        self.api_key = api_key or os.getenv("VINTAGE_AI_API_KEY") or os.getenv("OPENAI_API_KEY")
        self.base_url = (base_url or os.getenv("VINTAGE_AI_BASE_URL") or
                         "https://api.openai.com/v1").rstrip("/")
        self.model = model or os.getenv("VINTAGE_AI_MODEL") or "gpt-4o-mini"
        self.timeout = timeout
        self.retries = retries
        self.organization = organization or os.getenv("OPENAI_ORGANIZATION")

    def _headers(self):
        if not self.api_key:
            raise ProviderError("Missing AI API key. Set VINTAGE_AI_API_KEY or OPENAI_API_KEY.")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        if self.organization:
            headers["OpenAI-Organization"] = self.organization
        return headers

    def generate_json(self, prompt: str, schema: dict = None, system: str = None) -> AIResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = {"model": self.model, "messages": messages, "temperature": 0.7}
        if schema:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "vintage_episode", "strict": True, "schema": schema},
            }
        else:
            body["response_format"] = {"type": "json_object"}
        result = self._post("chat/completions", body)
        content = result["choices"][0]["message"]["content"]
        try:
            data = json.loads(content)
        except json.JSONDecodeError as error:
            raise ProviderError(f"AI provider returned invalid JSON: {error}") from error
        return AIResult(self.name, self.model, content, data, result.get("usage"))

    def embed(self, texts: Iterable[str]) -> list[list[float]]:
        model = os.getenv("VINTAGE_EMBEDDING_MODEL") or "text-embedding-3-small"
        result = self._post("embeddings", {"model": model, "input": list(texts)})
        rows = sorted(result["data"], key=lambda item: item["index"])
        return [row["embedding"] for row in rows]

    def _post(self, path: str, body: dict):
        url = f"{self.base_url}/{path.lstrip('/')}"
        payload = json.dumps(body).encode("utf-8")
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                request = urllib.request.Request(url, data=payload, headers=self._headers(), method="POST")
                LOGGER.info("AI provider request: provider=%s model=%s attempt=%d", self.name, self.model, attempt + 1)
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    return json.loads(response.read().decode("utf-8"))
            except Exception as error:
                last_error = error
                LOGGER.warning("AI provider request failed: attempt=%d error=%s", attempt + 1, error)
                if attempt < self.retries:
                    time.sleep(min(2 ** attempt, 5))
        raise ProviderError(f"AI provider request failed after {self.retries + 1} attempts: {last_error}")


class MockProvider(AIProvider):
    name = "mock"

    def __init__(self, responses=None):
        self.responses = list(responses or [])

    def generate_json(self, prompt: str, schema: dict = None, system: str = None) -> AIResult:
        if not self.responses:
            raise ProviderError("MockProvider has no configured response")
        data = self.responses.pop(0)
        content = json.dumps(data)
        return AIResult("mock", "mock-model", content, data, {"mock": True})

    def embed(self, texts: Iterable[str]) -> list[list[float]]:
        embeddings = []
        for text in texts:
            values = [(float(sum(ord(char) * (index + 1) for index, char in enumerate(text.lower())) % 997) / 997),
                      (float(len(text) % 257) / 257)]
            embeddings.append(values)
        return embeddings


def create_provider(env=None) -> AIProvider:
    env = env or os.environ
    provider_name = env.get("VINTAGE_AI_PROVIDER", "openai-compatible").lower()
    if provider_name in ("openai", "openai-compatible", "compatible"):
        return OpenAICompatibleProvider(
            api_key=env.get("VINTAGE_AI_API_KEY") or env.get("OPENAI_API_KEY"),
            base_url=env.get("VINTAGE_AI_BASE_URL"),
            model=env.get("VINTAGE_AI_MODEL"),
            timeout=float(env.get("VINTAGE_AI_TIMEOUT", "60")),
            retries=int(env.get("VINTAGE_AI_RETRIES", "2")),
        )
    if provider_name in ("none", "fallback", "off"):
        return None
    raise ProviderError(f"Unsupported AI provider: {provider_name}. Use openai-compatible or none.")
