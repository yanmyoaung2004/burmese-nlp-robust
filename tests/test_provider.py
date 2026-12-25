from __future__ import annotations

from pathlib import Path

import pytest

from src.generation.provider import (
    MockProvider,
    OpenAICompatibleProvider,
    ProviderError,
    load_provider_from_config,
)

ROOT = Path(__file__).resolve().parents[1]


def test_openai_provider_requires_credentials():
    with pytest.raises(ProviderError):
        OpenAICompatibleProvider(base_url="", api_key="k", model="m")
    with pytest.raises(ProviderError):
        OpenAICompatibleProvider(base_url="http://localhost", api_key="", model="m")
    with pytest.raises(ProviderError):
        OpenAICompatibleProvider(base_url="http://localhost", api_key="k", model="")


def test_mock_provider_scripted_and_callable():
    provider = MockProvider(responses=['{"examples": []}'])
    assert provider.complete("hello") == '{"examples": []}'
    with pytest.raises(ProviderError):
        provider.complete("again")

    callable_provider = MockProvider(responses=lambda prompt: f"echo:{prompt}")
    assert callable_provider.complete("hi") == "echo:hi"
    assert callable_provider.calls[0]["prompt"] == "hi"


def test_load_mock_provider_from_config(tmp_path):
    config = tmp_path / "gen.yaml"
    config.write_text(
        "provider:\n  name: mock\n  model_env: TEST_MODEL\n",
        encoding="utf-8",
    )
    provider = load_provider_from_config(config, role="provider", env_path=tmp_path / ".env")
    assert isinstance(provider, MockProvider)
