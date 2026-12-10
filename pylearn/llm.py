"""Text generation with graceful fallback: Groq (free) → local Ollama → None.

The app never depends on one provider being up. If every provider is
unavailable, callers fall back to PyLearn's built-in, rule-based content.
This module has no Streamlit code, so it can be tested and reused in scripts.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3:mini"


@dataclass
class LLMSettings:
    groq_api_key: str = ""
    use_ollama: bool = True


@dataclass
class LLMResult:
    text: str | None = None
    source: str | None = None            # "groq" | "ollama" | None
    errors: list[str] = field(default_factory=list)


def make_agent_client(settings: LLMSettings):
    """Pick a backend for the review agent: free Groq, if a key is set.

    Returns (client, label) or (None, "") when no key is available.
    """
    if settings.groq_api_key.strip():
        from .groq_agent import GroqAgentClient
        return GroqAgentClient(settings.groq_api_key.strip()), "free, on Groq"
    return None, ""


def _groq(key: str, prompt: str, max_tokens: int) -> str | None:
    r = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": GROQ_MODEL, "messages": [{"role": "user", "content": prompt}],
              "temperature": 0.4, "max_tokens": max_tokens},
        timeout=30,
    )
    if not r.ok:
        raise RuntimeError(f"Groq API error {r.status_code}: {r.text[:300]}")
    return r.json()["choices"][0]["message"]["content"].strip() or None


def _ollama(prompt: str) -> str | None:
    r = requests.post(OLLAMA_URL, json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
                      timeout=90)
    if not r.ok:
        return None
    return r.json().get("response", "").strip() or None


def complete(prompt: str, settings: LLMSettings, max_tokens: int = 800) -> LLMResult:
    """Try each configured provider in order and return the first answer."""
    result = LLMResult()

    key = settings.groq_api_key.strip()
    if key:
        try:
            text = _groq(key, prompt, max_tokens)
            if text:
                result.text, result.source = text, "groq"
                return result
        except Exception as exc:  # noqa: BLE001
            result.errors.append(f"Groq request failed: {exc}")

    if settings.use_ollama:
        try:
            text = _ollama(prompt)
            if text:
                result.text, result.source = text, "ollama"
                return result
        except requests.RequestException:
            pass        # Ollama not running locally: that is normal, stay quiet

    return result


SOURCE_LABELS = {"groq": "Groq", "ollama": "Ollama"}
