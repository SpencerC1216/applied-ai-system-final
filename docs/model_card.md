# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Intended Use

VibeFinder suggests the top 5 songs from a small catalog for one user's taste profile. It also explains each pick in plain words.

- It assumes a user can describe their taste with one favorite genre, one favorite mood, a target energy level, and whether they like acoustic sound.
- It is built for classroom exploration. It is **not** meant for real users or a real music service.

---

## 3. How the Model Works

Every song gets a score for each user. The songs with the highest scores are recommended. The model never "hears" a song. It only compares labels and numbers.

**What features of each song are used.** Every song has 16 columns. The recommender scores these:
- **genre** and **mood** (labels)
- **energy** (0 to 1) and **acousticness** (0 to 1)
- **artist monthly listeners**, **release year** and **song length** (minutes), used only if the user asks for them
- **mood tags** (a list of words like "smooth" or "gritty") and an **explicit** flag, also optional

The columns tempo, valence and danceability are stored but not used in scoring. The title, artist, album and genre also appear in the explanation text.

**What user preferences are considered.**
- Always: favorite genre, favorite mood, target energy (0 to 1) and whether the user likes acoustic sound.
- Optional: a target artist popularity (listener count), a preferred release year, a preferred song length, favorite mood tags, and "avoid explicit songs". If the profile leaves one out, that rule is skipped.

**How the model turns those into a score.** A song earns points like this:
- **Genre match:** +2.0 if the song's genre is the user's favorite genre.
- **Mood match:** +1.0 if the song's mood is the user's favorite mood.
- **Energy closeness:** up to +1.5. The closer the song's energy is to the user's target, the more points. A song exactly on target gets the full 1.5.
- **Acoustic fit:** up to +0.5. Users who like acoustic music get more points for acoustic songs. Users who do not get more points for non-acoustic songs.
- **Optional extras:** up to +1.0 for a close artist-listener count (on a log scale, so "10 times bigger" counts the same at any size), up to +0.75 for a close release year (zero at 20 years apart), up to +0.5 for a close song length (zero at 3 minutes apart), +0.4 per matching mood tag (capped at +1.2), and -1.0 for an explicit song if the user avoids them.

The best a song can score on the four basic rules is 5.0. With the optional extras on, a score can go higher. The program writes down a reason for every point, so each recommendation comes with an explanation.

**Building the list.** Songs are sorted by score and the top k are shown. A diversity step then picks one song at a time: each remaining song loses 0.6 points for every earlier pick by the same artist (so 0.6, then 1.2, then 1.8) and 0.1 for every earlier pick in the same genre, so one artist or genre can't fill the whole list. Four **scoring modes** change the weights: balanced (genre 2.0, mood 1.0, energy 1.5, acoustic 0.5), genre_first (3.0, 1.0, 1.0, 0.5), mood_first (1.0, 3.0, 1.5, 0.5) and energy_focused (1.0, 1.0, 3.0, 0.5).

**Changes from the starter logic.** The starter had only empty placeholders and 10 fictional songs. I made these changes:
- Wrote the CSV loader, the scoring rule, the ranking step and the explanation text.
- Replaced the fictional songs with 70 real ones and added six new columns (album, artist listeners, release year, song length, mood tags, explicit flag), plus optional scoring rules for them.
- Added the diversity penalty, four scoring modes (a simple Strategy pattern, so a new mode is one new entry) and a table with a "Why" column for the terminal output.
- Added tests: 19 in total, covering the scoring rules, the diversity penalty and the modes.

---

## 4. Data

- **How many songs:** the catalog has **70 real songs by 44 real artists**. The most common artists are Prince (5), Michael Jackson (4), Kendrick Lamar (4), John Coltrane (4) and Freddie Gibbs (3). Sixteen artists have two or more songs; the rest have one.
- **Genres:** 19 genres: hip-hop 13, rock 9, jazz 7, pop 5, soul 5, country 4, shoegaze 4, metal 3, r&b 3, and two each of funk, electronic, grunge, post-grunge, latin, reggae and classical. K-pop, folk and dream-pop have one song each.
- **Moods:** 25 moods. The most common are sad (8), intense, confident and hopeful (6 each), then playful and dreamy (5 each). Many moods have only one song (for example eerie, chill, spiritual, hypnotic).
- **Years and length:** songs range from a 1785 piano concerto to 2025 (Bad Bunny). Most are from 1980 to 2020. Lengths run from about 1.3 to 29 minutes.
- **Columns:** each song has 16 columns: id, title, artist, album, genre, mood, energy, tempo, valence, danceability, acousticness, artist monthly listeners, release year, song length in minutes, mood tags, and an explicit flag (7 songs are marked explicit).
- **Did I add or remove data?** Yes.
  - **Removed:** the starter's 10 fictional songs, and the language, release-month and release-day columns I had added and then dropped.
  - **Dropped songs I could not verify:** Brian Eno, J Dilla, Bob Dylan and a few others, because a source gave no date, length or listener count and I did not want to guess. Where a song had a missing fact, I swapped in another song (*Viva la Vida* became *Trouble*, *Crazy in Love* became *Hold Up*, *Ms. Jackson* became *The Way You Move*).
  - **Added columns:** album, artist monthly listeners, release year, song length, mood tags and explicit flag (6 new attributes).
  - **Added songs:** from the starter's 18 to 70, in rounds I requested: more hip-hop, reggae, shoegaze, soul, country, classical, k-pop and r&b.
- **Checked against public sources:** release year, song length (Wikipedia and track listings) and artist monthly listeners (kworb.net, which changes daily). Some figures came from you checking Spotify (album names, song lengths and listener counts). **Exceptions:** John Coltrane's count (4,500,000) is only a placeholder guess. The Ahmad Jamal Trio's (457,050) comes from an older third-party page. Counts for The Temptations, Rimsky-Korsakov, Mozart, BTS, Morgan Wallen, Toby Keith, Faye Webster and His Name Is Alive are my estimates. The length of *Lip* and *Butter* is also a guess.
- **My own estimates, not measurements:** genre, mood, energy, tempo, valence, danceability, acousticness, mood tags and explicit flags. I made these with AI help, so they are plausible, not official.
- **Missing from the data:** lyrics, real listening history, instrumental or ambient music, very calm sleep or study songs, very cheerful songs, and non-English music beyond Bad Bunny and BTS. Only 7 songs are from before 1970 and 6 from the 2020s.

---

## 5. Strengths

- **It works best when the user's taste is clear and the genre is well covered.** Hip-hop, rock, jazz, soul and country profiles got lists a real fan would accept. For example, Late-Night Jazz returned *Naima*, *Blue in Green* and *I Love Music*, and Sad Acoustic Ballads returned *Hurt*, *Jolene* and *7 Summers*.
- **The #1 pick is stable.** Across every experiment (weight shift, a bigger mood weight, the diversity penalty and four scoring modes), only the Conflicting profile got a different #1. If the first pick is right, small changes don't break it.
- **Every recommendation comes with a reason.** The "Why" column shows each point awarded (genre match, energy gap and so on), so you can see why a song ranked where it did and spot a bad result.
- **Optional rules change the list in sensible ways.** A Deep-Cut Hunter profile moved smaller artists up, and an Epic Long-Form Rock profile moved the 8:40 *Purple Rain* to #1. A user who adds a preference gets a different list.
- **It handles bad input without crashing.** An unknown genre ("polka"), a capitalized genre ("Hip-Hop"), an unknown mood and an out-of-range energy value all return a list.
- **It's easy to change and test.** The weights are named constants, scoring modes are one entry each, and 19 tests cover the rules, the diversity penalty and the modes.
- **The diversity penalty stops one artist from filling the list.** Clean Mainstream Rap went from 2 different artists to 4 in its top 5.

---

## 6. Limitations and Bias

**Features it does not consider**
- **Tempo, valence and danceability** are stored but never scored, so a calm song and a frantic one with the same energy score the same.
- **Lyrics, language, instruments and voice type.** The system can't tell a love song from a protest song, or a singer from an instrumental.
- **Listening history and context.** It has no memory of what a user has heard or skipped, and doesn't know the setting (studying, working out, driving).
- **Artist similarity.** Liking Prince doesn't boost Michael Jackson.
- **Song-level popularity.** Popularity is per artist, so a hit from a small artist counts as unpopular.

**Genres and moods that are underrepresented**
- **Genres with 1 or 2 songs:** k-pop (1), folk (1), dream-pop (1), and 2 each for funk, electronic, grunge, post-grunge, latin, reggae and classical. Hip-hop has 13. A fan of a small genre gets one good match and then a weak tail.
- **Moods with a single song:** emotional, relaxed, chill, eerie, soulful, hypnotic, swinging and spiritual. A user who picks one of these gets one mood match at most.
- **Missing tastes:** very calm sleep or study music (only 1 song has energy under 0.2), cheerful songs, romantic songs, instrumentals, and non-English music beyond Bad Bunny and BTS.
- **Time:** only 7 songs are from before 1970 and 6 from the 2020s.

**Cases where the system overfits to one preference**
- **Genre has too much pull.** A genre match is worth 2.0 points, more than a mood match and more than most of the energy score. In the "sad but 0.9 energy" test, *Ain't No Sunshine* ranked first even though its energy is 0.30, and the high-energy request was mostly ignored.
- **Exact labels only.** "Pop-funk" gets no credit for a "pop" fan, "sad" and "moody" are treated as unrelated, and *Kiss* and *Redbone* (funk) never reach a pop fan.
- **Mood can cross genres in odd ways.** For R&B Confidence, once the r&b songs run out, the list fills with hip-hop and pop songs that match "confident".
- **One song can hide the rest.** A single strong match (for example *Yellow* for a Coldplay fan) takes #1, and the remaining slots are filled with whatever is close in energy.

**Ways the scoring might unintentionally favor some users**
- **Hip-hop fans get the best lists.** Hip-hop is 13 of 70 songs, and four artists (Michael Jackson, Prince, Kendrick Lamar, Freddie Gibbs) supply 16 songs. Fans of small genres, or of music outside English and Western pop and rock, get worse recommendations through no fault of their own.
- **The catalog leans American and 1980 to 2020,** so users with other tastes are served less well.
- **The explicit penalty is a nudge, not a filter.** *Scottie Beam* (explicit) still ranks #2 for the Clean Mainstream Rap profile, because its genre, mood and energy points outweigh -1.0. Explicit flags also depend on which version of an album I used. A user who needs a clean list isn't protected.
- **The diversity penalty can work against a genre-loyal user.** The genre part of it (0.1 per repeat) pushed a second Michael Jackson pop song out of slot 5 for the Smooth Pop profile, in favor of a hip-hop song.
- **No warning for a weak match.** A polka fan gets five songs scoring under 3 with no message saying "nothing here fits", so a user may think the system is confident when it isn't.
- **My own guesses are baked in.** Energy, mood, valence and acousticness are my estimates, so songs I judged well are served well. Tiny gaps (*Billie Jean* beating *When Doves Cry* by about 0.1) come from those guesses, not real musical differences.
- **Scores can pass 5.0 with optional rules on,** so a profile that turns on many extras isn't scored on the same scale as one that doesn't.

---

## 7. Evaluation

**How I tested.** I ran 14 profiles on the 70-song catalog (default settings: balanced mode, diversity penalty on) and read the top 5 for each. I judged each list the way a listener would: "would a real fan of this taste be happy with these songs?"

**Normal profiles (7):** Smooth Pop (Michael Jackson fan), Hip-Hop Confidence, Deep Intense Rock, Sad Acoustic Ballads, Stadium Singalong (Coldplay fan), R&B Confidence, Late-Night Jazz.
**Edge cases (3):** Conflicting (soul, sad, energy 0.9), Unknown genre (polka), Middle-of-the-road (classical, angry, energy 0.5).
**Stretch profiles (4):** Clean Mainstream Rap, Deep-Cut Hunter, Retro Soul and Country, Epic Long-Form Rock.

### What each profile got (top pick, and a plain-words verdict)

| Profile | Top 3 | Did it make sense? |
|---|---|---|
| Smooth Pop | Billie Jean, When Doves Cry, Suit & Tie | Yes. Slot 5 is a hip-hop song (Clint Eastwood) because the pop songs ran low on mood and energy points. |
| Hip-Hop Confidence | HUMBLE., Scottie Beam, A Lot | Yes. Hip-hop has the most songs (13), so it gets the strongest list. |
| Deep Intense Rock | Everlong, Nowhere, Beat It | Yes. Loud rock first. |
| Sad Acoustic Ballads | Hurt, Jolene, 7 Summers | Yes. Slow, sad, acoustic country. |
| Stadium Singalong | Yellow, Beat It, Even Flow | Mostly. After Yellow the list is just "rock at similar energy". |
| R&B Confidence | Formation, So Blue, Hold Up | Slot 1 is right. Then it runs out of r&b songs and fills with hip-hop and pop. |
| Late-Night Jazz | Naima, Blue in Green, I Love Music | Yes. Slow, mellow jazz. |
| Conflicting (sad, 0.9 energy) | Ain't No Sunshine, What's Going On, I Can't Help It | Not really. It picks soft soul songs and mostly ignores "high energy". |
| Unknown genre (polka) | One More Time, Let's Go Crazy, Butter | Scores are low (best is 2.92), but the system doesn't tell the user. |
| Middle-of-the-road (classical, angry) | Mozart piano concerto, Flight of the Bumblebee, Bound for the Floor | The two classical songs come first, then angry rock/metal. Mood still pulls in loud songs. |
| Clean Mainstream Rap | HUMBLE., Scottie Beam, DNA. | Scottie Beam is explicit and still ranks #2. |
| Deep-Cut Hunter | Thuggin', Bank Account, 1985 | Yes. It prefers smaller artists, as asked. |
| Retro Soul and Country | Ain't No Sunshine, Mercy Mercy Me, Jolene | Yes. 1970s sad soul with country mixed in. |
| Epic Long-Form Rock | Purple Rain, Beat It, Even Flow | Yes. Purple Rain wins on length and year. |

### Comparing profiles, pair by pair

The table covers every pair of the seven normal profiles. "Shared" means songs that appear in both top 5 lists.

| Pair | Shared | What changed and why it makes sense |
|---|---|---|
| Smooth Pop vs Hip-Hop Confidence | Clint Eastwood | #1 Billie Jean vs #1 HUMBLE. They differ in genre (pop vs hip-hop), mood (moody vs confident). |
| Smooth Pop vs Deep Intense Rock | none | #1 Billie Jean vs #1 Everlong. They differ in genre (pop vs rock), mood (moody vs intense), energy (0.65 vs 0.88). |
| Smooth Pop vs Sad Acoustic Ballads | none | #1 Billie Jean vs #1 Hurt. They differ in genre (pop vs country), mood (moody vs sad), energy (0.65 vs 0.3), acoustic taste. |
| Smooth Pop vs Stadium Singalong | none | #1 Billie Jean vs #1 Yellow. They differ in genre (pop vs rock), mood (moody vs hopeful). |
| Smooth Pop vs R&B Confidence | Suit & Tie | #1 Billie Jean vs #1 Formation. They differ in genre (pop vs r&b), mood (moody vs confident). |
| Smooth Pop vs Late-Night Jazz | none | #1 Billie Jean vs #1 Naima. They differ in genre (pop vs jazz), mood (moody vs mellow), energy (0.65 vs 0.2), acoustic taste. |
| Hip-Hop Confidence vs Deep Intense Rock | none | #1 HUMBLE. vs #1 Everlong. They differ in genre (hip-hop vs rock), mood (confident vs intense), energy (0.62 vs 0.88). |
| Hip-Hop Confidence vs Sad Acoustic Ballads | none | #1 HUMBLE. vs #1 Hurt. They differ in genre (hip-hop vs country), mood (confident vs sad), energy (0.62 vs 0.3), acoustic taste. |
| Hip-Hop Confidence vs Stadium Singalong | none | #1 HUMBLE. vs #1 Yellow. They differ in genre (hip-hop vs rock), mood (confident vs hopeful). |
| Hip-Hop Confidence vs R&B Confidence | HUMBLE. | #1 HUMBLE. vs #1 Formation. They differ in genre (hip-hop vs r&b). |
| Hip-Hop Confidence vs Late-Night Jazz | none | #1 HUMBLE. vs #1 Naima. They differ in genre (hip-hop vs jazz), mood (confident vs mellow), energy (0.62 vs 0.2), acoustic taste. |
| Deep Intense Rock vs Sad Acoustic Ballads | none | #1 Everlong vs #1 Hurt. They differ in genre (rock vs country), mood (intense vs sad), energy (0.88 vs 0.3), acoustic taste. |
| Deep Intense Rock vs Stadium Singalong | Everlong, Beat It | #1 Everlong vs #1 Yellow. They differ in mood (intense vs hopeful), energy (0.88 vs 0.66). |
| Deep Intense Rock vs R&B Confidence | none | #1 Everlong vs #1 Formation. They differ in genre (rock vs r&b), mood (intense vs confident), energy (0.88 vs 0.62). |
| Deep Intense Rock vs Late-Night Jazz | none | #1 Everlong vs #1 Naima. They differ in genre (rock vs jazz), mood (intense vs mellow), energy (0.88 vs 0.2), acoustic taste. |
| Sad Acoustic Ballads vs Stadium Singalong | none | #1 Hurt vs #1 Yellow. They differ in genre (country vs rock), mood (sad vs hopeful), energy (0.3 vs 0.66), acoustic taste. |
| Sad Acoustic Ballads vs R&B Confidence | none | #1 Hurt vs #1 Formation. They differ in genre (country vs r&b), mood (sad vs confident), energy (0.3 vs 0.62), acoustic taste. |
| Sad Acoustic Ballads vs Late-Night Jazz | none | #1 Hurt vs #1 Naima. They differ in genre (country vs jazz), mood (sad vs mellow). |
| Stadium Singalong vs R&B Confidence | none | #1 Yellow vs #1 Formation. They differ in genre (rock vs r&b), mood (hopeful vs confident). |
| Stadium Singalong vs Late-Night Jazz | none | #1 Yellow vs #1 Naima. They differ in genre (rock vs jazz), mood (hopeful vs mellow), energy (0.66 vs 0.2), acoustic taste. |
| R&B Confidence vs Late-Night Jazz | none | #1 Formation vs #1 Naima. They differ in genre (r&b vs jazz), mood (confident vs mellow), energy (0.62 vs 0.2), acoustic taste. |

**The pattern:** two profiles with different favorite genres almost never share songs, because a genre match is worth 2.0 points and decides most of the list. Overlap happens when profiles share something else: Smooth Pop and R&B Confidence both get Suit & Tie, and Rock and Stadium Singalong both get Everlong and Beat It, because both are rock at similar energy.

**More comparisons that show what each setting does:**

- **Hip-Hop Confidence vs Clean Mainstream Rap.** Same genre, mood and energy, so they share four of five songs (HUMBLE., Scottie Beam, Clint Eastwood, Eye Know). The Clean profile adds a popularity target and a request to avoid explicit songs, and that reshuffles the order (DNA. moves up) without changing the genre. This is the correct size of change for "same taste, one extra preference".
- **Hip-Hop Confidence vs Deep-Cut Hunter.** Same genre, but Deep-Cut asks for gritty songs from smaller artists and a 2015 release year. They share nothing. Thuggin' and Bank Account (smaller artists) win instead of Kendrick Lamar. This is the popularity rule doing what it should.
- **Sad Acoustic Ballads vs Retro Soul and Country.** Both want sad, quiet songs, so they share Hurt, Jolene and Ain't No Sunshine. Retro Soul adds a 1975 year target, so the older soul songs (Mercy Mercy Me, My Girl) beat the newer country ones (7 Summers).
- **Deep Intense Rock vs Epic Long-Form Rock.** Both want rock, so they share Beat It and Smells Like Teen Spirit. Epic Long-Form asks for 8:30-long songs from 1985 and the tags "epic" and "emotional", so Purple Rain (1984, 8:40) jumps to #1 while the shorter, faster songs fall back.
- **Deep Intense Rock vs Stadium Singalong.** Same genre, different mood (intense vs hopeful) and energy (0.88 vs 0.66). Mood and energy are the only things that change the list, so Everlong and Beat It stay (they are close in energy) while Yellow (hopeful) takes #1 for Stadium.
- **Conflicting vs Sad Acoustic Ballads.** Both ask for "sad", so both give sad songs. The difference is energy (0.9 vs 0.3), and the Conflicting profile still gets low-energy songs. This is the clearest sign that genre + mood outweigh energy.
- **Conflicting vs Retro Soul and Country.** Both choose soul/sad. They share Ain't No Sunshine and My Girl. The energy request in Conflicting (0.9) barely changes the list.
- **Unknown genre (polka) vs Middle-of-the-road.** Neither has a real genre match, so only mood, energy and acoustic taste score. They share nothing, and both lists are low-scoring leftovers. This is a warning sign that the system is guessing.

### "Why does *Let's Go Crazy* keep showing up for rock fans?"

Think of it as a point game. A song earns points for being the right genre, the right mood, and the right energy. *Let's Go Crazy* by Prince is labeled rock, and its energy is almost exactly what an intense-rock fan asks for. That alone gives it most of the points. The only thing it misses is mood: it is "euphoric", not "intense", so it loses 1 point. But other songs lose more points than that, so it still lands in the top 5. It's the same reason a workout song keeps appearing for someone who only asked for "happy pop": it matches the rules the computer is checking (genre and energy) even though a person would say it doesn't feel right. The system can't hear the music. It only compares labels and numbers.

### Experiments

**1. Weight shift (genre halved, energy doubled).** I changed genre from 2.0 to 1.0 and energy from 1.5 to 3.0. I counted how many of the top 5 stayed the same. (All rerun with the same settings as the base results above.)

| Profile | Same songs (of 5) | #1 pick |
|---|---|---|
| Smooth Pop | 5 | same |
| Hip-Hop Confidence | 3 | same |
| Deep Intense Rock | 3 | same |
| Sad Acoustic Ballads | 3 | same |
| Stadium Singalong | 2 | same |
| R&B Confidence | 3 | same |
| Late-Night Jazz | 4 | same |
| Conflicting | 1 | **changed** (Ain't No Sunshine became Blue Line Baby) |
| Unknown genre (polka) | 5 | same |
| Middle-of-the-road | 1 | same |

*Result:* different, not clearly better. It fixed the Conflicting profile (a sad, loud song finally won), but it also let songs of the wrong genre into the lists of genre-loyal fans (for example Formation, an r&b song, and Suit & Tie, a pop song, into the Hip-Hop list). I kept the original weights.

**2. Mood weight 1.0 → 1.5.** Six of 14 profiles changed by one or two songs, and no #1 pick changed. Where it helped: Sad Acoustic Ballads gained I Know You and So Blue (both sad) in place of two "nostalgic" country songs, and Conflicting gained It's Been Awhile (sad, loud). Where it hurt: R&B Confidence swapped two r&b songs (So Blue, Hold Up) for Scottie Beam and Butter, which match "confident" but not the genre. (My first quick check of this experiment compared against a list with the diversity penalty off, so it undercounted the changes; these numbers are the corrected ones.) I still prefer a small mood boost to a big one, since mood labels are my own guesses.

**3. Scoring modes** (`compare_modes.py`): `genre_first` gives almost the same lists as `balanced`. `mood_first` and `energy_focused` change the lists a lot, because they let songs from other genres in. For a pop/sad/0.4-energy profile, `mood_first` returns three different sad songs (Hurt, Ain't No Sunshine, I Know You) while `balanced` returns three pop songs.

**4. Diversity penalty:** 9 of 14 lists changed, and the number of different artists went up in most of them. Trade-off: the genre penalty can push a good same-genre song out of slot 5.

### What surprised me

- **The #1 song almost never changes.** Across every experiment, only the Conflicting profile got a different #1. The first pick is stable; the changes happen in slots 2 to 5.
- **Genre decides almost everything.** The Conflicting profile asks for energy 0.9, but gets soft soul songs because a genre and mood match is worth 3 points and energy is only worth 1.5.
- **Tiny gaps are not real.** Billie Jean beats When Doves Cry by about 0.1 points, and that gap comes from my estimated numbers, not from music.
- **"Avoid explicit" is weak.** The penalty (1.0) is small next to the genre and mood points, so Scottie Beam is still #2 for the Clean Rap profile.
- **No warning for no match.** The polka fan gets five songs with low scores and no message saying "nothing here fits".

### Clear limitation and bias

**Limitation:** the system only checks exact labels and a few numbers. It can't tell that two moods are close (sad and moody), that two genres are close (pop and r&b), or that a song feels wrong.
**Bias:** genres with many songs (hip-hop has 13 of 70) get a full list of good matches, while genres with one or two songs (dream-pop, shoegaze, reggae) give one good result and then a weak tail. A fan of a small genre gets worse recommendations through no fault of their own.

---

## 8. Future Work

- Handle "avoid explicit" better than a small penalty. Many explicit songs have a clean or radio-edit version, so add a `clean_version_available` column (checked per song) and only penalize explicit songs with no clean version. For songs that do have one, keep them in the list and show "clean version available" in the reasons.
- Treat related genres as partly matching (for example, "pop-funk" counts as most of a "pop" match).
- Add a small penalty when a top-5 list repeats the same artist or genre, so results are more varied.
- Add more songs per genre and more artists, including non-English music, and use real listening data if available.
- Show a confidence note when no song scores well, instead of forcing five recommendations.

---

## 9. Personal Reflection

*(Write this section yourself in your own words. It is graded on your honest experience.)*

Prompts to answer:

- What was your biggest learning moment?
- When did you need to double-check what the AI gave you?
- What surprised you about how simple rules can feel like real recommendations?
- What would you try next?


---

## 10. Applied AI System Addendum (Final Project)

**What changed in the model.** Before scoring, a validator cleans the profile. A small knowledge base supplies neighbor genres and moods, which earn partial credit (+0.75 genre, +0.35 mood). After scoring, a confidence label says how far to trust the list, and an explainer (Claude with a guardrail, or a rule-based template) writes the explanation.

**Reliability results.** 30 of 30 scripted checks and 44 of 44 tests pass. The related-label credit changed the top 5 for 12 of 14 profiles but never the #1 pick. High-confidence lists matched the request on 98 percent of their songs, versus 40 percent for the Low list.

**Limitations that remain.**
- Confidence thresholds are hand-set on 14 profiles, so they may not transfer.
- The knowledge base is short descriptions written with AI help and not checked against an authority, so "related" is a judgment call (for example, folk is listed as related to country).
- The guardrail catches invented songs, artists and numbers, but not a vague claim like "this song is perfect for a rainy day".
- Catalog bias is only reported, not fixed: small genres still get weak tails, now with a Low or Medium confidence label.

**Misuse and prevention.** Someone could treat a confident-sounding explanation as proof that a list is good. The report always shows the confidence label and the real score reasons, the explainer may quote only supplied facts, and any text that breaks that rule is replaced by the template.

**What surprised me while testing.** The first confidence score and the first guardrail both looked right and both had flaws that only specific test cases exposed. Passing tests on normal inputs told me very little.

**Collaboration with AI.** Helpful: laying out the pipeline and writing the repetitive test cases. Flawed: the lenient confidence formula, the punctuation bug in the guardrail, and an overconfident "Why it fits" wording. I chose to reject a full agent loop as too heavy for the time I had.
