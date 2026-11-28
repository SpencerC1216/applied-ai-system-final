"""Input guardrails: check and clean a user profile before it reaches the scorer.

The recommender used to accept anything: a genre typo, an energy of 1.5 or a missing key
produced a confident-looking list with no warning. `validate_profile` fixes what it safely
can (case, spacing, close spellings, out-of-range energy) and says so in `warnings`.
It rejects what it cannot fix (missing genre or mood, non-numeric energy) in `errors`.
"""
from dataclasses import dataclass, field
from difflib import get_close_matches
from typing import Dict, List, Optional

REQUIRED = ("favorite_genre", "favorite_mood", "target_energy", "likes_acoustic")
OPTIONAL = (
    "target_monthly_listeners",
    "preferred_year",
    "target_duration_min",
    "liked_tags",
    "avoid_explicit",
)
TRUE_WORDS = {"true", "yes", "y", "1", "t"}
FALSE_WORDS = {"false", "no", "n", "0", "f"}


@dataclass
class ValidationResult:
    prefs: Dict = field(default_factory=dict)       # cleaned profile, safe to score
    warnings: List[str] = field(default_factory=list)  # things we changed or that look risky
    errors: List[str] = field(default_factory=list)    # things we could not fix

    @property
    def ok(self) -> bool:
        return not self.errors


def _clean_label(value, kind: str, known: set, result: ValidationResult) -> Optional[str]:
    """Lowercase a genre/mood, fix a close spelling, and warn if nothing in the catalog matches."""
    if not isinstance(value, str) or not value.strip():
        result.errors.append(f"{kind} is required (got {value!r}).")
        return None
    text = " ".join(value.strip().lower().split())
    if text in known:
        return text
    dashed = text.replace(" ", "-")
    if dashed in known:
        result.warnings.append(f"{kind} '{value}' read as '{dashed}'.")
        return dashed
    close = get_close_matches(text, sorted(known), n=1, cutoff=0.8)
    if close:
        result.warnings.append(f"{kind} '{value}' is not in the catalog; using the close match '{close[0]}'.")
        return close[0]
    result.warnings.append(
        f"{kind} '{value}' is not in the catalog, so it cannot earn {kind} points. "
        f"Known {kind}s: {', '.join(sorted(known))}."
    )
    return text


def _as_bool(value, name: str, result: ValidationResult) -> Optional[bool]:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        word = value.strip().lower()
        if word in TRUE_WORDS:
            return True
        if word in FALSE_WORDS:
            return False
    result.errors.append(f"{name} must be true or false (got {value!r}).")
    return None


def validate_profile(raw: Dict, songs: List[Dict]) -> ValidationResult:
    """Return a cleaned copy of `raw` plus warnings and errors. Never raises on bad user input."""
    result = ValidationResult()
    if not isinstance(raw, dict):
        result.errors.append("Profile must be a dictionary.")
        return result

    genres = {s["genre"].lower() for s in songs}
    moods = {s["mood"].lower() for s in songs}
    prefs: Dict = {}

    for key in REQUIRED:
        if key not in raw:
            result.errors.append(f"Missing required field: {key}.")

    if "favorite_genre" in raw:
        prefs["favorite_genre"] = _clean_label(raw["favorite_genre"], "genre", genres, result)
    if "favorite_mood" in raw:
        prefs["favorite_mood"] = _clean_label(raw["favorite_mood"], "mood", moods, result)

    if "target_energy" in raw:
        try:
            energy = float(raw["target_energy"])
            if energy != energy:  # NaN
                raise ValueError
        except (TypeError, ValueError):
            result.errors.append(f"target_energy must be a number from 0 to 1 (got {raw['target_energy']!r}).")
        else:
            if not 0.0 <= energy <= 1.0:
                clamped = min(1.0, max(0.0, energy))
                result.warnings.append(f"target_energy {energy} is outside 0 to 1; using {clamped}.")
                energy = clamped
            prefs["target_energy"] = energy

    if "likes_acoustic" in raw:
        prefs["likes_acoustic"] = _as_bool(raw["likes_acoustic"], "likes_acoustic", result)

    # ---- optional extras: keep when valid, drop with a warning when not ----
    def drop(key: str, why: str) -> None:
        result.warnings.append(f"Ignoring {key}: {why}.")

    if raw.get("target_monthly_listeners") is not None:
        v = raw["target_monthly_listeners"]
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
            prefs["target_monthly_listeners"] = int(v)
        else:
            drop("target_monthly_listeners", "must be a positive number")

    if raw.get("preferred_year") is not None:
        v = raw["preferred_year"]
        if isinstance(v, int) and not isinstance(v, bool) and 1000 <= v <= 2100:
            prefs["preferred_year"] = v
        else:
            drop("preferred_year", "must be a whole year between 1000 and 2100")

    if raw.get("target_duration_min") is not None:
        v = raw["target_duration_min"]
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v <= 120:
            prefs["target_duration_min"] = float(v)
        else:
            drop("target_duration_min", "must be between 0 and 120 minutes")

    if raw.get("liked_tags") is not None:
        v = raw["liked_tags"]
        if isinstance(v, (list, tuple)) and all(isinstance(t, str) for t in v):
            prefs["liked_tags"] = [t.strip().lower() for t in v if t.strip()]
        else:
            drop("liked_tags", "must be a list of words")

    if raw.get("avoid_explicit") is not None:
        flag = _as_bool(raw["avoid_explicit"], "avoid_explicit", ValidationResult())
        if flag is None:
            drop("avoid_explicit", "must be true or false")
        else:
            prefs["avoid_explicit"] = flag

    for key in raw:
        if key not in REQUIRED and key not in OPTIONAL:
            result.warnings.append(f"Ignoring unknown field '{key}'.")

    result.prefs = {k: v for k, v in prefs.items() if v is not None}
    return result
