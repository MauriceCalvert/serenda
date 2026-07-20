---
id: 0177
slug: held-support-carrier-seam-parallel
severity: low
disposition: open
scope: src/composition_model/device_schedule_model.py, src/figuration/figuration_spun_cell.py
rules: [D013]
blocked_by: []
---

> **Update 2026-07-20 — no live repro; latent.** The per-span auto-texture
> (`_auto_texture_sequences`) keeps V/V-free sequences on the parallel-clean parallel-sixth idiom and
> upgrades only the FEW V/V-bearing spans to a held support, and the applied-dominant pass now skips
> dialogue spans, so the `3331/Em` repro below is CLEAN — every test seed (1007/C, 3331/Em, 1005/Am,
> 1007/Am) composes clean. The architectural gap (no cross-span parallel veto in the legacy render path)
> is unchanged and could still surface on a seed where a held-support span abuts a carrier swap; kept
> open at low severity until such a seed is found or the seam-veto (fix 1) lands.

# A held-support spun span can plane into a parallel perfect across a carrier-swap seam (develop-heavy seeds)

Surfaced 2026-07-20 by the applied-dominant work. The applied-dominant V/V (grid) must sit on the
descending-fifths **sequence**, and its raised leading tone forces that sequence onto a **held-support**
figure family (`spun_suspension`) — the locked parallel-sixth shadow (`spun_parallel`) cannot carry the
raised third without a false relation (R014), so it was replaced. The held support consults the shared
`find_pair_parallels` authority (`figuration_spun_cell._first_parallel_free`) to veto parallels **within
its span**, but the legacy `device_schedule` render path (`render_body` -> `render_figuration`) renders
each span **independently**: there is NO cross-span parallel veto (only the VM route's `SpanCarry` has
one, and no genre enables `realizer: vm`). At a **carrier-swap seam** the two voices additionally switch
register roles (figure high<->low), so the boundary vertical is between lines the in-span veto never
compared. The parallel-sixth idiom avoided this by construction (a locked diatonic 6th is never a
perfect); a held support does not.

The primary audition seed (`1007/C`) and `1005/Am`, `1007/Am` are clean; the defect shows on
develop-heavy seeds where a carrier swap abuts a wide-register bar.

## Repro

```
prelude_fortspinnung seed 3331 / home_key Em --bars 30
# -> parallel_perfect at the carrier-swap seam bar 14->15 (voices 0,1): interval class 0 (octaves)
#    in similar motion, 67/43 -> 83/47. (On master this same seam threw a physical_leap instead; the
#    seam is a pre-existing hard spot, not a regression -- fault COUNT is unchanged 2->2.)
r = compose({'genre':'prelude_fortspinnung','seed':3331,'home_key':'Em'}, total_bars=30)
assert any(f.kind == 'parallel_perfect' for f in r.faults)   # currently fires
```

## Fix (candidates)

1. **Cross-span parallel veto in the legacy path** (canonical): thread a `SpanCarry`-style closing-notes
   carry through `render_body` -> `render_figuration` for the spun families, so a span's opening is
   `find_pair_parallels`-vetoed against the prior span's close — the exact mechanism the VM route already
   has (`realizer/realize_seam.py`), lifted to the legacy path (L017: one parallel authority). At a
   carrier swap the carry must map by ROLE (runner/holder), not voice index.
2. Make the held support **seam-aware** at the first strong beat of a span (veto against the previous
   span's last figure/support notes), a lighter local version of 1.
3. Restore a parallel-clean realisation of the suspension chain on the sequence (agent D's EMBEDDED
   re-struck 7th in the figure, both voices moving) so the sequence need not use a drone support at all.

Ear-gated where it changes the seam texture. Related: [[0175]] (the figure-register thread touches the
same seams), and the base_recipes note documenting the trade.
