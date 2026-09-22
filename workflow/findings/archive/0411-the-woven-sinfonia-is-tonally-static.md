---
id: 411
slug: the-woven-sinfonia-is-tonally-static
severity: high
disposition: superseded
scope: weave
rules: [D017]
blocked_by: []
---

## Problem

The woven sinfonia has nowhere to go. Bob, reading the score blind twice (2026-09-15 and 2026-09-16, two
different consorts), names the same binding fault both times and calls everything else downstream of it:

- **No accidentals at all** -- 584 notes, 27 distinct pitches, every one natural. The planned journey
  (`C@1 G@10 Dm@16 C@22` in the trace) never sounds: the weave transports the certified triple by a
  DIATONIC level inside the home scale (`driver_pipeline._gate_and_score`: "a modal journey"), so the
  entries at bars 10, 13, 16 and 19 are sequences, not departures, and no applied dominant is ever heard.
- **No prepared dissonance anywhere, and nothing tied across a barline.** Every dissonance is a passing
  semiquaver; there is not one suspension or 4-3 chain. The two baroque tension mechanisms -- chromatic
  inflection and prepared dissonance -- are both absent from the woven body (the cadence engine's
  suspensions, #0361, reach only the appended close).
- **The episodes are five two-bar descending-third sequences** (bars 8-9, 11-12, 14-15, 17-18, 20-21), each
  a bar and its repeat one step lower, then a reset -- "the minimum length at which a sequence is
  recognisable and the maximum at which it generates nothing".
- **The recapitulation repeats rather than returns**: bars 23-26 reproduce bars 1-6 voice for voice at pitch.
- **22 of 28 downbeats are attacked by all three voices at once**; no voice is ever mid-note across a bar
  line, so the parts differ only in pitch.
- **The close lands on the weakest beat** of bar 27, after which the top voice trills on the tonic over an
  already-resolved tonic chord; the final sonority has no fifth.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1002 --no-pdf --out output\sinfonia
```

The checker passes it (0 errors), so nothing in the gate sees this.

> **CORRECTED 2026-09-22 -- the original command no longer runs.** It named
> `--subject prize_C_1010_13`, and that row **no longer exists in the committed frame**; the
> command fails rather than reproducing anything. Seed 1002 without a pinned subject is the
> live repro and is what every measurement in the later passes uses. **A finding whose repro
> does not run is a trap**, and this one had been one for long enough that three sessions
> worked the finding without ever executing its own § Repro.
>
> Related, and the same trap one level up: pinning `--subject` at all composes a DIFFERENT
> piece from the seed-drawn default, because the invention's and sinfonia's subject length
> is drawn per seed. #0496 found two prior sessions comparing two pieces under one name that
> way. Prefer the bare seed.

## Coverage

Every woven genre -- the fault is in the weaver's plan, not in a consort or a register decision. Proof: the
operator-approved wind-trio anchor (`docs/Tier3_Design/weaver_design/composes/sinfonia_prize_C_1010_13/`)
carries the same subject levels, the same episode shape, the same absent accidentals and the same literal
recapitulation, and Bob's 2026-09-15 read of the flute+harpsichord piece and his 2026-09-16 read after the
register fix (#0400) name it identically.

## Impact

Bob fails the piece on it twice, with two different consorts and after two register fixes: "fix only the
merged voices and you get a clean but aimless loop". No consort, humanisation, balance or register change
reaches it. This is the "tonal treadmill" the operator ruled on 2026-09-15 should be filed; it subsumes it.

## Fix sketch

Its own session, and a corpus measurement first (`data/mined` before `canonical.db`): what Bach's fifteen
sinfonias actually do that this does not -- where they leave the home scale and by what device, how long a
sequence runs before it breaks, what proportion of downbeats are attacked by every voice, and how often a
line is tied over the bar. Then the weaver's key plan (a real applied-dominant departure at an entry, not a
diatonic level) and its episode variety, each with an ear gate. Distinct from #0410, which is the dwell's
register defect inside one episode.

## Progress 2026-09-21 -- the station key is BUILT; the finding stays OPEN

**The first bullet's ROOT is repaired and the journey now sounds. The other five bullets are
untouched, and blind Bob on the error-clean piece still says NOT FIT, so this is not closed.**

### The root, named

`weave_place.realize_line` minted every note through the HOME key's root and scale, and a station
was reached by a diatonic LEVEL inside that one scale. A diatonic rotation of one scale is a MODE:
it cannot produce a pitch class that scale does not hold. "No accidentals at all" was therefore not
a decision that went wrong -- it was the identity of the pitch path, and no level, seat or episode
change could ever have reached it.

### Corpus ground (measured first, `vKeyArea` / `vNoteStrict` over `corpus/canonical.db`, 15 Sinfonias)

- **62% of Bach's sinfonia bars carry a pitch class outside the home scale** (348 of 544 body bars
  over the 15 pieces; **11.0% of all notes**). Per piece the range is **39% (BWV792) to 100%
  (BWV795)** -- zero is outside his entire range.
- A key area of **>= 3 bars sounds its OWN leading tone in 37 of 42 cases (88%)** and sounds a pitch
  class of its scale the home scale does not hold in 27 of 42 (64%). A "key area" that never sounds
  its own leading tone is not one.
- His sinfonias visit **5-24 key areas** each, every one a real key: BWV787 (C major) goes to E
  minor, G major, D major and F major -- D major in C needs F-sharp and C-sharp.

### The fix

`src/weave/weave_station_key.py` (new): a block is realised in its **STATION KEY** -- the
`local_key` of the plan's harmonic-grid slot covering the BLOCK's onset -- as a REAL transposition.
Threaded as `weave_itinerary(grid=plan.harmonic_grid)`; `weaver_search._assemble` draws each
block's candidates against the re-keyed complex. `Placed` gains `local_key`, stamped at every
minting site and read by `to_notes`, so the speller letters a station's degree in the station's key.
Design: `weaver_algorithm.md` sec 2.5. Spec status: `fingerprints_w8_weave.md` sec 3 (its per-NOTE
`realize_line_in_grid` was deliberately NOT built -- the grid holds sub-beat slots whose key differs
from the bar's, and a per-note re-root would re-key the material inside one line).

Why it is the transport and not a knob: between two keys of the same mode a real transposition is an
isometry, so the certificate transports VERBATIM -- strictly stronger than the diatonic level, which
re-metrizes the complex and survives only because the gate re-certifies it. The level axis SURVIVES
as the register fold and the deploy-or-substitute ladder inside the station key.

### Measured result (9 pieces, seeds 1000-1004 x C/Am, all 0 errors)

| | bars carrying a non-home pc | notes off the home scale |
|---|---|---|
| before, C/1002 body | **0 of 30 (0%)** | 0 of 609 (0%) |
| after, C/1002 | 12 of 32 (38%) | 28 of 637 (4.4%) |
| after, 9-piece matrix | 16-44% (median 38%) | 2.3-10.2% |
| Bach, 15 Sinfonias | 39-100% (mean 64%) | 5.7-33.6% (mean 11.0%) |

C/1002's prediction was exact: the station's scale differs from the home scale read from the
station tonic at exactly ONE degree, so the Dm and F stations gain B-flat and nothing else. Bars
1-12 kept every pitch; only 10 note DURATIONS moved there (the global rest pass re-chopping).
**Where a plan visits the DOMINANT the applied leading tone now sounds**: C/1000 bars 12-17 and
C/1004 bars 17-26 carry F-sharp across their G stations, Am/1000 bars 11-17 carry F-sharp across
its E minor station.

### Blind Bob, on the error-clean piece (C/1002), answering this finding's own three targets

- **(a) accidentals / departure** -- ANSWERED: *"B-flat enters at bar 13 ... continuous through bar
  24 ... this is a real tonicization of the subdominant, not a colour, and it is confirmed by the
  subject itself being restated in it at bar 18. That is the one genuine structural event in the
  piece."* He also names what is still missing: no cadence IN the new key and no re-transition out
  of it -- *"the B-flat simply stops occurring after bar 24"*.
- **(b) prepared dissonance** -- UNCHANGED, still none: 183 dissonances where a sounding note is
  made dissonant by a later attack, 67 resolving down by step, **zero struck on beat 1 or 3**.
- **(c) across the bar line** -- UNCHANGED: **exactly one note in 637**, and it is in the appended
  close.

**Bob's verdict is still NOT FIT, and his binding fault has MOVED**: it is no longer the treadmill
but the held middle voice -- two notes a bar on beats 1 and 3 in 21 of 32 bars, the same six-note
figure on all three occasions it moves, relocating by +8/+9/+11/+7 between two sustained notes. That
is **#0430**, and his prescription ties (b), (c) and #0430 into ONE edit: *"make the middle part
hold over the change instead of stopping on it, and the suspensions, the elisions and the third
line all become available from the same edit."* A dwell that ends exactly where the next harmony
begins cannot BE a suspension.

### What this finding still owes (nothing here needs a new finding; each is already specified)

1. Bullet 2 -- prepared dissonance and ties over the bar. Root now named above: the dwell releases
   on the change. Joint with #0430.
2. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5, the plan-keyed march).
3. Bullet 4 -- the literal recapitulation (sec 6, the exposition's coordinate in the novelty set).
4. Bullet 5 -- downbeat coincidence, and bullet 6 the close: sec 1.2, out of W8's scope deliberately.
5. The pivot channel: a `V/x` slot's `raised_natural_pcs` is still unsounded, so a minor station
   sounds natural minor (no C-sharp in a D minor station) -- `fingerprints_w8_weave.md` sec 4.
6. Not the weave's: for C/1002 the PLAN's `subject_key_path` is `C C Dm F C` -- it never visits the
   dominant, which is why Bob says *"the dominant is never tonicized once"* on that seed. Other
   seeds' plans do, and those now sound it.

## Progress 2026-09-21 (second pass) -- #0430 landed; Bob's binding fault is NOT closed by it

**STILL OPEN. `s/f0411-weave2` landed #0430, #0379 and a subject-truncation fix; blind Bob on the
error-clean piece (sinfonia C/1002, 32 bars, 0 errors) still says NOT FIT.** What changed is that his
binding fault is now traced to ONE function, and the corpus numbers that falsify it are already on
disk.

### What the register half bought (and it is real)

#0430 moved the held middle voice off the floor of its lane. **Bob's read of this piece does not
mention middle-voice leaps at all** -- the complaint that opened his last three reads ("it leaps as
far as two octaves to deliver the next one") is gone. He also credits, unprompted, the thing this
finding's first bullet was about: *"a tonal journey with a hinge you can hear: B-flat arrives at bar
13, F holds through bar 24, B natural returns at bar 25, home by bar 32"* -- and, against bullet 4,
*"a real recapitulation at bar 28, bar 3's texture returned with the parts redistributed, subject in
the bass."* Both outer lines he passes outright: an arch, an apex, and they sing individually.

### The binding fault, stated exactly

> *"There is no middle voice. There is a top line, a bass line, and a hand holding down chords."*

In 21 of 32 bars the inner part puts a note down on beat 1, holds two beats, puts another down on
beat 3, holds two beats. It never anticipates, never suspends across a barline, never leans. It
states the subject at bars 2 and 8 and then **not once between bars 9 and 30**. *"Mute it and you
lose the harmony. You do not lose a line, because there is no line to lose."* The consequence is his
second sentence: with the inside hollowed out, **the two outer voices run semiquavers simultaneously
for most of the piece** -- no turn-taking after bar 4, nothing thins, so nothing is thrown and
nothing is caught.

### The root, in code (Chaz, on this piece)

Two facts produce it by construction, not by tuning:

1. `weaver_episode.march_candidates` hard-codes `weave_voices=(0, n-1)` and `dwell_voice=n-2` for
   EVERY episode of EVERY woven piece. Voice 1 is the support 100% of the time.
2. `weave_episode.episode_notes` gives that voice exactly ONE note per march copy, at the copy's
   onset, lasting the whole copy -- and `half_bar_cells` mints nothing but half-bar cells. So the
   dwell clock IS the half-bar: beat 1 and beat 3, always.

And the law's own basis does not reach that far. `tools/mine_sinfonia_dwell.py` selects its
population *on a hold existing* ("an inner-voice note of at least a quarter while BOTH outer voices
attack strictly inside it"). It can say WHERE a hold sits; it cannot say HOW OFTEN one happens or
WHICH voice takes it. **The weave promoted a conditional placement law into an unconditional texture
law.** #0430's ruling settled the register question inside that law and did not touch this.

### The measurement is already taken, committed, and read by nothing

`data/mined/sinfonias/weave_grammar.yaml` (15 Sinfonias, `tools/mine_sinfonia_weave.py`) holds
`support_role_identity`, `support_tenure_beats`, `rest_grammar.length_beats_by_role`,
`rotation.onsets_per_bar_median` and `currency_share`. **No module in `src/` loads it**; only
`weave_rest_pass._TARGET_BEATS` survives, as a hand-copy of one row. Against it, this piece:

| | ours (body bars 1-30) | Bach, 15 Sinfonias |
|---|---|---|
| holds the longest note while all three sound | inner **84.4%** | inner **47.5%** (treble 30.1, bass 22.4) |
| inner-voice onsets per bar | **2.88** (bars 5-30) | **6.2** |
| inner notes >= a dotted crotchet | **39.4%** | **5.5%** |
| inner-voice rests in the body | **0** | n=154, median 0.5 beat |
| inner-voice currency | half notes | 49.2% semiquavers, 27.8% quavers |

So the fix needs no measurement session: it needs the reader wired and the numbers obeyed.

### What is already parameterised (audit before building anything new)

- `episode_notes(weave_voices=..., dwell_voice=...)` is fully parameterised; every caller passes the
  same constants. **Support rotation is a caller change, not a mechanism.** The one genuinely
  missing piece is a lane rule for a treble or bass support -- `dwell_lane` is between-the-pair only
  and returns an empty lane otherwise. `support_tenure_beats` has treble n=165 and bass n=118, so
  the population to ask exists.
- `WeaveLine.sounding` (per-note sounding length, the canon-breathing Stage A2 channel) exists and
  `realize_line` never reads it. It is the typed channel for "hold less than the inter-onset
  interval" -- hold, then rest.
- `weave_measure_roles.hold_share` / `busiest_switch_per_bar` are diagnostics whose docstrings name
  the mined targets, called only from `tools/` and a test. **Run on the compose path they would have
  reported inner 84.4% against 47.5% on every woven sinfonia ever made.**
- `entry_breaths` / `_exp_breaths` candidates are enumerated after "no breath", so they only ever
  fire on a fault.

### The trap in the way (hold this before writing a suspension)

`weave_note.surface_sorted` asserts `a.off <= b.onset` per voice, so **a dwell longer than its copy
is an assertion failure today**, not merely an unmade choice. A suspension is therefore a change to
`episode_notes`' copy loop -- the next copy's dwell must start late, as the resolution -- never a
duration constant. That is this finding's own sentence from the first pass: *a dwell that ends
exactly where the next harmony begins cannot BE a suspension.*

### Fixed in this pass, so no longer owed

**The subject was being truncated at dovetailed entries.** `weaver_station._seat_candidates` offered
a Displacement-table shift on EVERY voice including the entry's LEAD, and a displaced voice breathes
at the bar (`entry_notes` then `breathe_tail`), so a 3/4 shift on an eleven-note subject left it
sounding four notes and dropping seven -- Bob's *"it begins a head at bar 25 beat 4 and abandons it
at the barline"*. `weaver_key.entry_breaths` already states the rule (*"the subject voice is never
breathed: it must sing whole"*) and enforces it on the breath path; only this path bypassed it. Now
fixed: **120 of 120 planned entries over 12 C pieces sound the subject's grid verbatim**, against
106 of 120 before.

### Measured, specified, NOT built -- and each is here rather than in a new finding

- **The two unisons (bar 27 downbeat, bar 30 beat 3)**, where the top voice lands on the note the
  inner voice is holding. Cause: `dwell_lane`'s ceiling is `min(band[1], upper)` -- the upper
  weaving voice's own attack -- and interval class 0 is in `_CONSONANT`, so a unison is lawful by
  design. Verified at both instants that the unison is the SOLE lawful candidate with or without
  #0430's `prev`, so it is not a regression. #0410's own population would fix it (a long hold starts
  under the treble by at least a minor third in **129 of 129** cases; `weave_grammar.yaml`'s
  `pairing.top_gap_semitones` p10 = 3.0), giving `ceiling = min(band[1], upper - 3)` for long holds
  only. **NOT built deliberately**: `weaver_algorithm.md` sec 2.4 records that the third margin is
  *"evidence, not imposed"*, and Bach's own `top_gap` minimum is 0.0, so narrowing every lane is a
  change to a recorded decision and an ear question, not a repair.
- **The countersubject's five identical descending major sevenths** (bars 2, 3, 4, 25, 28). Not the
  weave: `subject_C_1183_86`'s `cs_pitch_levels` open `[0, -6, ...]`, a COMPOSED seventh, minted
  faithfully. It is a subject-source or breath-ranking question.
- **The close's bass goes inert at bar 31** after thirty bars of semiquavers. Not the weave: bars
  31-32 are the shared appended close, whose bass follows a `CadenceTemplate.bass_harmonic_rhythm`
  that never reads the body's currency. Already deferred as bullet 6.

### What this finding still owes (revised)

1. **The inner voice's RATE, TENURE and ROLE ROTATION** -- the binding fault above. Wire
   `weave_grammar.yaml`, rotate `dwell_voice` over `support_role_identity`'s shares, draw the hold
   from `support_tenure_beats` and give the remainder to `rest_grammar`. A grammar-drawn rest is not
   sec 9.10's forbidden fallback: sec 9.10 forbids resting a note BECAUSE the gate faulted, and the
   mined premise is "one voice supports -- holds **or rests** -- while two weave".
2. Bullet 2 -- prepared dissonance and ties over the bar. Joint with (1), and blocked by the
   `surface_sorted` trap above.
3. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5).
4. Bullet 4 -- the literal recapitulation. Note Bob now CREDITS bar 28 as a real return, so this is
   narrower than it was: what remains is bar 4, an exact repeat of bar 1 one bar after the
   exposition closes, because `weaver_exposition` writes `("exp", k, breaths)` and a development
   statement writes `("stmt", level, order, ...)` -- disjoint namespaces, so the novelty set cannot
   see the collision (`fingerprints_w8_weave.md` sec 6, already specified).
5. Bullets 5 and 6 -- downbeat coincidence and the close: `fingerprints_w8_weave.md` sec 1.2, out of
   W8's scope deliberately. Bob's turn-taking complaint is downstream of (1), not of these.
6. The pivot channel: a `V/x` slot's `raised_natural_pcs` is still unsounded
   (`fingerprints_w8_weave.md` sec 4).

## Progress 2026-09-21 (third pass) -- the support ROLE now rotates; #0411 stays OPEN

**The second pass's owed item 1 is BUILT and measured. `weave_grammar.yaml` is wired, the support
role rotates over `support_role_identity`, and blind Bob's binding fault has MOVED OFF the inner
voice.** The finding stays open because his new binding fault is items 3 and 4 below, and he still
says NOT FIT.

### What was built

- `src/weave/weave_support.py` (new): the READER for `data/mined/sinfonias/weave_grammar.yaml`'s
  `weave.support_role_identity` (treble 30.1 / inner 47.5 / bass 22.4), plus `support_order` -- the
  order a copy offers the support role in, apportioned by the copy's own half-bar position with a
  highest-averages sequence. Deterministic, no RNG (L025), and interleaving, so no voice takes two
  consecutive postures while another is owed one. Over 400 postures the realised share is within
  1 percentage point of the mined one on every voice.
- `weave_dwell.dwell_lane` gains a `side` (`support_side`): the SAME law read from the supporting
  voice's own register position -- BETWEEN the pair (the default, and the only case #0410 measured),
  ABOVE it for a treble support, BELOW it for a bass one. Every existing caller keeps "between", so
  the stretto and the demonstrations are byte-unchanged.
- `weave_episode`: the per-copy realisation is extracted as `_copy` and shared by two loops.
  `episode_notes` is unchanged in signature, contract and behaviour (the certification tables and
  the demonstrations); `march_notes` is the new rotating sibling the compose path takes.
  `weaver_episode.march_candidates` builds one `support_order` per copy and calls it.

Two properties make this a rotation rather than a relaxation:

1. `march_notes` refuses **strictly less often** than the fixed-role path: the old (0, 2) pairing is
   in every copy's order, so nothing previously placeable became unplaceable, and a copy the middle
   voice cannot hold may now be held by an outer one. Guarded by a test on the #0410 fixture.
2. A weaving voice must be able to SEAT the cell it is handed (`weave_place.seatable`). On the
   rotating path an unseatable pairing is one the copy does not offer; on the fixed-role path it
   stays an ASSERT, because there a band too narrow for the material is a configuration fault to be
   named, not an honest refuse to be swallowed. (The screen never fires on a real consort: the three
   pieces below are note-identical with and without it.)

### Measured, three sinfonias, body bars, before and after (all 0 errors)

`tools/probe_weave_support.py` (new) reads each piece's own `.note` and `.trace` and transcribes the
miner's own measures, so the two sides answer the same question.

| | support identity treble/inner/bass | inner onsets/bar | inner rests |
|---|---|---|---|
| C/1002 before | 2.0 / **85.7** / 12.2 | **3.70** | 19, median 0.50 beat |
| C/1002 after | 30.8 / **44.2** / 25.0 | **6.10** | 19, median 0.50 beat |
| C/1000 before | 0.0 / **89.1** / 10.9 | 3.90 | 18 |
| C/1000 after | 29.2 / **31.2** / 39.6 | 6.55 | 18 |
| Am/1002 before | 0.0 / **80.8** / 19.2 | 3.40 | 19 |
| Am/1002 after | 18.4 / **40.8** / 40.8 | 5.47 | 19 |
| Bach, 15 Sinfonias | **30.1 / 47.5 / 22.4** | **6.2** | n=154, median 0.5 beat |

The outer voices came down toward his too (treble 8.27 -> 7.10 against 7.5; bass 7.70 -> 7.23
against 6.8 on C/1002). Support TENURE now spreads across all three voices -- C/1002's non-attacking
runs go from (treble 1, inner 43, bass 2) to (14, 23, 10), each with a median of 1.0 beat, which is
Bach's own median. C/1000 and Am/1002 over-weight the bass (39.6 / 40.8 against 22.4) because it is
last in the fallback order and takes the postures the apportioned voice refuses; that is a
diagnostic, not a work item.

### Two numbers of the second pass's table were STALE, and one of its owed items is REFUTED

- **"inner-voice rests in the body: 0" is not true on master.** `weave_rest_pass` grades every
  voice's cells toward the mined `cell_length_beats` medians and produced 16-38 rests per voice per
  piece, median 0.25-0.50 beat, BEFORE this change. The 84.4% / 2.88 / zero-rests row was measured
  on `s/f0411-weave2`; master reads 85.7 / 3.70 / 19 on the same seed.
- **So the owed item's rest half must NOT be built, and the measurement is why.**
  `weave.voices_sounding_at_attack` -- at every onset, how many voices are sounding -- is Bach
  1: 2.8, 2: 25.7, 3: **71.5**. Ours: C/1002 **3.6 / 25.8 / 70.6** after (72.7 before), C/1000 75.5,
  Am/1002 78.2. **Our silence rate already IS Bach's**, so resting the support on top of the
  rotation would move a number that is already his, away from him. Writing the negative result here
  rather than building the obvious fix.

### Blind Bob, on the error-clean rotated piece (sinfonia C/1002, 32 bars, 0 errors)

**His binding fault is no longer the inner voice**, and the four density requirements that named it
now answer differently:

- *Register separation* -- **PASSES**. *Role stability* -- **PASSES**, and he names bars 14-17 where
  "the middle voice climbs G3-A3-A#3-C4-D4-E4 and then holds"; it "briefly out-sings a lead that has
  stopped trying". *Recessive prominence* -- **MOSTLY PASSES**. *Direction* -- the middle is
  **MARGINAL** (a real climb at 14-16), not absent. The sentence "there is no middle voice ... a hand
  holding down chords" is gone from his read entirely.
- *Call-and-response* -- **FAILS**, and he says why: "sixteen of twenty-nine bars where all three
  voices are simultaneously running semiquavers". That is a CURRENCY observation, not a silence one
  (the sounding statistic above is Bach's), and he attributes it himself to the filler in the
  episodes -- i.e. to his binding fault, below.

**VERDICT: NOT FIT.** His one binding fault: *"The subject is stated three times in bars 1-3 and then
never developed -- it is repeated literally at bars 4, 8, 25 and 28, and is entirely absent from bars
13-24 -- so the piece has a figure but no argument, and every other fault is filler poured into the
space where the development should be."* **That is items 3 and 4 of the second pass's owed list, not
this change's**, so the refusal does not end this change; it keeps the finding open.

### Chaz, on the same piece (architectural)

- The literal repeats at bars 4, 8, 25, 28 are the disjoint novelty namespaces already recorded in
  owed item 4: `weaver_exposition` writes `("exp", k, breaths)` and a development statement writes
  `("stmt", level, order, ...)`, so the novelty set cannot see the collision.
- The subject's absence from the episodes is by construction: an episode marches `half_bar_cells`,
  and a half-bar cell of an eleven-note subject is not the subject. `ordered_models` only PREFERS
  S-bearing cell pairs. That is owed item 3 (`fingerprints_w8_weave.md` sec 5).
- The rotation reaches episode marches ONLY. The exposition, the development entries and the stretto
  still fix their roles, which is why every entry bar pulls the realised shares back toward the
  inner voice.

### Carried, diagnosed, not fixed (each already owned above or pre-existing)

1. C/1002 gains ONE soft checker warning it did not have: `exposed_second_over_sustain` at bar 13
   beat 2. Bar 13 is an ENTRY bar, not an episode, and the whole assembly differs because the
   episodes before it differ; the weave surface is hard-fault clean and `error_count` is 0. Not a
   defect of the rotation, and not chased.
2. Bob reports the subject as absent from bars 13-24 although the plan states entries at bars 13
   (Dm inversion) and 18 (F statement). Either he does not recognise an inversion and a subdominant
   statement, or a planned entry is not sounding its subject there. Unmeasured; it belongs with
   owed item 3.

### What this finding still owes (revised again)

1. ~~The inner voice's RATE, TENURE and ROLE ROTATION~~ -- **BUILT, this pass.** Its rest half is
   REFUTED by the sounding statistic above; do not re-propose it.
2. Bullet 2 -- prepared dissonance and ties over the bar. Unchanged, and still blocked by the
   `surface_sorted` trap recorded in the second pass.
3. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5). **Now Bob's binding fault**, with
   his own words above.
4. Bullet 4 -- the literal repeats at bars 4, 8, 25 and 28 (sec 6, the disjoint namespaces).
   **Also Bob's binding fault**, and the two are one edit: the episodes are filler because the
   development has nothing to develop.
5. Bullets 5 and 6 -- downbeat coincidence and the close: sec 1.2, out of W8's scope deliberately.
6. The pivot channel: a `V/x` slot's `raised_natural_pcs` is still unsounded (sec 4).

## Progress 2026-09-21 (fourth pass) -- the finding's OWN subject is still live, and its root is ONE LINE that is not the weave's

**NOTHING BUILT. The three earlier passes each moved a named fault and each left the title claim
untested against a corpus-calibrated measure. This pass takes that measurement, and the title
claim FAILS: the woven sinfonia is still tonally static by the engine's own checker. The root is
named below to one line of one function, and it is NOT in `src/weave/` -- so it was never
reachable from the three passes that came before.**

### "Tonally static" already has a falsifiable instrument, and nothing had pointed it at this piece

`checker/piece_checker_pitch_field.check_pitch_field` -- the `monotone_pitch_field` warning,
shipped 2026-08-26 from `planner_authority.md` S10.6 -- is exactly this finding's subject read as a
number: **a movement of >= 32 bars that sounds fewer than 10 distinct pitch classes is
harmonically inert.** The threshold is measured, not invented: it rejects 3.0% of real Bach
movements in band, which is why it is a WARNING and not an error. Its own docstring names the
percept: *"the monotony Bob hears as 'one figure, ninety-six times' read on the harmonic axis."*

This finding has never cited it. It fires on this finding's own repro seed.

### Bach's 15 Sinfonias, measured with that same function's measure (`vNoteStrict` over `corpus/canonical.db`)

| | distinct pitch classes |
|---|---|
| whole movement | **11-12** (median 12; **13 of the 15 sound all twelve**) |
| bars 1-16 alone | **9-12** (median 11) |
| below the checker's floor of 10 | **0 of 15** |

### Ours, four pieces composed and read (all 0 errors, `--mechanical`)

| piece | bars | notes | plan's key journey | distinct pcs | pcs in bars 1-16 |
|---|---|---|---|---|---|
| sinfonia C/1002 | 32 | 644 | `C@1 Dm@13 F@18 C@25` | **8** | 8 |
| sinfonia C/1000 | 31 | 605 | `C@1 G@11 Dm@18 C@24` | **9** | 8 |
| sinfonia C/1004 | 44 | 778 | `C@1 G@17 F@27 C@35` | **9** | 7 |
| sinfonia Am/1000 | 31 | 471 | `Am@1 Em@11 C@18 Am@24` | **10** | 9 |

**Our WHOLE piece sits at or below Bach's SIXTEEN-BAR minimum.** C/1002 trips
`monotone_pitch_field` outright (8 pcs in 32 bars); the other three escape it only by being 31 or
44 bars, or by one pitch class.

Four pieces rather than one because one seed is one key path, and the question is whether the
ceiling belongs to a draw or to the mechanism. It is the mechanism: the four key paths differ
(subdominant-only, dominant-then-subdominant, both, and a minor home) and the ceiling holds.

### Every non-home pitch class in those four pieces, located by bar -- and what it shows

- **C/1002**: **ONE** non-home pitch class in the entire piece -- B-flat, bars 13-24. The `Dm`
  station is five bars long and contributes **nothing of its own**: B-flat is in D *natural* minor
  and is also F's, and **D minor's own leading tone C-sharp never sounds anywhere in the piece.**
- **C/1000**: F-sharp bars 12-17 (the `G` station -- a MAJOR station, whose leading tone is already
  in its scale) and B-flat bars 18-23 (the `Dm` station, again the flat seventh and not C-sharp).
  One pitch class per station, and the minor one gives the wrong one.
- **C/1004**: F-sharp bars 17-26 (`G`), B-flat bars 27-34 (`F`). Both stations major, one pc each.
- **Am/1000**: F-sharp bars 11-17 (`Em` -- again its natural-minor sixth, **not** D-sharp, E minor's
  leading tone). C-sharp in 4 notes at bars 4, 8, 24 and 27 -- that is `weave_entry`'s deliberate
  one-note ficta for the dominant answer, not a station. And **G-sharp, the HOME key's own leading
  tone, sounds twice, in bar 30 only** -- the appended close, which the weave does not lay. In a
  31-bar A minor piece the tonic's leading tone is absent from the entire body.

Against Bach, from this finding's own first-pass measurement: **a key area of >= 3 bars sounds its
own leading tone in 37 of 42 cases (88%).** Ours does so in 0 of 6 minor stations across four
pieces.

### The root, in one line

`weave/weave_place._scale` -- the weave's single pitch-minting function, read by `realize_line`,
`realized_midis` and every seat search:

```python
def _scale(key: str) -> tuple[int, ...]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
```

`MINOR_SCALE_ST` is the **natural** minor. `theory/harmony_scale.py` defines the alternative six
lines below it and warns, in its own source, against exactly this:

> `# HARMONIC minor (raised 7th, 11), DISTINCT from the natural MINOR_SCALE_ST above: a minor`
> `# dominant must carry its leading tone. ... reusing MINOR_SCALE_ST would silently drop every`
> `# minor leading tone (finding 0162 trap).`

Two consequences, and the second is why the station-key fix could not reach this:

1. **A minor station in a major home adds ZERO pitch classes.** A natural-minor scale built on any
   diatonic degree of C major is a *rotation of C major* -- it holds exactly C major's seven pitch
   classes. So `Dm`, `Em` and `Am` stations are, in pitch-class terms, still the mode the first pass
   correctly identified and removed at the level axis. The first pass replaced a diatonic LEVEL with
   a real TRANSPOSITION and that was right; but transposing into a key whose scale is a rotation of
   the home scale is still a mode. Only a station whose scale genuinely differs -- the dominant (one
   sharp) or the subdominant (one flat) -- adds anything, and it adds exactly one pitch class.
   **A diatonic key plan therefore has a hard ceiling of 9 pitch classes in a major home, and 8 when
   its stations are all on one side.** That ceiling is what the table above measures.
2. **In a minor home the tonic's own leading tone is never minted by the body at all** -- it arrives
   only from the appended close and from `weave_entry`'s one-note answer ficta.

### The channel that is supposed to carry it exists, is PLANNED, and the weave does not read it

`HarmonicSlot.raised_natural_pcs` is, in its own words, *"the only alteration channel"*: the
natural pcs of `local_key` that sound a semitone higher in this slot -- *"leading tones under
dominant function, including tonicised degrees of secondary dominants."* The planner populates it
on every slot (`harmonic_planner_resolve.py:271`, `harmonic_planner_windows.py:203`, via
`alterations_from_chord`). The design is two-part by construction: mint the natural scale, then
raise per slot. `canon_seat.py:32-33` is the pattern, in three lines:

```python
natural: int = natural_scale_pcs(key=slot.local_key)[(degree - 1) % 7]
return (natural + 1) % 12 if natural in slot.raised_natural_pcs else natural
```

`raised_natural_pcs` is read by `canon_seat`, `piece_checker_chromatic`, `chromatic/panel_render`,
`device_schedule_gather_harmony`, `solo_line_windows`, `counterpoint/arpeggio_alteration` and
`render_certified_arpeggio`. **No module under `src/weave/` reads it** (grep, whole tree). So the
planner writes the leading tone into every slot's warrant and the woven body never sounds it. That
is `fingerprints_w8_weave.md` sec 4 and this finding's own owed item 6 -- filed as a residue.
**It is not a residue. It is the binding cause of this finding's title.**

### #0435's duetto sentence: the pitch-field half is the SAME mechanism, and it is NOT the weave's

Bob, on duetto G/1005 the same day: *"Bars 1-16 have no harmonic event of any kind -- seven subject
entries at only two pitch levels (G4 and G2/G3), not a single accidental in sixteen bars, and bars
3, 9 and 16 note-for-note identical in both voices."* Measured, not assumed:

- **A duetto is NOT woven.** `composition_model/woven.is_woven` requires `voice_count == 3` and a
  CS2 triple; a duetto is two voices, so it takes the block realizer and never enters
  `weave_place`. Whatever it shares with this finding cannot be a weave fault.
- **Composed and read** (duetto G/1005, 49 bars, 0 errors, journey `G@1 D@19 Bm@22 E@29 G@37`):
  bars 1-16 sound **exactly G major's seven pitch classes, zero accidentals** -- Bob's sentence
  confirmed on the number. Whole piece: 10 pcs. Its first non-home pitch class is at bar 18.
- **And its `Bm` station sounds no A-sharp either.** Its C-sharp is D major's, already in play from
  bar 18; its D-sharp and G-sharp arrive with the MAJOR `E` station at bars 28-29. Same shape as
  ours: every accidental comes from a major station, and the minor station contributes nothing of
  its own.

So the relationship, stated exactly:

- **SHARED, and broader than either finding.** `MINOR_SCALE_ST` is the realisation scale of **both**
  realisers and of roughly twenty-five modules besides -- the cadence engine, the entry renderer,
  every episode renderer, the counterpoint answer and CS builders, the register skeleton, the
  harmony realiser and seat. A minor key area does not sound its own leading tone **anywhere in the
  engine's imitative body surface**, in any genre. #0411 and #0435's (b) are two views of that one
  fact. This is the piece that must be designed, and it is not a weave item.
- **SHARED, and planner-level.** In both genres the key plan's first departure is at bar 11-19, so
  bars 1-16 are realised in the home key by construction and can carry no accidental. The duetto's
  plan departs at bar 19 and its first sixteen bars are therefore *completely* clean; ours depart at
  bar 11-17 and gain exactly one pitch class inside the window. That is a plan-length difference,
  not a mechanism difference.
- **NOT shared.** #0435's *"seven subject entries at only two pitch levels"* and *"bars 3, 9 and 16
  note-for-note identical"* are the stamp-not-develop family -- #0496 for the invention, and this
  finding's own owed items 3 and 4 (episode variety, and the disjoint novelty namespaces at bars 4,
  8, 25, 28) for the sinfonia. Those are entry-placement and novelty faults, not pitch-field ones.
  The two halves of Bob's duetto sentence have two different roots and must not be fixed as one.

### Why this pass builds NOTHING, stated so the next session does not re-derive it

1. **It is ear-gated and the change is not predictable.** Minting `raised_natural_pcs` would alter
   the pitch content of every minor key area in every genre that uses the shared realisation scale.
   That is not a repair with a foreseeable sound; it is a design change across two realisers.
2. **The obvious narrow version is the wrong shape.** Teaching `weave_place._scale` to return
   `MINOR_HARMONIC_ST` would raise the seventh of every minor station *unconditionally* -- including
   where the slot carries no warrant -- which is the opposite of the per-slot channel the
   architecture already provides, and would put two mechanisms behind one musical fact (A007).
   The channel exists; the work is to READ it at the right granularity, which is
   `fingerprints_w8_weave.md` sec 4's own subject.
3. **The granularity question is open and is a design question.** `weave_station_key`'s docstring
   records why the station key is read at the BLOCK's onset and never per note: the grid holds
   sub-beat slots whose local key differs from the bar's, and a per-note re-root would re-key the
   material inside one line. The alteration channel has the same hazard in a sharper form -- an
   alteration IS per-slot by definition, so reading it per block is wrong and reading it per note
   revives the hazard. Nobody has written down which unit it is read at.

### What this pass changes about the finding's owed list

The list is unchanged in content; the ORDER is now measured rather than assumed.

1. Bullet 2 -- prepared dissonance and ties over the bar. Unchanged, still blocked by the
   `surface_sorted` trap recorded in the second pass.
2. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5). Bob's binding fault as of the
   third pass, and unaffected by anything here.
3. Bullet 4 -- the literal repeats at bars 4, 8, 25 and 28 (sec 6, the disjoint namespaces).
4. Bullets 5 and 6 -- downbeat coincidence and the close.
5. **The pivot channel (was item 6, the last line of the list) is PROMOTED to the item that owns
   this finding's TITLE.** It is the difference between 8-10 pitch classes and Bach's 11-12, it is
   why a minor station is still heard as a mode, and it is the only one of the six that the phrase
   "tonally static" actually names. It is also the one item that is **not a weave item at all**: it
   is shared with #0435 and with every genre that mints a minor key on `MINOR_SCALE_ST`.

### The piece for a blind read

`serenda-wt/f0440-affect/output/f0411/sinfonia_C_1002.note` -- 32 bars, 644 notes, 0 errors, 2
warnings, one of which is `monotone_pitch_field` itself. It is **byte-identical** to the same seed
composed from the main checkout at `6fbbd952`, so it carries no change of this session; a read of
it answers whether the measured 8-pitch-class field is audible as the staticness this finding
names, which the measurement can establish and cannot hear.

## Progress 2026-09-22 (fifth pass) -- the pivot channel is BUILT; the finding stays OPEN

**The fourth pass's promoted item -- the one that owns this finding's TITLE -- is built, measured
and additive. `monotone_pitch_field` no longer fires on this finding's own repro seed.** The
finding stays open because three of its six owed items are untouched, because the census still
sits under Bach on three of four pieces, and because nobody has heard it.

### What the fourth pass got right, verified line by line before building

- `weave_place._scale` returns `MINOR_SCALE_ST`. Verbatim.
- `theory/harmony_scale.py` warns six lines below it that reusing it *"would silently drop every
  minor leading tone (finding 0162 trap)"*. Verbatim.
- `raised_natural_pcs` has eleven reader modules and **no reader under `src/weave/`**: the one
  occurrence there was a sentence in `weave_station_key`'s docstring saying it is not minted.
- The four-piece census reproduces exactly on this branch's base (`d1ae71599`): 9 / 8 / 9 / 10
  distinct pitch classes, C/1002 tripping `monotone_pitch_field` at 8.

**One correction.** The fourth pass says C/1004 *"escapes it only by being 31 or 44 bars"*. It does
not escape: 44 bars at 9 pitch classes trips the check, and did before this change and after it.

### What the fourth pass did NOT say, and it changes what the channel can deliver

**The planner does not warrant a raise on every minor station's dominant.**
`data/harmony/functions.yaml` gives minor degree 5 the numeral `v`, and `resolve_protos` upgrades it
to a true `V` only where it RESOLVES down a fifth into a T slot. So C/1000's and C/1002's `Dm`
stations print `Dm v` -- chord A-C-E, wholly diatonic to D natural minor -- and their
`raised_natural_pcs` is EMPTY. Am/1000's `Em` station prints `Em V` and warrants D-sharp.

So reading the channel does not make every minor station sound its own leading tone. It sounds the
leading tone exactly where the PLAN warrants one: the applied-dominant `V/x` pivots and the
resolving dominants. **The 0-of-6 half of this finding's headline is a PLANNER item, not a weave
item**, and it is recorded below rather than filed.

### The build -- `src/weave/weave_alteration.py` (new, 20 statements)

`sounded(block, grid)` hands a drawn block, grouped into per-voice lines in onset order, to
`theory.grid_harmony.spell_lines` -- **the engine's one raise component**, the L025 raise half that
`emission.emit`, `episode.render_finalise`, `entry.entry_renderer_register`,
`exordium.exordium_span_assembly` and `canon_bass` already finish through. No second mechanism is
introduced (A007): the granularity is the pitch-class lookup `spun_cell._sounding_pc` already uses,
which reads correctly where the block's station key and the slot's local key differ, and the
melodic-minor discipline travels with it. `MINOR_HARMONIC_ST` stays refused, for the fourth pass's
own reason.

`weaver_search._try` calls it on **every** candidate block, **before** `_clean_with`. That is the
answer to the granularity question the fourth pass left open, and it is settled by the gate rather
than by taste: the station key is read per BLOCK because a re-root inside one line would re-key the
material; the alteration is read per NOTE because that is what an alteration is; and applying it
before the gate means the search certifies the pitches that SOUND. `weaver_algorithm.md` sec 2.5's
own objection -- *"a raised note against a natural one in another voice is a vertical the
certificate never covered"* -- is answered by ordering, not by a new checker. Design:
`weaver_algorithm.md` sec 2.5a. `fingerprints_w8_weave.md` sec 4's **gate** ("certify what you
deploy") is NOT built and is still owed; only its mint half is.

### Predicted before the run, then run once

| piece | pcs before | predicted | measured after | errors |
|---|---|---|---|---|
| sinfonia C/1000, 31 bars | 9 | 10 | **9** -- MISSED | 0 |
| sinfonia C/1002, 32 bars | 8 | 10 | **10** | 0 |
| sinfonia C/1004, 44 bars | 9 | 9 | **9** | 0 |
| sinfonia Am/1000, 31 bars | 10 | 11 | **11** | 0 |
| Bach, 15 Sinfonias | | | 11-12, median 12 | |

- **`monotone_pitch_field` STOPS firing on C/1002** (8 -> 10; its warning count goes 2 -> 1, the
  survivor being the pre-existing `exposed_second_over_sustain` at bar 13). It **still fires on
  C/1004** (9 pcs, 44 bars), as predicted.
- Every piece is byte-identical up to its own FIRST warranted slot, as predicted -- first difference
  at bar 10 (C/1000, Am/1000), bar 12 (C/1002), and **nowhere at all in C/1004**, which is
  byte-identical entire. Bar and note counts are unchanged in all four (605 / 644 / 778 / 471).
- C/1002's gains are exactly the two predicted: **C-sharp at bar 12** (`C V/ii`) and **F-sharp at
  bar 29** (`C V/V`), with A-sharp -> B at bar 24 (`F V/V`) adding colour but no pitch class.

**The one miss, read rather than re-run.** C/1000's predicted C-sharp comes from its `G V/v` slot at
bar 17's second half. That half-bar holds ten notes and **not one of them is a C**, so there was no
natural for the warrant to raise. Nothing in the mechanism behaved unexpectedly: its other warranted
half-bar (bar 10, `C V/V`) raised its single F to F-sharp exactly as predicted. The same fact
explains C/1004 entirely -- **all four** of its warranted half-bars contain no note of the pitch
class they warrant, so it raises nothing anywhere.

**That is the shape of what is left, and it is `fingerprints_w8_weave.md` sec 4's gate.** A warrant
raises what the material happens to touch; it cannot make the material touch it. Of the eighteen
warranted half-bars across the four pieces, eight hold no note of the warranted pitch class.

**One more measured mechanism note.** Am/1000's `Em V` at bar 16 holds two D's and raised neither:
C -> D-sharp is three semitones, so `spell_lines._revert_augmented_seconds` reverts the raise rather
than leave an augmented second against the natural sixth. That is the engine's melodic-minor
discipline working, not a defect; Am/1000's D-sharp arrives instead from `Am V/V` at bar 28.

### Where this leaves the census against Bach

Three of four pieces still sit at 9-11 against Bach's 11-12 (median 12, 13 of 15 sounding all
twelve). The change moves C/1002 off the checker's floor and moves Am/1000 to 11. It does not close
the gap, and the two reasons are both now measured rather than guessed: a minor station whose
dominant the planner spells `v` carries no warrant at all, and a warranted half-bar whose material
never touches the warranted degree sounds nothing.

### The piece for a blind read

`serenda-wt/f0411-leading/output/f0411_after/sinfonia_C_1002.note` -- 32 bars, 644 notes, 0 errors,
1 warning, and **no `monotone_pitch_field`**. It is this finding's own repro seed and the direct
successor of the fourth pass's read piece: the question a read answers is whether the pitch field
moving from 8 classes to 10 -- a C-sharp at bar 12 into the D minor station and an F-sharp at bar 29
into the return -- is audible as the departure this finding's title says the piece does not make.

### What this finding still owes (unchanged in content; item 5 is now PART-DONE)

1. Bullet 2 -- prepared dissonance and ties over the bar, still blocked by the `surface_sorted` trap.
2. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5). Bob's binding fault as of the
   third pass.
3. Bullet 4 -- the literal repeats at bars 4, 8, 25 and 28 (sec 6, the disjoint namespaces).
4. Bullets 5 and 6 -- downbeat coincidence and the close.
5. The pivot channel -- **its MINT is built, this pass.** Two halves remain and neither needs a new
   finding:
   - **sec 4's stated-pivot GATE**, so a station whose material never touches the raised degree
     refuses instead of sounding natural. Eight of eighteen warranted half-bars measured above.
   - **the planner's `v`**: a non-resolving minor-station dominant carries no warrant, so a `Dm`
     station in a C-major piece cannot sound C-sharp however the weave reads the grid. Whether a
     station's dominant should be forced major is a PLANNER question (`resolve_protos`, the B2
     upgrade rule) and an ear question -- recorded here, deliberately not built, and not filed.

## 2026-09-22 BOB READ: a fault-scoped PASS, and he names the change's own note as the best event in the piece

Blind, on `sinfonia C/1002` -- this finding's own repro seed -- told nothing about pitch classes,
leading tones or what had changed.

### He credits exactly the two notes the change adds, and he found them himself

The build predicted its gains would be **C# at bar 12** (`C V/ii`) and **F# at bar 29** (`C V/V`).
Asked to name any bar where a note outside the home scale genuinely changes the colour, he named
three, and **two of them are these**:

> *"**Bar 12 beat 3 -- C#5 and C#3. Earns its place completely.** Doubled in the outer voices,
> functioning as the dominant of D minor, resolving onto bar 13. **It is the best single harmonic
> event in the piece and the only one I heard coming.**"*

and in his account of the journey, of the same bar:

> *"Bar 12 -> bar 13: D minor. **PREPARED -- the one properly prepared arrival in the piece.**"*

Of the other: *"Bar 29 beat 1 -- F#4 in D major. **Earns its place** and is then thrown away,
because the chord it exists to lead to never appears."*

**So the only prepared arrival in the piece is the one this change created**, and the blind ear
reached that verdict with no knowledge that anything had been added.

### The refusal is scoped elsewhere, measured not asserted

His named worst fault is **bar 7** -- a double twelfth (top A4->E6, bass G2->D4 simultaneously) and
a three-voice register collapse. Measured against master at the same seed, **only bars 12, 24 and
29 differ**. Bar 7 is not among them: it is byte-identical, pre-existing, and out of this finding's
scope. It is also the shape the handoff's section 3b names -- a unit placed by its own notation
rather than led from the departing note -- so it belongs with #0414/#0417/#0435, not here.

### The engine's own corpus-calibrated check agrees

`monotone_pitch_field` fires on master (*"32 bars but sounds only 8 distinct pitch classes; a
movement of >= 32 bars needs >= 10"*) and **does not fire on this branch**: 8 -> 10 pitch classes,
`[0,2,4,5,7,9,10,11]` becoming `[0,1,2,4,5,6,7,9,10,11]`. Against Bach's 11-12, median 12.

### What the read does NOT release, and it is this finding's remaining work

Bob's second fault is *"one cadence in thirty bars"*, and his closing sentence is the next item
whoever takes this should read first:

> *"The one thing that would transform this piece costs nothing in new material: **put dominants
> under the three places it changes colour** (bars 13, 19, 25) and the journey that is already
> there becomes audible."*

That is not the weave's -- it is the harmonic planner's, and it is the same `v`-versus-`V` question
the build already recorded: `functions.yaml` gives minor degree 5 the numeral `v` and
`resolve_protos` upgrades it only where it resolves down a fifth, so a station whose warrant is
empty cannot be raised by any weave change. **#0411 stays OPEN on that half.**

## Progress 2026-09-22 (sixth pass) -- the `v` is a TIER1 LAW, and the corpus refutes the law

**NOTHING BUILT, and the reason is not scope: `harmonic_grid.md`'s dominant-upgrade rule is a
restatement of Tier1 L010's own final sentence. The corpus refutes that sentence. Amending it is an
operator ruling, and the canonical alternative is blocked by a second measured floor.** This pass
takes the measurement the 2026-09-22 Bob read asked for, and it lands somewhere neither the read nor
the fifth pass predicted.

### Bach's minor stations are not modal -- three independent measures, one discarded as circular

15 Sinfonias, `corpus/canonical.db`, BWV 787-801, `preferred = 1`.

| measure | source | minor | major |
|---|---|---|---|
| key areas >= 3 bars sounding their OWN leading tone | `vNoteStrict` (no detector) | **33/36 = 91.7%** | 35/37 = 94.6% |
| degree-5-rooted chords carrying the leading tone | `tHarmony`, unrestricted by function label | **99/130 = 76.2%** | 97/120 = 80.8% |
| vertical slices with the area's degree 5 in the BASS: raised 7th vs natural 7th | `tSlice` (no detector) | **114 raised / 51 natural = 69.1%** | -- |

All areas together: **68 of 73 (93.2%)**, which confirms the first pass's 37-of-42 (88%) in
direction and raises it; the denominators differ because this pass takes every area >= 3 bars in all
fifteen movements.

**DISCARDED as circular, and recorded so nobody cites it.** `tHarmony` restricted to
`function = 'dominant'` gives 96/96 = 100% in minor -- worthless, because
`corpus/tools/canonical/interpret_chords.function` returns `"dominant"` only if the chord already
contains the local leading tone. The 76.2% row above is the same population with that label ignored.

**So a modal `v` as the unconditional default is REFUTED.** Ours is 0%.

### There is no predicate hiding in the data -- three candidate discriminators, all refuted

The engine's rule is not "always natural"; it is "natural unless the dominant FUNCTIONS". So the
question is whether Bach's 31 natural cases are distinguishable from his 95 raised ones. They are
not:

- **What follows it.** Raised -> degree 1 in 46.3%; natural -> degree 1 in 16.1%. But the natural
  ones' own top destinations (III 19.4%, VI 16.1%) overlap the raised ones'. The best conditional
  rule this supports -- *raise unless the next chord is III or a key change* -- scores **93 of 126**
  against the constant "always raise"'s **95 of 126**. **The constant beats every conditional tested.**
- **Position in the key area.** Interior **80.0%** raised (n=65), penultimate bar 84.2% (n=19),
  **last bar 69.2%** (n=13). The INTERIOR of a station is MORE raised than its cadential edge --
  the exact opposite of the hypothesis that the leading tone belongs where the dominant cadences.
- **Metric position.** Downbeat 66.7%, off the downbeat 79.0%. No signal.

**The raise is near-uniform at ~75%, conditioned on nothing.** That makes it a DRAW, not a predicate
and not a fixed property -- which is the ruling question stated exactly.

### The engine's real defect is an ASYMMETRY, and it is 100 points wide

In a MAJOR local key the plain diatonic degree-5 triad IS the dominant: `triad_pcs(key=F,
root_degree=5)` is C-E-G and E is F's leading tone. No upgrade rule is consulted and none is needed,
so **every** major-key degree-5 slot carries its leading tone. In a MINOR local key the plain triad
is A-C-E in D minor and carries nothing, so only `_should_force_dominant` can raise it.

| | major local key | minor local key |
|---|---|---|
| Bach | 80.8% | 76.2% |
| ours | **100%** | **0%** |

Bach makes a **4.6-point** distinction between the modes here. The engine makes a **100-point** one,
and it is an artefact of which mode's triad happens to contain its own leading tone -- not a decision
anybody took.

### Why nothing is built: the rule is Tier1 law, and no reading of it reaches these slots

`docs/Tier4_Specs/harmonic_grid.md` sec *The dominant upgrade rule* calls the narrow rule "the
deliberate reading of the amended L007/L010". It is more than a reading -- it is the law's own words:

> **L010** ... *"A sequence-interior minor v that resolves nowhere is not a functioning dominant and
> stays natural."*
> **L007** *"Raised 6/7 exactly where the HarmonicGrid declares a functioning dominant."*

And the implementation is **not** narrower than the law where it matters. C/1002's two `Dm v` slots
genuinely resolve nowhere in L010's sense: bar 15+1/2 -> `Dm ii` (root E) and bar 16+1/2 -> `Dm VI`
(root B-flat), neither a fifth below A. **No widening consistent with L010 as written reaches
either.** The one widening that looked plausible -- the deceptive V -> VI -- was tested and refuted:
of Bach's twelve minor degree-5 chords that move to degree 6, **7 are raised and 5 natural (58%)**,
*below* the 75% base rate. Do not re-propose it.

So the measurement refutes the LAW, not the code. That is an operator ruling and not session work.

### And the canonical alternative is blocked by a second floor, measured

If the decision is a draw, A007 forbids inventing a second mechanism for it: the engine already has
exactly one chord-quality draw -- `planner/quality_draw.draw_quality` over a `QualityTable` (S18,
#0290) -- and the imitative/woven model simply passes `quality=None`, which is that design's own
adoption gate. Adopting it needs a table mined over the SLICE, because chord quality is
texture-dependent (ruled 2026-08-07: *"a four-note chord cannot sound in two voices"*).

**The sinfonias slice is 15 movements. `HULL_MIN_POPULATION` is 16**, and its own comment in
`common/constants_planner_axes.py` reads: *"15 is exactly the census size R5 calls unsafe, so 16 is
the first it does not."* `quality_table.load_quality_table` asserts on it. So a sinfonia
chord-quality table **cannot be built, by design, by one movement** -- and pooling the inventions
(15 more) is precisely what the texture ruling forbids, two voices against three. The table that
does exist, `data/mined/_corpus/chord_quality.yaml`, is **prelude-mined, staged, un-promoted and
un-auditioned** by its own header.

### Bob's prescription, tested against the corpus -- the dominant he wants is INSIDE the station, not at its seam

His sentence was *"put dominants under the three places it changes colour (bars 13, 19, 25)"*. As a
structural practice the corpus does not corroborate it, and the numbers say where the audible
dominant actually lives:

- **At an interior key-area boundary Bach's bass does V -> I in 4 of 66 cases (6.1%)**; 80.3% are
  neither on the incoming tonic nor on its dominant (`tSlice` bass across every station boundary,
  stations >= 3 bars).
- `data/mined/sinfonias/interior_cadence.yaml`, already on disk and **read by no module in `src/`**:
  cleaned interior-cadence count per movement median **1**, mean 1.27, and **4 of 15 movements carry
  ZERO**. Our C/1002 plans **exactly one cadence, the final PAC at bar 32** -- so *"one cadence in
  thirty bars"* is literally exact, and it is inside Bach's range.
- Against that, his minor stations sound their **own leading tone 91.7% of the time**.

**So the contrast is 91.7% inside the station against 6.1% at its boundary.** Bob is not missing a
cadence at the seam; he is missing the leading tone in the middle of the station -- which is the one
thing L010 forbids us.

Two of his three seams also cannot be made audible by any chromatic means. Bar 17+1/2 is
`Dm V/bIII`, the dominant of F, whose chord is **C-E-G -- every pitch class diatonic to D minor AND
to F major**. There is nothing to hear, and a seventh would only add B-flat, also diatonic to both.
That seam needs the BASS, which is the weave's and not this pass's.

### A correction the finding needs: the fifth pass's C-sharp is NOT in the station

C/1002's `Dm` station is bars 13-17 and sounds **zero C-sharps**: its pitch classes are
`C D E F G A A#`. The C-sharp the landed half added sits at **bar 12**, inside the outgoing **C**
station, as `C V/ii`. So the fifth pass took the piece from 8 to 10 pitch classes **without changing
the 0-of-6 headline at all** -- no station of ours sounds its own leading tone, before it or after it.

Stated at slot granularity over the four census pieces (all recomposed this pass; 605 / 644 / 778 /
471 notes, all 0 errors, identical to the fifth pass's census), there are **nine** minor-local-key
degree-5 slots in total:

- **four `Dm v`** -- C/1000 bars 20+1/2 and 21+1/2, C/1002 bars 15+1/2 and 16+1/2. Every one a minor
  STATION inside a major home. **Zero upgraded.**
- **four `Am V`** -- Am/1000 bars 29, 29+1/2, 30+1/2, 31: the minor HOME key's final cadence and its
  prep, all inside the last three bars of a 31-bar piece.
- **one `Em V`** -- Am/1000 bar 16+1/2, whose D-sharp `spell_lines._revert_augmented_seconds` then
  reverted (the fifth pass recorded this).

**So across four pieces the body of a woven sinfonia mints a minor key's leading tone exactly once,
and that once was reverted.**

### The two rulings this pass parks, stated so they can be answered without re-deriving anything

1. **Does a minor station's dominant carry its leading tone where it does not resolve down a fifth?**
   This is an L007/L010 amendment, not a code change. Corpus: yes, at 69-76%, conditioned on nothing
   the data exposes; the station INTERIOR is more raised than its edge; and the best rule available
   without a draw is the constant, which beats every conditional tested. Cost of the constant: it
   overshoots Bach's minor rate by 24 points -- the same overshoot the engine already accepts in
   major (100% against 80.8%), and it would take a 100-point mode asymmetry down to none.
2. **If it is a draw, the sinfonia cannot have a table.** 15 movements against
   `HULL_MIN_POPULATION = 16`, and the 2026-08-07 texture ruling forbids pooling with the
   inventions. Either the floor moves for this artefact, or the decision stays a fixed property, or
   the slice definition changes. Nothing can be drawn until one of those is answered.

### What this finding still owes (unchanged in content; item 5's second half is now RULING-BLOCKED)

1. Bullet 2 -- prepared dissonance and ties over the bar, still blocked by the `surface_sorted` trap.
2. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5). Bob's binding fault as of the third pass.
3. Bullet 4 -- the literal repeats at bars 4, 8, 25 and 28 (sec 6, the disjoint namespaces).
4. Bullets 5 and 6 -- downbeat coincidence and the close.
5. The pivot channel -- its MINT is built (fifth pass). Two halves remain:
   - **sec 4's stated-pivot GATE**, so a station whose material never touches the raised degree
     refuses instead of sounding natural. Eight of eighteen warranted half-bars, fifth pass.
   - **the planner's `v` -- RULING-BLOCKED, this pass.** It is Tier1 L007/L010, not
     `resolve_protos`, and the draw that would replace it has no table it is allowed to mine.
6. **NEW, and not this finding's: the arrival has no BASS.** The grid warrants pitch classes and
   obliges no voice to state a root, so an applied dominant sharing every pitch class with its
   surroundings (`Dm V/bIII` = C-E-G) is completely silent. Measured on C/1002: bar-to-bar lowest
   notes move 1-4 semitones at 29 of 31 transitions. That is the weave's and is recorded here rather
   than filed.

## OPERATOR RULING 2026-09-22 -- L010 IS AMENDED: A MINOR STATION'S DOMINANT RAISES

**A minor key area's dominant carries its leading tone whether or not it resolves down a fifth.**
L010's closing sentence -- *"a sequence-interior minor v that resolves nowhere is not a functioning
dominant and stays natural"* -- is **struck**, and the amendment is written into
`docs/Tier1_Normative/laws.md` and `docs/Tier4_Specs/harmonic_grid.md` in the same commit as this
ruling.

**It is a CONSTANT, not a draw**, and that is the part that unblocks everything. The finding parked
two questions; the answer to the first removes the second. No predicate exists -- the successor
chord, the position in the key area and the metric position all fail, and the interior is MORE
raised than the cadential edge -- and the constant beat every conditional tested, **95/126 against
93/126**. So there is nothing to mine, `draw_quality` is not needed, and
`HULL_MIN_POPULATION = 16` against the sinfonia slice's 15 movements **no longer blocks this
finding**. The 2026-08-07 texture ruling against pooling with the inventions stands untouched and
is simply not reached.

**Accepted cost, stated so it is not re-litigated:** the constant overshoots Bach's minor rate by
24 points. That is the same overshoot the engine already accepts in major (100% against 80.8%), and
it takes a 100-point mode asymmetry down to none.

**Still outside the ruling:** the deceptive V -> VI, measured at 58% -- BELOW the base rate. Do not
widen to it.

**What this does and does not close.** It discharges item 5's second half (the planner's `v`). The
rest of this finding is untouched and still owed: the stated-pivot GATE (sec 4), prepared dissonance
and ties (bullet 2), episode variety (bullet 3, Bob's binding fault), the literal repeats at bars 4,
8, 25 and 28 (bullet 4), downbeat coincidence and the close (bullets 5-6), and the BASS observation
recorded at the foot. Two of Bob's three seams still cannot be made audible by any chromatic means
-- bar 17+1/2 is `Dm V/bIII`, whose C-E-G is diatonic to both keys -- and those need the weave's
bass, not this pass.

**READY FOR CODE** on the `v` half.


## Progress 2026-09-22 (drain) -- the `v` half is BUILT to the ruling. It is NECESSARY and NOT SUFFICIENT, and the ear says exactly why.

**Built, measured before and after, and read blind by Bob. The finding stays OPEN**: the ruling
discharged item 5's second half and nothing else, which is what it said it would do.

### What was built

`planner/harmonic_planner_resolve._should_force_dominant` now upgrades a degree-5 D slot in a
**MINOR** local key unconditionally. Structurally it is one early return placed before the
successor lookup, plus the removal of the last-slot guard for that branch -- a minor key area's
dominant does not need a successor to be a dominant. The existing forced-dominant branch
(`_resolve_chord:196-199` -> `dominant_triad_pcs`, numeral `V`, `alterations_from_chord` filling
`raised_natural_pcs`) carries it, so **no new mechanism was added** (A007) and nothing downstream
needed changing.

**MAJOR is untouched, deliberately.** There the plain diatonic degree-5 triad already IS the
dominant -- C major's G-B-D contains B -- which is why our major rate was 100% and our minor rate
0%, the 100-point asymmetry the ruling names. Extending the mode test to major would change no
pitch and would only suppress the S18 quality draw, which the ruling does not ask for.

**The minor degree-7 `VII` is NOT upgraded.** It is D-function in both modes, so a rule written on
`function == "D"` alone would sweep it in; the ruling names the key area's *dominant*, and the
minor VII is the subtonic. There is a reject fixture for it.

**The deceptive V -> VI is not a clause anywhere.** Under a constant it does not need to be, and
the ruling's "do not widen to it" is honoured by there being no successor condition at all to widen.

Test: `tests/minor_dominant_upgrade_test.py`, 9 checks. Four acceptances (successor VI, successor
III, no successor at all, and the already-legal v -> i) and **five rejections** -- the minor VII,
a minor tonic, a minor predominant, a sweep proving no successor degree leaves the natural A-C-E
standing, and a major-mode control.

Doc drift cleared in the same change, every site that restated the struck clause:
`harmonic_planner_resolve.py` (module + two function docstrings), `harmonic_planner.py`,
`phrase_plan.py`, `constants_phrase_grammar.py`, `data/harmony/functions.yaml`, and
`tools/composition_guide/digests.json` (guide rebuilt, its path guard green).

### The measurement, before and after, same seeds, same checkout

Three woven sinfonias, composed at master and again with the change (SOP patch recipe -- never
`git stash` in a worktree):

| piece | minor `V` minted | sounded | notes | distinct pcs | notes differing |
|---|---|---|---|---|---|
| `sinfonia C/1002` | 0 -> **2** | 0 -> **1** | 644 -> 644 | 10 -> 10 | **1** |
| `sinfonia C/1000` | 0 -> **2** | 0 -> **1** | 605 -> 605 | 9 -> **10** | **1** |
| `sinfonia Am/1000` | 5 -> 5 | 1 -> 1 | 471 -> 471 | 11 -> 11 | **0** |
| **total** | **5 -> 9** | **1 -> 3** | | | |

All three are 0 errors before and after. **Exactly one note moves per affected piece**, which is
what a pitch-only amendment should do and is the confirmation that nothing structural shifted.

`Am/1000` is unchanged because all five of its minor `V` slots were already forced -- they are the
minor HOME key's final cadence and its prep. So the change's whole effect is the four `Dm v` slots
this finding enumerated, and it converted them exactly.

The trace confirms the grid at slot granularity: `sinfonia C/1002` bar 15+1/2 and bar 16+1/2 are
now `Dm V D` where they were `Dm v D`, while bar 15's `Dm VII D` correctly stays VII -- the reject
fixture holding in a live piece.

### The gap this exposes, measured: 9 warrants MINTED, 3 SOUNDED

The grid warrants a pitch class; it obliges no voice to state one. Of the nine minor `V` slots now
minted across the three pieces, **six are silent** -- and three of those six were silent before this
change too (`Am/1000`'s cadence group, and the `Em V` at bar 16+1/2 that `spell_lines
._revert_augmented_seconds` reverts). **The mint->statement gap is pre-existing and this change
neither caused nor closed it.** It is item 5's FIRST half, the stated-pivot GATE, still owed.

### BOB, BLIND, ON THE ERROR-CLEAN PIECE -- he found the C sharp and it is not enough

Asked last, after his own read was written, whether the D minor stretch has an audible leading tone:

> *"There is **one** C-sharp in the whole of bars 13-17: a single eighth in the bass at bar 16, beat
> 4.5, resolving to D on the downbeat of bar 17 -- and that is the only leading tone in five bars,
> against roughly eighteen C naturals. So the stretch is **modal and unled**: it is announced by
> B-flat entering the scale rather than by any cadence, it has no applied dominant until that last
> half-beat, and what the ear will hear is a change of **colour** ... rather than a key that has
> been argued for and arrived at."*

**That is the verdict this change earns and it should not be dressed up.** He detected the one note
it added, in the right bar, doing the right thing -- and one eighth in the bass against eighteen C
naturals does not make a station led. **The warrant is necessary and the STATEMENT is what is
missing**, which is the stated-pivot gate named above, not more warrants.

**His refusal is fault-scoped elsewhere and is therefore not a refusal of this build.** He refuses
the piece on his ranked #1: *"all seven subject statements (bars 1, 2, 3, 4, 8, 25, 28) are on C at
the octave; there is no answer at the fifth anywhere in the piece ... a three-voice sinfonia in
which the subject never once leaves the tonic is not a sinfonia, it is an ostinato with company."*

**THAT IS A SHARPER STATEMENT THAN THIS FINDING'S BULLET 1 AND IT IS NOT THE SAME FAULT.** Bullet 1
was about the *station* key, and the station key is built. Bob's #1 is about the *subject entries*:
they never leave the tonic, whatever the stations do. Verified in the file -- the piece contains
exactly **two F-sharps in 644 notes, both in bar 29**, neither in a subject entry. This is the live
head of this finding and the next session should start there, not on the remaining texture bullets.

### Four of his observations verified against the file, because they are measurements and not opinion

- **"Octave-displaced steps used as leaps -- 28 instances."** Counted independently: **30**, across
  21 of 32 bars, one every 1.07 bars. Each is a destination that is a STEP from the departure,
  shoved a whole octave. **This is the shared register root of `continue_code_drain.md` section 3b
  appearing in the WOVEN genre**, found by the ear with no knowledge of that diagnosis. That family
  (#0414/#0417/#0435/#0515) was diagnosed on preludes, inventions and duetti; this is the first
  evidence it governs the weave too, and it is strong evidence because it is independent.
- **"Bar 7 detonates both extremes -- +19 in the top and +19 in the bass."** Confirmed: the two
  largest leaps in the piece are both **+19**, both in bar 7, in voices 0 and 2.
- **"Eleven opening bars with not one accidental."** Confirmed: zero in bars 1-11.
- **"One stray thirty-second note at bar 30."** Confirmed: exactly one `0.03125` duration in 644
  notes. Same artefact family as #0507's single `5/16` and `5/32` in 419 notes -- two findings now,
  independently, with a single off-vocabulary duration nobody has traced.

### What this discharges, and what it does not

**Discharged:** item 5's second half, the planner's `v`. It was RULING-BLOCKED; the ruling landed
and the code now matches `laws.md`.

**Still owed, unchanged:** item 5's first half (the stated-pivot GATE -- and the measurement above
turns it from "eight of eighteen warranted half-bars" into the thing that decides whether any of
this is audible); bullet 2 (prepared dissonance and ties over the bar); bullet 3 (episode variety
-- Bob's bars 13-24, *"twelve bars of undifferentiated three-voice sixteenths with no placeable
statement or answer"*); bullet 4 (the literal repeats -- he names bar 4 repeating bar 1 verbatim in
the same voice at the same pitch); bullets 5-6 (downbeat coincidence, and the close: the trill runs
on past the resolution and the final chord has no fifth); and the BASS observation at the foot.

**NEW and ranked first by the ear:** no subject entry outside the tonic. Two F-sharps in the piece,
both in bar 29.


## ROOT CAUSE 2026-09-22 -- the warrant is not lost to the false-relation gate. It is lost to the AUGMENTED SECOND, because the engine cannot warrant a raised 6th.

**This replaces section 4's "stated-pivot GATE" framing.** That framing says the loss is *"a
station whose material never touches the raised degree"*. Measured across the three census pieces,
that describes **3 slots of 11** and nothing else. The real mechanism is a different one, it
accounts for **every** case where the material DOES touch the degree, and it has a nameable root.

### The measurement

For every minor-key degree-5 `V` slot in `sinfonia C/1002`, `C/1000` and `Am/1000`, classify each
occurrence of the station's degree 7 inside the slot window:

| outcome | occurrences |
|---|---|
| sounded RAISED, and it survived | **3** |
| sounded, raise MINTED, then **reverted to natural by the augmented-second cascade** | **6** |
| degree 7 never sounded at all, raised or natural (`Am/1000` bars 29, 30+1/2, 31) | 3 slots |
| **lost to the OD-3 false-relation suppression** | **ZERO** |

All six reverts, in three different pieces and two different minor stations, have the identical
shape: the note next to the leading tone is **the station's natural 6th**.

```
C/1002  bar 15+1/2  Dm V  v0  C  prev=A#  next=A#   -> reverted
C/1002  bar 15+1/2  Dm V  v1  C  prev=A#  next=D    -> reverted
C/1002  bar 16+1/2  Dm V  v2  C  prev=A#  next=D    -> reverted
C/1000  bar 20+1/2  Dm V  v1  C  prev=A#  next=D    -> reverted
Am/1000 bar 16+1/2  Em V  v0  D  prev=A   next=C    -> reverted
Am/1000 bar 16+1/2  Em V  v0  D  prev=C   next=C    -> reverted
```

A# is D minor's natural 6th; C is E minor's. `_revert_augmented_seconds`
(`grid_harmony_spelling.py:127-176`) is doing exactly what it was written to do: the pair is a
SECOND in natural form (`A#->C` = 2 semitones, within `_DIATONIC_SECOND_MAX_ST`) and an AUGMENTED
second once raised (`A#->C#` = 3 = `_AUGMENTED_SECOND_ST`), with exactly one side raised. **It is
correct and it must not be weakened.**

The three survivors prove the rule rather than break it: `C/1002` bar 16+1/2's second C, at beat
4.5, is approached from D and quits to D -- a semitone either side, no augmented second, so it
stands. That is the one leading tone Bob found, and the reason it is the only one is geometric.

### The root: a minor dominant warrants its 7th and CANNOT warrant the 6th that makes it reachable

`alterations_from_chord` fills `raised_natural_pcs` from the CHORD's own members and from nothing
else. A `Dm V` chord is A-C#-E. The raised 7th (C#) is a member, so it is warranted. **The raised
6th (B natural, against D minor's A#) is not a member of any dominant chord, so it can never be
warranted, so it can never be minted.**

But the raised 6th is exactly what the melodic minor exists for: ascending, a line raises 6 AND 7
together, precisely so the step into the leading tone is not an augmented second. The engine knows
the scale -- `harmony_scale.MINOR_MELODIC_ST` is right there, and `theory.locally_complete` unions
over all three minor forms -- but the ALTERATION channel is chord-membership only, so the melodic
ascent is **inexpressible**.

So the engine is in a bind it cannot get out of at the spelling layer: it can mint a leading tone,
and every time the line approaches that leading tone the way minor lines most often do -- from the
sixth degree -- it must take it back.

**This is why the L010 amendment's measured 24-point overshoot never materialises in the surface.**
We do not raise too often. We raise wherever the line happens to avoid the natural 6th, which on
this evidence is 3 times in 9.

### Two candidate cures, NEITHER to be built on a session's authority

Both touch Tier1, so both are the operator's:

1. **Warrant the melodic-minor 6th under a minor dominant.** The musically correct answer and the
   classical rule. It needs a warrant channel that is not chord membership, because the raised 6th
   is in no dominant chord. **It may already be legal without one:** L010's figural amendment
   (2026-06-22) licenses a brief chromatic tone that *"steps by a semitone to a harmonically-licit
   pitch in the adjacent same-voice note"* -- and the raised 6th steps by a semitone to the raised
   7th, which under the amended L010 is licit. Whether that clause was meant to reach a scale
   degree rather than a passing decoration is a reading of the law and not a session's call.
2. **Let `_revert_augmented_seconds` raise the 6th instead of reverting the 7th**, in a minor key,
   under a slot whose warrant contains the 7th. That is literally what melodic minor is. It is the
   smaller diff and the worse shape: it would make a *repair pass* mint an alteration, and a
   function that "fixes" things is illegal here (CLAUDE.md). It is recorded only so it is not
   proposed later as though it were new.

**Do not weaken the revert, and do not weaken the OD-3 suppression.** The suppression is not
implicated at all -- zero cases -- and the revert is the only thing standing between a minor
station and an augmented second in the surface.

### What this corrects in the record

- Section 4's stated-pivot GATE describes 3 slots of 11 (`Am/1000`'s cadence group, where degree 7
  is not sounded at all in 5, 4 and 3-note slots). It is real and it is the minority case, and its
  cure is a chord-STATEMENT obligation -- the same root as #0404's live subject, the second voice
  being under no chord-membership obligation.
- The `## Progress 2026-09-22 (drain)` section above says *"the WARRANT is built and the STATEMENT
  is what is missing"*. True, and now mechanised: the statement is missing because the raise is
  minted and then correctly withdrawn, not because the material never offers the degree.
- The earlier pass's note that `Am/1000`'s `Em V` D-sharp *"was reverted by
  `spell_lines._revert_augmented_seconds`"* was right about the mechanism on that one slot. **It
  generalises to every case in the census, and nobody had looked.**


## THE AMENDMENT'S MEASURED COST 2026-09-22 -- one errored piece in twelve, and the cure is a DESIGN decision, not a session's

The `v` half is built and on master. This section records what it costs, why the obvious repair was
built and then REVERTED, and the one cure that survives. **A hard stop fired here** (the first
follow-on fault, `way_of_working.md`), so the output is a diagnosis and a question, not a fix.

### The cost, measured over twelve non-dance pieces at master

| | |
|---|---|
| pieces composed | 12 (duetto x5, invention x3, sinfonia x2, prelude x2) |
| **errors** | **1** -- `duetto G/1007` only |
| everything else | 0 errors |

`duetto G/1007` was **0 errors at `18a3d777f` and 1 at `0f48e1c17`**:

```
bar 32 beat 2.5: unwarranted_chromatic (bass) -- the chromatic F#3 is unwarranted in the
iv (PD) slot of A minor ... and it is not a figural chromatic (no semitone resolution to a
licit tone)
```

### The mechanism, traced end to end

Bar 32's slots are `Am iv PD` (beats 1-2.99) then `Am V D` (beats 3-4.99). That `V` is **new from
this amendment** -- it was `Am v` and its G was natural. Then, in `grid_harmony_spelling.spell_line`:

1. **Pass 1** raises the G to G#, correctly: pc 7 is in the `V` slot's `raised_natural_pcs`.
2. **Pass 2, the "ascending submediant"**, sees the natural 6th (F, bass, beat 2.5) stepping up
   into that raised leading tone, and raises it to F# to remove the augmented second. **It reads
   `slots[i]` for the key and never asks what that slot warrants** -- and the F sits in the `iv`
   slot, which warrants nothing.
3. The checker faults it, correctly.

**The L010 figural amendment can never rescue this, and that is the load-bearing finding.** A
figural chromatic must step by a SEMITONE to a licit tone (`piece_checker_chromatic._steps_to_licit`).
Pass 2's entire purpose is to turn an augmented second into a **WHOLE TONE** -- F#->G# is two
semitones. **The very interval pass 2 is built to produce is the one that disqualifies it from the
only licence available to an unwarranted note.** So the earlier section's cure option 1 ("it may
already be legal under L010's figural amendment") is **REFUTED**, by construction rather than by
sampling.

### The obvious repair was BUILT and REVERTED, and the reason matters

Gating pass 2 on the 6th's own slot licensing the raise removes the error: `duetto G/1007` goes to
**0 errors**, and a twelve-piece batch is clean. It was reverted anyway, because it is not a bug
fix:

- **Pass 2 is a CONTRACTED behaviour**, not a latent accident. It has a named docstring clause
  ("Pass 2, ascending submediant") and **two dedicated tests** --
  `check_spell_line_raises_the_sixth_ascending_into_the_seventh` and
  `check_spell_lines_keeps_raises_when_voices_agree`. The second one builds the V of A minor,
  whose `raised_natural_pcs` is `{7}`, and asserts the line `[65, 67, 69]` spells `[66, 68, 69]`
  -- i.e. **it contracts an F# in a slot that warrants only G.**
- So the tree contracts the speller to mint exactly what it contracts the checker to fault. That is
  a design contradiction, and deleting the melodic-minor convention to resolve it is not a session's
  call -- it is audible, and it is the operator's.
- **The repair also had a follow-on fault of its own**, which is the hard stop that ended it.
  Withdrawing the 6th leaves the augmented second standing, so `_revert_augmented_seconds` then
  reverts the LEADING TONE as well, and the piece loses both. On `duetto G/1007` bar 24 and on
  `prelude Bb/33` bar 16 it turned the error into `cross_relation` WARNINGS -- a raised form in one
  voice against a natural form of the same pc in the same slot.

### AND THAT FOLLOW-ON EXPOSED A SEPARATE ARCHITECTURAL GAP, worth more than the repair

`spell_lines`' false-relation suppression is documented as covering all voices of a span. **It is
UNIT-scoped, while a false relation is SLOT-scoped.** `spell_lines` has **nine independent call
sites** -- `cadence_render_pipeline`, `emission/emit`, `entry_renderer_register`,
`episode/render_finalise`, `episode/pseudo_third`, `exordium_span_assembly`, `weave_alteration`,
plus `spell_line` direct in `canon_bass` -- and each spells only the voices of its OWN unit. Two
voices in one slot but two units are never compared. `pseudo_third.py:150` even calls it with a
single line, making its cross-voice suppression vacuous by construction.

Meanwhile `piece_checker_chromatic.py:28` says *"Generation prevents these (spell_lines
coordination); this guard ..."* -- the checker asserts a coordination the architecture does not
deliver across units.

That gap is pre-existing and was MASKED here: before the repair, the bass's unwarranted pass-2 F#
happened to AGREE with the soprano's warranted F#, so no false relation showed. **The piece was
clean by accident.**

### THE CURE THAT SURVIVES, and the code already anticipates it

**Let the minor forced-dominant slot DECLARE the melodic 6th raised, alongside the 7th it already
declares.** Then pass 2's raise is warranted, `pitch_is_licit` passes it, the checker is satisfied,
the convention is kept, and no note moves except the one that was already being minted.

`spell_line`'s own pass-1 docstring anticipates exactly this producer:

> *"The condition is kept explicit instead of deleted because a test builder can construct a slot
> the producers cannot, and because **a future producer that declares a raise NOT backed by a chord
> tone would want exactly this behaviour**."*

The melodic-minor 6th IS that producer. And it does not strain `raised_natural_pcs`'s documented
meaning -- *"natural pcs of `local_key` that sound a semitone higher in this slot"* -- because the
melodic 6th does sound a semitone higher in it.

**Why it is still not a session's call.** `raised_natural_pcs` has exactly one producer today,
`alterations_from_chord`, which derives it FROM THE CHORD. Adding a second, non-chord channel
changes what a warrant is, and a warrant is a slot-wide permission: declaring the 6th raised
licenses it for every voice in the slot, not only the ascending one. That wants a measurement and
probably the ear.

### The question for the operator

> **May a minor dominant's slot warrant the melodic-minor 6th as well as its leading tone --
> a raise not backed by a chord tone, which `spell_line` already anticipates and which is the only
> route by which pass 2's contracted behaviour can be legal?**
>
> If NO, then pass 2 must be deleted or gated, both tests rewritten, and minor lines lose the
> augmented-second repair -- and `duetto G/1007`'s error is the standing cost until then.
> If YES, it is a small build with a clear gate.

**Left standing meanwhile:** `duetto G/1007` composes with 1 error, root-caused above. It is the
amendment's measured price at 1 piece in 12, not a mystery.


## THE CORPUS ANSWERS THE OPEN QUESTION 2026-09-22 -- Bach raises the 6th in 90.2% of approaches

The section above left one question for the operator and it turns out most of it is a corpus
question, not a taste one. Taken with `tools/probe_melodic_augmented_second.py` (new, on master),
over **every minor key area in `canonical.db`** -- 11,794 areas, 0 skipped:

| melodic step between the 6th and 7th degree, inside a minor key area | count |
|---|---|
| flat-6 -> sharp-7 -- **AUGMENTED SECOND** | **1,059** |
| nat-6 -> sharp-7 -- the melodic-minor tone | **9,704** |
| flat-6 -> flat-7 -- the natural-minor tone | 21,927 |

> **Of the 10,763 melodic steps that APPROACH the raised 7th from the 6th degree, the 6th is
> RAISED in 90.2%.**

339 of 1,169 movements carry at least one augmented second, so it is a real device and not an
impossibility -- but it is a minority one, at roughly one approach in ten.

**Why this needs no spelling, which the corpus does not carry.** Inside a key area whose tonic pc
is T, pc (T+8) is the flat 6th and (T+11) the raised 7th, and those are ADJACENT SCALE DEGREES by
construction -- so a step between them IS an augmented second whatever letters an editor would
print. No detector, no threshold, no judgement. Only true melodic STEPS are counted (sounding gap
<= 3 semitones): an octave-displaced pair is a leap and folding it in would count register motion
as voice leading.

**A surprise, recorded as one.** The prediction before running was *under 5%*. The measured 9.8% is
about twice that. It does not change the direction of the answer, and it does mean "Bach never
writes an augmented second" is FALSE and must not be written anywhere.

**Two caveats on the instrument, stated rather than buried.** `tKeyArea` is the corpus's own
detector and carries a confidence column which this probe does NOT threshold -- areas are taken
whole. And the count is pitch-class based, so a chromatic passing figure that happens to touch both
degrees is counted as an approach. Both push in the direction of OVER-counting the augmented
second, so 90.2% is a floor on the raise rate, not a ceiling.

### What this settles, and what it leaves

**It settles the musical half: pass 2 is RIGHT.** Raising the 6th into the raised 7th is what Bach
does nine times in ten. Deleting pass 2 -- the repair built and reverted above -- would have put
the engine on the 9.8% case **100%** of the time, which is the wrong end of a 9:1 corpus fact. So
the earlier section's option "if NO, pass 2 must be deleted or gated" is now the expensive answer,
not the safe one.

**What is left is purely the LICENCE, and the measurement suggests a better mechanism than the one
proposed above.** Pass 2 is a LINE convention -- it depends on what the voice does before and
after, not on what the chord contains -- so a slot-shaped warrant is the wrong shape for it. A
slot-wide `raised_natural_pcs` entry licenses the raised 6th for every voice in the slot, including
voices that never ascend into the leading tone, which is a much broader permission than the
convention needs.

**The narrower mechanism: license it in the CHECKER, line-shaped, beside the figural clause.**
`piece_checker_chromatic` already exempts a brief chromatic that steps by a SEMITONE to a licit
tone. The melodic-minor 6th fails that exemption for one reason only -- its resolution is a WHOLE
TONE, which is the very thing raising it achieves. A second clause of the same shape would read:

> a raised 6th of a minor local key, stepping by a whole tone into a raised 7th that is itself
> licit in its own slot, is licensed -- the ascending melodic minor.

That is narrow (one degree, one direction, one interval, minor only), corpus-grounded at 90.2%,
and it touches no warrant, no producer and no slot. It is still an amendment to L010's licit set,
so it is still the operator's -- but it is a smaller one than the warrant channel.

### The question, restated now that the corpus has answered its musical half

> **Bach raises the 6th into the raised 7th in 90.2% of approaches, so pass 2's behaviour is
> right and only its LICENCE is missing. Which licence: a slot warrant (`raised_natural_pcs`
> gains a non-chord producer, slot-wide) or a checker clause (line-shaped, beside the figural
> one)? The measurement argues for the checker clause.**

Until then `duetto G/1007` carries 1 error, which is the amendment's price at 1 piece in 12.


## OPERATOR RULING 2026-09-22 (second) -- THE CHECKER CLAUSE. BUILT, and the amendment now costs nothing.

Put to him with the corpus in hand; he took the **checker clause** over the slot warrant.

> A raised 6th of a minor local key, stepping by a WHOLE TONE into a raised 7th that is itself
> licit in its own slot, is licensed -- the ascending melodic minor.

### It widened an existing clause rather than adding one, and that was not obvious

`theory.grid_harmony_warrant.licit_raise_of` **already licensed the melodic-minor 6th** -- its
docstring says so in terms: *"the melodic-minor 6th, licensed by the slot raising the 7th rather
than by any declaration reaching the 6th itself."* What it could not license was an ascent that
CROSSES A SLOT BOUNDARY: the 6th under the pre-dominant, the leading tone only in the dominant it
steps into. That is exactly `duetto G/1007` bar 32 -- F# in `Am iv`, G# in the `Am V` beside it.

So the build is one optional parameter, `into_slot`, on a clause that already existed. Default
`None` is the slot-scoped reading unchanged, so every caller that does not know the line is
bit-for-bit as before.

**The arithmetic needs no separate test of the next note, and that is worth stating.** In minor the
flat 6th and flat 7th are a whole tone apart, so `raised-6 + 2` IS the raised 7th. A whole tone
above the raised 6th therefore lands on exactly the pitch class `into_slot` must declare raised for
the clause to fire. The two conditions together are the ruling's words and nothing else is needed.

### Where the line half lives, and why it is not in the warrant module

`piece_checker_chromatic._ascent_slot` returns the next note's slot when that note is a whole tone
above, and `None` otherwise. The warrant module is a pure function of a SLOT and knows nothing of
lines; the checker walks each voice in onset order and is the only place the step can be seen.

**Both of the checker's tests pass it, which is the non-obvious half.** The false-relation test
reads `licit_raise_of` too, and its own comment records what happens when the two disagree:
*"reading only the slot's declared raises left a raised 6th against its natural unreported."*
Licensing the 6th in the chromatic test alone would have made it licit to one check and invisible
to the other -- the exact bug that function was written to end.

### Measured

| piece | before the amendment (`18a3d777f`) | with the amendment, no licence | with the clause |
|---|---|---|---|
| `duetto G/1007` | 0 err / 6 warn | **1 err** / 6 warn | **0 err / 6 warn** |
| `duetto G/1000` | — | 0 / 3 | 0 / 3 |
| `invention Am/1002` | — | 0 / 15 | 0 / 15 |
| `invention Am/1000` | — | 0 / 17 | 0 / 17 |
| `sinfonia Am/1000` | — | 0 / 0 | 0 / 0 |
| `sinfonia C/1002` | — | 0 / 1 | 0 / 1 |
| `prelude Bb/33` | — | 0 / 0 | 0 / 0 |

**Every warning count is unchanged and the one error is gone.** The clause adds permission and
takes none away, so error counts can only fall; the batch confirms nothing else moved. The
amendment's cost, measured at 1 errored piece in 12 this morning, is now **zero**.

### The test, and the one fixture that had to be retargeted

`tests/melodic_minor_sixth_licence_test.py`, 10 checks, six of them rejections: a 6th that goes
nowhere, a descending 6th, a leap to the leading tone, an ascent into an UNWARRANTED leading tone
(two unwarranted notes must not license each other), the natural 6th control, and a major key.

**The semitone fixture could not be written at the checker level and that is a fact about the
laws, not a gap in the test.** A semitone above the raised 6th is G natural, which is DIATONIC in A
minor, so the FIGURAL clause licenses that note on its own -- a checker-level fixture would have
passed for the wrong reason. The discriminator `_ascent_slot` is tested directly instead: `None`
for a semitone, `None` for a leap, `None` for a descent, the next slot for a whole tone.

### What is now closed on this finding, and what is not

**Closed:** item 5's second half (the planner's `v`) and its entire licence tail. The law, the
warrant, the checker and the speller now agree, and `laws.md` carries the amendment.

**Still owed, unchanged:** item 5's FIRST half (the stated-pivot gate -- the warrant is licensed
but the surface still has to SOUND it, and Bob's read stands: *"the stretch is modal and unled"*),
bullets 2-6, and the ear's ranked #1 from this morning, that no subject entry leaves the tonic.


## MECHANISM PROVEN 2026-09-22 -- two voices on the 6th degree kill the leading tone. ONE voice would sound it.

Bob's verdict on the `v` half was *"the stretch is modal and unled"*, and the earlier section
measured why in outline: of nine minor `V` slots, six lost their raise to the augmented-second
cascade. **What made the cascade fire was not established there. It is now, by running the
speller on the exact notes.**

`sinfonia C/1002` bar 15+1/2, `Dm V` (A-C#-E, warranting the raised 7th). Two voices in the slot:

    v0:  C  A#          the 7th FIRST, descending into the 6th
    v1:  A# C  D        ascending 6 -> 7 -> 1, a textbook melodic minor

Handed to `spell_lines`:

| | v1 spells as |
|---|---|
| **v1 ALONE** | **B -- C# -- D** : the melodic-minor ascent, complete, leading tone sounding |
| **v1 WITH v0** | **A# -- C -- D** : flat. No raised 6th, no leading tone, nothing. |

### The chain, all four steps inside ONE `spell_lines` call

1. Pass 1 raises v1's C to C# under the slot's warrant. Correct.
2. **Pass 2 raises v1's A# to B** -- the ascending submediant, removing the augmented second.
   Correct, and it is what Bach does in 90.2% of approaches.
3. **The OD-3 cross-voice suppression kills the B**, because v0 sounds a natural A# in the same
   slot. Also correct on its own terms: a raised and a natural form of one degree in one slot is
   the false relation OD-3 exists to prevent.
4. With the 6th back to natural the augmented second REAPPEARS, so
   `_revert_augmented_seconds` takes the leading tone as well.

**Every step is right and the result is a station with no leading tone in it.** Nothing here is a
bug to fix; it is four correct rules composing into a musical loss.

### What it actually is: a CONTRAPUNTAL problem, not a spelling one

v0 descends 7 -> 6 and v1 ascends 6 -> 7 in the same slot. The descending voice wants the natural
6th and the ascending voice wants the raised one, and they cannot both have it. Bach does not write
that collision; the engine writes it and then discovers it in the speller, where the only move left
is to flatten everything.

So the cure is at the DRAW, not in `spell_lines`: do not set a voice descending through the 6-7
against another ascending through it under a dominant. That is the *stated-pivot gate* of section 4,
now with its real shape -- it is not *"a station whose material never touches the raised degree"*,
it is **a station whose two voices touch it in opposite directions**.

### E011 applies to this and the answer is not obvious -- recorded for the operator, not decided

Restoring those six raises is **6 notes in 1715 across the three census pieces, 0.35%** -- far under
E011's 2% bar, so as a SPELLING change it is refuted outright and must not be built. As a
COMPOSITIONAL change (the draw declining the collision) it would move more, and nobody has measured
how much.

**But the fault is not a statistic.** Bob did not report a ratio; he reported that a key area does
not sound like a key. A leading tone is the thing that makes a station audible as a station, and one
note can decide it. This is the first case where E011's bar and a fault the EAR named point in
opposite directions, and it is his to resolve, not a session's. **Nothing is built here.**


## 2026-09-22 (evening) -- the SPELLER is settled; the live front is the station's PLAN, and a second root is written down

### The speller: a chord-tone raise stays unless it is a leading tone that does not lead

The previous section left *"E011 applies ... his to resolve"*. It was resolved twice the same day: the
operator ruled E011's ear exception (`4680697a4`), and the speller change was built under it. It took
three builds, each against a fault Bob or the checker NAMED, and the one that landed reads:

`_revert_augmented_seconds` keeps a raise that is a CHORD TONE of its slot **unless it is that chord's
LEADING TONE (a dominant triad's major third, a diminished triad's root) and does not lead** -- its line's
next pitch is not the semitone above. `spell_lines` then runs suppression and cascade to a FIXPOINT, the
repeat passes reading the other voices only.

| build | what it did | why it was not the answer |
|---|---|---|
| v1: every chord tone exempt | kept the leading tone in C/1002's A#-C#-D; removed duetto G/1005's `cross_relation` | Bob, blind, on `sinfonia Am/1000` bar 16: *"the D# points at E and is then dropped ... unresolved, they are ugly"*; master's natural D5s there were *"clean"* |
| v2: the ascent only, plus a fixpoint | fixed bar 16; the fixpoint removed a second `cross_relation` (duetto C/1000 bar 32) | reverted G/1005 bar 36's D5 -- the ROOT of `V/bIII` (D-F#-A), which the sharp-only encoding writes as a raised C#; B-D-B is a minor third, not an augmented second, and the chord's root went unstated (`chord_not_stated`) |
| v3: the descent clause governs the leading tone only | kept the V/bIII root | the fixpoint read `sinfonia C/1000` bar 21's bass C#3-D3-C3-A#2 -- raised up, natural down, L007's own melodic convention -- as a false relation and deleted the resolving leading tone |
| v3.1: repeat passes read the other voices only | kept that C#3 | bar 16's second D#5 falls to C5 across a SPAN boundary the speller cannot see, so only its rising half was judged, and kept |
| **v3.2: a leading tone must LEAD** | a leading tone entered by a rising augmented second stays only if its next pitch is the semitone above; one at the end of its line reverts | -- |

Against master, over sinfonia C/1000, C/1002, Am/1000 and duetto G/1005, G/1007, C/1000: **4 notes of 4,068
move, each a named repair** -- Am/1000 bar 10's D#5 (Bob: *"convincing"*), G/1005 bar 36's D5 (the V/bIII's
root; the `cross_relation` gone, 2 warnings -> 1), duetto C/1000 bar 32's C5 (a `cross_relation` gone,
4 -> 3). Am/1000 bar 16 keeps master's D naturals. All six pieces 0 errors. Seven speller fixtures: the
#0014 cross-relation still suppressed; a non-chord-tone raise still reverts; a chromatic root kept rising
and falling; a leading tone that falls, or never leads, reverts; a revert cannot mint a cross-voice natural.

**What it does NOT do: make the D minor station led.** On the current repro it moves nothing there.
Bob's verdict on it -- *"Drifting. Modal, unled."* -- has another root.

### The live front: the station's PLAN gives it almost no dominant (verified against the file)

Bob, blind, on `output/ear6/sinfonia_C_1002.note` (32 bars, 636 notes, 0 errors -- NOT the 644-note surface
every earlier section measured; the seed now draws `subject_C_1110_85`), recorded here from the chat log:

- **Bars 13-17, the Dm far point, plan NINE slots and exactly TWO `Dm V`**, both half-bar (15+1/2, 16+1/2):
  `13 i, 14 i, 14+1/2 ii, 15 VII, 15+1/2 V, 16 ii, 16+1/2 V, 17 VI, 17+1/2 V/bIII` (the `.trace`; the
  `.note` carries no harmony). V/VII-shaped slots (15 VII, 17+1/2 V/bIII) make C natural a chord ROOT.
- **The one C# of the station** is v0 C#4 at bar 15 beat 3.5, over A2 with G3 held, no E, an EIGHTH long
  (Bob said a sixteenth). The second V slot (16+1/2) sounds no C# at all -- a thirdless A-E-G.
- **The seam's planned V/ii (bar 12+1/2) is not stated**: its onset sounds G2-B3-B4; C#5 is a passing eighth.
- **Bar 13 beat 1 is D3 under A#4 in BOTH upper voices** -- no third, no fifth, two pitch classes, one
  sixteenth: *"a key cannot arrive on a bare sixth degree."*

What would change his verdict, in his words: *"an A chord bearing C# in bar 12 resolving to a COMPLETE D
minor triad on the downbeat of 13, plus a second leading tone in bars 16-17."*

**The mechanism, in code.** The episode bars' half-bar roots are an OPEN grammar walk:
`planner/progression_planner.py:148 plan_episode_progression`, called with `close=()` and
`max_root_run=1` (:187), via `harmonic_grammar.plan_grammar_progression`. Nothing in it asks a minor
station for its dominant. The entry bar is forced to the tonic (`harmonic_planner_lines.py:61/85`); the
seam pass (`harmonic_planner_seam.py:94`) overwrites the last half-bar with the pivot. And the weave lays
its surface AFTER the grid, so a planned `V` can sound as a thirdless shell. **So the station is unled
by the plan's dominant density AND by the surface's statement of the dominant it does plan** -- not by the
speller, which on this piece is not the cause (the lone C# is not beside a 6th at all).

**Measure before building (owed):** Bach's V-with-leading-tone share of the slots of a minor key area in
the 15 Sinfonias, against our 2 of 9 -- `tHarmony` x `tKeyArea` over `corpus/canonical.db`. Build a
planner change only if the gap is outside his range.

### A second root, written down: the inner voice FREEZES and the lead collides with it

Bob, same read: the lead meets the inner voice on LITERAL UNISON, and the inner voice *"recedes by
FREEZING to two notes a bar ... A frozen line is not a support, it is an obstacle"*; the lead's compound
leaps are *"recoil"*. Verified against the file, with corrections:

- **v0/v1 literal unisons at bars 6, 13, 17, 20, 22, 24** (Bob missed bar 6); every one in a bar where v0
  falls below its traced band floor of 71 (to 60 at bar 17). Bars 22 and 24 carry the identical v0 figure
  G4 F4 E4 D4 E4 over a held v1 E4, crossing below it at beat 4.
- **v1 freezes to two onsets a bar at bars 14, 17, 22** (the only body bars at <= 2).
- **Six compound leaps in v0**; two (20->21 +15, 24->25 +15) depart FROM the colliding note. 15->16 (+18,
  a compound tritone) is NOT near a collision -- his claim there is refuted. 23->24 lands on a crossing.
- **His "no collision at a subject entry" is REFUTED**: the bar-13 A#4 unison sounds exactly at the bass
  entry's onset (the Dm far-point arrival).

This joins the held candidate of the second pass (a long-hold ceiling `min(band[1], upper - 3)`, backed by
129 of 129 long holds), deliberately NOT built then because `weaver_algorithm.md` §2.4 records the third
margin as *"evidence, not imposed"*. Bob has now NAMED the fault, so that recorded decision is re-opened.

### Also recorded here

- **Bob's ranked #1 of the drain read -- no subject entry leaves the tonic -- is DISCHARGED** by
  `10e37497f` (the exposition answered at the octave): ear6 C/1002's entries are C, G, C, C, C, Dm, F, C, C.
- The trace names the bar-13 entry `inversion`; the bass sounds a right-way-up statement. The weaver
  substitutes an undeliverable device (`driver_weave.py:60-64`) and leaves no trace line.
- `tools/probe_melodic_augmented_second.py` counts UNDIRECTED pairs: its "90.2% of approaches" is both
  directions; ascending only it is 6,048 / 6,624 = 91.3%.

### What this finding owes now (revised)

1. **The station's dominant** -- measure Bach's minor-station V share (above), then plan it, and make the
   weave STATE a planned V's leading tone and a key arrival's complete triad. Bob gates.
2. **The freeze/collision root** -- the long-hold ceiling, re-opened by Bob's naming. Bob gates.
3. Bullets 2-6 of the original list, unchanged in content: prepared dissonance and ties (blocked by
   `weave_note.py:72`'s per-voice non-overlap), episode variety (W8 §5), literal repeats (W8 §6, which as
   written cannot reach bar 4), downbeat coincidence (26 of 32), the close (the shared cadence engine's).

## 2026-09-23 -- the station's dominant: the PLAN is inside Bach's range, the SURFACE is not; the stated-dominant gate was BUILT, confirmed as predicted, and REFUSED by blind Bob

The evening section left *"measure Bach's minor-station V share ... build a planner change only if the
gap is outside his range."* Measured, and it is not outside: the plan stays as it is. The gap is the
surface's, and the build is `fingerprints_w8_weave.md` sec 4's gate in the shape the measurement gives it.

### The measurement (`tools/probe_station_dominant.py`, new -- one instrument, both sides)

Bach: the `sinfonias` slice (15 movements, `slice_movements`), `tKeyArea` minor areas of >= 3 bars,
read at the HALF-BAR, each half-bar taking the `tHarmony` row covering its first instant; `dominant` is
`interpret_chords.function`'s own (a degree-5 or leading-tone chord that CONTAINS the leading tone), and
a half-bar the analysis withholds is left out of the denominator. Ours: the same test on the plan's
grid slots (`chord_pcs`), minor areas >= 3 bars of the BODY, four pieces at `e530b0c7b`.

| minor STATIONS | dominant half-bars | half-bars ATTACKING the leading tone | leading-tone onsets / bar |
|---|---|---|---|
| Bach, 21 areas, 109 bars | **23/159 = 0.145** (median 0.125, p90 0.286) | **72/218 = 0.330** (median 0.300) | 0.98 (median 0.80) |
| ours, 4 areas, 23 bars (before) | **7/46 = 0.152** | **4/46 = 0.087** | 0.35 |
| C/1002's D minor station alone | 2/10 = 0.200 | 1/10 = 0.100 | 0.20 |

Home minor areas read the same way: Bach 0.160 dominant / 0.371 leading tone, ours 0.100 / 0.083.

**So the decision rule's first branch holds: our dominant density is inside Bach's range, and the plan
is not the cause.** `plan_episode_progression`'s open walk (`close=()`, `max_root_run=1`) gives C/1002's
station 2 dominants in 10 half-bars against Bach's median 1.25; no planner change is built. What is
outside his range is the STATEMENT: his minor stations attack their leading tone in a third of their
half-bars, ours in a twelfth.

Dominant RUNS -- adjacent slots whose chromatic leading tone is the same -- and whether the surface sounds
them, body only, before the build: **17 of 24 sounded.** Silent: C/1002 16+1/2 (`Dm V`, C#) and 24+1/2
(`F V/V`, B); C/1000 10+1/2 (`C V/V`, F#); Am/1000 16+1/2 (`Em V`, D#); Am/1002 12+1/2 (`Am V/v`,
D#), 16+1/2 (`Em V`, D#), 24+1/2 (`C V/vi`, G#).

### Built (and reverted below): `src/weave/weave_stated_dominant.py` (new, 25 statements)

A MARCH candidate is offered to the search only if its SOUNDED block (`weave_alteration.sounded`, the
pitches the search then gates) states the leading tone of every dominant run it completes --
`stating(...)`, wrapped round `march_candidates` in `weaver_search._assemble` (no statement added
there). The leading tone is `theory.grid_harmony.leading_tone_pc`, factored out of the speller's private
`_is_leading_tone` so the two read ONE definition (`grid_harmony_spelling`, re-exported through
`grid_harmony` for the module's existing import cycle). Three choices, each argued in the module:
the leading tone and not every raised pc (an applied V/V in minor also raises its fifth, which leads
nowhere); per RUN and not per slot (`dominant_prep`'s V/V V/V is one dominant); MARCHES only (an
entry bar's chord is READ from its own line, `_entry_bar_proto`, so no fixed station's stream changes
and every `Unplaceable` proof stands). A gate, never a repair: a march that states nothing is a
candidate not taken. Design: `weaver_algorithm.md` sec 2.5b. Tests: `tests/weave_stated_dominant_test.py`,
11 checks: a silent dominant refused, the NATURAL seventh refused, one leading tone stating a whole run
with its silent twin refused, a run cut by the block start read from the surface before it (and its
natural-seventh twin refused), and three things the gate must NOT reach -- a major key's diatonic
leading tone, a run the block does not complete, the grid-free frame path.

### Predicted in writing, then composed once (sinfonia C/1002, C/1000, Am/1000, Am/1002)

| prediction | result |
|---|---|
| all four compose, 0 errors, the same subject draw (offsets 4, 6, 0, 4) | **held**: 0 errors, 0 warnings, offsets 4, 6, 0, 4 |
| silent runs 7 -> 0 | **held**: 24 of 24 runs sound their leading tone |
| pitches identical to the first march that completes a silent run, then moving: bars 16, 9, 15, 11 | **held** at the pitch/onset level in all four. **Partly missed** at byte level: the global rest pass (`weave_rest_pass`, which re-chops cells over the whole surface) changed 7 and 10 DURATIONS earlier in C/1002 and Am/1002 -- the mechanism the first pass recorded, not a new one |
| C/1002's station: leading-tone half-bars 1/10 -> >= 2/10, dominant half-bars unchanged | **held**: 2/10 and 2/10; the C# at 16+1/2 is v1's C#4-D4-E4-F4-G4, the leading tone RESOLVING up |
| pooled stations' leading-tone half-bars 4/46 -> about 7-9/46 | **held**: 7/46 (0.087 -> 0.152), 0.35 -> 0.48 onsets a bar |

E011: 295 of 2234 notes moved (13.2%: C/1002 129, Am/1002 109, C/1000 31, Am/1000 26), and the fault is a
listener's, so the bar does not apply either way. (`tools/probe_notes_moved.py` first read 1322 of 2217:
it compared the MIDI column row by row, so one inserted note misaligned every later row -- C/1000's
change is two bars and 31 notes, and it read 405. Fixed in this commit to compare the pieces as
multisets of (onset, pitch, voice), with `tests/probe_notes_moved_test.py`.)

**What it does not reach, measured rather than assumed.** Bach's leading tone sounds in 2.3 times as many
half-bars as his dominants (0.330 against 0.145): melodic-minor ascents over i and iv, passing vii
figures. Ours can sound it only where a slot warrants it, so the gate lifts the stations to 0.152 and no
further; Am/1000's home area bars 3-11 plans no dominant at all and sounds no G# in eight bars, which no
statement gate can touch. Recorded, not built.

**Bob's second ask is not the weave's, measured.** *"A COMPLETE D minor triad on the downbeat of 13"*:
Bach's minor V->i downbeat arrivals sound the complete triad 9 of 22 times (root and third 18/22, the
third 20/22). And bar 13's downbeat is the ENTRY's own vertical: this complex opens the subject on
degree 1 under BOTH countersubjects on degree 6 (bar 3: A5 A3 C3; bar 4: C4 A3 A3; bar 13: A#4 A#4 D3),
so no seat, orbit or station of it can sound the tonic's third there -- and where the two countersubjects
seat in one octave it is also the bar-13 and bar-4 unison. That is the drawn triple's, the subject
library's, not a weave obligation.

### BOB, BLIND (C/1002 after the gate, 32 bars, 635 notes, 0 errors)

**VERDICT: NOT FIT -- REFUSED.** Focus bars 12-18, told nothing else. In his words:

> *"At four points in those seven bars one voice walks into another's octave: bar 13 beat 1, bar 16
> beats 1.5-2.5, bar 17 beat 4 and bar 18 ... Both events the passage exists to deliver are spoiled by
> this: the arrival in D minor at bar 16 and the F-major entry at bar 18."*

> *"The voices do not keep to a register band, and their scale runs have no goal note. Each run carries
> on until it meets another voice, and the collision is then undone by a leap."*

What he no longer says, and what he credits, recorded because it is the change's own target: the
stretch is not called modal or unled this time. He hears *"the arrival in D minor at bar 16"* as the
passage's event, an A7 whose seventh *"the middle resolves ... properly, G3 to F3"*, and bar 12's
*"B-C#-D into D, the one purposeful gesture here."* He does not mention the new C#4-D4 at 16+1/2.

**Why the refusal ends the change, checked against the file rather than assumed.** His root is the
register fault this finding already owns as its item 2 -- and the gate made it worse IN THE WINDOW HE
WAS READING. Three of his four fusion points in bars 12-18 are in bars the gate redrew: bar 16 (the
new march's bass D3-E3-F3-G3 strikes the inner voice's held F3 and climbs over it), bar 17 beat 4 (the
inner A#3 a semitone over the held bass A3) and bar 18 (the redrawn march leaves v0 on E5, so the F
entry's head F4 is a falling major seventh onto the bass's D4). On master the same window held two
collisions (bars 13 and 17). Piece-wide the collision count FELL -- voice-pair unison/crossing bar-events
11 -> 7, bars 17, 22 and 24 cleared -- but a gate that obliges a march to state a pitch also obliges the
search to take whatever march does, and the march's register is governed only at the dwell's onset
(`dwell_lane`), not by its cells. That is the first follow-on fault (`way_of_working.md`), and under
this session's gate a Bob refusal ends the change.

**REVERTED** -- the build is `fc2242168`, the revert `1432a73a2`, both on `s/f0411-station`. Kept:
the measurement (`tools/probe_station_dominant.py`, its run definition moved into the tool),
`theory.grid_harmony.leading_tone_pc` (the speller reads it; the tool reads it), and the
`probe_notes_moved` fix. The build stays on this branch's history for a later
session: **re-entry condition** -- a march whose cells keep their voices' register bands (`copy_notes`
seats each cell at level 0 and the copies then step out of it: on master C/1002's v0 falls 9-11
semitones under its band floor of 71 in bars 17-24, which is where it met the inner voice). Until that
exists, forcing a different march is forcing a different collision. It is `fingerprints_w8_weave.md`
sec 5's "copies bounded by the register (`seatable`)", item 3's, not this section's.

## 2026-09-23 (second) -- the freeze/collision root: the hold's ONSET margin was BUILT, confirmed as predicted, and REFUSED by blind Bob -- and both refusals have ONE cause

The orchestrating session re-opened the evening section's item 2 (Bob had named the fault, so sec 2.4's
*"evidence, not imposed"* could be revisited) and asked that the candidate be checked against the
MECHANISM before it was built.

### Verified against the mechanism first: the candidate reaches only part of it

The evening section's six collision bars on C/1002 (v0 meeting v1 on a literal unison), read one by one
on master's surface (`e530b0c7b`, the same 636 notes Bob read), and what makes each:

| bar | what collides | mechanism |
|---|---|---|
| 6 | v1's dwell A4 STRUCK on v0's attack A4 | a hold at the upper weaving voice's attack -- `dwell_lane`'s ceiling IS that attack |
| 13 | A#4 in v0 and v1 at the entry's downbeat | the ENTRY's own vertical: the complex opens S on 1 under both CS on 6, seated here in one octave (also bar 4: A3/A3) |
| 17 | v0's cell E4-C4-E4 falls onto v1's held C4 | a hold struck a major third under the attack; the lead's cell descends onto it |
| 20 | v0 A4-G4-F4-E4-D4 meets v1 A#3-C4-D4 on D4 | two WEAVING cells in contrary motion, no hold |
| 22, 24 | v0 G4-F4-E4-D4-E4 through v1's held E4 | a hold struck a minor third under the attack; the lead crosses it |

**So the second pass's candidate -- a ceiling a minor third under the upper voice's ATTACK -- reaches
bar 6 only on this piece.** Bars 17, 22, 24 start a third or more under the attack and are met AFTER it;
13 is the complex's; 20 is not a hold. (The reverted item-1 build redrew bars 16-24 and cleared 17, 22
and 24 by accident of the redraw -- and struck three new collisions in their place.)

**What the corpus says about each half** (`tools/probe_hold_sides.py`, new; the `sinfonias` slice, holds
of a dotted crotchet or longer -- every woven dwell is a half-bar or a bar -- while both other voices
attack inside them; the same code reads ours):

| long hold (>= a dotted crotchet), at its ONSET, against the voice weaving beside it | Bach, 15 Sinfonias | ours, 4 pieces, master | ours, after |
|---|---|---|---|
| inner hold under the treble: struck in unison / crossed | **0 of 129** (min gap 3) | **10 of 69** | **0 of 67** (min 3) |
| inner hold under the treble: closer than a minor third | 0 of 129 | 10 of 69 | 0 of 67 |
| treble hold over the inner voice: unison / crossed | **0 of 116** (min 1) | **2 of 48** | **0 of 50** |
| bass hold under the inner voice: unison / crossed | 0 of 56 (min 2) | 0 of 35 | 0 of 35 |
| inner hold over the bass: unison / crossed | 3 of 119 | 0 of 68 | 0 of 66 |
| DURING the hold: the treble meets or crosses an inner hold | 10 of 140 (7.1%) | 14 of 69 | 3 of 67 |

(Denominators are the holds whose neighbour sounds at the hold's first sixteenth; the DURING row counts
every hold.)

The onset is where we leave Bach: he never STRIKES a long hold on the pitch of the voice above an inner
hold, or of the inner voice beside an outer one (0 of 301 across those three), and an inner hold starts
at least a minor third under the treble in 129 of 129 (`weave_grammar.yaml`'s `pairing.top_gap_semitones` p10 = 3.0 says the same from another
population). What happens DURING the hold is not a gap: his treble meets or crosses a long inner hold in
10 of 140 (7.1%), ours 4 of 69 once the onset unisons are set aside. So the onset margin is the
canonical form and a whole-cell bound is not -- imposing "the lead never touches the hold" would be 0%
against his 7%, a statistic nobody heard. (Nor over the bass: an inner hold does start on the bass's
pitch, 3 times in 119, and our doubled-bass rule already forbids it.)

(`weaver_algorithm.md` sec 2.4's 129 of 129 reproduces on the current `canonical.db`. The dwell miner
that produced it could no longer run: `mine_sinfonia_weave.SINFONIA_IDS` was a literal id tuple that
went stale at the corpus rebuild -- 1367 is now a four-actuator file and the loader asserted -- so both
miners now read the population through `slice_movements` and its stamp check, and reproduce the
handoff's tessitura 73.3 / 65.7 / 53.3 exactly.)

### Built (and reverted below): the ONSET margin in `weave_dwell.dwell_lane`

- Between the pair the lane's roof is `upper - 3`: a dwell starts at least a MINOR THIRD under the
  upper weaving voice's attack (129 of 129).
- Above the pair (a treble support) the floor is `upper + 1`: strictly over the inner voice's attack
  (116 of 116).
- Below the pair, and over the bass between it, no margin is written: the lower neighbour is the lowest
  attacking voice and `dwell_candidates` already refuses its pitch class (the doubled bass) -- a test
  pins that, so the redundancy is a checked fact rather than an assumption.
- `dwell_note` ASSERTS a dwell is at least a dotted crotchet, the length the margins were measured on
  (every woven dwell is: a half-bar march copy, a stretto's bar). A shorter hold must be measured
  before it borrows the law.

Tests (`tests/weave_dwell_law_test.py`): the lanes' exact bounds move; one new check per side refusing
the unison the old lane OFFERED (between: the #0410 repro's own F4 held on the flute's F4; above: a
treble hold on the inner voice's E4), the below side pinned as already refused, the short dwell refused,
and the episode, march-rotation and stretto checks tightened to the margin. Tools:
`tools/probe_hold_sides.py` (new, one instrument for Bach and ours), and both sinfonia miners' population
fixed as above.

### Predicted in writing, then composed once (C/1002, C/1000, Am/1000, Am/1002, on master's behaviour)

| prediction | result |
|---|---|
| 0 errors, the same subject draws (offsets 4, 6, 0, 4) | **held** |
| onset unisons 10/69 (inner) and 2/48 (treble) -> 0 | **held**: 0 of 67 and 0 of 50, inner holds' least onset gap under the treble 3 |
| pitches identical up to the first march that chose a unison dwell -- at the latest bars 6, 6, 26, 11 | **held exactly** at 6, 6, 26 and 11 |
| C/1002: bar 6's unison goes, bar 13's stays | **held**: bar 6's dwell A4 (on v0's A4) is now D4, D-F-A under the lead; it is the ONLY note of C/1002 that moves, so 13, 17, 20, 22 and 24 stand |
| contacts DURING a hold stay near Bach's 10 of 140 | **held**: 3 of 67 |

E011: 66 of 2234 notes moved (2.95%: Am/1002 35, C/1000 29, C/1002 1, Am/1000 1) -- a listener named the
fault, so the bar does not apply. Voice-pair unison/crossing bar-events over the four bodies 32 -> 19
(C/1002 11 -> 10, C/1000 11 -> 6, Am/1000 4 -> 2, Am/1002 6 -> 1).

**What it does not reach on the repro, stated before the read, not after it.** C/1002 moves one note.
Its remaining collisions are 13 (the complex's vertical), 20 (two weaving cells) and 17/22/24 (the lead's
cell falling onto or through a hold that started a third or more under it, 9-11 semitones below the lead's
own band floor because `copy_notes` seats a cell at level 0 and the march's copies then step out of it).
The last is `fingerprints_w8_weave.md` sec 5's register-bounded copies -- item 3's, not this one's.

**The FREEZE itself is not changed, deliberately.** Bars where the inner voice has two onsets or fewer
(body bars 5-29) are the same before and after on three pieces (C/1002 14, 17, 22; C/1000 11, 23; Am/1000
6, 7, 10, 15-17, 28) and Am/1002 gains bar 28. The margin moves WHERE a hold starts, not how long it is
held or who holds it; the third pass measured the support's tenure at Bach's own median (1 beat) and
its rest rate at his, so a tenure change is not what the numbers ask for. What Bob named as the
obstacle -- the lead arriving on the held note -- is the onset; that is what is built.

### BOB, BLIND (sinfonia Am/1002 after the margin -- the piece it moved most, 35 notes -- focus bars 11-17 and 26-30)

**VERDICT: REFUSED.** In his words:

> *"Bars 26-27 collapse the three voices into octaves. There are six octave-to-octave moves by the beat
> in eight beats, and on three of those beats all three voices sound the same pitch class."*

> *"Bar 11 lands on A minor, then the top rests an eighth and leaps a major seventh, C5 to B5. It sits
> there for two beats while the middle voice circles C-D-C-B underneath."*

> *"At bar 14, beat 2, the bass climbs E-G-B straight onto the middle voice's B3 in unison."*

He names no top/middle unison at a hold's onset anywhere in the piece -- the fault the margin targets is
gone, and he does not hear it.

**Why the refusal ends the change, checked against the file.** Every one of those three faults is in a
bar the margin MOVED, and none was there before it:

- **bar 11**: master struck v1's dwell B4 on v0's B4 (the unison). With the between lane closed to it,
  the copy's support ROTATED to the treble, which took a hold on B5 -- a major seventh up from its C5 --
  and handed the cell to the middle voice.
- **bars 26-27**: master's march under the held E4 had the bass on A2-B2-C3-B2-D3. The redrawn march's
  bass runs C3-D3-E3-D3-C3 against the top's C5 and E5, and the next copy's inner cell A3-B3-C4 against
  the top's A4 and C5: octaves by the beat, E3-E4-E5 on beat 2 -- the beat-level doubling the
  note-to-note parallel gate does not see.
- **bar 14**: master's dwell G4 was on v0's G4; the re-picked dwell B3 is where the bass cell E3-G3-B3
  arrives.

That is the same follow-on as item 1's, one level down: the margin removes a candidate, and the search
takes the next gate-clean one in table order -- another voice's hold, another march -- whose own faults
nothing ranks. **REVERTED** -- the build is `484ec8f31`, reverted by the commit after it. Kept: `tools/probe_hold_sides.py`, the miners' population fix, and sec 2.4's
measured facts, with the margin recorded as built, heard and refused.

### What both refusals say, and it is the one thing this section adds

**Both builds did exactly what they were predicted to do, both removed the fault they targeted, and both
were refused for faults of the candidate the search took INSTEAD.** The weave has no preference among
gate-clean candidates (`fingerprints_w8_weave.md`'s extraction note 3: *"the weaver has NO cost function:
every decision is first-fit over a fixed candidate order gated by `gate_faults`"*). So any obligation
added to it -- sound the leading tone, keep off the lead's pitch -- is a filter on a first-fit walk, and
the survivor is simply the next row of the table: a march whose cells leave their band, a hold on another
voice a seventh away, a copy doubling the top in octaves. The gate is blind to all three (they are not
hard kinds); Bob is not.

**Recorded for whoever takes this next, not built, not filed:** neither obligation can be re-tried on
this search as it stands. Two things would change that, both already specified elsewhere: the march's
copies bounded by the register (`fingerprints_w8_weave.md` sec 5, item 3's), and a RANKING among
gate-clean candidates instead of table order -- which is the missing cost function, and a design question
this finding cannot answer inside a session.

### What this finding owes now (revised)

1. **The station's dominant.** Measured: the plan is inside Bach's range, the statement is not (leading
   tone attacked in 0.087 of a minor station's half-bars against his 0.330). The statement gate is built,
   heard and refused (`fc2242168`, reverted `1432a73a2`); re-try it only after (a) or (b) below. Bach's
   leading tone outside his dominants (0.330 against 0.145) is reached by no warrant of ours -- recorded.
2. **The freeze/collision root.** The onset margin is built, heard and refused (this section's two
   commits); the corpus facts are in `weaver_algorithm.md` sec 2.4. What remains on C/1002 is 13 (the
   complex's vertical), 20 (two weaving cells) and 17/22/24 (the lead's cell leaving its band).
3. Bullets 2-6 of the original list, unchanged: prepared dissonance and ties, episode variety (W8 sec 5),
   literal repeats (W8 sec 6), downbeat coincidence, the close.
4. **Not the weave's, measured:** the arrival's complete triad (Bach 9/22 at minor V->i downbeats);
   C/1002's arrival vertical is the drawn complex's own 1-6-6, which also makes the bar-4 and bar-13
   unisons -- the subject library's.

The two design questions both refusals point at, for the operator and not filed: **(a)** march copies
bounded by their voices' register bands (W8 sec 5, item 3's), and **(b)** a ranking among gate-clean
candidates in place of table order -- the weave's missing cost function. Until one exists, an obligation
added to the weave moves faults rather than removing them.


## Resolution 2026-09-23 -- SUPERSEDED by the weave's register-bounded marches (fingerprints W8 §5), with every residue homed

Disposition set by the drain session under the operator's delegation of 2026-09-22 (*"make sensible decisions
yourself"*). The shas `fc2242168` and `484ec8f31` named in the two sections above and in their log entries are
the pre-rebase ids of `4e98fae2e` and `91b45aa7e` on master.

**What landed for this finding, on master.** The station key (real transposition, not a diatonic level); the
alteration mint (`weave_alteration`); L010's two amendments (a minor dominant raises; the melodic-minor 6th) and
the checker clause that licenses the second; the exposition answered at the octave (`10e37497f` -- Bob's ranked
#1, *"no subject entry leaves the tonic"*, discharged); the support-role rotation; the speller's chord-tone
exception (`e530b0c7b`: a leading tone that leads is kept, cross-voice suppression to a fixpoint). The piece
this finding was filed on sounded 27 pitch classes all natural; the census sinfonias now sound 10-11.

**What the title still describes, measured, and why it moves.** `tools/probe_station_dominant.py` (one instrument
for Bach and ours): the PLAN is inside Bach's range -- a minor station is dominant in 7/46 half-bars against his
23/159 -- and the STATEMENT is not: the leading tone is attacked in 4/46 half-bars against his 72/218. Two cures
were built, confirmed exactly as predicted, and refused by blind Bob in the bars they redrew: the stated-dominant
gate (*"one voice walks into another's octave"*) and the hold-onset margin (*"bars 26-27 collapse the three voices
into octaves"*). **One cause under both:** the weave takes the first gate-clean candidate in table order and
ranks nothing among them, and a march's register is governed only at its dwell's onset, so any new obligation
hands the slot to the next candidate and its own collision. Both builds carry a written RE-ENTRY CONDITION --
march copies that keep their voices' register bands -- which is exactly fingerprints **W8 §5** (*"the marches
follow the plan"*, specified, not built). That item now owns the finding's title percept.

**Every other residue, and where it lives:**

| residue | home |
|---|---|
| the station's leading tone stated (the stated-dominant gate, to be re-tried after §5) | W8 §5; `weaver_algorithm.md` §2.5b |
| the freeze and collision at holds (the onset margin, to be re-tried after §5) | W8 §5; `weaver_algorithm.md` §2.4 |
| a ranking among gate-clean candidates -- the weave's missing cost function | `weaver_algorithm.md` §2.4 (named there as the other re-entry) |
| episode variety | W8 §5 |
| the recapitulation's literal repeats | W8 §6 (which as written cannot reach bar 4; recorded in the evening section above) |
| downbeat coincidence, ties and prepared dissonance over the bar | W8 §1.2 (*"measured here, designed later"*) |
| the close | W3 and `unified_close.md` (ruling S5.1 item 13, "the close DECELERATES") |
| the subject library's degree 1-6-6 opening vertical (the bar-4 and bar-13 unisons of C/1002) | the W7 subject re-sweep's ranking |

**Do not re-propose**, in addition to the hazard lists above: the stated-dominant gate or the hold-onset margin
before §5 lands; a minor-station dominant quota (the plan is already inside Bach's range); a speller cure for the
station (the lone C# of C/1002's station is not beside a 6th at all).
