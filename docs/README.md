# 🎵 Music Recommender Simulation

## Project Summary

This project is a small content-based music recommender written in Python. It loads a 48-song catalog of **real songs by 27 real artists** (Michael Jackson, Prince, Kendrick Lamar, Freddie Gibbs, OutKast, Coldplay, Beyoncé, Childish Gambino, 21 Savage, and more) from a CSV file, compares every song to a user's "taste profile," and returns a ranked top-5 list. Every recommendation comes with plain-language reasons showing exactly which points the song earned. I tested it on 14 profiles, including adversarial ones, and documented where it works well and where it is biased in `model_card.md`.

---

## How The System Works

**Real-world recommenders.** Big platforms like Spotify and YouTube mix two main ideas. *Collaborative filtering* uses the behavior of many users (likes, skips, playlists, listening history) to say "people who liked what you liked also liked this." *Content-based filtering* uses the attributes of the songs themselves (genre, mood, tempo, energy) to find songs similar to what a user already likes. Real systems combine these with huge amounts of data. My version uses only the content-based idea, with no user history.

**What each piece is.**

- **Input data:** the songs in `data/songs.csv`.
- **User preferences:** a taste profile I write by hand.
- **Ranking:** a scoring rule judges each song, then the songs are sorted by score.

**Song features:** title, artist, album, genre, mood, energy, tempo (bpm), valence, danceability, acousticness, plus stretch attributes (artist monthly listeners, release year, song length in minutes, mood tags, explicit flag). The core scorer uses genre, mood, energy, and acousticness; the stretch attributes are described below.

**Taste profile:** `favorite_genre`, `favorite_mood`, `target_energy` (0.0 to 1.0), and `likes_acoustic` (True or False), plus optional stretch preferences.

**Algorithm recipe.** Each song starts at 0 and earns points:

| Rule | Points |
|---|---|
| Genre matches the user's favorite | +2.0 |
| Mood matches the user's favorite | +1.0 |
| Energy closeness: `1.5 x (1 - abs(song energy - target))` | 0 to 1.5 |
| Acoustic fit (acoustic fans reward acousticness, others reward its absence): `0.5 x fit` | 0 to 0.5 |

`score_song` judges one song and returns the score plus a list of reasons. `recommend_songs` applies that judge to every song and sorts from highest to lowest, which is the ranking step.

**Expected bias.** Genre is worth the most points, so the system may favor songs in the user's genre even when the mood or energy is a poor fit.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app from the repo root:

   ```bash
   python -m src.main
   ```

### Running Tests

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Command: `python -m src.main` (the program prints 14 profiles; four are shown here, and the rest are below or in `sample_output.txt`).

```
Profile: Smooth Pop (Michael Jackson fan)
  genre=pop, mood=moody, energy=0.65, likes_acoustic=False
----------------------------------------------------------------
1. Billie Jean by Michael Jackson  [pop/moody]
   Album: Thriller (1982)
   Score: 4.99
     - genre match: pop (+2.0)
     - mood match: moody (+1.0)
     - energy 0.65 vs target 0.65 (+1.50)
     - non-acoustic fit (+0.49)
2. When Doves Cry by Prince  [pop/moody]
   Album: Purple Rain (1984)
   Score: 4.97
     - genre match: pop (+2.0)
     - mood match: moody (+1.0)
     - energy 0.65 vs target 0.65 (+1.50)
     - non-acoustic fit (+0.47)
3. Suit & Tie by Justin Timberlake  [pop/confident]
   Album: The 20/20 Experience (2013)
   Score: 3.95
     - genre match: pop (+2.0)
     - energy 0.65 vs target 0.65 (+1.50)
     - non-acoustic fit (+0.45)
4. Hey Ya! by OutKast  [pop/playful]
   Album: Speakerboxxx/The Love Below (2003)
   Score: 3.64
     - genre match: pop (+2.0)
     - energy 0.87 vs target 0.65 (+1.17)
     - non-acoustic fit (+0.47)
5. Human Nature by Michael Jackson  [pop/chill]
   Album: Thriller (1982)
   Score: 3.55
     - genre match: pop (+2.0)
     - energy 0.45 vs target 0.65 (+1.20)
     - non-acoustic fit (+0.35)
```

```
Profile: Hip-Hop Confidence
  genre=hip-hop, mood=confident, energy=0.62, likes_acoustic=False
----------------------------------------------------------------
1. HUMBLE. by Kendrick Lamar  [hip-hop/confident]
   Album: DAMN. (2017)
   Score: 5.00
     - genre match: hip-hop (+2.0)
     - mood match: confident (+1.0)
     - energy 0.62 vs target 0.62 (+1.50)
     - non-acoustic fit (+0.50)
2. Scottie Beam by Freddie Gibbs  [hip-hop/confident]
   Album: Alfredo (2020)
   Score: 4.95
     - genre match: hip-hop (+2.0)
     - mood match: confident (+1.0)
     - energy 0.60 vs target 0.62 (+1.47)
     - non-acoustic fit (+0.47)
3. A Lot by 21 Savage  [hip-hop/reflective]
   Album: I Am > I Was (2018)
   Score: 3.95
     - genre match: hip-hop (+2.0)
     - energy 0.60 vs target 0.62 (+1.47)
     - non-acoustic fit (+0.48)
4. Bank Account by 21 Savage  [hip-hop/gritty]
   Album: Issa Album (2017)
   Score: 3.94
     - genre match: hip-hop (+2.0)
     - energy 0.65 vs target 0.62 (+1.46)
     - non-acoustic fit (+0.49)
5. Alright by Kendrick Lamar  [hip-hop/hopeful]
   Album: To Pimp a Butterfly (2015)
   Score: 3.92
     - genre match: hip-hop (+2.0)
     - energy 0.60 vs target 0.62 (+1.47)
     - non-acoustic fit (+0.45)
```

```
Profile: Deep Intense Rock
  genre=rock, mood=intense, energy=0.88, likes_acoustic=False
----------------------------------------------------------------
1. Everlong by Foo Fighters  [rock/intense]
   Album: The Colour and the Shape (1997)
   Score: 5.00
     - genre match: rock (+2.0)
     - mood match: intense (+1.0)
     - energy 0.88 vs target 0.88 (+1.50)
     - non-acoustic fit (+0.49)
2. Beat It by Michael Jackson  [rock/intense]
   Album: Thriller (1982)
   Score: 4.89
     - genre match: rock (+2.0)
     - mood match: intense (+1.0)
     - energy 0.82 vs target 0.88 (+1.41)
     - non-acoustic fit (+0.48)
3. Let's Go Crazy by Prince  [rock/euphoric]
   Album: Purple Rain (1984)
   Score: 3.98
     - genre match: rock (+2.0)
     - energy 0.88 vs target 0.88 (+1.50)
     - non-acoustic fit (+0.48)
4. Smells Like Teen Spirit by Nirvana  [rock/angry]
   Album: Nevermind (1991)
   Score: 3.97
     - genre match: rock (+2.0)
     - energy 0.90 vs target 0.88 (+1.47)
     - non-acoustic fit (+0.50)
5. Even Flow by Pearl Jam  [rock/restless]
   Album: Ten (1991)
   Score: 3.94
     - genre match: rock (+2.0)
     - energy 0.85 vs target 0.88 (+1.46)
     - non-acoustic fit (+0.48)
```

```
Profile: Stadium Singalong (Coldplay fan)
  genre=rock, mood=hopeful, energy=0.66, likes_acoustic=False
----------------------------------------------------------------
1. Yellow by Coldplay  [rock/hopeful]
   Album: Parachutes (2000)
   Score: 5.00
     - genre match: rock (+2.0)
     - mood match: hopeful (+1.0)
     - energy 0.66 vs target 0.66 (+1.50)
     - non-acoustic fit (+0.50)
2. Beat It by Michael Jackson  [rock/intense]
   Album: Thriller (1982)
   Score: 3.75
     - genre match: rock (+2.0)
     - energy 0.82 vs target 0.66 (+1.26)
     - non-acoustic fit (+0.48)
3. Even Flow by Pearl Jam  [rock/restless]
   Album: Ten (1991)
   Score: 3.70
     - genre match: rock (+2.0)
     - energy 0.85 vs target 0.66 (+1.22)
     - non-acoustic fit (+0.48)
4. Everlong by Foo Fighters  [rock/intense]
   Album: The Colour and the Shape (1997)
   Score: 3.67
     - genre match: rock (+2.0)
     - energy 0.88 vs target 0.66 (+1.17)
     - non-acoustic fit (+0.49)
5. Purple Rain by Prince  [rock/emotional]
   Album: Purple Rain (1984)
   Score: 3.66
     - genre match: rock (+2.0)
     - energy 0.50 vs target 0.66 (+1.26)
     - non-acoustic fit (+0.40)
```

**Why *Let's Go Crazy* is #3 for Deep Intense Rock:** it is a rock song with energy 0.88, exactly the target, so it earns the genre points (+2.0) and the full energy points (+1.50). It has the wrong mood (euphoric, not intense), which only costs it the +1.0 mood bonus. *Everlong* ranks #1 because it also matches the mood.

---

## Experiments You Tried

**Adversarial profiles.**

```
Profile: Conflicting (sad but 0.9 energy)
  genre=soul, mood=sad, energy=0.9, likes_acoustic=False
----------------------------------------------------------------
1. Ain't No Sunshine by Bill Withers  [soul/sad]
   Album: Just As I Am (1971)
   Score: 3.74
     - genre match: soul (+2.0)
     - mood match: sad (+1.0)
     - energy 0.30 vs target 0.90 (+0.60)
     - non-acoustic fit (+0.14)
2. It's Been Awhile by Staind  [post-grunge/sad]
   Album: Break the Cycle (2001)
   Score: 2.40
     - mood match: sad (+1.0)
     - energy 0.55 vs target 0.90 (+0.98)
     - non-acoustic fit (+0.42)
3. Trouble by Coldplay  [rock/sad]
   Album: Parachutes (2000)
   Score: 2.20
     - mood match: sad (+1.0)
     - energy 0.50 vs target 0.90 (+0.90)
     - non-acoustic fit (+0.30)
4. Smells Like Teen Spirit by Nirvana  [rock/angry]
   Album: Nevermind (1991)
   Score: 2.00
     - energy 0.90 vs target 0.90 (+1.50)
     - non-acoustic fit (+0.50)
5. Master of Puppets by Metallica  [metal/angry]
   Album: Master of Puppets (1986)
   Score: 1.97
     - energy 0.92 vs target 0.90 (+1.47)
     - non-acoustic fit (+0.50)
```

The soul/sad song ranks first even though its energy (0.30) is far from the 0.9 target. Genre and mood together (+3.0) outweigh the energy gap.

```
Profile: Unknown genre (k-pop)
  genre=k-pop, mood=euphoric, energy=0.8, likes_acoustic=False
----------------------------------------------------------------
1. One More Time by Daft Punk  [electronic/euphoric]
   Album: Discovery (2001)
   Score: 2.92
     - mood match: euphoric (+1.0)
     - energy 0.85 vs target 0.80 (+1.43)
     - non-acoustic fit (+0.49)
2. Let's Go Crazy by Prince  [rock/euphoric]
   Album: Purple Rain (1984)
   Score: 2.86
     - mood match: euphoric (+1.0)
     - energy 0.88 vs target 0.80 (+1.38)
     - non-acoustic fit (+0.48)
3. Harder, Better, Faster, Stronger by Daft Punk  [electronic/intense]
   Album: Discovery (2001)
   Score: 1.99
     - energy 0.80 vs target 0.80 (+1.50)
     - non-acoustic fit (+0.49)
4. Beat It by Michael Jackson  [rock/intense]
   Album: Thriller (1982)
   Score: 1.96
     - energy 0.82 vs target 0.80 (+1.47)
     - non-acoustic fit (+0.48)
5. DNA. by Kendrick Lamar  [hip-hop/intense]
   Album: DAMN. (2017)
   Score: 1.93
     - energy 0.85 vs target 0.80 (+1.43)
     - non-acoustic fit (+0.50)
```

No song has the genre "k-pop," so nobody gets genre points. The ranking falls back to mood and energy, and the top two songs are only 0.06 points apart.

**Weight shift (genre 2.0 -> 1.0, energy 1.5 -> 3.0).** The #1 song changed for only two of 10 profiles (*Conflicting (sad but 0.9 energy)* went from *Ain't No Sunshine* to *Smells Like Teen Spirit*; *Middle-of-the-road (no genre fit)* went from *Smells Like Teen Spirit* to *Blue Train*). The others kept the same #1. The change made results different, not clearly better. Full table in `model_card.md`.

---

## Stretch: Additional Song Attributes

Besides the core columns, the catalog has these extra columns: `album`, `artist_monthly_listeners` (a Spotify-style popularity measure for the artist), `release_year`, `duration_min` (song length in minutes, for example 4.9 = 4:54), `mood_tags`, and `explicit`. The scorer uses them **only when a profile asks for them**.

| New rule | Profile key | Points |
|---|---|---|
| Artist listeners closeness (log scale; 1,000x apart = 0) | `target_monthly_listeners` | up to +1.0 |
| Release-year closeness (fades to 0 at 20 years apart) | `preferred_year` | up to +0.75 |
| Song-length closeness (fades to 0 at 3 minutes apart) | `target_duration_min` | up to +0.5 |
| Overlapping mood tags | `liked_tags` | +0.4 each, max +1.2 |
| Explicit song (user avoids it) | `avoid_explicit` | -1.0 |

The output shows the album and release year next to each song (for example, `Album: Thriller (1982)`). In the CSV, listener counts are stored as plain numbers (89563979) so the file stays valid, and the program prints them with commas (89,563,979).

Example (Deep-Cut Hunter, who wants smaller artists and gritty tracks):

```
Profile: Deep-Cut Hunter (smaller artists)
  genre=hip-hop, mood=gritty, energy=0.6, likes_acoustic=False
  extra: target_monthly_listeners=4000000, liked_tags=['gritty', 'laid-back'], preferred_year=2015
----------------------------------------------------------------
1. Thuggin' by Freddie Gibbs  [hip-hop/gritty]
   Album: Piñata (2014)
   Score: 7.38
     - genre match: hip-hop (+2.0)
     - mood match: gritty (+1.0)
     - energy 0.65 vs target 0.60 (+1.42)
     - non-acoustic fit (+0.45)
     - artist listeners 3,841,025 vs target 4,000,000 (+0.99)
     - released 2014 vs preferred 2015 (+0.71)
     - mood tags: gritty, laid-back (+0.80)
2. Bank Account by 21 Savage  [hip-hop/gritty]
   Album: Issa Album (2017)
   Score: 6.65
     - genre match: hip-hop (+2.0)
     - mood match: gritty (+1.0)
     - energy 0.65 vs target 0.60 (+1.42)
     - non-acoustic fit (+0.49)
     - artist listeners 41,021,112 vs target 4,000,000 (+0.66)
     - released 2017 vs preferred 2015 (+0.68)
     - mood tags: gritty (+0.40)
3. 1985 by Freddie Gibbs  [hip-hop/relaxed]
   Album: Alfredo (2020)
   Score: 6.23
     - genre match: hip-hop (+2.0)
     - energy 0.55 vs target 0.60 (+1.43)
     - non-acoustic fit (+0.45)
     - artist listeners 3,841,025 vs target 4,000,000 (+0.99)
     - released 2020 vs preferred 2015 (+0.56)
     - mood tags: gritty, laid-back (+0.80)
```

Without the extra attributes, this profile's top 3 was *Bank Account*, *Thuggin'*, *A Lot*. With them, it is *Thuggin'*, *Bank Account*, *1985*, which favors artists closer to the 4 million-listener target (Freddie Gibbs has 3.8 million) and releases near 2015.

**Known weakness:** the explicit penalty (-1.0) is a nudge, not a filter. The "Clean Mainstream Rap" profile avoids explicit songs, but *Scottie Beam* (explicit) still ranks #4 with the penalty applied (4.92, or 5.92 without it). The Kendrick Lamar songs are marked not explicit because the Spotify listing of *DAMN.* shows no explicit tag, so the penalty only affects the Freddie Gibbs, Beyoncé, Childish Gambino, and 21 Savage songs. An explicit flag depends on which version of an album is in the catalog.

---

## Data Sources and What Is Real

All artists, songs, and albums are real. I verified these fields against public pages on **2026-11-19**:

- **Release year and song length:** Wikipedia album and song pages (or mirrors of them), plus a Northsound track listing for *Ease* (3:27). Albums credited to a duo (*Piñata* with Madlib, *Alfredo* with The Alchemist) are listed under Freddie Gibbs.
- **Artist monthly listeners:** the [kworb.net Spotify listener ranking](https://kworb.net/spotify/listeners.html), read the same day. These numbers change daily.
- **When a source disagreed or gave no value** (for example a missing track length or a conflicting release date), I picked a different song from a verified album instead of guessing.
- **Some listener counts did not come from kworb:** John Coltrane (4,500,000) is only a placeholder guess, and the Ahmad Jamal Trio figure (457,050) comes from an older third-party page.
- **Also not from kworb:** Miles Davis (2,800,000) and Whirr (818,800) were not on the page I could read, so these are the Spotify figures the person who built this catalog gave me.

These fields are **my own estimates, not measured values**: genre, mood, energy, tempo, valence, danceability, acousticness, mood tags, and the explicit flags.

---

## Limitations and Risks

- The catalog is small (48 songs), and 14 of them come from just four artists.
- Hip-hop is 12 of the 48 songs (25%), while four genres have only one song.
- Genre matching is an exact word match, so a "pop-funk" song gets no credit for a "pop" fan.
- It ignores lyrics and user history, and the core score ignores the stretch attributes unless a profile asks for them.
- The audio-style numbers are my estimates, so a 0.02-point gap between two songs is not meaningful.

More detail is in `model_card.md`.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

*(Write 1 to 2 paragraphs here in your own words: what you learned about how recommenders turn data into predictions, and where bias or unfairness could show up.)*


---

# Applied AI System (Final Project)

**Base project:** the Music Recommender Simulation above (70 songs, rule-based scoring, 4 scoring modes, diversity penalty).
**What I extended it into:** a small applied AI system that checks its input, retrieves background knowledge, scores songs, says how confident it is, explains the result in plain language with an optional Claude call, and logs every request.

## What was added

| Piece | File | What it does |
|---|---|---|
| Input guardrails | `src/validators.py` | Repairs case, spacing, close spellings and out-of-range energy; rejects missing or non-numeric fields instead of silently returning a list. |
| Knowledge base + retrieval (RAG-lite) | `data/knowledge_base.json`, `src/retriever.py` | 19 genre and 25 mood entries (description plus neighbor labels). Retrieval gives the scorer related labels (soul is near r&b, sad is near moody) and gives the explainer facts to quote. |
| Related-label credit | `src/recommender.py` | +0.75 for a neighboring genre and +0.35 for a neighboring mood, only when the profile carries them. Fixes the "exact label only" limitation in my model card. |
| Confidence score | `src/confidence.py` | High / Medium / Low from how close the #1 song is to the best possible score, how many songs match the favorite genre, how long the weak tail is, how far the energy is from the request, and whether the genre or mood exists at all. |
| Explainer with fallback | `src/explainer.py` | Claude writes one plain-language line per song from the facts only. A guardrail rejects any answer that names a song or artist outside the list, invents a number, or skips a song. If the check fails, there is no key or the API errors, the rule-based explanation is used. `--no-llm` forces it. |
| Logging | `src/assistant.py`, `logs/assistant.log` | One JSON line per request: cleaned profile, warnings, top songs, confidence, which explainer was used. |
| Reliability harness | `eval.py`, `tests/test_assistant.py` | 30 scripted checks and 44 pytest tests. No network needed. |

## Architecture

The diagram is in [`diagrams/architecture.mmd`](diagrams/architecture.mmd) (paste it into https://mermaid.live or view it on GitHub). In words:

`profile -> validator -> (errors stop here) -> retriever (related labels) -> scorer and ranker -> confidence -> explainer (Claude, checked by a guardrail, or the template) -> report`, with every step writing to the log. A person reads the table, the reasons and the confidence label; `eval.py` and `pytest` are the automated checks.

## Setup and running

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your key"        # optional; without it the rule-based explainer is used

python3 -m src.assistant --profile "Late-Night Jazz"
python3 -m src.assistant --genre pop --mood sad --energy 0.4 --acoustic
python3 -m src.assistant --genre pop --mood sad --no-llm     # force the rule-based explainer
python3 -m src.assistant --list-profiles
python3 eval.py                                              # reliability report
python3 -m pytest -q                                         # 44 tests
```

## Sample interactions (real output, `--no-llm`)

**1. A well-covered taste** (`--profile "Late-Night Jazz"`): Confidence **High (0.81)**.
Top 5: *Naima*, *Blue in Green*, *I Love Music*, *Mercy Mercy Me (The Ecology)*, *Blue Train*. Slot 4 is a soul song that entered through the related-genre credit (+0.75); slot 5 shows the diversity penalty (`artist already picked 1x (-0.60)`).

**2. A taste the catalog cannot serve** (`--genre polka --mood zzz --energy 1.7`):
```
  warning: genre 'polka' is not in the catalog, so it cannot earn genre points. Known genres: ...
  warning: mood 'zzz' is not in the catalog, so it cannot earn mood points. Known moods: ...
  warning: target_energy 1.7 is outside 0 to 1; using 1.0.
Confidence: Low (0.14)
  Low confidence: the catalog has little that fits this taste. Treat this list as a rough guess.
```
Before this project the same input returned five songs with no warning.

**3. Unusable input** (`--genre pop --mood sad --energy abc`) is refused with a clear message instead of a stack trace.

## Reliability and testing

`python3 eval.py` result: **30 of 30 checks passed**, and **44 of 44 pytest tests passed**.

| Area | What I checked | Result |
|---|---|---|
| Profiles | 10 profiles with a hand-written expectation (confidence label, top song's genre, warning when the genre is unknown) | 10/10 |
| Bad input | 12 malformed profiles (energy 5, energy "loud", None, empty dict, a list, 5,000-character genre, emoji, code-like text, unknown fields, text year) | 12/12 repaired or rejected, 0 crashes |
| LLM guardrail | Simulated answers: grounded, names a song outside the list, names an artist outside the list, invents a number, skips a song, free-form chatter | 6/6 |
| Related-label credit | Changes the top 5 for 12 of 14 profiles; changes the #1 pick for 0 of 14 | as intended |
| Confidence | Average share of the top 5 matching the favorite genre or mood: High lists 98%, Medium 70%, Low 40% | label tracks quality |

**What the testing caught.** (1) My first confidence formula gave the "sad but 0.9 energy" profile a High score although the list ignored the energy request, so I added an energy-fit signal and it became Medium. (2) The guardrail's first version used a plain `\b` word-boundary check and missed song titles that end in punctuation (*HUMBLE.*, *Hey Ya!*), so a made-up recommendation of *HUMBLE.* got through; `eval.py` caught it and there is now a regression test.

**Limits of this evidence.** The Claude call was tested only with a stand-in client (no live API request in my test environment), so it still needs one run with a real key (see "Live check" below). The confidence thresholds (0.75 and 0.50) were set by hand on my 14 profiles, so they may not transfer to other catalogs. The knowledge base is hand-written by me with AI help, not an authoritative source.

## Responsible use

- **Misuse:** the risk is low, but the explainer could present a weak list with false authority. That is why it only quotes provided facts, is checked by the guardrail, and the report always shows the confidence label and the real score reasons.
- **Bias:** the catalog is 19 percent hip-hop and has one song in several genres, so fans of small genres get worse lists; the confidence label now says so when the match is weak. It does not fix the missing data.
- **Privacy:** the log stores the taste profile and the recommended titles, not names or accounts. Delete `logs/` before sharing a repo if the profiles are personal.
- **Surprise:** the biggest gain came from the least "AI" part: validating input and saying "Low confidence" changed the experience more than any model call.

## Live check with Claude

*(Fill this in after you run it once: `python3 -m src.assistant --profile "Late-Night Jazz"` with `ANTHROPIC_API_KEY` set. Paste the output below and note whether the header says `Explanations (llm)` or `template (fallback: ...)` and why.)*
