import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


@pytest.fixture(autouse=True)
def _no_real_api(monkeypatch):
    """Tests never reach a real API, even on a machine with a Groq key set."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
