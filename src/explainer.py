"""Turn a ranked list into plain-language explanations.

Two explainers share one interface:
  * `template_explanations` - rule-based, always available, never invents anything.
  * `llm_explanations`      - asks Claude to write friendlier text, but ONLY from the facts we hand it
                              (scores, reasons, and retrieved knowledge-base entries).

The LLM answer is never shown unchecked. `check_explanation` rejects text that mentions a song or artist
that is not in the list, uses a number that was not in the provided facts, or skips a song. If the check
fails, or the API is missing or errors, the template explainer is used and the reason is returned.
"""
import os
import re
from typing import Dict, List, Optional, Tuple

from src.retriever import Doc, lookup, retrieve

DEFAULT_MODEL = "claude-sonnet-5-5"

SYSTEM_PROMPT = (
    "You explain music recommendations to a non-technical listener. Use ONLY the facts provided in the "
    "message. Do not mention any song, artist, album or number that is not in the facts. Do not claim to "
    "have heard the music. Write exactly one numbered line per recommended song, in the same order, "
    "each 1 or 2 plain sentences that say why it fits and, if the facts show one, what is an imperfect fit."
)

Results = List[Tuple[Dict, float, str]]


def facts_for(prefs: Dict, results: Results, docs: List[Doc]) -> List[Dict]:
    """Collect, for each recommended song, the facts an explanation is allowed to use."""
    facts = []
    for rank, (song, score, reasons) in enumerate(results, 1):
        genre_doc = lookup("genre", song["genre"], docs)
        mood_doc = lookup("mood", song["mood"], docs)
        tag_query = " ".join(song.get("mood_tags", []) if isinstance(song.get("mood_tags"), list) else [])
        extra = [d for d in retrieve(tag_query, docs, k=2) if d not in (genre_doc, mood_doc)] if tag_query else []
        notes = [d.text for d in (genre_doc, mood_doc) if d] + [d.text for d in extra[:1]]
        facts.append({
            "rank": rank,
            "title": song["title"],
            "artist": song["artist"],
            "genre": song["genre"],
            "mood": song["mood"],
            "energy": song["energy"],
            "score": round(score, 2),
            "reasons": reasons,
            "background": notes,
        })
    return facts


def profile_line(prefs: Dict) -> str:
    return (
        f"The listener likes {prefs.get('favorite_genre')} music with a {prefs.get('favorite_mood')} mood, "
        f"energy around {prefs.get('target_energy')}, "
        f"and {'likes' if prefs.get('likes_acoustic') else 'does not especially like'} acoustic sound."
    )


def build_prompt(prefs: Dict, facts: List[Dict]) -> str:
    lines = [profile_line(prefs), "", "Recommended songs and the facts you may use:"]
    for f in facts:
        lines.append(f"{f['rank']}. \"{f['title']}\" by {f['artist']} ({f['genre']}, {f['mood']}, energy {f['energy']}), "
                     f"score {f['score']}. Scoring reasons: {f['reasons'] or 'none'}.")
        for note in f["background"]:
            lines.append(f"   Background: {note}")
    lines.append("")
    lines.append(f"Write {len(facts)} numbered lines, one per song.")
    return "\n".join(lines)


def template_explanations(prefs: Dict, results: Results) -> List[str]:
    """Rule-based explanations built straight from the scoring reasons. Deterministic and safe."""
    out = []
    for rank, (song, score, reasons) in enumerate(results, 1):
        parts = [r for r in reasons.split("; ") if r]
        good = [p for p in parts if "(-" not in p]
        bad = [p for p in parts if "(-" in p]
        text = f"{rank}. \"{song['title']}\" by {song['artist']} scored {score:.2f}. "
        text += ("Points earned: " + "; ".join(good) + ". ") if good else "It earned very few points. "
        if bad:
            text += "Points lost: " + "; ".join(bad) + "."
        out.append(text.strip())
    return out


def _allowed_numbers(facts: List[Dict]) -> set:
    nums = set()
    for f in facts:
        for value in (f["score"], f["energy"]):
            nums.add(f"{value:g}")
            nums.add(f"{value:.2f}")
        for n in re.findall(r"\d+(?:\.\d+)?", f["reasons"] + " " + f["title"] + " " + " ".join(f["background"])):
            nums.add(n)
            nums.add(f"{float(n):g}")
    nums.update(str(f["rank"]) for f in facts)
    return nums


def check_explanation(text: str, facts: List[Dict], songs: List[Dict]) -> Optional[str]:
    """Return None if the text is acceptable, otherwise a short reason it was rejected."""
    n = len(facts)
    numbered = re.findall(r"^\s*(\d+)[.)]\s", text, flags=re.M)
    if [int(x) for x in numbered] != list(range(1, n + 1)):
        return f"expected {n} numbered lines, found {numbered}"

    lowered = text.lower()
    for f in facts:
        if f["title"].lower() not in lowered:
            return f"missing song '{f['title']}'"

    listed_titles = {f["title"].lower() for f in facts}
    listed_artists = {f["artist"].lower() for f in facts}
    for s in songs:
        title, artist = s["title"].lower(), s["artist"].lower()
        # (?<!\w)/(?!\w) instead of \b, so titles that end in punctuation ("HUMBLE.", "Hey Ya!") are still caught
        if len(title) > 3 and title not in listed_titles and re.search(rf"(?<!\w){re.escape(title)}(?!\w)", lowered):
            return f"mentions a song that is not in the list: '{s['title']}'"
        if len(artist) > 3 and artist not in listed_artists and re.search(rf"(?<!\w){re.escape(artist)}(?!\w)", lowered):
            return f"mentions an artist that is not in the list: '{s['artist']}'"

    allowed = _allowed_numbers(facts)
    body = re.sub(r"^\s*\d+[.)]\s", "", text, flags=re.M)
    for num in re.findall(r"\d+(?:\.\d+)?", body):
        if num not in allowed and not re.fullmatch(r"(19|20)\d\d", num):
            return f"uses a number that was not in the facts: {num}"
    return None


def llm_explanations(prefs: Dict, results: Results, docs: List[Doc], songs: List[Dict],
                     client=None, model: Optional[str] = None) -> Tuple[Optional[List[str]], str]:
    """Ask Claude for explanations. Returns (lines or None, status). None means "use the template"."""
    if client is None:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return None, "no ANTHROPIC_API_KEY set"
        try:
            import anthropic
            client = anthropic.Anthropic()
        except ImportError:
            return None, "anthropic package not installed"
    facts = facts_for(prefs, results, docs)
    try:
        reply = client.messages.create(
            model=model or os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL),
            max_tokens=700,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(prefs, facts)}],
        )
        text = "".join(getattr(block, "text", "") for block in reply.content).strip()
    except Exception as exc:  # network, auth, rate limit: never crash the recommender
        return None, f"API error: {type(exc).__name__}"
    problem = check_explanation(text, facts, songs)
    if problem:
        return None, f"guardrail rejected the LLM text ({problem})"
    return [line.strip() for line in text.splitlines() if line.strip()], "llm"


def explain(prefs: Dict, results: Results, docs: List[Doc], songs: List[Dict],
            use_llm: bool = True, client=None) -> Tuple[List[str], str]:
    """Best available explanation and which explainer produced it ("llm", "template", or a fallback reason)."""
    if use_llm:
        lines, status = llm_explanations(prefs, results, docs, songs, client=client)
        if lines:
            return lines, "llm"
        return template_explanations(prefs, results), f"template (fallback: {status})"
    return template_explanations(prefs, results), "template"
