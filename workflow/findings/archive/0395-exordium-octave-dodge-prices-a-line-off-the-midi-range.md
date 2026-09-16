---
id: 395
slug: exordium-octave-dodge-prices-a-line-off-the-midi-range
severity: high
disposition: implemented
scope: exordium.exordium_safe_octave
rules: [L003, D003]
blocked_by: []
---

## Problem

`duetto` in G at seed 1005 does not compose. The exordium's collision dodge crashes while it prices a
candidate opening octave whose line leaves MIDI:

```
seed 1005: FAILED: MIDI out of range: line at opening=(6, oct 7), key=G leaves valid MIDI [0, 127]
```

The call path is `driver.compose` -> `_render_body_stages` -> `imitative.render_model_body` ->
`exordium_span.render_exordium` -> `exordium_span_octave.dodge_octave` ->
`exordium_safe_octave._find_safe_octave` -> `_score_octave_penalty` ->
`theory.harmony_scale.degrees_to_midi_with_octave` (the assert).

Suspected root, from the code (not yet traced for this seed):

- `_find_safe_octave` walks the candidates `default_octave + d * k` (k in 0..3, d in 0, +1, -1),
  clamped only to octaves 1..7, and stops early only at a zero penalty.
- It prices each candidate with `_score_octave_penalty`, which converts through the STRICT
  `degrees_to_midi_with_octave`. A candidate whose line leaves MIDI [0, 127] is therefore a crash,
  not a skipped candidate.
- The screening variant exists for exactly this probe: `degrees_to_midi_or_none`'s docstring says
  an octave-fitting probe "skips a None line rather than crashing", and `_octaves_in_band` already
  uses it. But that filter runs only when `band_is_hard` (a consort line). A keyboard voice
  (duetto: harpsichord) has no allowed set, so every octave up to 7 is priced.
- The search reaches a far octave only when every nearer candidate priced above zero, so a
  collision or crossing at each nearer seat is part of this. Why this entry collides at every nearer
  seat at G/1005 is not traced.

~~The failed seed writes no `.brief` and no `.trace` (only `batch_summary.txt`), so the drawn subject
is not recorded.~~ **STALE, fixed since (2026-09-16).** #0377's Task 1 (`c3e23b4d`) moved the
`.brief` write to the subject draw and added `@writes_trace_on_refusal` to `driver.compose`, so this
seed now writes `duetto_G_1005.brief` and `duetto_G_1005.trace` beside `batch_summary.txt`. This is
the first confirmation of that work on a refusal path it was not built against, and it is what made
the trace below readable without a debugger.

## Repro

Verified 2026-09-15 on master `33f7155e`. The same message was seen on `5bf772b7`.

```
$env:OPENBLAS_NUM_THREADS=1; $env:OMP_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
```

Exit 1, with the message above.

## Fix sketch

- First trace the seed: which entry, which default octave, and what each nearer candidate costs.
  If every nearer seat collides, the defect may be the entry's register seat, not the search.
- A line that leaves MIDI is never a candidate: screen it out (L003: the physical bound excludes,
  it is not priced), the way `_octaves_in_band` screens a consort line. Screening alone must not
  become a fallback that picks a far octave. If no in-range candidate exists, the refusal names the
  entry and the seat.
- Must-reject fixture: a line whose far octaves leave MIDI, with collisions at every nearer octave.
  The search must return an in-range octave or refuse with a message, never crash in the pricing.

## Traced (2026-09-16), on master `739a8987` -- WHICH entry, WHICH octave, and why nothing screens

Reproduced exactly (`--genre duetto --home-key G --seed 1005 --no-pdf`). The seed draws
`prize_C_15_23` (`.brief`), a grail row of the 1-bar frame, and the plan reaches `L2 Cadence bar 49`
before the exordium refuses -- so the crash is in the FIRST render stage, with the whole plan intact.

**Which event.** `data/exordia/standard_exposition.yaml` has exactly three events: subject (voice 0,
onset `0`), answer (voice 1, onset `subject_end`), and `counter_subject_with_answer` (voice 0, onset
`subject_end`). `dodge_octave` calls `_find_safe_octave` only when the event OVERLAPS another voice's
already-rendered notes, so:

- the subject is first -- no other voice has sounded, no overlap, no dodge;
- the answer begins exactly where the subject ends, so `e.onset < rev_end and rev.onset < e.onset +
  e.duration` is false for every subject note -- no overlap, no dodge;
- the counter-subject sounds AGAINST the answer, overlaps it, and is the only event ever dodged.

**Which octave, and why 7 is in the sweep.** That third event is on voice 0, which already has an
octave, so `choose_octave` returns it unchanged (`if rev.voice in voice_octaves`). Voice 0's octave is
the subject's, and the brief's `opening_octave` is 4. `_find_safe_octave` then walks
`default_octave + direction * offset` for offset 0..3 and direction 0/+1/-1, so it prices octaves
4, 5, 3, 6, 2, 7, 1 (clamped to 1..7), and exits early ONLY on a penalty of exactly 0.0. Octave 7 is
`4 + 3`, the eleventh of twelve evaluations: the finding's original reading is right, the far octave
is reached because no nearer candidate priced free.

**Which line.** `counter_subject_with_answer` is CS1 TRANSPORTED by the answer's per-note shift
(`resolve_material` -> `transport_line`). The row's `cs_degrees` open on 3 and its `cs_pitch_levels`
are `[0, 6, 9, 12]` -- a line spanning twelve diatonic steps before any shift. The answer's shift
moves the opening degree 3 to **6**, which is exactly the `opening=(6, oct 7)` the assert names. A
line that wide, shifted up, seated at octave 7, leaves MIDI 127.

**Why nothing screens it.** `dodge_octave` passes `band_is_hard=is_own_body`, and a duetto is one
harpsichord body, so `is_own_body` is False -> `band_is_hard` False -> `_allowed_octaves` returns
None -> every octave in the sweep is PRICED. `_score_octave_penalty` converts with the STRICT
`degrees_to_midi_with_octave`, which asserts. **The inconsistency is inside one module family:**
`_least_breach_octave` (`if line is None: continue`), `_pick_voice_octave` and `_octaves_in_band` all
sweep octaves through the SCREENING `degrees_to_midi_or_none` and skip a non-viable one.
`_find_safe_octave` is the only sweep that does not.

## Design (2026-09-16), and its predictions

Screen the line where it is priced: `_score_octave_penalty` reads `degrees_to_midi_or_none`, and an
octave whose line leaves MIDI is EXCLUDED from the sweep rather than priced (L003 -- a physical bound
excludes, it is not a cost). This is the convention its three siblings already follow, not a new one.
Screening is not a fallback: it removes candidates, never adds one, and when NO candidate in the
sweep is viable the search refuses naming the voice, the material, the default octave, the band and
the octaves tried -- the way `_least_breach_octave` already asserts.

- P1 **every seed that composes today is byte-identical.** A sweep that reaches a MIDI-leaving octave
  CRASHES today, so no surviving output can depend on one having been priced; excluding them can only
  turn a crash into a compose or a named refusal. This makes the finding's own worry -- "changing
  which octaves it prices changes the chosen octave whenever the search reaches its far candidates"
  -- wrong, and P1 is the falsifiable form of that claim. A single differing byte is a hard stop.
- P2 duetto G/1005 composes, and the octave chosen for its counter-subject is one whose whole line
  lies inside MIDI [0, 127].
- P3 the must-reject fixture (a line whose far octaves leave MIDI, collisions at every nearer octave)
  returns an in-range octave; with EVERY octave non-viable it raises a message naming the seat, and
  never reaches the strict converter.
- P4 no new checker error on G/1005, and the piece is error-clean before any audition (E010).

## Result (2026-09-16): all four predictions held

Ten duetto G seeds (1000-1009) composed on this branch and on master content with identical flags.

- **P1 CONFIRMED.** Every file produced on both sides is byte-identical: 12 of 12 by md5 (six
  composing seeds x `.note` + `.mid`), none differing. The only extra files are seed 1005's, which
  crashes on master. The three unrelated refusals are identical on both sides, message for message
  (1002 episode bar 7, 1008 episode bar 46, 1009 directed free tail at bar 17). **This refutes the
  finding's own stated worry** that screening "changes the chosen octave whenever the search reaches
  its far candidates": a MIDI-leaving octave never yielded a seat, it aborted the compose, so no
  surviving output could depend on one being priced.
- **P2 CONFIRMED.** duetto G/1005 composes -- 49 bars, 756 notes, 0 errors, 6 warnings.
- **P3 CONFIRMED.** Both must-reject fixtures pass in `tests/tessitura_test.py`: the #0395 shape
  (a wide line whose far octaves leave MIDI, with a collision at the default seat so the sweep cannot
  stop at a zero penalty) returns a seat whose whole line sounds; and with EVERY octave non-viable the
  search raises, naming the seat, instead of returning an unplayable octave.
  **A correction worth recording:** the first version of both fixtures used pitch level 40 (and 200)
  from degree 1, which breaks the degree/pitch-level agreement that BOTH converters assert -- only the
  MIDI range screens -- so they asserted on the invariant and never reached the screen at all. The
  fixtures now use multiples of 7 (42 and 203), as the existing test beside them already did.
- **P4 CONFIRMED.** Zero checker errors on 1005.

**Gate.** 43 targeted checks pass (`tessitura`, `exordium_recipe`, `consort_register_floor`,
`subject_dcp_second_entry` -- the last two chosen because the new refusal carries a consort exemption
and because the failing line is the answer-transported counter-subject). lawcheck exits 0. M008
measured directly: `exordium_safe_octave.py` module 50 -> 55, `_score_octave_penalty` 17 -> 19,
`_find_safe_octave` 23 -> 26 against the 30 function cap; nothing was added to `exordium_octave.py`,
which sits at 78.

**Not covered.** Only the duetto in G was swept. The seat search is shared by every imitative genre's
exordium, so other genres and keys are unmeasured -- though P1's argument (a crashing candidate can
have produced no output) is general, not specific to this sweep. The operator's ear has not heard
1005; there is no A/B to offer, because every other piece is unchanged to the byte and 1005 did not
exist before.

## Bob, on the piece that now exists (2026-09-16, blind, notes only)

**Verdict: NOT FIT to be heard.** Recorded here in full weight, because the point of fixing a crash
is the music that comes out of it.

His worst fault is the counter-subject's seat, and it is THIS finding's own code path: at bar 2 beat
1 the upper voice drops from D5 to E3 -- 22 semitones -- and lands a minor third BELOW the entering
bass. **Verified against the `.note`, not taken on his word:** bar 1's upper voice ends D5 (74) at
beat 4.5; bar 2 beat 1 the upper voice is E3 (52) and the lower is G3 (55). He also reports the same
plunge recurring at bars 6, 12, 18, 24, 30, 36 and 42 -- those are NOT the exordium (the recipe seats
three events inside the exposition), so their cause is unattributed here.

Other faults he names, none of them this finding's: bars 3, 15 and 39 identical in both voices, and
6, 12 and 42 likewise; the head stated twelve times, nine on the same D5; bars 9-11 circling; bar 14
beat 3 with the voices 36 semitones apart and both stuck; the upper voice never resting in 48 bars;
bar 47 sprouting double stops in the lower voice; bar 49 closing on a bare G4 over G1.

**This is not a reason to revert.** The change converts a crash into a piece and leaves every other
piece byte-identical (P1, 12 of 12 files). Before it, this seed produced NOTHING -- there was no
better-sounding alternative being displaced, and the octaves the screen removed do not sound at all,
they leave MIDI. What Bob's read establishes is that the crash was hiding a seating problem, not that
the screen caused one.

**So the disposition stays open and the crash half is done.** The seat problem is filed separately as
**#0408** (the dodge never prices a voice crossing: `dodge_octave` omits `voice_below`, so
`_count_crossings` is dead on this path, and a minor third clears `_has_collision_with_events`, whose
test is `< 3` semitones). The repetition and register faults above belong to the duetto's development
and episode paths and are not filed from a single piece.

## Why its own session

The seat search is shared by every imitative genre's exordium. Changing which octaves it prices
changes the chosen octave whenever the search reaches its far candidates, so it changes notes. That
needs a prediction, a confirming compose, and the Bob -> Chaz pass. #0377 (duetto C/1000, the
episode's free tail) is a different root.

## Resolution

Closed as `implemented` 2026-09-16 (findings drain): the defect this finding names is fixed on master.
- **Fix, `58cea384`:** the dodge SCREENS an octave whose line leaves MIDI instead of pricing it through
  the strict converter, and refuses by name when no octave in the sweep is viable.
- **Result:** P1-P4 held. Every duetto G seed 1000-1009 that already composed is byte-identical,
  12 of 12 files. G/1005 composes with 0 errors.
- **Fixtures:** the must-reject fixtures live in `tests/tessitura_test.py`.

The finding was left open only because Bob found G/1005's exposition NOT FIT. That seat is a different
root, a crossing the dodge never prices, and **#0408** owns it, so it is not tracked twice.
