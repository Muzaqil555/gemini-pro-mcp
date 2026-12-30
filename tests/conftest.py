import pytest


@pytest.fixture(autouse=True)
def print_mode(monkeypatch):
    """Tests fake `agy --print`. Without this, they would start the real `agy acp`."""
    monkeypatch.setenv("GEMINI_PRO_AGY_ACP", "0")
