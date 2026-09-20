---
id: 480
slug: a-gather-pedal-outside-the-home-key-mints-a-note-the-speller-refuses
severity: medium
disposition: implemented
scope: composition_model.device_schedule_gather_harmony, realizer (pedal path), output.spelling
rules: [D008, L021]
blocked_by: []
---

# A gather pedal outside the home key mints a note the speller refuses

## Problem

`compose --genre prelude --affect klage --seed 1001` (Cm, 2/4) refuses at ENGRAVE:

```
note at onset 19/2 in voice 1 (midi 44) sits 3 semitones off letter F -- beyond a double accidental. The
note's own (degree, local_key) predict F but the sounding pitch disagrees: the emitter minted an inconsistent
tonal identity (finding 0179)
```

Onset 19/2 is bar 20's downbeat. Bars 19-20 are the walk's `D.pedal` block, which the trace labels "the
gather into the close" -- in the E-flat (D#) key area, mid-piece, twenty bars before the close. Its bass
sounds A-flat 2 (midi 44, the IV of E-flat the harmony plans at bar 20), yet the note's degree and local key
spell F.

**Suspected root, not yet verified.** `device_schedule_gather_harmony.apply_gather_arc_harmony` replaces every
gather-bar slot with the chromatic-arc chord and sets `local_key=home_key` (C minor), while the pedal span
itself sits in D# (`from_key`). A note labelled by one key and pitched by the other is exactly this
refusal. `gather_block_range` also chose a pedal that is not pre-cadence here, which the #0207 gather assumes.

## Repro

Branch `s/close-draw-guarantee` (2026-09-17). Seed 1001 crashed earlier inside the body (the B3 empty-window
defect, fixed on that branch) and so never reached engraving; with that fixed it renders every bar and the
speller refuses bar 20. Nothing on that branch touches bars 19-20: the seed's relief schedule is empty and the
panel-transform change is confined to the liquidation bars 36-39.

## Fix sketch

Read the gather plan first: which block `gather_block_range` picks, and whether a gather may sit outside the
home key at all. If it may, the arc chords must be built and labelled in the span's key; if it may not, the
walk's pedal outside the close region is not a gather. Fix the label at source (D008), never at the speller.

## Already FIXED on an unmerged branch (noted 2026-09-20, findings drain)

`s/prelude-voices` carries `1eebbdc3 fix(theory): degree_of_pc reads the natural degree first
(#0480)`, and it **overturns this finding's own suspected root**:

> #0480 was misdiagnosed as a gather defect. The root is `realize_degree.degree_in_key` testing
> "natural or raised" per degree in ONE loop, so a raised lower degree won wherever two naturals
> sit a semitone apart: F in C read as a raised E (degree 3, spelled E#), and in a sharp-named key
> area the speller refused outright.

So the "Suspected root" above -- `apply_gather_arc_harmony` labelling with the home key while the
pedal sits in `from_key` -- is **withdrawn**. It is recorded here so it is not re-investigated: the
gather plan is not the defect.

**Status: LANDED on master by cherry-pick (2026-09-20 drain).** `1eebbdc3` touches three source
files and adds one test; it carries none of the `nvoice_corpus` refactor that sits beside it on
`s/prelude-voices`, so it was picked alone rather than rebasing another session's in-flight branch
across 48 commits. The prelude-voices branch keeps its own copy; git will absorb the duplicate when
it rebases.


## Resolution (2026-09-20)

Cherry-picked `1eebbdc3` onto master. The root is the one that commit names, not this finding's
original suspicion: `realize_degree.degree_in_key` tested "natural or raised" degree by degree in
ONE loop, so a raised lower degree won wherever two naturals sit a semitone apart -- F in C read as
a raised E (degree 3, spelled E#), and G# in a D#-named key area as a raised F## the speller
refuses. `theory.grid_harmony.degree_of_pc` is now the one definition: the natural reading is tried
across the WHOLE scale before any raised one, and it ASSERTS rather than defaulting, since every pc
of a well-formed major or natural-minor key is either a natural or a raised natural.

Verified on master's own code:

| piece | before | after |
|---|---|---|
| `prelude --affect klage --seed 1001` (the repro) | refused at ENGRAVE, note 44 three semitones off letter F | **41 bars, 259 notes, 0 errors**, 14 warnings |
| `prelude --seed 34` | 23 bars, 536 notes | byte-identical `.note` |
| `invention --home-key Dm --seed 1000` | 37 bars, 535 notes | byte-identical `.note` |

The gather-defect hypothesis stays withdrawn above: `apply_gather_arc_harmony` is not the cause,
and `gather_block_range` was not re-investigated.

**What the unblocked piece then shows is not this finding's.** All 14 of its warnings are one class
-- `chord_not_stated`, "the planned chord is not the chord heard" -- which is #0467's class, here in
a prelude rather than an imitative entry window. The piece is also sparse and leapy for its length
(mean melodic interval 8.15 semitones, smoothness 0.171 against ~0.5 for the other preludes). Both
are properties of a piece that previously did not compose at all, not of the spelling fix, which
leaves every already-composing piece byte-identical.
