---
id: 0317
slug: suspended-pac-template-masked-resolution
severity: medium
disposition: wontfix
scope: src/cadence/cadence_render_pipeline.py, src/cadence/cadence_voice_geometry.py, src/checker/piece_checker_harmony.py, tests/cadence_renderer_test.py
rules: [D010, D012]
blocked_by: []
---

# The suspended-PAC template cadence trips the masked_resolution checker (red test on master)

`tests/cadence_renderer_test.py::check_render_suspension_is_checker_clean` asserts a rendered
suspended PAC is checker-clean. It FAILS on master @18b160d2: the checker reports a
`masked_resolution` error inside the rendered suspension. A test on the shared integration line
is red.

## Repro

```bash
python -m pytest tests/cadence_renderer_test.py::check_render_suspension_is_checker_clean -q
```

```
AssertionError: Suspended PAC must be clean, got [PieceFault(kind='masked_resolution',
  onset=Fraction(9, 1), voices=(1, 0),
  detail='G3 resolves by leap to C4 (5 st), but C4 sounds only 5 st away in another voice --
  nearer than the resolution, so the ear takes it as a cross-voice resolution (masked
  resolution)', severity='error')]
```

Confirmed PRE-EXISTING (not introduced by the 2026-08-22 retrieved-final grid fix on
`s/0314b-figure`): reverting that change and re-running the one test still fails identically.
The retrieved-final path is unrelated -- this is the degree-driven TEMPLATE renderer
(`cadence_render_pipeline` + the suspension splice in `cadence_voice_geometry._insert_suspension`).

## What to decide (root-cause, don't patch the test)

Two candidates, mutually exclusive; measure the corpus before choosing:

1. **The template is wrong.** The suspension's resolution (`G3 -> C4` by leap, with `C4`
   sounding 5 st away in another voice) genuinely reads as a masked resolution. Fix at source
   in the suspension geometry / template so the resolving voice moves by step or the collision
   voice is voiced clear (D010: the generator must not emit it).
2. **The checker over-fires on a legitimate 4-3 suspension resolution.** A prepared suspension
   resolving over a chord tone a third away may be an idiom the `masked_resolution` rule should
   exempt at the cadence (as the retrieved-final and running-final spans already are). Then the
   fix is the checker scope, not the cadence.

Bach's own suspended PACs (corpus, `analysis.io.canonical_reader`) settle it: if he writes
this exact shape freely, the checker is over-firing; if he never does, the template is wrong.

## Provenance

Surfaced 2026-08-22 during the finding-0314 crash fix while running the cadence test subset at
the gate. Filed rather than fixed inline (separate code path, needs its own corpus measurement
and a checker-vs-generator adjudication).

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
