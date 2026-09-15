---
id: 357
slug: close-handover-gated-on-figurations
severity: medium
disposition: implemented
scope: planner.register_driver_step
rules: [L021]
blocked_by: []
---

## Problem

The register close handover (`register_authority.md` S4.5, S5) seats a retrieved final at the frame's
own per-voice **gather target** — the corpus close register, an idiomatic drop from the body —
instead of the finding-0316 **compass-floor** seat. It was reached only on the prelude path, because
`attach_register_plan` returned early on a genre with no figuration spans:

```python
if result is None or brief.canon is not None or not plan.figurations:
    return plan                       # <- imitative genres leave HERE
...
return _stamp_close_handover(plan=plan, frame=result.frame, scoring=scoring)   # last line
```

The stamp was the function's last statement, so `not plan.figurations` skipped it. Every **imitative**
genre — invention, sinfonia, duetto — therefore kept the compass-floor seat, which places the
gesture's TOP line just above the top voice's floor and aims at nothing else. `domain_cadence.py:67`
recorded the symptom as if it were the design: *"Stamped by attach_register_plan on the prelude path;
None elsewhere"*.

**Having figuration spans has nothing to do with whether a close can be seated.** The walk-stamp needs
figurations; the handover needs only a frame. The two were coupled because the stamp sat after the
walk-stamp's guard.

## Repro (measured 2026-09-05)

`compose --genre invention --home-key C --seed 1000` (37 bars, 0 errors) — the frame draws
`gather {0: 70, 1: 47}` and the piece's body spans MIDI 33–84, yet the close sounded:

```
bar 36 beat 1.00  C4 (60)   upper        <- ten semitones below its own gather target of 70
bar 36 beat 1.00  G1 (31)   lower        <- BELOW the body's own floor of 33
bar 37 beat 1.00  C4 (60)
```

The arithmetic identifies the branch: with `gather_target` set, `_octave_shift` centres the resolving
sonority on the targets, and no whole-octave shift maps this gesture onto 60/36 under that rule —
only the legacy `ceil((top_floor - hi_low) / 12) * 12` floor-seat does. So `gather_target` reached
`render_retrieved` as `None`.

This is L021 silent degradation: the handover exists, the frame computes its targets, the trace even
prints them, and the seat quietly ignores them.

## Why it surfaced now

It is **pre-existing** and independent of the vocabulary. It became visible while re-mining for #0347:
the re-mine changes which final is drawn, and this seed's new final has a lower internal shape, so the
floor-seat put it under the body. With the old vocabulary the drawn final happened to sit high enough
that the floor-seat looked acceptable — the defect was masked by luck, not absent.

Not a frame-SPAN problem, which was the first hypothesis and is refuted by the corpus: Bach's own
two-part invention finals span **24–45 semitones** (n=7) and the offending close spans 29.

## Resolution (2026-09-05)

`_stamp_close_handover` now runs **before** the walk-stamp guard and independently of it — seating the
close is a property of having a frame, not of having figuration spans. The walk-stamp keeps its own
`not plan.figurations` guard, unchanged, and the canon's degenerate path still returns early before
both. `domain_cadence.py`'s comment is corrected in the same commit.

Measured, same seed, `invention C/1000` (37 bars, **0 errors**): the close moves from C4/G1 to
**C5 (72) / G2 (43)** — onto the frame's 70/47 targets, and clear of the body's floor of 33. 232
cadence/close/register tests pass.

**Ear-gated, and it reaches every imitative genre.** Measured close registers, before -> after:

> **Corrected 2026-09-15 (survey close-out).** The handover does NOT reach every imitative genre.
> `run_register_plan` returns `None` for a genre with no `register_slice`, and only `invention` and
> `prelude` declare one, so neither the sinfonia nor the duetto is stamped (at `5b2b18ce`, this
> finding's commit, as today). The duetto's 43–79 -> 38–69 below is therefore not this change: it
> came from the #0347 final-vocabulary re-mine that landed in the same commit and changed which final
> is drawn. Only the invention row is the handover's. The ear question about the duetto's lower close
> belongs to the two-voice close (#0347 / #0352), not to this finding.

| piece | close range before | after |
|---|---|---|
| `invention C/1000` | 48–84 | 43–74 |
| `sinfonia Am/1000` | 45–81 | 45–81 (unchanged) |
| `duetto G/1000` | 43–79 | 38–69 |

The duetto's close drops to its body floor, which is the handover behaving as specified (the corpus
close register puts the bass ~6 st below home) but is the case most worth an ear. The sinfonia is
untouched. This change is separable from #0347 and can be reverted on its own.

**Heard and approved (operator, 2026-09-15).** The survey close-out's two-voice close listen at
`ff98a95f` played both "after" rows above as they stand. The last two bars of `invention C/1000` span
43–74, and those of `duetto G/1000` span 38–69 (unhumanised `.mid`, harpsichord). Verdict:
"two_voice_close approved." The duetto's lower close was accepted by ear, so the revert path is not
needed. The same verdict passed #0352's ear gate.
