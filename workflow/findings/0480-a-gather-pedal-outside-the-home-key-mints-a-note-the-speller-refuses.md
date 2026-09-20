---
id: 480
slug: a-gather-pedal-outside-the-home-key-mints-a-note-the-speller-refuses
severity: medium
disposition: open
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

**Status: fixed, not integrated.** That branch is 2 commits ahead of `master` and 48 behind, and
its second commit is the large `nvoice_corpus` refactor, so the ff needs a rebase. This drain did
NOT merge it: rebasing another session's in-flight branch across 48 commits, carrying a refactor
whose output only the prelude ear can judge, is not a findings-drain decision. The integration is
owed to the prelude-voices session (its own next step is S0's N=2 census), or to the operator.

Left `open` deliberately: the defect is not gone from `master`, so a compose on master still
refuses. Close it when `1eebbdc3` lands.
