"""Make the bot importable on a fresh clone, with no secrets and no leftover files."""
import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("TELEGRAM_TOKEN", "test-placeholder")
os.environ.setdefault("TELEGRAM_CHAT_ID", "test-placeholder")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def _own_folder(tmp_path, monkeypatch):
    """The paper trader writes iron_sentry.db to the current folder."""
    monkeypatch.chdir(tmp_path)
