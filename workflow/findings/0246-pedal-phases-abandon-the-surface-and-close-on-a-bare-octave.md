---
id: 0246
slug: pedal-phases-abandon-the-surface-and-close-on-a-bare-octave
severity: medium
disposition: wontfix
scope: src/device_schedule/device_isa.py, src/composition_model/device_schedule_model.py, src/realizer/realize_plan.py, src/cadence/cadence_render_pipeline.py
rules: [D017, E003]
blocked_by: []
---

# The arch's last seven bars drop the running surface, repeat themselves transposed, and close on a bare octave

## Repro

```
python tools/analysis/pin_prelude_cli.py --corpus <canonical.db> --movement 1564 \
    --key Cm --seed 42 --bars 32 --family spun_dialogue --out out.note
```

The piece runs semiquavers in both voices for 25 bars, then stops doing so:

```
bar 26  G3 held as 1/2 x2, upper jabs A#5 / G5 / A#4, ends on TWO identical A#4 semiquavers
bar 27  the same pitch set as bar 26, reshuffled
bar 28  as 26-27 with B natural for A#
bar 29  C3 held as 1/2 x2, upper D#5 / C5 / D#4   <- bars 26-27 transposed
bar 30  as 29, reshuffled                          <- bars 26-27 transposed
bar 31  F4/F2, D4/G2, B4          -- iv - V, no suspension, no ornament, 3 notes
bar 32  C5 + C3                   -- pitch classes {0}. A BARE OCTAVE, no third.
```

Three independent blind evaluators reached the same verdict on this passage without
prompting: *"it does not end, it stops"*; *"the last five bars reduce to three pitches per
two-bar unit over two chords"*; *"a bare two-voice iv-V-i with no suspension and no
ornament, reached from five bars of stasis"*.

The real Bach the same evaluators were comparing against does the opposite at the identical
structural moment: it holds its dominant pedal for five bars with the oscillation locked and
the head note climbing chromatically **into** the dissonance, then breaks into new ascending
entries over the retained pedal, then into spread chords and free runs.

## Cause

These are the `pedal` spans. `prelude_arch` plans five figuration spans -- three
`spun_gesture` (bars 1-25) and two `pedal` (bars 26-32) -- and only the spun family carries
the invariant cell (`prelude_arch.build_spans`: the cell is filled onto spans whose
`figure_family` is the spun one; the pedal spans are explicitly *"untouched"*). So whatever
figure the piece has been spinning for 25 bars is simply dropped for the last seven, and
`figuration_pedal` fills them from its own vocabulary instead.

That is the design working as written. What the design does not do is give the pedal phase
anything to intensify **with**: no accumulation, no registral climb, and no reference to the
material the piece is made of. The result reads as running out rather than arriving.

## Against D017

D017 requires the final cadence to be *"a genuine, distinctly audible cadence"* and permits
the strength-5 decoration menu there -- cadential trill, hemiola -- reserved for exactly this
one moment. A bare octave with no third and no suspension takes none of it. The law is
satisfied in the letter (a cadence is present and audible) and unused in the spirit: the one
place the engine is allowed to decorate is the place it decorates least.

## Two things to separate before fixing

1. **The bare-octave final is a taste question**, and open-fifth/octave finals are
   period-legitimate. It is listed here because it lands at the end of a passage already
   judged inert, not because an octave close is wrong per se. The operator's ear decides.
2. **The transposed self-repeat (bars 29-30 = bars 26-27) is not a taste question.** It is
   the literal-repeat class, and #0236 is already open on the checker's exemption being too
   narrow. Whether these bars should have been flagged by `literal_repeat` is a concrete
   question with a yes/no answer, and it should be answered before any of item 1 is touched.

## 2026-08-01 -- item 2 is ANSWERED: no, and correctly so

This finding says the transposed self-repeat "is not a taste question ... whether these bars
should have been flagged by `literal_repeat` is a concrete question with a yes/no answer, and
it should be answered before any of item 1 is touched". Measured on the repro:

```
voice 0   bars 26 -> 29   same rhythm, pitch offset -7 throughout
voice 1   bars 26 -> 29   same rhythm, pitch offset -7 throughout
voice 1   bars 27 -> 30   same rhythm, pitch offset -7 throughout
```

So bars 29-30 are bars 26-27 transposed **down a fifth**, exactly as reported. (Voice 0's bar
27 -> 30 is not an exact transposition -- 10 notes against 11 -- so the repeat is not total.)

**The answer is NO, and the gate is right.** `checker/repetition.py` keys on the ABSOLUTE
(pitch, duration) plane by design, and its docstring states the reason:

> Fortspinnung / harmonic sequence is immune: it transposes, so the absolute (pitch, duration)
> stream is not periodic -- only the interval stream is, and we do not key on that.

A -7 transposition IS a sequence. Keying on the interval stream instead would flag every real
Bach sequence, which is the cardinal sin the gate is built to avoid -- and
[#0236](0236-literal-repeat-exempts-only-period-1-pedals-so-real-bach-figuration-is-flagged.md)
has since measured how narrow the safe margin already is: three candidate relaxations tried,
all three dead, one of them refuted by the very fixtures this gate exists to catch.

So this passage is not a checker gap. `literal_repeat` was never going to speak to it, and
widening it until it did would break the thing it protects.

### What that leaves

Everything in this finding is now item 1 -- the taste question, and the design gap under it:

> What the design does not do is give the pedal phase anything to intensify WITH: no
> accumulation, no registral climb, and no reference to the material the piece is made of.

That is a feature build (the pedal spans carry the invariant cell, or gain a climb), and its
acceptance is the ear's. The bare-octave final is the operator's call as filed. Both are
unchanged; what has changed is that they are no longer waiting on a checker verdict that was
never coming.

Disposition stays **open**, on item 1 alone.

## OPERATOR RULING 2026-08-01 -- GREENLIT to build

The operator has approved building this. It changes notes, so it is auditioned AFTER landing,
not before: build it canonically, verify against the checker (Bob's correctness floor), commit,
and flag it for the ear.

## 2026-08-01 -- the SURFACE half is fixed; the CLIMB half is measured and is not available here

This finding's live item 1 names three gaps under the pedal phase: "no accumulation, no
registral climb, and no reference to the material the piece is made of". One of them is
closed, one is measured and refused at this layer, one is unchanged.

### Closed: the three-pitches-per-two-bar-unit surface

The sharpest complaint in the repro -- "the last five bars reduce to three pitches per
two-bar unit over two chords" -- was not a metaphor. `_figure_tones` returns exactly THREE
positions and the role wave cycles those three, so a pedal bar could not sound a fourth
pitch. [#0165](0165-pedal-gather-upper-verb-variety.md) is now implemented and its cascade is
that fourth pitch and the rest: a drone bar drawn into `pedal_scale_bars` runs a stepwise
diatonic run from its peak to its anchor instead of the broken chord, at the mined ~40%
share of real pedal points. Measured on `wtc_prelude` G seed 1000 bar 33: `G5 B4 G5 B5 G5
B4` became `A5 G5 F#5 E5 D5 C5 B4`. Hard faults unchanged over 54 pieces.

### Refused HERE: the registral climb

Built and reverted the same day. The obvious cure is to let the drone bars' peak walk UP the
peak menu across the span instead of threading nearest the previous bar's peak (which is a
definition of flat). It is a **no-op on this finding's own repro**, and the trace says why:

`_seam_safe_open_peak` advances the span's opening peak to the first menu rung IMPERFECT
against the drone. Over the GATHER's DOMINANT pedal the 5th is a perfect fifth above it and
the octave is an octave, so the search runs to the 10th -- the menu's TOP rung -- and the
span opens at its ceiling. A climb through the peak menu therefore has nowhere to go, and
bars 26-28 measure identical before and after.

That is worth recording precisely, because it means **the pedal phase's flatness is not a
threading bug**: the figure is pinned at the top of a three-rung ladder by a D013 seam
guard that is itself correct. A climb needs a register vocabulary wider than the ladder --
which is a per-bar register TRAJECTORY, the same missing mechanism
[#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md) is down to its last route
on and [#0207](0207-dramaturgic-arc-planned-but-inaudible.md)'s phase 2 needs. Three
findings, three symptoms, one absent planner output.

### Unchanged: the invariant cell, and the bare-octave final

The pedal spans still carry no reference to the material the piece is made of -- the cell is
filled onto the spun spans only. And the bare-octave final is the taste question this
finding filed it as; the operator's ear decides, and nothing here touched it.

Disposition stays **open** on the climb and the cell.

## 2026-08-02 -- the climb is blocked by ARITHMETIC, not by the missing trajectory

This finding's live item says the registral climb "needs a register vocabulary wider than the
ladder -- which is a per-bar register TRAJECTORY, the same missing mechanism #0229 is down to its
last route on". That trajectory is now built (#0229), and it does **not** unblock the climb. The
pedal phase was deliberately left out of it, and the reason is a computation rather than a
judgement.

`figuration_pedal._drone_bar` seats its figure through `_bar_base_positions` with
`max_offset = max(FIGURATION_CHORD_TONE_LADDER)` = 9 diatonic steps, about 15 semitones, reserved
ABOVE the root against the right hand's ceiling of 89. So a seatable root must be <= 74. Over the
GATHER's dominant pedal the root degree is constant for the whole span, which leaves at most two
octaves, and the seat is usually already in the upper one. Enumerated with the engine's own
`octave_seats` over the right hand [53, 89] against the figure target 64:

| key | V-pedal seats | seat taken | an octave up available? |
|---|---|---|---|
| C | 55, 67 | 67 | no |
| G | **62 only** | 62 | no -- one seat exists at all |
| D | 57, 69 | 69 | no |
| F | 60, 72 | 60 | yes -> 72 |
| A | **64 only** | 64 | no |
| E | 59, 71 | 59 | yes -> 71 |
| Bb | 53, 65 | 65 | no |
| Am | **64 only** | 64 | no |
| Dm | 57, 69 | 69 | no |
| Em | 59, 71 | 59 | yes -> 71 |
| Gm | 62, 74 | 62 | yes -> 74 |
| Cm | 55, 67 | 67 | no |

**A base-octave climb over the dominant pedal is available in 4 keys of 12**, and in three of
those twelve the compass admits exactly ONE seat, so there is no octave choice to make at all.

That is the same wall this finding already measured one level up. `_seam_safe_open_peak` runs the
opening peak to the menu's TOP rung over a dominant pedal, so a peak-menu climb is a no-op; and
the base octave is pinned at its top seat for the same underlying reason -- the figure reserves
its full ladder reach above the root against a ceiling it is already near. The trajectory would
have been a third no-op, so it was not wired, and the A007 fork it would have closed is recorded
here instead of being closed for its own sake.

**Where the climb actually lives:** the reservation. `max_offset` reserves the whole ladder even
though `_figure_tones` picks three rungs from it, so the seat budgets headroom the bar will not
use, and that budget is what caps the root at 74. Reserving what the bar will actually sound --
or lowering the ceiling reservation for the drone surface specifically -- is the change that makes
a climb expressible. That is a seat change, not a planner change, and it is unbuilt.

Stays **open** on the climb and the cell, with the climb's blocker now named and quantified
rather than attributed to an absent planner output.

## 2026-08-15 -- SCOPE REPOINTED: both named modules were excised by the VM migration

The `scope:` line named two modules that no longer exist, so this finding could not be actioned as
written. Repointed. The prose above is left verbatim -- it is the record of what was measured in the
modules of the day, and rewriting it would falsify that record -- but a reader must know it no longer
names live code:

| the prose says | state today |
|---|---|
| `figuration/figuration_pedal.py` (`_drone_bar`, `_figure_tones`, `_bar_base_positions`) | **gone.** `src/figuration/` contains no `.py` at all; none of those three symbols appears anywhere in `src/` |
| `composition_model/prelude_arch.py` (`build_spans`) | **deleted, not renamed** -- `composition_model/__init__.py` records it among seven Form families excised under `vm_implementation.md` D3 |
| `_seam_safe_open_peak` (the D013 seam guard the 2026-08-01 note measured the climb against) | **gone** from `src/` |
| `pedal_scale_bars` (the #0165 cascade) | survives, but only as a `common/domain_plan.py` plan field |

**The pedal path today**, and the new scope: `device_schedule/device_isa.py` expands `D.pedal` via
`_pedal(...)`, stamping `figure_family="pedal"` (`_PEDAL_FAMILY`) with a `pedal_degree`;
`composition_model/device_schedule_model.py::build_spans` is the span planner that succeeds
`prelude_arch.build_spans`; `realizer/realize_plan.py` routes that family to `F.arpeggio`
(`_VM_PEDAL_FAMILY` / `_PEDAL_RUNNER_FIGURE`) -- so the drone surface is now the VM's arpeggio
figure, not a private pedal vocabulary. `cadence/cadence_render_pipeline.py` is unchanged and stays
in scope for the bare-octave final.

**What this does to the finding's live items.** The two open items are unchanged as *questions* --
the pedal phase still carries no reference to the piece's material, and the bare-octave final is
still the operator's call. But the 2026-08-02 note's blocker analysis is now **unverified against the
live engine**: it quantified the climb as blocked by `_drone_bar`'s `max_offset` reservation of the
full `FIGURATION_CHORD_TONE_LADDER` against the right-hand ceiling, and that reservation lived in a
module that no longer exists. Whether the VM's `F.arpeggio` seat reserves the same headroom is a
question for whoever takes this up -- **do not inherit the 4-keys-of-12 table as current.** It was
true of the module it was measured in. Note also #0298's finding in the same area: the seat reserved
a fixed 12 where a seventh ladder's true summit is 13, which is exactly this class of reservation
arithmetic and was wrong.

Disposition unchanged (**open**); no item resolved here, only the scope made actionable.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
