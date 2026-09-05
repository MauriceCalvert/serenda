---
id: 356
slug: declared-canon-crossing-reported-as-unplanned
severity: medium
disposition: open
scope: checker.crossing
rules: [L004]
blocked_by: []
---

## Problem

`data/canon/presets/third_accompanied.yaml` and `fifth_accompanied.yaml` declare
`crossing_exempt: true` -- the L004 "intentional and marked" clause, and the whole reason those two
canons may ride one keyboard body (R-4). The flag never reaches the checker. It is read once, at
LOAD, by `canon_spec_refuse._refuse_crossings` (the R-4 refusal), is not a field of `CanonSpec`, and
dies there. The checker's exemption comes from a different place entirely.

So the pair crosses exactly as the preset says it will, and every crossing is reported as
`voice_crossing ... (unplanned crossing, L004; hand identity lost, #0015)`.

## Repro

```
compose.cmd --genre canon_third_accompanied --home-key C --seed 1000 --no-pdf
```

24 warnings, 6 of them `voice_crossing` between the two strict voices (and one `voice_unison`).
`canon_fifth_accompanied` reads 13 with 4 crossings. `canon_engine` (an octave pair, no crossing)
reads 4, and the distinct-body `canon_contrary_accompanied` reads 10 with none -- distinct bodies are
never flagged, per L004.

## The map (measured)

- The checker reads `PieceSpan.crossing_exempt` (`checker/piece_checker_faults.py:25`) at
  `piece_checker_crossing.py:131` (crossing) and `:163-164` (unison).
- The **only** writer of `crossing_exempt=True` is `driver_spans._plan_spans`, on ENTRY spans, and
  only when `plan.entries` is non-empty.
- `CanonEngineModel.build_spans` returns `PlanSpans(entries=[], ...)`, as does `CanonModel`. A canon
  plan yields `figuration@N` and `cadence@N` spans only, neither exempt. So no canon can ever be
  exempted, however its preset is written.
- `harpsichord3` binds all three voices to one `harpsichord` body, so
  `_shared_body_pair_selector` keeps every pair in scope.

## Why now

Before #0354 the keyboard pair was seated an authored octave apart and did not cross, so the flag
being inert cost nothing. #0354 seats the pair by the preset's own map -- a third or a fifth apart,
in one register, crossing -- which is the point, and it is what makes the missing wiring visible.

## Not an E010 blocker

`voice_crossing` and `voice_unison` are deliberately excluded from `TWO_VOICE_HARD_ERROR_KINDS` /
`PAIR_GATE_HARD_KINDS`, so they are warnings. All seven engine canons compose 0-error.

## The open design question (why this is a session, not a patch)

WHICH region is exempt? The strict body only, or the appended close too? Does the free bass's pair
with each strict voice inherit it (it should not -- the bass is not invertible against the pair)?
`driver_spans` hardcodes the exemption to entry spans, so the answer needs a span the canon model can
emit and a `CanonSpec` field to carry the preset's declaration into it. Files that would change:
`common/domain_canon.py` (the field), `canon/canon_spec_parse.py` (read it),
`composition_model/canon_engine_model.py` (emit the region), `driver_spans.py` (stop assuming
entries), and `docs/Tier4_Specs/piece_checker.md` + `docs/Tier1_Normative/grammar.md`.

## Also exposed

`data/genres/canon.yaml` (the shipped v1 canon) binds the two-voice `harpsichord` consort, so its
pair is shared-body too; its v1 `canon:` block cannot carry `crossing_exempt` at all. R-4 does not
fire there only because its level gap is a whole octave (`seatable`).
