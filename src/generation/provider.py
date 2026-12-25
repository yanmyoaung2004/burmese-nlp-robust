"""Model provider abstraction for generation and independent review.

Supports OpenAI-compatible chat completion endpoints and a mock provider for tests /
plumbing checks. API keys are read from environment variables (loaded from .env by
scripts) and are never logged or written to dataset artifacts.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Sequence

from src.utils import load_yaml


class ProviderError(RuntimeError):
    """Raised when a model provider is misconfigured or a request fails."""


class BaseProvider:
    name: str = "base"
    model: str = ""

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        max_tokens: int | None = None,
    ) -> str:  # pragma: no cover - interface
        raise NotImplementedError


class OpenAICompatibleProvider(BaseProvider):
    """Minimal OpenAI-compatible ``/chat/completions`` client using stdlib HTTP."""

    name = "openai_compatible"

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 120.0,
        temperature: float = 0.7,
        top_p: float = 0.95,
        max_tokens: int = 4096,
    ) -> None:
        if not base_url or not base_url.strip():
            raise ProviderError("base_url is required (check *_BASE_URL in .env)")
        if not api_key or not api_key.strip():
            raise ProviderError("api_key is required (check *_API_KEY in .env)")
        if not model or not model.strip():
            raise ProviderError("model is required (check *_MODEL in .env)")
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key
        self.model = model
        self.timeout = float(timeout)
        self.temperature = float(temperature)
        self.top_p = float(top_p)
        self.max_tokens = int(max_tokens)

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature if temperature is None else temperature,
            "top_p": self.top_p if top_p is None else top_p,
            "max_tokens": self.max_tokens if max_tokens is None else max_tokens,
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                pass
            raise ProviderError(
                f"provider request failed with HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise ProviderError(f"provider request failed: {exc.reason}") from exc
        except TimeoutError as exc:
            raise ProviderError("provider request timed out") from exc

        try:
            data = json.loads(body)
            content = data["choices"][0]["message"]["content"]
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError("unexpected provider response shape") from exc
        if not isinstance(content, str):
            raise ProviderError("provider response content is not a string")
        return content


class MockProvider(BaseProvider):
    """Deterministic provider for tests and pipeline plumbing.

    Do not use mock outputs as dataset examples for research.
    """

    name = "mock"

    def __init__(
        self,
        *,
        model: str = "mock-model",
        responses: Sequence[str] | Callable[[str], str] | None = None,
        default_response: str = '{"examples": []}',
    ) -> None:
        self.model = model
        self._responses = responses
        self._response_index = 0
        self._default_response = default_response
        self.calls: list[dict[str, Any]] = []

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        self.calls.append(
            {
                "prompt": prompt,
                "system": system,
                "temperature": temperature,
                "top_p": top_p,
                "max_tokens": max_tokens,
            }
        )
        if callable(self._responses):
            return self._responses(prompt)
        if self._responses is not None:
            if self._response_index >= len(self._responses):
                raise ProviderError("MockProvider scripted responses exhausted")
            response = self._responses[self._response_index]
            self._response_index += 1
            return response
        return self._default_response


def load_provider_from_config(
    config_path: str | Path = "configs/generation.yaml",
    *,
    role: str = "provider",
    env_path: str | Path = ".env",
) -> BaseProvider:
    """Build a provider from ``configs/generation.yaml`` and environment variables.

    ``role`` is ``provider`` (generation) or ``reviewer`` (independent review).
    """
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path, override=False)
    except ImportError:  # pragma: no cover - python-dotenv is in requirements
        pass

    config = load_yaml(config_path)
    role_config = config.get(role)
    if not isinstance(role_config, dict):
        raise ProviderError(f"missing {role!r} section in {config_path}")

    name = str(role_config.get("name", "openai_compatible")).lower()
    if name == "mock":
        return MockProvider(model=os.environ.get(str(role_config.get("model_env", "LLM_MODEL")), "mock-model"))
    if name != "openai_compatible":
        raise ProviderError(f"unsupported provider name: {name}")

    base_url = os.environ.get(str(role_config.get("base_url_env", "LLM_BASE_URL")), "")
    api_key = os.environ.get(str(role_config.get("api_key_env", "LLM_API_KEY")), "")
    model = os.environ.get(str(role_config.get("model_env", "LLM_MODEL")), "")

    return OpenAICompatibleProvider(
        base_url=base_url,
        api_key=api_key,
        model=model,
        timeout=float(role_config.get("timeout_seconds", config.get("provider", {}).get("timeout_seconds", 120))),
        temperature=float(role_config.get("temperature", 0.7)),
        top_p=float(role_config.get("top_p", 0.95)),
        max_tokens=int(role_config.get("max_tokens", 4096)),
    )


def ensure_independent_reviewer(generator_model: str | None, reviewer_model: str | None) -> None:
    """Raise if the reviewer model identifier equals the generator model."""
    if generator_model and reviewer_model and generator_model.strip().lower() == reviewer_model.strip().lower():
        raise ProviderError(
            "reviewer model must be independent of the generation model "
            f"(both are {generator_model!r})"
        )
