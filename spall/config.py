"""Paths, model settings and prices. Nothing here holds a secret.

The API key is read only from the SUBQ_API_KEY environment variable
(a git-ignored .env file locally, or a GitHub Actions secret in CI).
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MANIFESTS = DATA / "manifests"
RAW = DATA / "raw"          # downloaded PDFs / HTML (git-ignored)
TEXT = DATA / "text"        # extracted plain text, committed so runs are reproducible
RESULTS = ROOT / "results"  # every model call's request summary, output and usage
DOCS = ROOT / "docs"        # static report site

BASE_URL = os.environ.get("SUBQ_BASE_URL", "https://api.subq.ai/v1")
MODEL = os.environ.get("SPALL_MODEL", "subq-savant-1.4")
WINDOW_TOKENS = 4_000_000

# Prices in USD per million tokens: Savant's launch prices as reported by SiliconANGLE on
# 2 Dec 2026 (10 cents input, 1 cent cached input, 50 cents output). SubQ's own docs list no
# price, so the README calls every dollar figure an estimate; override with SPALL_PRICE_*.
PRICE_SOURCE = ("https://siliconangle.com/2026/12/02/subquadratic-releases-savant-ai-model-to-bring-"
                "low-cost-ultra-long-context-reasoning-to-agents/")
PRICE_INPUT = float(os.environ.get("SPALL_PRICE_INPUT_PER_M", "0.10") or 0)
PRICE_CACHED = float(os.environ.get("SPALL_PRICE_CACHED_PER_M", "0.01") or 0)
PRICE_OUTPUT = float(os.environ.get("SPALL_PRICE_OUTPUT_PER_M", "0.50") or 0)

USER_AGENT = "Spall/0.1 (research tool; contest entry; polite crawler)"


def load_dotenv(path: Path | None = None) -> None:
    """Minimal .env loader so the project has no extra dependency for it."""
    path = path or ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def api_key() -> str:
    load_dotenv()
    key = os.environ.get("SUBQ_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "SUBQ_API_KEY is not set. Put it in a .env file at the repo root "
            "(see .env.example) or set it as an environment variable."
        )
    return key
