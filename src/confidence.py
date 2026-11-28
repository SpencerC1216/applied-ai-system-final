"""A confidence score for one recommendation list: "how much should you trust this list?"

It is a hand-built rule of thumb, not a statistical probability. It combines four signals:
  strength  - how close the #1 song's score is to the best score this profile could possibly get
  coverage  - how many of the returned songs match the favorite genre exactly
  depth     - how far the last song in the list falls behind the #1 song (a long weak tail is a warning)
  energy    - how close the returned songs' energy is to the target (catches "asked for loud, got quiet")
and subtracts a penalty when the favorite genre or mood does not exist in the catalog.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from src import recommender as R

HIGH, MEDIUM = 0.75, 0.50  # thresholds chosen by hand and checked against the 14 test profiles (see eval.py)


@dataclass
class Confidence:
    score: float
    label: str
    reasons: List[str] = field(default_factory=list)


def max_possible(prefs: Dict, mode=R.DEFAULT_MODE) -> float:
    """Best score a perfect song could earn under this profile and mode."""
    w = R.get_mode(mode)
    total = w.genre + w.mood
    if "target_energy" in prefs:
        total += w.energy
    if "likes_acoustic" in prefs:
        total += w.acoustic
    if prefs.get("target_monthly_listeners") is not None:
        total += R.LISTENER_WEIGHT
    if prefs.get("preferred_year") is not None:
        total += R.YEAR_WEIGHT
    if prefs.get("target_duration_min") is not None:
        total += R.DURATION_WEIGHT
    if prefs.get("liked_tags"):
        total += R.TAG_MAX
    return total


def assess(results: List[Tuple[Dict, float, str]], prefs: Dict, warnings: List[str], mode=R.DEFAULT_MODE) -> Confidence:
    """Score the confidence of a ranked list. `results` is the output of recommend_songs."""
    if not results:
        return Confidence(0.0, "Low", ["no songs were returned"])

    top = results[0][1]
    last = results[-1][1]
    strength = max(0.0, min(1.0, top / max_possible(prefs, mode)))
    genre = str(prefs.get("favorite_genre", "")).lower()
    coverage = sum(1 for s, _, _ in results if s["genre"].lower() == genre) / len(results)
    depth = max(0.0, min(1.0, last / top)) if top > 0 else 0.0
    if "target_energy" in prefs:
        mean_gap = sum(abs(s["energy"] - prefs["target_energy"]) for s, _, _ in results) / len(results)
        energy_fit = 1.0 - min(1.0, mean_gap / 0.5)
    else:
        mean_gap, energy_fit = 0.0, 1.0
    unknown = sum(1 for w in warnings if "not in the catalog" in w and "close match" not in w)

    score = 0.4 * strength + 0.25 * coverage + 0.15 * depth + 0.2 * energy_fit - 0.15 * unknown
    score = round(max(0.0, min(1.0, score)), 2)
    label = "High" if score >= HIGH else "Medium" if score >= MEDIUM else "Low"

    reasons = [
        f"top song earned {strength:.0%} of the best possible score",
        f"{coverage:.0%} of the list matches the favorite genre",
        f"last song scores {depth:.0%} as much as #1",
        f"songs are on average {mean_gap:.2f} away from the target energy",
    ]
    if unknown:
        reasons.append(f"{unknown} requested label(s) not found in the catalog (-{0.15 * unknown:.2f})")
    return Confidence(score, label, reasons)
