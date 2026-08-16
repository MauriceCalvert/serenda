## 2026-08-16 (07:58) — prelude_arch ported onto the VM -- structurally verified, NOT fit to audition (D4 falsified, #0305 filed)

Ported the WTC 846 phase-bank Form back onto the VM (vm_migration.md S5.6b/c/d). The
model is reachable, composes, and every structural claim it was restored for is verified
on the trace. It is NOT fit to audition, on two independent counts, and both are written
up rather than repaired.

## What landed

- `src/composition_model/prelude_arch.py` -- the phase-bank PLAN restored intact
  (HEAD -> SPIN x2 carrier-swapped -> GATHER -> PEDAL), its RENDER seam moved onto
  `realizer.realize_span`. The budget figure engine is NOT restored (A002 / T10 stand).
- The four dead dependencies: `render_figuration` -> `realize_span`;
  `draw_pedal_scale_bars` -> dropped (the VM pedal route never reads `pedal_scale_bars`);
  `choose_head` -> `device_schedule_cells.draw_cell` (`cell_source: mined`);
  `VALID_FIGURE_FAMILIES` -> dropped with the injectable `spun_family` knob it guarded.
- `src/composition_model/mined_recipe_source.py` -- the recipe source (overlay path, #0292
  attribution assert, cache) extracted out of `device_schedule_vm_route` so both VM Forms
  share ONE loader, one cache, one assert.
- Wiring: `MODELS` row, `legality.yaml` (`forms:` entry + the prelude occasion's
  `legal_forms`), `data/genres/prelude_arch.yaml`, `_LENGTH_DEBT_MODELS` + Form bar
  geometry (floor DERIVED from the phase budgets as `constants_prelude.ARCH_MIN_BODY_BARS`).
- `tests/prelude_arch_test.py` (new, 14 checks incl. falsifications), plus the gate and
  overlay tests updated. 31 passed. `validate.py` OK. lawcheck clean on every changed module.

## The trap, settled in writing BEFORE coding (S5.6b D2/D3)

`brief.realizer` IS needed. Since T10 excised the budget engine it selects between no
alternatives -- it has stopped being a routing switch and become the genre's DECLARATION
of which engine composes its body, and that declaration is the only thing that arms
#0292's refusal at brief resolution. A Form reaching `realize_span` without it composes on
whatever overlay resolves, unasked. So the genre declares `realizer: vm` and the model
asserts it.

That exposed a latent defect in the gate: it compared `attribution.genre` against
`brief.genre`, which is the preset FILENAME (`vector_resolver` sets it from
`vectors.preset`), while the mine's stamp names the slice's OCCASION. They coincide for
every VM genre shipped before now. The comparator moved to `brief.occasion` at both sites
-- inert for every existing genre, and it still refuses a dance that declares the prelude
slice.

## Verified on the trace / in the notes (seed 1000, C, 35 bars, 580 notes)

Phase bank stated; SPIN roots 4-7-3-6-2 running straight THROUGH the carrier swap; tonic
and dominant withheld for all 24 spin bars; one terminal PAC; both pedal phases carrying
`F.arpeggio`.

## Why it is not fit to audition

BOB: "No. Not fit to be played to anyone... I can account for the entire piece with eleven
bars of material and a photocopier." Every claim he made was checked and holds.

1. **#0305 (filed, high, shared VM code, NOT this Form's).** `F.arpeggio` over a HELD pedal
   is a two-tone oscillation: `chord_ladder_pos` excludes the chord root (D4, operator-ruled,
   "the bass states it, 83.3% of spans"), which on a triad leaves 2 rungs, so
   `span_rungs = 2 * rungs_per_octave` is 4 and the bar's figure is a closed 4-pitch cycle.
   Over a walking bass those pitches change every bar; over a held pedal the chord is static
   AND the bass states the root once then holds it, so both halves of D4's premise fail at
   once. Any triad pedal span >= 2 bars literal-repeats arithmetically. `device_schedule`'s
   `D.pedal` takes the identical path -- it stayed invisible because that walk draws pedals
   rarely and briefly.

2. **D4 of my own design decision, FALSIFIED (S5.6d).** Restoring `_tiled(STATIONS_SPIN)`
   gives period 5; with an invariant cell, a single key and a register keyed to the root,
   bars five apart are byte-identical. Thirteen verbatim bar pairs. I reasoned from the
   campaign's stated objection (the fifth RATE) and missed the tiling's SECOND property,
   exact periodicity, which `plan_grammar_progression` never had. The declared-circle
   exemption covers the rate; it does not cover the period.

   **The checker reported none of the thirteen** -- `literal_repeat` scans for adjacent
   loops and these are five bars apart. Only the ear caught it.

Not repaired: a falsified prediction is a full stop whose cure is understanding, and the
four candidate resolutions (`spun_develop` rosalia / a register arch / tonicisation via
applied_dominants+quality+pivot_seams / a longer circle) each make a different piece and
trade against the declared fifths the restore was asked for. That is the operator's call.

Awaiting operator decision; nothing committed.
