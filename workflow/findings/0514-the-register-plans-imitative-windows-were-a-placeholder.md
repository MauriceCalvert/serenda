---
id: 514
slug: the-register-plans-imitative-windows-were-a-placeholder
severity: medium
disposition: implemented
scope: planner.register_script_costs (the imitative DP span), planner.entry_line_seats, planner.entry_material_line, planner.register_script_solve (the apex-ceiling term)
rules: [L003, L025, L030]
blocked_by: []
---

# The invention's register plan claimed a window no line occupies, so every proof over it proved a fiction

## Problem

`register_script_costs.build_dp_spans` gave every imitative span the authored placeholder
`_DEFAULT_REACH = (2, 2)` -- "a moderate melodic ambitus" -- with the note that "the exact material
reach is an S3/S4 concern". The Tier4 spec (§4.4) had already said what it should be: *"Each span
kind yields candidates from `octave_seats` over its own material's reach (figuration: `spec.spun_cell`
via `cell_reach`; entry: **the pair's pitch-level span**; episode: the skeleton's)."* S1 shipped the
placeholder for both.

Two consequences, both measured on `invention C/1000` (master `4b298ca8`):

**The window was a fiction.** At reach (2, 2) a span claims `seat +/- 3` semitones. The piece's own
entry lines span 8 to 21. So `plan_invariants_register`'s compass, apex-supremacy and seam-reach
proofs were all evaluated against a band no line occupies, and reported clean.

**The candidate set was a singleton.** `fig_seat_window` reserves `2 * (down + cushion)` semitones
above the instrument floor -- a SNAP cushion, right for a tiled figure cell and wrong for a melodic
line. At (2, 2) on the harpsichord it leaves the seat window [61, 88] for the right hand and [37, 64]
for the left, and in C major exactly ONE root octave survives in each (72 and 48). A DP with one
candidate per voice per key places nothing; the plan's only shape was the local tonic.

**And the plan covered one voice of two.** An entry span placed `voices=(e.lead_voice,)`. Seventeen
of invention C/1000's seventy-three sounding bar-voices therefore had no planned window at all, and
every one of them was a counter-line -- so the register plan had nothing to say about the second hand
at an entry bar, which is exactly the gap between the hands the ear reports (#0466).

## Repro (before)

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0512 --no-pdf --mechanical
```

In the `.trace`: every `R2 Register bar N` line reads `v0=(72,69,75)` -- a 7-semitone window -- while
the `R3 Realized` rows beside it show the realised median missing its own target by a mean of **7.73
semitones** (max 21) over 56 bar-voices, and 17 rows carry no delta because the plan says TACET where
notes sound.

## Resolution

`src/planner/entry_line_seats.py` and `src/planner/entry_material_line.py` are the imitative span's
own seat geometry, and `_entry_span` in `register_script_costs` uses them.

* **The span covers the pair.** Its voices are the entry's own `octaves` keys -- the plan's record of
  which voices it sounds (L025).
* **The window is the line's extent.** `line_seats` returns, for each octave, the line's real
  `(lo, hi)` from the pair's own pitch levels through `entry_planner_octaves.line_pitches` -- one
  statement of that arithmetic, shared with `pl_anchored_octaves` (A007).
* **A budget is the wrong instrument, not merely an imprecise one.** Reusing `fig_seat_window` for a
  line was tried first and is infeasible: a subject descending eight diatonic steps asks it for twenty
  semitones of floor reserve where the line spans thirteen, and on the right hand no root octave
  survives -- `voice_candidates` threw on `invention Am/1001`.
* **The seat stays the chord ROOT.** Stating it as the line's first note was tried and refuted: an
  episode span states its seat as the root, so a seam between them would differ by the line's own
  offset and read as a register move nobody made -- invention C/1000 refused with four
  `reach ... 12 > 10 (sequence_walk)` rows, every one that artefact. Only the window is the line's.
* **`line_home_seat`** converts the frame's sounding-centre home into seat space through the line's
  own centre offset. Measured against the episode convention (`round(home_centre)`, no correction)
  over twelve pieces: apex breaches 6 vs 11, seam-reach breaches 8 vs 10. The corrected conversion
  is strictly better.
* **The apex ceiling is priced where the seat is chosen** (`register_script_solve._span_value`): the
  semitones a candidate's window sounds above `frame.apex.midi_by_voice`, co-equal with every other
  term (D016), for corridor-shaped voices only -- a `late_singleton` is allowed to reach its apex
  inside the apex bars. It is a PRICE, not a bound: a one-semitone breach can still be the cheapest
  seat and the report names it. Measured: `invention Dm/1001` goes from 2 apex breaches to 0.

## Byte-inert, and verified so

No renderer reads the imitative script (`register_wiring_test`), so none of this changes a note.
Twelve pieces (invention x C, G, Am, Dm x seeds 1000-1002) compose **byte-identical to master**,
verified by hash against a master worktree.

## What it exposes, and where that went

With true windows the invention's plan stops proving clean: **7 of the 12 swept pieces carry at least
one unprovable seam** (6 apex-supremacy, 8 seam-reach, 14 rows in all). None of that is new damage --
it is the same plan, told truthfully. Two classes, both filed rather than patched here:

- **#0515** -- the entry span is honest and the episode span beside it is not, so the chain lands an
  octave apart at their seam. That is S3, the episode path, and the staging already puts it first.
- **#0516** -- an entry line sounds above the frame's own drawn apex ceiling with no cheaper seat.

## Tests

`tests/entry_line_seats_test.py` (5) and `tests/register_entry_span_test.py` (6). Must-reject
fixtures: a line whose BOTTOM leaves the compass (the budget checks only a top); a line wider than
its compass, refused by name rather than clamped; an inverted lead, whose sounding line is the mirror
and not the subject; a lead-only span; a fixed-width window; a seat stated as the first note; a flat
ceiling on a `late_singleton` voice. `tests/register_regime_test.py` (3) carries #0517's half.
