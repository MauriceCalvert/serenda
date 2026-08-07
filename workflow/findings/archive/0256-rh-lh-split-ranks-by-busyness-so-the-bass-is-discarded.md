---
id: 0256
slug: rh-lh-split-ranks-by-busyness-so-the-bass-is-discarded
severity: high
disposition: implemented
scope: src/analysis/features/features.py, src/analysis/features/feature_calc.py, src/analysis/io/selection.py, src/analysis/run.py, docs/Tier3_Design/analysis_harness.md
rules: [L021, A007, D003, E007]
blocked_by: []
---

# `_rh_lh` ranks actuators by BUSYNESS, so the real bass is discarded from 33 of 77 preludes and the `lh_*` fields describe an inner voice — with nothing in the emitted row saying so

## Problem

The feature table's bass fields are named for the bass and are not measured on it. The split
picks the two streams with the most notes; on a keyboard texture the bass is the *sparsest*
stream by construction, so busyness selects against it systematically.

## Repro

```bash
tools\analyse.cmd --catalog BWV --numbers 881 --ordinals 1 --name handsplit
```

`src/analysis/runs/handsplit/features.json`, the BWV 881 row (trimmed):

```json
{ "piece_id": 1632, "metre": "2/4", "tracks": 3, "total_notes": 128, "voices": 3,
  "rh_onsets": 68, "lh_onsets": 39,
  "lh_max_pedal_run": 3, "lh_step": 0.421, "lh_leap": 0.289, "lh_static": 0.289,
  "rh_range": 20, "lh_range": 13 }
```

The three actuators actually present in that 128-note window:

```
  actuator 7296: n=68  mean 69.8  min 60  max 80
  actuator 7297: n=39  mean 67.2  min 62  max 75
  actuator 7298: n=21  mean 49.9  min 39  max 60     <- the bass. DISCARDED.
```

Actuator 7298 is a real bass line — D♯2 to C4, opening F3 C4 C3 F3 F2 A♯2 B2 C3. The row's
`lh_*` fields describe actuator **7297**, whose mean sits **17.3 semitones above** the music
the field is named for. 128 − 68 − 39 = 21 notes are unaccounted for and nothing names the
drop.

BWV 852 is the sharper case: the emitted bass profile is `step 0.81 / leap 0.14`; the actual
lowest stream is `0.00 / 1.00`. **The two profiles are opposites.**

The existing tests are green throughout:

```
.venv\Scripts\python.exe -m pytest tests/analysis/features_test.py -q
3 passed in 0.29s
```

## Root cause

`src/analysis/features/features.py:34-41`:

```python
34  def _rh_lh(vs: dict[str, list[Row]]) -> tuple[list[Row], list[Row]]:
35      """Keyboard 2-hand split: the two busiest voices, RH/LH by mean pitch."""
36      ranked = sorted(vs.values(), key=len, reverse=True)
37      if len(ranked) < 2:
38          return ranked[0], []
39      top, second = ranked[0], ranked[1]
40      mean = lambda v: sum(r.midi for r in v) / len(v)
41      return (top, second) if mean(top) >= mean(second) else (second, top)
```

Line 36 is the defect: `key=len`. Mean pitch (line 40) only **orders** the pair that busyness
already chose; it never **chooses** the pair.

`bass_step_profile`'s own docstring (`feature_calc.py:64`) reads *"Bass motion: share of steps
(<=2 semitones), leaps (>=3), and static repeats"* — the field's contract is explicitly the
bass, and `features.py:87` hands it whichever of the two busiest streams happened to be lower.

**Line 38 is the same fault at its limit and is arguably worse.** With one stream in the window
it returns an empty LH; `bass_step_profile([])` then returns `{"step": 0.0, "leap": 0.0,
"static": 0.0}` and `max_pedal_run([])` returns 1 — three fabricated zeros and a fabricated 1,
emitted as measurements with no throw and no flag (L021). **That branch fires on 42 movements
corpus-wide.** A wrong number at least has a plausible magnitude; `0.0/0.0/0.0` is invented.

**Window order matters and is load-bearing.** The 128-note cap is applied BEFORE the split
(`canonical_reader.py:106` `rows[:limit]`, then `features.py:62-63`), so "busiest" means
busiest in the opening, not in the movement — 33/77 windowed against 37/77 whole-movement. It
also changes the actuator *population*: BWV 543 exposes 1 actuator in the window and 6 in the
movement (two of them pedal, mean 39.1, floor MIDI 26), which is how it reaches line 38.

**Second, uncoordinated copy.** `src/analysis/features/feature_calc.py:37` reimplements the
same pick — `sorted(voices.values(), key=len, reverse=True)[:2]` — so `imitation_lag` also
cannot see a subject entering in a non-busy stream. Two sites, one heuristic, no shared
definition (A007). Note that `homorhythm` (`feature_calc.py:56-59`) also ranks by busyness but
compares `ranked[0]` against **all** others, so it is CORRECT and must not be "fixed".

**Nothing marks the loss (D003).** `features.json` at least carries `total_notes`, `voices`
and the onset counts, so a reader who thinks to subtract can spot 21 missing notes — but 21 is
equally consistent with a legitimately ignored ornament stream. In `args.json` even that is
gone: `run.py:38-43` `_PROJECT` omits `total_notes`, `voices` and `tracks`, so the shortfall is
not computable from the payload the model-interpretation leg actually reads.

## Blast radius

Measured at the engine's own window (`_OPENING = 128`), read-only.

**`--work-genre prelude-and-fugue --ordinals 1`** — 77 movements, 0 unbarred:

- **33/77 (42.9%)** exclude the lowest-mean actuator from the pair.
- By actuator count: 2 actuators 0/19 dropped, 3 actuators 10/29, 4 actuators 5/9, 5 actuators
  5/5, 6 actuators 8/8, 7 actuators 5/5. **Every movement with ≥5 actuators drops its bass.**
- 23 of the 33 discard an actuator with ≥10 notes in the window; 19 of the 33 put the assigned
  "LH" ≥12 semitones above the true bass.
- STRICT (≥10 notes AND ≥6 semitones below the assigned LH AND a lower floor): **19 of 77 =
  24.7%**.
- The pair misses the movement's lowest sounding note in 30 of 75 multi-actuator movements.
- 9,856 notes read across the slice; 1,889 (19.2%) fall outside the pair.

**The 48 WTC ordinal-1 preludes** — the harpsichord case, where there is no third hand:
**13/48 = 27.1%**. Quote both denominators: "43% of preludes" alone invites the rebuttal "organ
has a pedal, of course there are three streams". The rebuttal fails anyway — the corpus GIVES
the pedal as an actuator and the harness discards it.

## This is NOT voice separation

Stating it explicitly so the finding is not refused on sight. Voice separation was built, run
corpus-wide, measured to degrade gait, contour and imitation alike, and excised @8e9d0d7.
**Nothing here splits a stream.** The corpus GIVES the actuators — `tActuator` is the given read
unit (E5/E6) — and the defect is purely in how the harness *chooses* two of the given streams
and *labels* them. This is label assignment over given data.

## Fix sketch — and the design question it must answer first

"Assign the lowest-mean actuator to LH" fixes the LABEL but not the MODEL: on a 3-actuator WTC
prelude the actuators are S/A/B and the left hand plays A+B, so neither "lowest actuator" nor
"two busiest" is a hand. State the choice before writing code:

- **(a) Refuse.** Emit `lh_*` only where the texture really is two streams, and throw otherwise
  (L021). Honest, and costs the feature on 47% of the corpus.
- **(b) Rename.** Redefine the fields as `bass_*` over the lowest-mean actuator and drop the
  hand metaphor entirely.
- **(c) Declare.** A role table per work-set/genre, as §10.3 intended.

### OPEN OPERATOR DECISION — where the role declaration lives

§10.3 of `analysis_harness.md` (ratified 2026-07-10) adopted "work-set-declared voice roles".
The field exists — `Slice.voice_roles: str = "keyboard_2hand"` (`selection.py:77`) with a
declarative dispatch table `_HAND_SPLITTERS` (`features.py:45`) — but `add_slice_args` adds no
`--voice-roles` flag and `slice_from_ns` never sets it, so `keyboard_2hand` is the only value
any entry point can produce and the table has exactly one entry. **And the declaration site the
ruling named no longer exists**: work-sets were deleted (`selection.py` docstring). The remedy
points at a removed mechanism, so the operator must say where the declaration now lives — a
`--voice-roles` flag, a per-genre default, or a catalogue field.

## Doc drift to fix in the same commit

`docs/Tier3_Design/analysis_harness.md:507-513` (§10.3) says the RH:LH split is "2-hand-keyboard
only" and that Corelli/Vivaldi strings "mis-split under a 2-longest-tracks heuristic" — i.e. it
declares the CONSORT case and treats 2-hand keyboard as the case that works. **It asserts the
opposite of what is measured here.** Not merely silent: wrong.

## Reject fixtures (E007)

The suite's one nearby reject fixture (`tests/analysis/features_test.py:45`
`check_unknown_voice_roles_throws`) rejects an unknown role NAME, never a bad split — all 3
checks pass while 47% of the corpus is mis-split.

The checker must be STRUCTURAL, not arithmetic: `lh_step + lh_leap + lh_static == 1.0` holds
for BWV 881's wrong answer (0.421 + 0.289 + 0.289), so a sum invariant passes it. The property
is: **no actuator whose mean pitch lies below the assigned LH's mean may be excluded from the
pair.**

MUST REJECT:
1. Synthetic three-actuator dict — A: 60 rows mean 72, B: 40 rows mean 66, C: 20 rows mean 45.
   C is below the assigned LH (B) and excluded.
2. The `len(ranked) < 2` branch: an LH of `[]` while a lower stream exists in the movement —
   rejected, not emitted as `lh_step=0.0`.
3. Catalogue-addressed corpus fixture (survives a rebuild): `BWV 881 ordinal 1` at `limit=128`
   — actuator 7298 (n=21, mean 49.9) excluded while the assigned LH sits at mean 67.2.
4. `BWV 543 ordinal 1` at `limit=128` — the branch limit, 1 actuator in window / 6 in movement.
5. Whole-slice count: over `--work-genre prelude-and-fugue --ordinals 1` the checker reports
   exactly **33 of 77**. Reporting 0 means broken; reporting 77 means trivially true.

MUST NOT REJECT — these stop it degenerating into "more than two actuators is an error":

6. `BWV 848 ordinal 1` — 2 actuators, counts [64, 64], means [75.6, 58.2]. Exact by
   construction.
7. `BWV 851 ordinal 1` — 2 actuators, counts [95, 33].
8. **The discriminating negative — `BWV 846 ordinal 1`** — THREE actuators, counts [96, 16, 16],
   means [71.9, 59.6, 62.5]. The excluded third stream (62.5) sits ABOVE the assigned LH (59.6),
   so the bass was NOT dropped and the checker must stay silent. Without this fixture a checker
   could pass 1–5 by rejecting `len(vs) > 2`, which fires on 928 of 1,322 movements and is
   useless. This is the case that separates "three streams" from "the bass was dropped".

## Adjacent — not measured, worth its own finding

**Organ pedal actuators appear DUPLICATED in `canonical.db`.** Movement 1269 (BWV 534)
actuators 5934/5935 have identical `(offset, midi)` sequences (n=20 each); likewise 1271
(BWV 535, n=4) and 1267 (BWV 533, n=4), verified by exact sequence comparison. This
**compounds** the defect: the duplication halves each copy's note count, so BWV 534's pedal
would have out-ranked the assigned LH at 20+20=40 notes had it not been split in two. Extent
unmeasured. #0215 is the decorator counting orchestral doubling as parallels — related in kind,
different site.

## Resolution

Implemented @b9658f70. **Renamed to `bass_*`/`treble_*` over the lowest- and highest-mean
stream, AND a single-stream window is refused** (the operator default, option (b) plus (a)'s
refusal at the limit).

`_treble_bass` sorts by MEAN PITCH, so no stream below the assigned bass can be excluded --
that is the structural property the finding asks for, not an arithmetic one. The hand metaphor
is dropped because it was never true of the data: the corpus gives ACTUATORS, and on a
three-actuator prelude the left hand plays alto+bass, so no pair of given streams is a hand.

The `len(ranked) < 2` branch THROWS (L021) instead of emitting `0.0/0.0/0.0` and a fabricated
pedal run of 1. Because a driver must not meet that refusal one movement at a time,
`analysis.io.stream_window` partitions a slice on it exactly as `analysis.io.barring` does for
the metre -- measured on the prelude slice, 3 of 79 movements are dropped and REPORTED
(`single_stream` in the phase-4 record and in `run.json`).

`unnamed_onsets` is on the feature row and in `args.json`, so the shortfall is stated rather
than left to subtraction -- D003, and the finding's point that `args.json` did not even carry
the operands.

**The second, uncoordinated copy is gone.** `feature_calc.imitation_lag` searched the two
BUSIEST streams, so a subject entering in a sparse stream -- in a keyboard texture, a bass
entry -- could not be seen. It searches every pair. `homorhythm` is untouched: it ranks by
busyness and compares against ALL others, so it is correct, as the finding says.

Reject fixtures in `tests/analysis/treble_bass_test.py`, including the discriminating
negative the finding names: **BWV 846/1**, three actuators whose excluded stream sits ABOVE
the assigned bass, so the property must hold for HEAD too -- without it a checker could pass
by rejecting `len(vs) > 2`, which fires on 928 of 1,322 movements and is useless.

**The doc drift is corrected in the same commit.** `analysis_harness.md` §10.3 declared the
CONSORT the failing case and 2-hand keyboard the case that works, which is the opposite of what
is measured; §10.3 now carries the correction, and records that the work-set declaration site
the 2026-07-10 ruling named no longer exists.

**Adjacent and still unmeasured:** the duplicated organ pedal actuators the finding names
(movements under BWV 533/534/535) are not investigated here.
