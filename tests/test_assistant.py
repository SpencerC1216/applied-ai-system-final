"""Tests for the applied-AI layer: validators, retrieval, confidence, explainer guardrails, pipeline."""
import json
from types import SimpleNamespace

import pytest

from src.assistant import get_logger, run
from src.confidence import assess
from src.explainer import check_explanation, explain, facts_for, template_explanations
from src.recommender import load_songs, recommend_songs
from src.retriever import load_kb, related_labels, retrieve
from src.validators import validate_profile

SONGS = load_songs("data/songs.csv")
DOCS = load_kb()
GOOD = {"favorite_genre": "pop", "favorite_mood": "moody", "target_energy": 0.65, "likes_acoustic": False}


def fake_client(text=None, error=None):
    """Stand-in for the Anthropic client so tests never touch the network."""
    def create(**kwargs):
        if error:
            raise error
        return SimpleNamespace(content=[SimpleNamespace(text=text)])
    return SimpleNamespace(messages=SimpleNamespace(create=create))


# ---------- validators ----------
def test_valid_profile_passes_unchanged():
    r = validate_profile(GOOD, SONGS)
    assert r.ok and not r.warnings and r.prefs == GOOD


def test_energy_is_clamped_with_warning():
    r = validate_profile({**GOOD, "target_energy": 1.7}, SONGS)
    assert r.ok and r.prefs["target_energy"] == 1.0 and any("outside 0 to 1" in w for w in r.warnings)


def test_spelling_and_case_are_repaired():
    r = validate_profile({**GOOD, "favorite_genre": " Hip Hop ", "favorite_mood": "SADD"}, SONGS)
    assert r.prefs["favorite_genre"] == "hip-hop" and r.prefs["favorite_mood"] == "sad"


def test_unknown_genre_is_kept_but_warned():
    r = validate_profile({**GOOD, "favorite_genre": "polka"}, SONGS)
    assert r.ok and any("not in the catalog" in w for w in r.warnings)


@pytest.mark.parametrize("bad", [{"target_energy": "loud"}, {"favorite_genre": ""}, {"likes_acoustic": "maybe"}])
def test_unfixable_input_is_an_error_not_a_crash(bad):
    assert not validate_profile({**GOOD, **bad}, SONGS).ok


def test_missing_required_field_and_non_dict():
    assert not validate_profile({"favorite_genre": "pop"}, SONGS).ok
    assert not validate_profile("pop", SONGS).ok


def test_bad_optional_fields_are_dropped_not_fatal():
    r = validate_profile({**GOOD, "preferred_year": "1990", "bogus": 1}, SONGS)
    assert r.ok and "preferred_year" not in r.prefs and len(r.warnings) == 2


# ---------- retrieval and related labels ----------
def test_retrieve_finds_relevant_entry_and_ignores_nonsense():
    assert retrieve("hazy dreamy guitar", DOCS)[0].name == "dreamy"
    assert retrieve("qqqq", DOCS) == []


def test_related_labels_for_known_and_unknown():
    assert "r&b" in related_labels({"favorite_genre": "soul", "favorite_mood": "sad"}, DOCS)["related_genres"]
    assert related_labels({"favorite_genre": "polka", "favorite_mood": "zzz"}, DOCS) == {"related_genres": [], "related_moods": []}


def test_related_genre_earns_partial_credit_only_when_asked():
    plain = recommend_songs(GOOD, SONGS, 50, diversity=False)
    boosted = recommend_songs({**GOOD, **related_labels(GOOD, DOCS)}, SONGS, 50, diversity=False)
    assert not any("related" in ex for _, _, ex in plain)
    assert any("related genre" in ex for _, _, ex in boosted)


# ---------- confidence ----------
def test_confident_for_covered_genre_and_low_for_unknown():
    good = validate_profile({**GOOD, "favorite_genre": "hip-hop", "favorite_mood": "confident"}, SONGS)
    r1 = recommend_songs(good.prefs, SONGS, 5)
    assert assess(r1, good.prefs, good.warnings).label == "High"
    bad = validate_profile({**GOOD, "favorite_genre": "polka", "favorite_mood": "zzz"}, SONGS)
    r2 = recommend_songs(bad.prefs, SONGS, 5)
    assert assess(r2, bad.prefs, bad.warnings).label == "Low"


def test_confidence_drops_when_energy_request_is_ignored():
    p = validate_profile({"favorite_genre": "soul", "favorite_mood": "sad", "target_energy": 0.9, "likes_acoustic": False}, SONGS)
    r = recommend_songs(p.prefs, SONGS, 5)
    assert assess(r, p.prefs, p.warnings).label != "High"


def test_empty_results_are_low_confidence():
    assert assess([], GOOD, []).label == "Low"


# ---------- explainer guardrails ----------
def _setup(k=3):
    prefs = {**GOOD, **related_labels(GOOD, DOCS)}
    results = recommend_songs(prefs, SONGS, k)
    return prefs, results, facts_for(prefs, results, DOCS)


def test_template_explanation_covers_every_song():
    prefs, results, _ = _setup()
    lines = template_explanations(prefs, results)
    assert len(lines) == 3 and all(r[0]["title"] in l for r, l in zip(results, lines))


def test_guardrail_accepts_grounded_text():
    prefs, results, facts = _setup()
    text = "\n".join(f"{f['rank']}. {f['title']} fits because it is {f['genre']} with a {f['mood']} feel." for f in facts)
    assert check_explanation(text, facts, SONGS) is None


def test_guardrail_rejects_song_not_in_list():
    prefs, results, facts = _setup()
    other = next(s for s in SONGS if s["title"] not in {f["title"] for f in facts} and len(s["title"]) > 5)
    text = "\n".join(f"{f['rank']}. {f['title']} is great." for f in facts) + f"\nYou might also like {other['title']}."
    assert "not in the list" in check_explanation(text, facts, SONGS)


def test_guardrail_rejects_invented_number_and_missing_line():
    prefs, results, facts = _setup()
    lines = [f"{f['rank']}. {f['title']} fits." for f in facts]
    assert "number" in check_explanation("\n".join(lines[:2] + [lines[2] + " It has 987 plays."]), facts, SONGS)
    assert "expected" in check_explanation("\n".join(lines[:2]), facts, SONGS)


def test_llm_text_is_used_when_it_passes_the_guardrail():
    prefs, results, facts = _setup()
    text = "\n".join(f"{f['rank']}. {f['title']} matches the mood." for f in facts)
    lines, source = explain(prefs, results, DOCS, SONGS, client=fake_client(text))
    assert source == "llm" and len(lines) == 3


def test_falls_back_to_template_on_bad_llm_text_and_on_api_error():
    prefs, results, _ = _setup()
    _, source = explain(prefs, results, DOCS, SONGS, client=fake_client("just chatting, no list"))
    assert source.startswith("template (fallback: guardrail")
    lines, source = explain(prefs, results, DOCS, SONGS, client=fake_client(error=TimeoutError()))
    assert "API error" in source and len(lines) == 3


def test_no_llm_flag_and_missing_key_use_template(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    prefs, results, _ = _setup()
    assert explain(prefs, results, DOCS, SONGS, use_llm=False)[1] == "template"
    assert "no ANTHROPIC_API_KEY" in explain(prefs, results, DOCS, SONGS, use_llm=True)[1]


# ---------- pipeline and logging ----------
def test_pipeline_end_to_end_and_log_line(tmp_path):
    log = tmp_path / "a.log"
    rep = run(GOOD, SONGS, DOCS, k=5, use_llm=False, logger=get_logger(str(log)))
    assert rep.ok and len(rep.results) == 5 and rep.confidence and rep.explainer == "template"
    entry = json.loads(log.read_text().splitlines()[-1])
    assert entry["ok"] and entry["explainer"] == "template" and len(entry["top"]) == 5


def test_pipeline_rejects_bad_profile_without_recommending(tmp_path):
    rep = run({"favorite_genre": "pop"}, SONGS, DOCS, use_llm=False, logger=get_logger(str(tmp_path / "b.log")))
    assert not rep.ok and rep.results == [] and rep.errors


def test_guardrail_catches_titles_that_end_in_punctuation():
    """Regression: a plain \\b regex missed 'HUMBLE.' and 'Hey Ya!' because '.' and '!' are not word characters."""
    prefs, results, facts = _setup()
    text = "\n".join(f"{f['rank']}. {f['title']} fits." for f in facts) + "\nAlso try HUMBLE. by someone."
    assert "not in the list" in check_explanation(text, facts, SONGS)
