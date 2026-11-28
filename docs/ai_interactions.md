# AI Interactions Log

> Challenges documented here: **Challenge 1 (Advanced Song Features, via an agentic workflow)**, **Challenge 2 (Multiple Scoring Modes, Strategy pattern)**, **Challenge 3 (Diversity Penalty)** and **Challenge 4 (Visual Summary Table)**.

---

## Agentic Workflow (SF8)

**What task did you give the agent?**

Add more than 5 new attributes to the song catalog and update the scoring to use them without breaking the existing tests. Then revise them in steps: release year instead of decade, popularity from the artist's Spotify monthly listeners, song length, release month and day plus an album name, replace the fictional songs with real ones by real artists, then switch song length to minutes, add five more artists, add four songs in other genres (shoegaze, grunge/alt rock, jazz), and drop the release month/day and language columns, then add four more rock/metal songs (Soundgarden, Creed, Staind, Deftones) two Bad Bunny songs, Suit & Tie by Justin Timberlake, and four jazz songs (three by John Coltrane, one by the Ahmad Jamal Trio).

**Prompts used:**

<!-- EDIT: replace/extend these with the exact prompts you typed, in your own words. -->
1. "i want the stretch rn"
2. "replace release decade with release year, do popularity off the artist by spotify monthly listeners"
3. "also add the time length of the song"
4. "can you also do next to the release year, the release month and release day and also add an album name. Use only real artist example such as kendrick lamar, prince, michael jackson, freddie gibbs"
5. "put the duration in minutes and add some more artist like outkast, coldplay, beyonce, childish gambino, 21 savage. Would it be bad to have a big list of songs for the csv data?"
6. "also add the other songs: ease by whirr, everlong by foo fighters, even flow by pearl jam, blue in green by miles davis; add commas to the monthly listeners, remove the language, and remove release day and month"
7. "add black hole sun, higher by creed, it's been awhile by staind, change by deftones"
8. "Add, EoO and dTMF by bad bunny"
9. "add suit and tie by justin timberlake"
10. "add giant steps, naima and blue train by john coltrane, i love music by ahmad jamal trio"
11. "add milestones by miles daivs and my favorite things by john coltrane, also which other genres should I add?"
12. Later rounds of "add ... by ..." for hip-hop, reggae, shoegaze, soul, country, classical, k-pop and r&b songs, plus corrections I gave from Spotify (album names, song lengths, listener counts), which brought the catalog from 48 to 70 songs.

**What did the agent generate or change?**

- `data/songs.csv`: now 70 real songs by 44 real artists with 16 columns (10 original columns plus 6 new ones). New columns: `album`, `artist_monthly_listeners`, `release_year`, `duration_min` (minutes, e.g. 4.9 = 4:54), `mood_tags`, `explicit`.
- `src/recommender.py`: `load_songs` converts the new fields; `score_song` gained five optional rules (artist-listener closeness on a log scale, release-year closeness, song-length closeness, mood-tag overlap, explicit penalty). `Song` and `UserProfile` got the new fields **with defaults**.
- `src/main.py`: fourteen profiles (7 normal, 3 edge cases, 4 stretch) and a printout that shows album and release year.
- `tests/test_recommender.py`: 19 tests in total (13 for the attributes and the original rules, 3 for the diversity penalty, 3 for scoring modes).
- Research: the agent searched and read public pages (Wikipedia, kworb.net) to get release years, track lengths, and monthly listeners instead of recalling them.

**What did you verify or fix manually?**

- Ran `pytest`: 13 passed.
- **A fact check caught a mistake.** I would have guessed *Thriller* came out on 30 November 1982. The page I read says 29 November 1982, so the CSV uses that.
- **Facts I could not verify, so the songs were dropped:** Brian Eno, J Dilla, Bob Dylan, Bad Bunny, and Bob Marley (Miles Davis was dropped at first, then added back later with a listener count you supplied). Pages gave a missing day, a missing track length, or no listener count, and I did not want to guess. I replaced them with songs whose date, length, and listener count I could read.
- **What is still my estimate:** genre, mood, energy, tempo, valence, danceability, acousticness, mood tags, and explicit flags. I wrote these myself, so they should be double-checked.
- - **Songs swapped for lack of a verifiable fact:** *Viva la Vida* (no track length found) became *Trouble*; *Crazy in Love* (conflicting release dates) became *Hold Up*; *Ms. Jackson* (no clear date) became *The Way You Move*.
- **Listener counts I could not verify myself:** Miles Davis and Whirr were not on the kworb page, so I used placeholders and then replaced them with the Spotify figures you gave me (2.8 million and 818.8 thousand). *Ease* (3:27) comes from a Northsound track listing, and its release year (2014) from a Stereogum premiere post that says "out 11/17".
- **Extra checks for the last four songs:** lengths come from Wikipedia (*Change* is 4:59 in the infobox but 4:58 in the track list, so I used 4:59; *Higher* uses the 5:16 album version, not the 4:44 radio edit). Listener counts came from kworb (12,465,800 for Soundgarden; 17,289,697 for Creed; 12,696,205 for Staind; 19,385,145 for Deftones).
- **Bad Bunny songs:** lengths (EoO 3:25, DtMF 3:57) come from a Northsound track listing; the album (*Debí Tirar Más Fotos*) came out January 5, 2025. His listener count (89,209,152) came from kworb. EoO's Wikipedia infobox lists a different date (April 24, 2025, a radio release), which I ignored. Tempo, energy, mood and the explicit flags are my estimates, and the explicit flags are unchecked.
- **Suit & Tie:** I used the 5:26 album version (the radio edit is 4:29), the album year 2013, and kworb's listener count (56,489,664).
- **Jazz songs:** lengths and years come from Wikipedia (*Giant Steps* 4:43 and *Naima* 4:21, 1960; *Blue Train* 10:43, 1958; *I Love Music* 7:19 from *The Awakening*, 1970). **Listener counts were not found for John Coltrane, so 4,500,000 is a placeholder guess; replace it with the real Spotify number.** The Ahmad Jamal Trio figure (457,050) comes from a third-party page that was about 10 months old.
- **Two more jazz songs:** *Milestones* (Miles Davis, 1958, 5:49) and *My Favorite Things* (John Coltrane, 1961, 13:41), both from Wikipedia track listings. I raised the test's maximum song length from 12 to 15 minutes because *My Favorite Things* is 13.68 minutes.
- Design catch: the starter tests build `Song(...)` and `UserProfile(...)` with only the original fields, so the new fields need defaults.
- Design choice: listener counts range from 3.8 million to 90.4 million, so I used a log scale. "10x apart" then counts the same at any size.
- Surprises:
  - The explicit penalty (-1.0) is weak: *Scottie Beam* (explicit) still ranks #4 for the "Clean Mainstream Rap" profile. After checking Spotify, the user told me Kendrick Lamar's songs show no explicit tag, so I set `explicit` to 0 for his four songs.
  - *Billie Jean* and *When Doves Cry* tie within 0.02 points for the Smooth Pop profile because of my estimated values.
  - Song length changed scores but not the top-3 order for the profiles that use it.
- Still to check yourself: kworb listener counts change daily, and the listener counts were read on 2026-11-19, the *Parade* release date (1986-03-31) comes from a SiriusXM post, not Wikipedia.

### Before / after (top 3)

| Profile | Original four rules | With the extra attributes |
|---|---|---|
| Clean Mainstream Rap (penalty off vs on) | HUMBLE., Scottie Beam, DNA. | HUMBLE., Scottie Beam, **The Way You Move** |
| Deep-Cut Hunter | Bank Account, Thuggin', A Lot | **Thuggin', Bank Account, 1985** |
| Retro Soul and Country | Ain't No Sunshine, Hurt, Trouble | Same order, bigger score gaps |
| Epic Long-Form Rock | Purple Rain, Yellow, Beat It | Purple Rain, **Beat It, Let's Go Crazy** |


## Challenge 2: Multiple Scoring Modes (Strategy pattern)

**Design pattern chosen: Strategy.** Each ranking mode is a small `ScoringMode` object (a frozen dataclass)
holding the four core weights (genre, mood, energy, acoustic). All modes live in one registry,
`SCORING_MODES`. `score_song(prefs, song, mode)` and `recommend_songs(..., mode=...)` read their weights from the
mode they are given, so the scoring and ranking code is the same for every strategy. Adding a new mode means adding
one entry to the registry; nothing else changes. `main.py` picks a mode with `--mode`, lists them with
`--list-modes` and shows them side by side with `--compare`.

| Mode | Genre | Mood | Energy | Acoustic | Idea |
|---|---|---|---|---|---|
| balanced (default) | 2.0 | 1.0 | 1.5 | 0.5 | the original recipe |
| genre_first | 3.0 | 1.0 | 1.0 | 0.5 | stay inside the genre |
| mood_first | 1.0 | 3.0 | 1.5 | 0.5 | chase the feeling |
| energy_focused | 1.0 | 1.0 | 3.0 | 0.5 | match the intensity |

**How AI contributed to the brainstorm.** I attached `recommender.py` and asked for a way to support several ranking
strategies without copy-pasting `score_song`. The assistant compared three options: (1) an `if mode == ...` chain
inside `score_song`, (2) one function per mode, and (3) a Strategy-style registry of weight bundles. It recommended
(3) because the modes differ only in numbers, so data is simpler than classes with methods, and it keeps the
explanations ("genre match (+3.0)") accurate because the reasons are built from the mode's own weights. It also
suggested raising a clear `ValueError` for an unknown mode name and testing that the same song set is ranked
differently by different modes. **What I checked myself:** that the default `balanced` mode gives identical scores
to the old code (test), that modes change which song wins (test), and that scores are not comparable across modes
because each mode has a different maximum.

**Prompt used (example):** "Attached is recommender.py. Suggest a simple Strategy-pattern design so a user can switch
between Genre-First, Mood-First and Energy-Focused scoring from main.py without duplicating score_song. Keep the
default behavior unchanged and tell me how to test it."


## Challenge 3: Diversity Penalty

**Rule added to `recommend_songs`:** the top-k list is built one pick at a time. Before each pick, every remaining song
loses 0.6 points for each earlier pick by the same artist ("voter fatigue", so the penalty grows: 0.6, 1.2, 1.8) and 0.1
for each earlier pick in the same genre. The penalty appears in the reasons, for example
`artist already picked 1x (-0.60)`. `diversity=False` gives the old behavior.

**Prompt used (example):** "Add a diversity penalty in `recommend_songs`: build the top-k list one pick at a time, and
before each pick subtract 0.6 x (number of earlier picks by the same artist) and 0.1 x (number of earlier picks in the
same genre) from each remaining song's score. Show the penalty in the reasons, keep the first pick unchanged, and verify
the math with tests."

**What I verified:** 3 new tests (repeats allowed when off, artists spread when on, first pick never changes). Across the
14 profiles, 9 lists changed. Trade-off I noticed: in the Smooth Pop profile the genre penalty added up to 0.4 by the 5th
slot, so a hip-hop song (Clint Eastwood) replaced a second Michael Jackson song. Lowering `GENRE_FATIGUE` reduces this.

## Challenge 4: Visual Summary Table

`src/main.py` now prints each profile's top songs as a table (rank, song and artist, genre/mood, score, and a "Why
(reasons)" column with one reason per line). It uses `tabulate` when installed and a small ASCII fallback when not.
**Prompt used (example):** "Suggest a way to use `tabulate` or simple ASCII formatting to show my top recommendations.
The table must include the reasons for each score." **Verified:** ran all 14 profiles with and without `tabulate`.


## Final Project: Applied AI System

**Goal I gave the AI:** "Extend my music recommender into an applied AI system with input validation, a retrieval step over a small knowledge base, a confidence score, an LLM explainer that cannot invent facts (with a fallback when there is no API key), logging, and an evaluation script."

**Plan the AI proposed and what I chose:**
1. Validator for the profile (kept: fixes the silent-failure bugs I found during evaluation).
2. Retrieval over a hand-written genre and mood file (kept; used for two things: related-label credit in scoring and facts for the explainer).
3. Confidence score (kept, but as a transparent rule of thumb, not a probability).
4. Claude explainer with a guardrail and a template fallback (kept; the guardrail is the part I care about most).
5. A full agent loop with tool calls (**rejected**: too much for a 24-hour deadline and it would make results harder to test).

**Where the AI was wrong and I (or the tests) caught it:**
- Its first confidence formula rated the "sad but 0.9 energy" profile High even though the list ignored the energy request. Spotting this took reading the lists, not the score. Fix: an energy-fit signal.
- Its guardrail regex used `\\b`, which silently failed for titles ending in "." or "!". `eval.py` showed one guardrail check failing; I traced it to the regex and added a regression test.
- It first worded the template explanation as "Why it fits" even for weak matches. I changed it to "Points earned / Points lost" so a weak list does not sound confident.

**Manual verification notes:** ran `python3 eval.py` (30/30) and `python3 -m pytest -q` (44 passed); read the output for Late-Night Jazz and the polka profile by hand; checked the log file after each run; **[TO DO before submitting: run the Claude path once with your own key and record the result in the README "Live check" section; until then the live path is untested.]**
