---
id: 47
slug: final-cadence-vv-dropped-when-entry-owns-prep-zone
severity: medium
scope: planner/harmonic-grid
rules: [L010]
blocked_by: []
disposition: open
---

# The final cadence's secondary dominant (V/V) silently vanishes when an entry sits in the prep zone

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

The grid trace contains NO `V/` numeral anywhere:

```
grep -c "V/" output/x/invention_C_42.trace   ->  0
```

The piece is therefore entirely diatonic — the one bit of chromatic
enrichment the machinery can produce (the final cadence's `V/V`) never
renders. The final prep is a single plain `V`:

```
bar 29 C vi T          (entry-owned: the peroration subject statement)
bar 30 C V D prep      (should be the SECOND prep bar; the V/V was bar 29)
bar 31 C IV PD ...      (cadence approach)
```

## Root cause

`_apply_dominant_prep` (`harmonic_planner.py:516`) wants
`DOMINANT_PREP_BARS_FINAL` (2) prep bars for the final cadence: `V/V`
then `V`. It walks backwards from the bar before the cadence collecting
bars, but only while they are episode-owned:

```python
while len(zone) < prep_n and b >= 1 and owner[b][0] == "episode":
    zone.append(b); b -= 1
```

Bar 29 is owned by the peroration ENTRY (`vi T`), and entry bars are
never overridden (correct — the subject statement takes precedence). So
the loop stops with `zone == [bar 30]` only. Then:

```python
is_vv = len(zone) == 2 and j == 0
```

`len(zone)` is 1, so `is_vv` is false and bar 30 becomes a plain `V`,
not the `V/V`. The secondary dominant is the FIRST of the two prep bars
by construction, so whenever the prep zone is shortened to one bar the
V/V is exactly the bar that gets dropped. There is no trace line
recording the truncation (unlike the `dominant prep skipped` case when
zone is empty).

## Direction

A 1-bar final prep should still be allowed to carry the `V/V` rather than
defaulting to plain `V` — a single tonicising secondary dominant before
the close is idiomatic and is the piece's only chromatic colour. Decide
(ruling 7 / B2 warrant, L010):

1. When the final prep collapses to one bar, make that bar the `V/V`
   (it resolves into the cadence's own `V`): `V/V -> [IV] V -> I`.
2. Or keep plain `V` but emit a trace line so the drop is visible
   (`L2h Harmony: ... V/V dropped, prep zone is 1 bar`), matching the
   existing skip-trace contract (D003).

Option 1 restores the intended enrichment. Note the interaction with
#0046: a `V/V` prep feeding the cadence's `IV` is still a mild
retrogression (`V/V -> IV`), so the two findings are best resolved
together — `V/V -> V -> I` (dropping the approach `IV`) is the clean
target.
