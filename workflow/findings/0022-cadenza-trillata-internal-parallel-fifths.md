---
id: 22
slug: cadenza-trillata-internal-parallel-fifths
severity: high
disposition: implemented
scope: data/cadences, cadence
rules: [D013, A003, D008]
blocked_by: []
---

# cadenza_trillata carries parallel fifths by construction

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/n6_diag
# invention_C_42: 31.3 [error] parallel_perfect 243/8->61/2: 72/41 -> 74/43
```

Five of the seven criterion-2 errors in the post-N5 batch (C_42 31.3,
C_7 31.3, C_13 32.3, Am_99 29.3, Am_2026 30.3) are this one defect.
All five final closes are hot enough to stamp `cadenza_trillata`
(CADENCE_TRILLATA_MIN_TENSION), and the stamp itself contains the
parallel: template sixteenths 4-5 put soprano degree 1 over bass
degree 4, then soprano 2 over bass 5 — fifth-class verticals with
both voices stepping up. Interval class is octave-invariant, so NO
octave assignment can rescue it; the fault is in the degree data.

The v1_5_plan item 5 design notes (written during N5 scoping)
mischaracterised these five as X->cadence SEAM parallels — "the
pre-final section ends on a compound-fifth-class vertical (72/41) and
the stamp opens a step higher (74/43)". The artifacts say otherwise:
both verticals lie INSIDE the cadence window (e.g. C_42 section
[30,32), parallel at 30.375->30.5 = template positions .375->.5). A
seam contract cannot fix a stamp-internal parallel; the data must.

## Why it survived since v1.1

`template_for` stamps trillata only on hot FINAL closes; until the
v1.4/v1.5 tension and budget moves, finals mostly stamped the (clean)
cadenza_composta. No validator ever walked the template data itself —
"a validator that has never failed proves nothing".

## Resolution

`data/cadences/templates.yaml`: the trillata bass drops its fourth
sixteenth; degrees [1,7,5,4,5,5,1] / durations [8th,8th,8th,8th,
half,quarter,dotted-half] become [1,7,5,5,5,1] / [8th,8th,quarter,
half,quarter,dotted-half]. The bass now holds the dominant under the
soprano's 7-1-2 turn — the historical trillata shape (static dominant
under the trill). The soprano's degree-1 sixteenth becomes a stepwise
passing fourth over the held 5 (weak position, step-approached and
step-left, R015-legitimate). Verticals: 3/1, 2/7, 7/5, 1/5, 2/5,
7/5(+suspension), 1/1 — no consecutive same-class perfects, all
strong beats consonant. The suspension hook is untouched (last
degree-5 bass note still at template offset 1.0).

Validator added (cadence_renderer_test.py): every template x metre in
the live YAML renders and must produce zero parallel_perfect faults,
with and without a suspension, in major and minor; falsifiability
proven by a fixture carrying the OLD trillata bass, which the same
walk must reject.
