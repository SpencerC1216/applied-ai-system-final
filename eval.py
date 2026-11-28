"""Reliability harness for the applied recommender. Run from the repo root:

    python3 eval.py            # print the report
    python3 eval.py --save eval_results.txt

It never calls the LLM API, so results are the same every run. Sections:
  1. Profile checks    - 14 profiles through the full pipeline, with pass/fail expectations
  2. Bad-input checks  - malformed profiles must be repaired or rejected, never crash
  3. Guardrail checks  - made-up LLM answers must be rejected, grounded ones accepted
  4. Enhancement check - what the knowledge-base "related label" credit changes
  5. Confidence check  - does a High/Low label go with lists that really match the request?
"""
import argparse
import sys

from src.assistant import ALL_PROFILES, run
from src.explainer import check_explanation, facts_for
from src.recommender import load_songs, recommend_songs
from src.retriever import load_kb
from src.validators import validate_profile

SONGS = load_songs("data/songs.csv")
DOCS = load_kb()
OUT = []
CHECKS = []


def say(text=""):
    OUT.append(text)
    print(text)


def check(name, passed, detail=""):
    CHECKS.append((name, bool(passed)))
    say(f"  [{'PASS' if passed else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def share_matching(rep, prefs):
    """Fraction of the list that matches the favorite genre or mood exactly (a simple 'did it listen' proxy)."""
    g, m = prefs["favorite_genre"], prefs["favorite_mood"]
    hits = sum(1 for s, _, _ in rep.results if s["genre"] == g or s["mood"] == m)
    return hits / len(rep.results)


# Expectations are written by hand from what a listener would accept.
EXPECT = {
    "Smooth Pop (Michael Jackson fan)": {"label": {"High"}, "top_genre": "pop"},
    "Hip-Hop Confidence": {"label": {"High"}, "top_genre": "hip-hop"},
    "Deep Intense Rock": {"label": {"High"}, "top_genre": "rock"},
    "Sad Acoustic Ballads": {"label": {"High"}, "top_genre": "country"},
    "Stadium Singalong (Coldplay fan)": {"label": {"High"}, "top_genre": "rock"},
    "R&B Confidence": {"label": {"High", "Medium"}, "top_genre": "r&b"},
    "Late-Night Jazz": {"label": {"High"}, "top_genre": "jazz"},
    "Conflicting (sad but 0.9 energy)": {"label": {"Medium", "Low"}, "top_genre": None},
    "Unknown genre (polka)": {"label": {"Low"}, "top_genre": None, "must_warn": True},
    "Middle-of-the-road (no genre fit)": {"label": {"Medium", "Low"}, "top_genre": None},
}


def section_profiles():
    say("\n1. PROFILE CHECKS (full pipeline, rule-based explainer)")
    say(f"  {'profile':38} {'confidence':14} {'top pick':32} matches-request")
    rows = {}
    for name, raw in ALL_PROFILES.items():
        rep = run(raw, SONGS, DOCS, k=5, use_llm=False)
        rows[name] = rep
        top = f"{rep.results[0][0]['title']} ({rep.results[0][0]['genre']})"
        say(f"  {name[:37]:38} {rep.confidence.label + ' ' + format(rep.confidence.score, '.2f'):14} {top[:31]:32} {share_matching(rep, rep.prefs):.0%}")
    for name, exp in EXPECT.items():
        rep = rows[name]
        ok = rep.confidence.label in exp["label"]
        if exp["top_genre"]:
            ok = ok and rep.results[0][0]["genre"] == exp["top_genre"]
        if exp.get("must_warn"):
            ok = ok and any("not in the catalog" in w for w in rep.warnings)
        check(f"{name}: confidence in {sorted(exp['label'])}" + (f", top genre {exp['top_genre']}" if exp["top_genre"] else ""), ok)
    return rows


def section_bad_input():
    say("\n2. BAD-INPUT CHECKS (must be repaired or rejected, never crash)")
    good = {"favorite_genre": "pop", "favorite_mood": "sad", "target_energy": 0.4, "likes_acoustic": True}
    cases = [
        ("energy 5 is clamped", {**good, "target_energy": 5}, True),
        ("negative energy is clamped", {**good, "target_energy": -2}, True),
        ("text energy is rejected", {**good, "target_energy": "loud"}, False),
        ("None genre is rejected", {**good, "favorite_genre": None}, False),
        ("empty profile is rejected", {}, False),
        ("list instead of dict is rejected", ["pop"], False),
        ("misspelled genre is repaired", {**good, "favorite_genre": "hiphop"}, True),
        ("very long genre does not crash", {**good, "favorite_genre": "x" * 5000}, True),
        ("unicode genre does not crash", {**good, "favorite_genre": "música 🎵"}, True),
        ("genre with code-like text is just a label", {**good, "favorite_genre": "'; DROP TABLE songs;--"}, True),
        ("unknown extra field is ignored", {**good, "colour": "blue"}, True),
        ("year as text is dropped, not fatal", {**good, "preferred_year": "nineties"}, True),
    ]
    for name, raw, should_be_ok in cases:
        try:
            rep = run(raw, SONGS, DOCS, use_llm=False)
            check(name, rep.ok == should_be_ok and (not rep.ok or len(rep.results) == 5))
        except Exception as exc:  # any crash is a failure
            check(name, False, f"crashed: {type(exc).__name__}")


def section_guardrails():
    say("\n3. GUARDRAIL CHECKS (simulated LLM answers, no API calls)")
    prefs = {"favorite_genre": "pop", "favorite_mood": "moody", "target_energy": 0.65, "likes_acoustic": False}
    results = recommend_songs(prefs, SONGS, 3)
    facts = facts_for(prefs, results, DOCS)
    titles = [f["title"] for f in facts]
    artists = {f["artist"] for f in facts}
    outsider = next(s for s in SONGS if s["title"] not in titles and s["artist"] not in artists and len(s["title"]) > 5)
    grounded = "\n".join(f"{f['rank']}. {f['title']} fits the {f['mood']} mood." for f in facts)
    check("grounded answer is accepted", check_explanation(grounded, facts, SONGS) is None)
    check("answer naming a song outside the list is rejected",
          check_explanation(grounded + f"\nTry {outsider['title']} too.", facts, SONGS) is not None)
    check("answer naming an artist outside the list is rejected",
          check_explanation(grounded + f"\nFans of {outsider['artist']} agree.", facts, SONGS) is not None)
    check("answer with an invented statistic is rejected",
          check_explanation(grounded + "\nOver 5000000 plays.", facts, SONGS) is not None)
    check("answer missing a song is rejected",
          check_explanation("\n".join(grounded.splitlines()[:2]), facts, SONGS) is not None)
    check("free-form chatter is rejected", check_explanation("Great picks, enjoy!", facts, SONGS) is not None)


def section_enhancement():
    say("\n4. ENHANCEMENT CHECK (knowledge-base related-label credit ON vs OFF)")
    changed_set = changed_top = 0
    for name, raw in ALL_PROFILES.items():
        v = validate_profile(raw, SONGS)
        base = [s["id"] for s, _, _ in recommend_songs(v.prefs, SONGS, 5)]
        rep = run(raw, SONGS, DOCS, k=5, use_llm=False)
        new = [s["id"] for s, _, _ in rep.results]
        changed_set += set(base) != set(new)
        changed_top += base[0] != new[0]
    say(f"  lists that changed: {changed_set}/{len(ALL_PROFILES)}; #1 pick changed: {changed_top}/{len(ALL_PROFILES)}")
    check("related-label credit changes lists but keeps most #1 picks",
          changed_set > 0 and changed_top <= len(ALL_PROFILES) // 3, f"{changed_top} #1 picks changed")


def section_confidence(rows):
    say("\n5. CONFIDENCE CHECK (does the label track how well the list matches the request?)")
    by_label = {"High": [], "Medium": [], "Low": []}
    for name, rep in rows.items():
        by_label[rep.confidence.label].append(share_matching(rep, rep.prefs))
    for label, vals in by_label.items():
        avg = f"{sum(vals) / len(vals):.0%}" if vals else "n/a"
        say(f"  {label:6} lists: {len(vals):2}   average share matching genre or mood: {avg}")
    high, low = by_label["High"], by_label["Low"] + by_label["Medium"]
    check("High-confidence lists match the request more than the others",
          bool(high) and bool(low) and sum(high) / len(high) > sum(low) / len(low))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--save", help="also write the report to this file")
    args = p.parse_args()
    say("Applied recommender reliability report")
    rows = section_profiles()
    section_bad_input()
    section_guardrails()
    section_enhancement()
    section_confidence(rows)
    passed = sum(1 for _, ok in CHECKS if ok)
    say(f"\nSUMMARY: {passed}/{len(CHECKS)} checks passed")
    for name, ok in CHECKS:
        if not ok:
            say(f"  failed: {name}")
    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            f.write("\n".join(OUT) + "\n")
    sys.exit(0 if passed == len(CHECKS) else 1)


if __name__ == "__main__":
    main()
