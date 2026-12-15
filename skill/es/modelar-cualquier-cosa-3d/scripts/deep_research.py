#!/usr/bin/env python3
"""Run the installed GPT-Researcher and save its Markdown report.

The skill's bootstrap puts GPT-Researcher in
~/.model-anything-3d/research/.venv. This helper re-executes itself with that
Python when the current interpreter does not have the package.

Example:
  python scripts/deep_research.py "DJI Mavic 4 Pro specifications" --out sources/DEEP-RESEARCH.md
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".model-anything-3d"
RESEARCH_ENV = CONFIG_DIR / "research" / ".venv"


def _reexec_with_research_python() -> None:
    candidates = [
        RESEARCH_ENV / "Scripts" / "python.exe",
        RESEARCH_ENV / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.exists() and os.path.realpath(candidate) != os.path.realpath(sys.executable):
            os.execv(str(candidate), [str(candidate), str(Path(__file__).resolve()), *sys.argv[1:]])
    raise SystemExit(
        "GPT-Researcher is not installed. Run scripts/bootstrap.ps1 (Windows) or "
        "scripts/bootstrap.sh (macOS/Linux) first."
    )


def main() -> int:
    import argparse
    import asyncio

    parser = argparse.ArgumentParser(description="Run the installed GPT-Researcher.")
    parser.add_argument("query", help="research question or object")
    parser.add_argument("--out", default="sources/GPT-RESEARCHER.md", help="Markdown output path")
    parser.add_argument("--report-type", default="research_report", help="GPT-Researcher report type")
    args = parser.parse_args()

    try:
        import gpt_researcher  # noqa: F401
    except ImportError:
        _reexec_with_research_python()

    env_file = CONFIG_DIR / ".env"
    if env_file.exists():
        from dotenv import load_dotenv

        load_dotenv(env_file)

    known = [
        key
        for key in (
            "OPENAI_API_KEY",
            "TAVILY_API_KEY",
            "ANTHROPIC_API_KEY",
            "GOOGLE_API_KEY",
            "DEEPSEEK_API_KEY",
        )
        if os.environ.get(key)
    ]
    if not known:
        print(
            "No research API keys found. Copy ~/.model-anything-3d/.env.example to "
            "~/.model-anything-3d/.env and fill in a provider, or use your host's "
            "web-search tools instead.",
            file=sys.stderr,
        )
        return 2

    from gpt_researcher import GPTResearcher

    async def run() -> str:
        researcher = GPTResearcher(query=args.query, report_type=args.report_type)
        await researcher.conduct_research()
        return await researcher.write_report()

    report = asyncio.run(run())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"Saved report: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
