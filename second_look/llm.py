"""Thin GLM (Zhipu / Z.ai) wrapper used by all LLM-backed agents."""

import os
import re
from typing import Any, cast

from zai import ZaiClient, ZhipuAiClient


class LLMError(RuntimeError):
    pass


def _api_key() -> str:
    key = os.environ.get("ZAI_API_KEY") or os.environ.get("ZHIPUAI_API_KEY")
    if not key:
        raise LLMError(
            "ZAI_API_KEY is not set. Copy .env.example to .env and add your key, "
            "or export the variable directly."
        )
    return key


def _client():
    region = os.environ.get("SECOND_LOOK_ZAI_REGION", "cn").lower()
    key = _api_key()
    if region in ("global", "overseas", "zai"):
        return ZaiClient(api_key=key)
    return ZhipuAiClient(api_key=key)


def _max_tokens() -> int:
    raw = os.environ.get("SECOND_LOOK_MAX_TOKENS", "32768")
    return int(raw)


def _reasoning_effort(model: str) -> str | None:
    """GLM thinking models bill reasoning + answer against ``max_tokens``.

    Default ``low`` so long structured outputs (reader/feasibility) still leave
  room for ``message.content``. Override with ``SECOND_LOOK_REASONING_EFFORT``
    (``low`` / ``high`` / ``max``) or set to empty string to omit the parameter.
    """
    effort = os.environ.get("SECOND_LOOK_REASONING_EFFORT", "low")
    if not effort or effort.lower() in ("off", "none", "disable"):
        return None
    return effort


def _assistant_text(choice: Any) -> str:
    message = choice.message
    content = getattr(message, "content", None)
    text = content.strip() if isinstance(content, str) else ""
    if text:
        return text

    finish = getattr(choice, "finish_reason", None)
    reasoning = getattr(message, "reasoning_content", None) or ""
    raise LLMError(
        "The model returned no assistant text in message.content "
        f"(finish_reason={finish!r}, reasoning_chars={len(reasoning)}). "
        "Thinking models (e.g. glm-5.3-flash) may use the entire max_tokens "
        "budget on reasoning before writing the answer. Raise SECOND_LOOK_MAX_TOKENS "
        "(default 32768), set SECOND_LOOK_REASONING_EFFORT=low, or use a "
        "non-thinking model for long outputs."
    )


def call_llm(system: str, prompt: str, model: str | None = None) -> str:
    client = _client()
    model = model or os.environ.get("SECOND_LOOK_MODEL", "glm-5.3-flash")
    create_kwargs: dict[str, Any] = {
        "model": model,
        "max_tokens": _max_tokens(),
        "stream": False,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    }
    effort = _reasoning_effort(model)
    if effort is not None:
        create_kwargs["reasoning_effort"] = effort

    response = cast(Any, client.chat.completions.create(**create_kwargs))
    return _assistant_text(response.choices[0])


def extract_code_block(text: str) -> str:
    """Return the first fenced code block in *text*, or the raw text.

    LLM responses for code/LaTeX are usually wrapped in ``` fences, but may
    also arrive as raw source, with prose before the fence, or without a
    closing fence. Handle all of these instead of assuming one shape.
    """
    text = text.strip()
    match = re.search(r"```[^\n]*\n(.*?)(?:\n```|\Z)", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text
