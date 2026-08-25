---
id: 0315
slug: minuet-gait-not-error-clean
severity: medium
disposition: implemented
scope: src/gait/renderer.py, src/gait/bass.py, src/gait/gait_span.py, src/gait/dev_span.py, src/composition_model/periodic.py
rules: [D010, E010]
blocked_by: []
---

# The minuet gait surface is not error-clean

The periodic/minuet gait renders with checker **errors** on clean master
(`d1c3923c`), so by E010 (a piece with errors is not fit for audition) the genre
cannot currently be auditioned. This predates the fallback sweep
(`s/fallback-sweep`) and is unrelated to it — it reproduces with `src/gait/bass.py`
reverted to master.

## Repro

```
tests/gait_test.py::check_minuet_gait_renders_fault_clean   (seed 3331, home_key C)
tests/gait_test.py::check_minuet_gait_clean_across_seeds     (seeds 1,7,13,42,99,256,3331)
```

Both assert `errors == []` and both FAIL. Equivalent driver call:
`compose(brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"}, output_dir=None)`.

## Observed faults (seed 3331)

- `unrooted_arrival` @ bar 1: "structural arrival on the I of C major: the lowest
  sounding note is E, not the root C — the arrival is inverted and does not plant
  its chord."
- `chord_not_stated` @ bar 8 (I of G), bar 15 (IV of C), bar 16 (V of C).
- `unrooted_arrival` @ bar 16 (V of C): "the lowest sounding note is C, not the
  root G."
- `chord_not_stated` @ bar 16 (I of C).

Seed 1 adds `chord_not_stated` at bars 11 (iii) and 12 (vii).

## Root-cause direction (not yet diagnosed)

Two distinct fault families, both bass-placement shaped:

1. **`unrooted_arrival` at structural arrivals** — the gait bass seats an inverted
   chord (third/fifth in the bass) at the piece's opening tonic and at the
   dominant arrival. The bass placement is register-nearest / imperfect-preferring
   (`_gait_bass_pos`) and does not force the ROOT under a structural arrival. A
   structural-arrival gate that pins the root in the bass is the likely fix
   (D010: prevent at source, not defer to the checker).

2. **`chord_not_stated`** — the two-voice gait states only melody + a single bass
   tone per slot, so a triad whose third or fifth never sounds in either voice is
   "planned but not heard." Same class as the two-voice episode residual in
   [[0314]]; a joint per-slot chord-statement guarantee is the shared root.

## Notes

The minuet is a two-voice texture, so a full triad cannot sound in one vertical —
the checker's chord-statement expectation and the gait's voice budget are in
tension, exactly as in #0314. Any fix must decide whether the arrival planting is
a bass-role duty (state the root at arrivals, tolerate incomplete interior slots)
or whether the checker over-fires on two-voice gait the way it once did on
two-voice episodes.

## UPDATE 2026-08-23 — operator ruled the fork; chord_not_stated RESOLVED, unrooted_arrival REMAINS the scope

The operator ruled the two families separately (the fork the Notes above named):

**`chord_not_stated` = the two-voice over-fire, RESOLVED (tests silence it, like the canon).**
A two-voice gait / figure-trading prelude structurally cannot voice a full triad, so a
planned third/fifth that never sounds is idiomatic — the harmonic-fabric fault the operator
ruled "must not be driven to zero" (`canon_invariant_test` already EXCEPTS it). The minuet /
prelude tests were inconsistent (they still asserted it to zero). Fixed by excepting
`chord_not_stated` in those tests exactly as the canon test does (operator ruling 2026-08-23):
`gait_test::check_minuet_gait_renders_fault_clean` + `::check_minuet_gait_clean_across_seeds`,
`periodic_test::check_minuet_composes_symmetric_binary`,
`figuration_trading_test::check_trading_prelude_is_parallel_clean`. No generator change; no new
normative decision (it applies the existing "must not drive to zero" ruling consistently).

**`unrooted_arrival` = the REAL bass-role defect, STILL OPEN — this finding's remaining scope.**
The gait / prelude bass seats an inverted chord at structural arrivals: the minuet OPENS on a
first-inversion tonic (seed 3331: C5 melody over an E3 bass) and its V arrival (bar 16) sounds
a C octave, not the root G; the figure-trading prelude inverts its V arrival (bar 29). The bass
CAN root these — the canon does (its bass roots, so it passes). So the fix is a gait bass-role
duty: pin the ROOT under a structural arrival (`_gait_bass_pos` / `src/gait/bass.py`,
`gait/walk_line.py`), D010 (prevent at source). Deferred to this finding's own session by the
operator (2026-08-23).

**Test state until the fix lands:** the four tests above are `@pytest.mark.xfail(strict=True)`
referencing this finding — they fail only on the residual `unrooted_arrival` (chord_not_stated
now excepted), so they stay green as expected-fail and will XPASS (strict → alerts to remove the
xfail) the moment the bass-role fix roots the arrivals.

**COORDINATE with `s/v-opening-answer`:** that active session reworked
`piece_checker_harmony.check_rooted_arrivals` for dominant-OPENING subjects (findings 0320/0321,
a monophonic-opening exemption). This finding is the GENERATOR side (the gait bass placing an
inverted chord), not the checker side, but both touch the rooted-arrival concept — the fix
session must not collide with or duplicate that work.

## Repro (broadened)

Same root reproduces beyond the minuet gait — same two-voice bass-placement shape:
```
tests/gait_test.py::check_minuet_gait_renders_fault_clean         (minuet, seed 3331)
tests/gait_test.py::check_minuet_gait_clean_across_seeds          (minuet, seeds 1..3331)
tests/periodic_test.py::check_minuet_composes_symmetric_binary    (minuet, seed 3331)
tests/figuration_trading_test.py::check_trading_prelude_is_parallel_clean  (prelude, seeds 3331/42/13)
```

## UPDATE 2026-08-24 — the gait OPENING rooting LANDED; the "V arrival" residual REATTRIBUTED to 0310

The gait-bass fix this finding's remaining scope named — *pin the ROOT under a
structural arrival* — landed on `s/errors-to-zero`. `_gait_bass_pos` takes a
`require_root` flag and `_lay_bass_bar` sets it at the piece's FIRST sonority
(absolute onset 0, first strong beat): there the span-open seam-imperfect force —
a dodge against a parallel into a *preceding* stamp, of which the piece opening has
none — yields to the root. The opening now plants a rooted octave/third-below-root
(`check_gait_opening_plants_the_root`, `check_opening_bass_requires_the_root`, and a
must-reject `check_opening_bass_raises_when_only_a_non_root_tone_fits`).

Confirmed: the bar-1 `unrooted_arrival` is cleared on all four periodic dances —
minuet(53) 3→2, hornpipe(52) 3→2, sarabande(55) 4→3, bourree(50) 3→2 — one note
changes at the opening (minuet: bar-1 bass A3→F3), nothing downstream.

**The finding conflated two root causes.** Its "V arrival (bar 16) sounds a C
octave, not root G" is **not a gait defect**: bars 15–16 are a *driver-rendered
cadence STAMP* (`render_cadence`), not gait, and its template resolves V→I a
half-bar *before* the harmonic grid's planned `V` slot (grid: `V` at bar 16 beats
1–1.5; render: `I` there). That is the **cadence grid/template half-bar
misalignment — finding 0310**, and it is why the four whole-piece xfail tests still
fail (now on the bar-16 residual alone, the opening being rooted).

**Remaining, both OUTSIDE the gait bass:**
- **bar-16 final `V` `chord_not_stated` + `unrooted_arrival`** → finding **0310**
  (cadence grid ↔ template alignment). Hits every periodic dance + the rondo final.
- **interior `ii` `chord_not_stated`** (sarabande b25, bourree b14) → the two-voice
  gait not stating the slot ROOT; the #0314-family chord-statement gap, now
  root-essential after the 2026-08-24 checker relaxation (root required, third/fifth
  omissible). Distinct from the opening bass-role duty resolved here.

## Resolution

**Closed as implemented** on 2026-08-25 (findings-drain pass). This finding's own technical
scope -- the gait bass-role duty that seated an inverted chord at the piece opening -- is **done**
(the 2026-08-24 opening-rooting fix; `check_gait_opening_plants_the_root` and its must-reject
sibling). The two residuals that kept the minuet from being fully error-clean are **not** this
finding's scope and were reattributed above:

- the **bar-16 final `V`** `chord_not_stated` + `unrooted_arrival` -> the cadence-grid/template
  half-bar misalignment, **#0310**;
- the **interior `ii`** `chord_not_stated` -> the #0314-family two-voice chord-statement gap.

Both are carried by their own findings; keeping this one open only as an umbrella duplicated that
tracking. Closing here reflects the ruling that a finding covers a single technical scope, and
this one's is resolved.
