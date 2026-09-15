---
id: 362
slug: bourree-bass-fitter-aborts-the-compose
severity: medium
disposition: implemented
scope: realizer
rules: []
blocked_by: []
---

## Problem

Three seeds in thirty abort the compose outright with

```
FAILED: no parallel-clean consonant chord-tone bass fits below melod...
```

This is a HARD failure, not a fault count: the piece is not produced at all. A ~10% abort
rate on a supported genre means one seed in ten is simply unavailable to an audition sweep,
and the message names the symptom (no candidate bass survived the filter) rather than the
cause (why the melody left no admissible bass).

## Repro

Reproduces identically on unmodified `master` -- verified this session in a clean baseline
worktree, so it is NOT caused by the 9-8 cadence work that surfaced it:

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 2003 --seed 2008 --seed 2016 --out output\base
```

All three seeds raise during compose. Seeds 2000-2029 otherwise succeed, so the failing set
is stable and small enough to bisect against.

## Why it is its own session

The failure is in the melody/bass fitting path, unrelated to the cadence layer that surfaced
it; folding a fix into a cadence change would make that change unreviewable. It needs its own
root-cause analysis: whether the melody is genuinely unaccompaniable (a generation defect
upstream) or the bass filter is over-constrained (a legality defect), and those two have
opposite fixes. Do not widen the filter before establishing which.

## Analysis 2026-09-15

**Verdict: neither of the two framings. The melody is accompaniable and the filter set is
satisfiable. The defect is the SEARCH: the gait bass is chosen one strong beat at a time,
greedily, with no lookahead, so one beat before the tightest vertical in the span it commits to a
bass from which no legal continuation exists.** Nothing is widened by the fix below.

### Reproduction (tip `5bf772b7`)

All three seeds raise the identical assertion, from the same stack
(`periodic.render_model_body -> render_gait -> _emit_gait_bars -> _lay_bass_bar ->
_gait_bass_pos`):

```
AssertionError: no parallel-clean consonant chord-tone bass fits below melody 76 in [29, 65],
imperfect under the seam pitch 72 -- widen the register or revisit the melody; never degrade to a
parallel or dissonant bass (L021, fallback is a sin)
```

Seeds 2000-2029 otherwise compose with 0 errors (27/30).

### The dead end, bar by bar (frame locals dumped at the raise)

| seed | span | progression | the bars before the dead end (bass) | dead bar |
|---|---|---|---|---|
| 2003 | 10-16, C | I vi V iii iii V I | E3 C3 A2 A2 G2 G2 E2 E2 E2 E2 **G1 G1** | 16 |
| 2008 | 1-7, C | I IV IV V vii V I | C3 C3 F3 F3 F3 F3 G2 G2 F2 B1 **G1 G1** | 7 |
| 2016 | 1-7, C | I I vi vii I V I | C3 C3 C3 C3 A2 A2 F2 B1 C2 C2 **G1 G1** | 7 |

In every case the span's last bar is I in C and carries the cadence cell: melody C5 (beat 1) -> E5
(beat 3) -> C5 (the bar's last note, beat 4 or 4.5). The bass reached G1 on the V bar and took
**C2** on beat 1 of the last bar: the root, nearest the previous bass. Beat 3 then has to sit under
E5 and, because it is the span's last bass note, be imperfect and consonant under the seam note C5.
Every candidate dies:

| candidate at beat 3 | rejected by | nature of the constraint |
|---|---|---|
| C2 / C3 / C4 | perfect octave under the seam note C5 | the seam-imperfect force, which stands in for a parallel into the cadence stamp that the span renderer cannot see |
| E2 / E3 / E4 | parallel octaves (C5/C2 -> E5/E) | D013, a law. The contrary-motion escape, E1 (28), is one semitone below the harpsichord floor F1 (29) |
| G1 / G2 / G3 | fourth under the seam note C5 | seam consonance |

### Which stage is at fault

- **The melody (upstream) is not.** Under the unchanged constraint set a legal bass exists for the
  same bar: beat 1 **C3** (a clean octave under C5; from G1/B4 or G1/D5 no parallel) and then beat 3
  **E2** (falling while the melody rises, so contrary motion; E5/E2 consonant; seam C5/E2 a minor
  sixth, imperfect). The melody is accompaniable.
- **The constraint set is satisfiable for every span of all three seeds**: C3 then E2 is a
  complete legal line for the dead span.
- **The search is at fault.** `_gait_bass_pos` returns the preference-first legal candidate for
  ONE beat (`min` over root first, then nearest the previous bass, then imperfect) and threads it
  forward. It cannot see that C2 leaves the next beat, the most constrained vertical in the span
  (D013 plus strong-beat consonance plus both seam constraints), with no admissible bass. Its own
  docstring promises to raise only when "no parallel-clean, seam-imperfect chord tone fits";
  here one fits, one beat earlier.

### Evidence on the two over-reach questions (canonical.db, 14 two-actuator Bach bourrees)

- **Register.** Bach's bourree bass: median 53, p05 40, 1.6% of notes below C2, 0.5% at or below
  G1, lowest 30. The baseline gait bourree bass (27 passing seeds): median 48, p05 40, 1.7% below
  C2, 0.7% at or below G1. The pooled register matches Bach, so the drift to G1 is **not** a
  register defect to correct with a band or target knob; it is only what removes the
  contrary-motion escape here.
- **The seam constraints.** At a bar's last upper-voice attack over a HELD bass, off the strong
  beats (n=294), Bach writes a perfect octave or fifth 38.8% of the time, a fourth 10.2%, and an
  imperfect 34.4%. So the seam-imperfect and seam-consonant rules are stricter than Bach's surface.
  They are at-source proxies for D013 across a seam the renderer cannot see, not laws in their own
  right. **Relaxing them is not this finding's fix**: it would move notes in passing pieces (ear
  gate), and it is not needed, because a legal line already exists under them.

### The fix (implemented, uncommitted)

**Lay each gait span's bass as ONE line**: the preference-first legal line over the whole span,
using the per-beat candidates and preference order exactly as they stand, with a complete
feasibility lookahead. The existing per-beat legality and preference become
`_gait_bass_candidates` (unchanged logic, returned in preference order). The new
`_gait_bass_line` finds the reachable states forward, the states that can complete backward, and
then takes at each beat the first preferred candidate that can still complete. It raises only when
**no** legal line exists for the span, and then names the onset where every line dies and the
previous basses that reached it. Every constraint is kept; nothing is relaxed, widened or
defaulted. This is not a fallback: it is one algorithm, the complete form of the search the
greedy loop approximated.

**Blast radius (provable by construction).** If the greedy line completes, each greedy choice has
a legal continuation (the greedy line's own suffix), so the first preferred candidate that can
complete *is* the greedy choice, at every beat. The line is therefore identical in every piece
that composes today, in every gait genre and every seed. Only pieces that currently ABORT
change. Of seeds 2000-2029, exactly **2003, 2008 and 2016** change. The drone (musette) pedal path
is untouched.

### Prediction (written before the confirming compose)

1. 2003, 2008 and 2016 compose. In the dead bar (2003 bar 16, 2008 bar 7, 2016 bar 7) the bass is
   **C3 on beat 1, E2 on beat 3**; every earlier note of the span is what the dump above shows.
   The spans after the dead one render for the first time.
2. Each of the three reports **0 errors**, with warnings in the siblings' range (2-4).
3. Passing seeds 2000 and 2023 (2023 is a floor-drift seed, bass down to F1) produce `.note` files
   byte-identical to the unmodified tip's. This is the blast-radius check the ear-gate exception
   requires, not a quality acceptance (E008).

## Resolution

**Fixed in the search; no constraint was relaxed. Commit pending operator approval**
(branch `s/f0362-bourree-bass`, uncommitted).

### What changed

- `src/gait/gait_bass.py`: the one-beat `_gait_bass_pos` is split in two.
  `_gait_bass_candidates` keeps the same legality and the same preference order, and returns the
  candidates ranked. `_gait_bass_line` returns the span's preference-first legal line: the
  reachable positions forward, the positions that can still complete backward, then at each beat
  the first candidate that can still complete. A frozen `GaitBassBeat` carries each strong-beat
  slot. When no legal line exists, the raise names the onset where every line dies and the
  previous basses that reached it.
- `src/gait/gait_span.py`: `_lay_bass_bar` chose greedily bar by bar, threading the previous bass.
  It is replaced by `_bass_beats`, which collects a bar's slots with the seam and `require_root`
  logic unchanged, and `_bass_entries`, which keeps the drone pedal path unchanged and otherwise
  lays the line. `_emit_gait_bars` still walks the melody bar by bar and now lays the bass once
  per span.
- `src/gait/gait_renderer.py`: the facade re-exports the new names. Docs updated:
  `src/gait/_readme.md` and `docs/Tier3_Design/surface_algebra.md`.

### Tests

`tests/gait_test.py` plus `tests/rng_port_test.py`: 25 passed.

- The three existing no-fallback and rooting fixtures now drive the line.
- New `check_gait_bass_line_finds_the_line_a_one_beat_choice_strands`: the #0362 shape. The
  one-beat chain dead-ends on it, and the line returns G1 C3 E2.
- New `check_gait_bass_line_is_the_one_beat_choice_whenever_that_completes`: the blast-radius
  contract.
- New must-reject `check_gait_bass_line_raises_when_no_line_exists`.

Lawcheck `--new-only` is clean; the two moved pitch-class and degree wraps carry L028
justifications. M008 counts: `gait_span.py` 79/80, `gait_bass.py` 67/80, largest function 25/30.

### Confirmation (one compose; all three predictions held)

| seed | errors | warnings | bass in the formerly dead bar |
|---|---|---|---|
| 2003 | 0 | 2 | bar 16: C3, E2 |
| 2008 | 0 | 3 | bar 7: C3, E2 |
| 2016 | 0 | 2 | bar 7: C3, E2 |

Every earlier bass note of each span matches the pre-fix dump. The `.note` files for 2000 and 2023
are byte-identical to the unmodified tip's. All warnings are `chord_not_stated` or
`unrooted_arrival`, the same close/grid class the passing seeds carry (2000: bars 17-18).

### Bob, then Chaz, on 2003

The Bob read was done in-session: no isolated evaluator was available to this session, so the
read was not blind in the mechanical sense.

**Bob:** not fit to audition. The piece is correct but inert:

- one rhythm cell hammered through 12 of the 16 body bars;
- a bass plodding in minims that re-strikes one pitch per bar;
- a tune circling inside a fourth;
- bars 13-14 identical in both voices.

The one observation that belongs to this change: bars 15-16 sit a whole bar on G1, then the bass
bounds up an eleventh to C3 and falls a sixth to E2, an audible lurch into the close.

**Chaz:**

- **The lurch.** The line is preference-first, so it keeps every earlier choice and moves only the
  latest beat that can move. The bar-15 G1 comes from the `_gait_bass_candidates` ranking, which
  puts the root before nearness. G2 is refused as parallel octaves (E4/E2 -> G4/G2), and the B1/D2
  inversions rank after the root. A line cost that weighs leap or register would avoid G1, but it
  moves notes in pieces that compose today, so it is ear-gated and not done here.
- **The rest predates this change** and is present in the passing seeds:
  - `gait_rhythm._phrase_rhythm`'s plan draw repeats one cell;
  - the nearest-previous-bass preference re-strikes the same pitch;
  - `_arch_offset` with a narrow `peak_steps` keeps the tune circling;
  - `harmonic_grammar`'s `max_root_run=2` allows iii iii.
- **The bar-18 warnings** (`chord_not_stated` and `unrooted_arrival`: the grid plans V where the
  close lands I) come from the close/grid, not the gait span.

### Left for the operator

1. **Ear gate on the repaired bar:** is the G1 -> C3 -> E2 bass at the approach to the close
   acceptable?
2. **Separate question (not #0362):** should the gait bass be scored as a line (leap and register
   weighted) rather than chosen preference-first? That would move notes in pieces that compose
   today.

**Operator ruling 2026-09-15: land it.** The per-beat ranking that sinks the bass to G1 before the leap is a separate defect, filed as #0389 (a whole-line bass cost, verified by corpus measurement rather than an A/B on bourrees).
