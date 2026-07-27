---
id: 0194
slug: tnote-beat-stale-after-rebar
severity: low
disposition: open
scope: gestures/tools/bach_clean
rules: []
blocked_by: []
---

# `tNote.beat` is never recomputed, so it goes stale whenever `Offset` or the metre changes

## Repro

`a17dc76` made `tNote.bar` a **derived** column — `rebar.py` recomputes it from
`tNote.Offset` plus the per-change `tTimeSignature` (`rebar.py:35`, `:50-53`), reached
through `p6_hygiene`. `67a01a3` then made the metre itself MIDI-authoritative and rebar
segment-aware.

`tNote.beat` received no such treatment. **No phase of the clean build recomputes it.**
It is carried through from the upstream `bach.db` extractor, which derived it from the
old (often wrong) whole-piece metre — the very defect `67a01a3` fixed for `bar`.

So after a clean build, `bar` is correct and `beat` may not be, for the same piece and
the same note.

## Impact

Currently cosmetic rather than a correctness break. `beat` is loaded into
`NoteRow.beat` (`analysis/decoration/rows.py`) and exposed by the `vNoteDeco` and
`vNoteRole` views, but no computation consumes it — `beat_strength` is derived from
`Offset` minus the bar start, not from `beat`. It is a stale display column.

It becomes a real defect the moment any consumer trusts it, and the requantisation
project (`docs/Tier3_Design/requantisation_spec.md`) will move every `Offset`, widening
the gap.

## Fix

Either extend `rebar.py` to recompute `beat` alongside `bar` from the same segment
arithmetic — it already has the metre and the bar start in hand, so the marginal cost is
one expression — or drop the column outright and delete it from the two views. Do not
leave a third state where it is present but untrustworthy.

Prefer extending rebar: dropping the column is an interface change for the views, and
`beat` is genuinely useful once correct.
