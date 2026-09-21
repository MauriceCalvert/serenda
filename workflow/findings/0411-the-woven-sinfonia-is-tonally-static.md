---
id: 411
slug: the-woven-sinfonia-is-tonally-static
severity: high
disposition: open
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
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --no-pdf --out output\sinfonia
```

The checker passes it (0 errors), so nothing in the gate sees this.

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
