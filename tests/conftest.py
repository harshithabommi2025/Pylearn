import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


@pytest.fixture(autouse=True)
def _no_real_claude(monkeypatch):
    """Tests never reach the real API, even on a machine signed in with `ant auth login`."""
    monkeypatch.setenv("PYLEARN_IGNORE_CLI_PROFILE", "1")
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        monkeypatch.delenv(var, raising=False)
