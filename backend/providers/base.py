from __future__ import annotations

from dataclasses import dataclass


@dataclass
class LLMUsage:
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


@dataclass
class LLMResponse:
    text: str
    usage: LLMUsage


class LLMProvider:
    provider_name: str

    async def generate(self, model: str, messages: list[dict[str, str]]) -> LLMResponse:
        raise NotImplementedError


