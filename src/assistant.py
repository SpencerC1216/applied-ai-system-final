"""The full pipeline: validate -> retrieve related labels -> score -> confidence -> explain -> log.

Run it from the repo root:
    python3 -m src.assistant --genre pop --mood sad --energy 0.4 --acoustic --no-llm
    python3 -m src.assistant --profile "Late-Night Jazz" --k 5
    python3 -m src.assistant --list-profiles
"""
import argparse
import json
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

from src.confidence import Confidence, assess
from src.explainer import explain
from src.main import EDGE_CASES, PROFILES, STRETCH_PROFILES, format_table
from src.recommender import DEFAULT_MODE, SCORING_MODES, load_songs, recommend_songs
from src.retriever import load_kb, related_labels
from src.validators import validate_profile

LOG_PATH = "logs/assistant.log"
ALL_PROFILES = {**PROFILES, **EDGE_CASES, **STRETCH_PROFILES}


@dataclass
class Report:
    ok: bool
    prefs: Dict = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    results: list = field(default_factory=list)
    confidence: Optional[Confidence] = None
    explanations: List[str] = field(default_factory=list)
    explainer: str = ""


def get_logger(path: str = LOG_PATH) -> logging.Logger:
    """A file logger that writes one JSON object per line."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    logger = logging.getLogger("assistant")
    if not any(isinstance(h, logging.FileHandler) and h.baseFilename == os.path.abspath(path) for h in logger.handlers):
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def run(raw_profile: Dict, songs: List[Dict], docs, k: int = 5, mode: str = DEFAULT_MODE,
        use_llm: bool = True, client=None, logger: Optional[logging.Logger] = None) -> Report:
    """Run one request end to end. Never raises on bad user input; check `report.ok`."""
    check = validate_profile(raw_profile, songs)
    report = Report(ok=check.ok, warnings=check.warnings, errors=check.errors)
    if check.ok:
        prefs = {**check.prefs, **related_labels(check.prefs, docs)}
        report.prefs = prefs
        report.results = recommend_songs(prefs, songs, k, mode=mode)
        report.confidence = assess(report.results, prefs, check.warnings, mode)
        report.explanations, report.explainer = explain(prefs, report.results, docs, songs, use_llm=use_llm, client=client)

    if logger is not None:
        logger.info(json.dumps({
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "ok": report.ok,
            "profile": {k_: v for k_, v in (check.prefs or {}).items()},
            "mode": mode,
            "warnings": report.warnings,
            "errors": report.errors,
            "top": [s["title"] for s, _, _ in report.results],
            "confidence": report.confidence.label if report.confidence else None,
            "confidence_score": report.confidence.score if report.confidence else None,
            "explainer": report.explainer,
        }))
    return report


def print_report(report: Report) -> None:
    for w in report.warnings:
        print(f"  warning: {w}")
    if not report.ok:
        for e in report.errors:
            print(f"  error: {e}")
        print("  No recommendations: fix the problems above and try again.")
        return
    print(format_table(report.results))
    c = report.confidence
    print(f"\nConfidence: {c.label} ({c.score:.2f})")
    for r in c.reasons:
        print(f"  - {r}")
    if c.label == "Low":
        print("  Low confidence: the catalog has little that fits this taste. Treat this list as a rough guess.")
    print(f"\nExplanations ({report.explainer}):")
    for line in report.explanations:
        print(f"  {line}")


def main() -> None:
    p = argparse.ArgumentParser(description="Music recommender assistant")
    p.add_argument("--profile", help="name (or part of a name) of a built-in profile")
    p.add_argument("--list-profiles", action="store_true")
    p.add_argument("--genre")
    p.add_argument("--mood")
    p.add_argument("--energy", type=float, default=0.5)
    p.add_argument("--acoustic", action="store_true")
    p.add_argument("--k", type=int, default=5)
    p.add_argument("--mode", default=DEFAULT_MODE, choices=list(SCORING_MODES))
    p.add_argument("--no-llm", action="store_true", help="use the rule-based explainer only")
    args = p.parse_args()

    if args.list_profiles:
        for i, n in enumerate(ALL_PROFILES, 1):
            print(f"{i:2}. {n}")
        return

    if args.profile:
        found = {n: v for n, v in ALL_PROFILES.items() if args.profile.lower() in n.lower()}
        if not found:
            raise SystemExit(f"No profile matches {args.profile!r}. Use --list-profiles.")
        name, raw = next(iter(found.items()))
    else:
        name, raw = "Custom", {"favorite_genre": args.genre, "favorite_mood": args.mood,
                               "target_energy": args.energy, "likes_acoustic": args.acoustic}

    songs = load_songs("data/songs.csv")
    docs = load_kb()
    print(f"\nProfile: {name}  [mode: {args.mode}]")
    report = run(raw, songs, docs, k=args.k, mode=args.mode, use_llm=not args.no_llm, logger=get_logger())
    print_report(report)


if __name__ == "__main__":
    main()
