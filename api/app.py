"""Entrypoint for Vercel, which loads the `app` variable from this file (see pyproject.toml)."""

import sys
from pathlib import Path

# The package lives in src/; make it importable without installing the project.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from helpbot.main import app

__all__ = ["app"]
