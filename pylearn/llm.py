"""Text generation with graceful fallback: Claude → Groq → local Ollama → None.

The app never depends on one provider being up. If every provider is
unavailable, callers fall back to PyLearn's built-in, rule-based content.
This module has no Streamlit code, so it can be tested and reused in scripts.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import requests

CLAUDE_MODEL = os.environ.get("PYLEARN_CLAUDE_MODEL", "claude-opus-5-5")
CLAUDE_EFFORT = os.environ.get("PYLEARN_CLAUDE_EFFORT", "low")   # tutoring answers are short
FALLBACK_BETA = "server-side-fallback-2026-07-01"

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3:mini"


@dataclass
class LLMSettings:
    anthropic_api_key: str = ""
    groq_api_key: str = ""
    use_ollama: bool = True

    @property
    def claude_enabled(self) -> bool:
        return bool(self.anthropic_api_key.strip()
                    or os.environ.get("ANTHROPIC_API_KEY")
                    or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                    or os.environ.get("ANTHROPIC_PROFILE")
                    or _has_cli_profile())


def _has_cli_profile() -> bool:
    """True after `ant auth login`, which stores a profile the SDK reads automatically."""
    if os.environ.get("PYLEARN_IGNORE_CLI_PROFILE"):
        return False
    config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "anthropic"
    return config.is_dir() and any(config.iterdir())


@dataclass
class LLMResult:
    text: str | None = None
    source: str | None = None            # "claude" | "groq" | "ollama" | None
    errors: list[str] = field(default_factory=list)


def make_claude_client(settings: LLMSettings):
    """Create an Anthropic client, or None if the SDK or credentials are missing."""
    if not settings.claude_enabled:
        return None
    try:
        import anthropic
    except ImportError:
        return None
    key = settings.anthropic_api_key.strip()
    return anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()


def make_agent_client(settings: LLMSettings):
    """Pick a backend for the review agent: Claude if set up, else free Groq.

    Returns (client, label) or (None, "") when neither is available.
    """
    client = make_claude_client(settings)
    if client is not None:
        return client, "Claude"
    if settings.groq_api_key.strip():
        from .groq_agent import GROQ_AGENT_MODEL, GroqAgentClient
        return GroqAgentClient(settings.groq_api_key.strip()), f"Groq ({GROQ_AGENT_MODEL}, free)"
    return None, ""


def claude_text(client, prompt: str, max_tokens: int = 4000) -> str | None:
    """One Claude call that returns plain text. Raises anthropic errors to the caller."""
    response = client.beta.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,
        betas=[FALLBACK_BETA],
        fallbacks="default",            # if a request is declined, the API retries on a fallback model
        output_config={"effort": CLAUDE_EFFORT},
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        return None
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    return text or None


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


def complete(prompt: str, settings: LLMSettings, max_tokens: int = 800,
             claude_client=None) -> LLMResult:
    """Try each configured provider in order and return the first answer."""
    result = LLMResult()

    client = claude_client or make_claude_client(settings)
    if client is not None:
        try:
            text = claude_text(client, prompt, max_tokens=max(max_tokens, 4000))
            if text:
                result.text, result.source = text, "claude"
                return result
        except Exception as exc:  # noqa: BLE001 - surface any provider failure, then fall back
            result.errors.append(f"Claude request failed: {exc}")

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


SOURCE_LABELS = {"claude": "Claude", "groq": "Groq", "ollama": "Ollama"}
