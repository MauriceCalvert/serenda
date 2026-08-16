## 2026-08-16 (08:46) — Experiment disposition -- yield kept (#0305, #0306, the #0292 comparator fix), apparatus dropped

Operator ruling: this was an EXPERIMENT, so commit the yield and not the apparatus. Amends
the disposition recorded in the two entries above (which describe what was BUILT; this
records what was KEPT).

## Kept

- `#0305` -- F.arpeggio over a held pedal is a two-tone oscillation (shared VM code; hits
  device_schedule's D.pedal identically).
- `#0306` -- the cell mine measures from the first NOTE, not the bar line, so a voice that
  rests at the barline loses its leading rest. BWV 846's own figure is stored as a 12-note
  7/8 blob and disqualified by `_fits_metre`, when it is really a 6-note statement of span
  1/2 that tiles 4/4 twice. Six cells affected, both readings of the canonical figure among
  them. This is the session's most valuable result and it was found by the operator's ear:
  "the bass is just minims, like bach, but the soprano has no resemblance whatsoever."
- The #0292 comparator fix: the gate compared the mine's stamp against `brief.genre`, which
  is the preset FILENAME (`vector_resolver` sets it from `vectors.preset`), where the stamp
  names the slice's OCCASION. Moved to `brief.occasion` at both sites (brief_mined_gate,
  device_schedule_vm_route._mined_recipes) + `grammar_attribution.describes`. INERT for every
  shipped genre -- preset == occasion for all of them -- and verified so: `--genre prelude
  --home-key C --seed 1000` composes 40 bars / 943 notes / 19 errors, identical to the
  pre-change baseline.
- The 846 difference measurements + the literal-repeat correction (vm_migration S5.6c-f).

## Dropped, deliberately

`prelude_arch.py`, `data/genres/prelude_arch.yaml`, its `MODELS` row, its `legality.yaml`
entries, its `formal_planner` bar geometry, `tests/prelude_arch_test.py`, the
`constants_prelude.ARCH_MIN_BODY_BARS` derivation, the `CELL_RNG_SALT` publicisation, and
the `mined_recipe_source` extraction (which existed only so a SECOND VM Form could not
duplicate the #0292 assert -- with one caller again it is dead structure).

Landing them would put a Form in the roster that composes something not fit to play, with
no present consumer and two open blockers (#0305, #0306) in front of it. Rebuild cost is
`git show eef62753^:src/composition_model/prelude_arch.py` plus vm_migration S5.6b D1-D4,
which is why those decisions are written out in full rather than summarised.

## Note for whoever picks this up

The lever was re-ranked twice by evidence and the final answer is #0306, not the two I
proposed earlier. Do not reach for `spun_develop` or an idiom-aware cell draw first: fix the
mine, re-mine, re-promote, and the Form can draw 846's own figure -- which is the only
version of this experiment worth re-running.
