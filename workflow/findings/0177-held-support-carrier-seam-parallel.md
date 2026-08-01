---
id: 0177
slug: held-support-carrier-seam-parallel
severity: low
disposition: implemented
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

# A held-support spun span can plane into a parallel perfect across a BAR boundary (and therefore also across a span seam)

> **RE-SCOPED 2026-07-31.** The title said "across a carrier-swap seam". That framing is
> WRONG and it is load-bearing: the live faults are one BAR apart, INSIDE spans, and the
> span-seam-only fix (candidate 1 below) provably catches **none** of them. The bar-wide
> blind spot SUBSUMES the span seam. See the re-measurement at the end.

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

## Re-measured 2026-07-31 -- the header is right that the repro is dead, and wrong about the mechanism

**(a) The named repro IS clean.** `prelude_fortspinnung 3331/Em --bars 30` yields
`faults=[]`; this finding's own `assert any(f.kind == 'parallel_perfect' ...)` does not
fire. The 2026-07-20 header stands.

**(b) The fault class is LIVE, at error severity.** In a 60-point sweep (10 seeds x 6 keys,
`total_bars=30`) **six** combinations produce `parallel_perfect`: (777,C), (42,Am),
(2024,Am), (42,Em), (2024,D), (777,D). For example:

```
777/C  voices=(0,1) sev=error  parallel fifths 319/16->20: 67/48 -> 69/50
42/Am  voices=(0,1) sev=error  parallel fifths 223/16->14: 73/54 -> 78/59
```

**(c) None of them is at a carrier-swap seam.** Every one sits INSIDE a `spun_suspension`
span, at a BAR boundary: 777/C bar 21 inside span (19,21); 42/Am bar 15 inside (14,15);
2024/Am bar 21 inside (19,21); 42/Em bar 15 inside (14,15); 777/D bar 21 inside (19,21).

Proof at source: `figuration_spun_cell.py:398` and `figuration_spun_suspension.py:93` both
open with `notes: list[RawNote] = []` **per bar**, and both then call
`_first_parallel_free(..., prev_notes=notes, fig_objs=fig_objs, ...)` where `fig_objs` is
built from the CURRENT bar's `fig_notes` alone. `spin_bar_support` / `spin_bar_suspension`
have no parameter that could carry the previous bar's notes -- `prev_pos` is a bare position
used only for the voice-led tiebreak. So `find_pair_parallels` is **never shown a cross-bar
pair**, at a seam or anywhere else.

### Consequence for the fix

**Fix candidate 1 (cross-span veto) is not enough** -- it would catch zero of the six. The
correct fix is candidate 2 generalised from the span seam to the BAR seam: give
`spin_bar_support` and `spin_bar_suspension` the previous bar's closing figure and support
tails, and SEED the accumulator with them instead of resetting, so `_first_parallel_free`
sees the cross-bar pair. Reuse `realize_seam.py`'s `_SEAM_TAIL` length rather than retyping
the literal (L017). That subsumes the span seam, so it also delivers what candidate 1 was
for.

Severity stays low only because the finding thought it latent; on this evidence it is a live
error-severity fault on 6 of 60 seed/key combinations. Raise it when the coupled change of
[[0175]] is scheduled -- it is step 2 of that one change, and [[0175]]'s carry must not ship
without it (that pairing is why the earlier cross-span attempt was reverted for
`exposed_second` faults).

## BUILT and MEASURED 2026-08-01 -- the veto lands; it answers 2 of the 6, and the other 4 are three different defects

The bar-boundary veto is implemented: `spin_bar_support` and `spin_bar_suspension` take the
previous bar's closing figure/support tails and SEED the accumulator instead of resetting it,
so `find_pair_parallels` is finally shown a cross-bar pair. A frozen `SpunCarry` threads it
span-to-span, mirroring `realizer/realize_seam.py` with its `_SEAM_TAIL` hoisted rather than
retyped (L017).

**60-point sweep, before and after, run in ONE checkout** with the carry neutralised for the
baseline (and the neutralised run reproduced the untouched tree's numbers exactly, which
validates the neutraliser):

| | before | after |
|---|---|---|
| `parallel_perfect` | 6 | **4** |
| `physical_leap` | 13 | 13 |
| `exposed_second` (warning) | 24 | **24** |
| worst voice-0 leap | 27 st | 27 st |

**Exactly two pieces of 60 changed at all, and both strictly improved** (`777/C`, `777/D`).
Crucially `exposed_second` is UNCHANGED -- the failure mode that caused the earlier cross-span
attempt to be reverted does not appear, which is what the pairing with [[0175]] was for.

### The other four are not this defect

Instrumenting every `_first_parallel_free` call at the faulting onsets, rather than adjusting
anything:

* `42/Am` and `42/Em` -- created by the grid SPELLER **after** the veto runs. The veto sees raw
  72/54 (a tritone); the checker sees spelled 73/54 (a fifth). **No pre-spelling veto can ever
  see these**, by the #0008 seam convention that `find_pair_parallels`' own docstring states.
* `2024/Am` -- only two support candidates survive the clear/compass filter and BOTH parallel.
  The veto correctly reports that nothing clean exists: a draw-time feasibility problem (L021),
  not a veto gap.
* `2024/D` -- at the figuration -> cadence seam, outside the spun engine altogether.

Each is recorded in the test, in `base_recipes.yaml` and in the log rather than left to be
rediscovered.

### Landing is blocked on THREE M008 splits, not on the ear

10 new checks pass, including a reject fixture asserting the UNSEEDED veto still takes the
parallel so the seeded test cannot pass vacuously; 110 figuration/seam and 90
device-schedule/prelude checks green. But `figuration_spun_cell.py` (201 statements),
`device_schedule_model.py` (169) and `figuration_spun_gesture.py` (97) are all post-cutoff and
already far over the M008 cap, and the pre-commit hook lints every staged file. Landing this
therefore requires splitting three modules of the composition engine first -- real work with
real behaviour risk, and not something to fold into this change.

### The built change is preserved, not discarded

Reverted from the branch rather than committed, because the pre-commit hook lints every staged
file and the three modules above are far over the cap. It is kept whole so re-applying it is a
patch, not a rebuild:

```
<scratchpad>/seam/seam_veto.patch              the src/ + data/ diff
<scratchpad>/seam/figuration_spun_carry.py     the new module
<scratchpad>/seam/spun_seam_carry_test.py      the 10 checks
```

Order to land it: split `figuration_spun_cell.py`, `device_schedule_model.py` and
`figuration_spun_gesture.py` under M008 first -- each on a real seam, as
[#0208](0208-canonical-code-comments-cite-retired-section-form.md) and
[#0176](0176-fortspinnung-module-m008-split.md) did -- then apply the patch. The measurement
above stands whatever order it lands in: it was taken as a before/after A/B in ONE checkout
with a validated neutraliser.

**Severity should rise to medium** on this evidence -- it is a live error-severity fault on 4
of 60 seed/key combinations even after the veto, and the residue is three named defects rather
than this one.

## Resolution

### LANDED 2026-08-01 -- the three M008 splits were done, and the veto is in

The blocker recorded above is cleared. All three modules split on real seams first, then the
patch re-applied to wherever each function now lives.

**The splits are proven behaviour-neutral** by a THREE-run A/B of the same 60-point sweep, in
one checkout:

| run | `parallel_perfect` | `physical_leap` | `exposed_second` (warn) |
|---|---|---|---|
| HEAD baseline | 6 | 13 | 24 |
| after the SPLITS | **6** | 13 | 24 |
| after the SEAM VETO | **4** | 13 | 24 |

The middle row is the load-bearing one: the splits moved nothing, so the -2 belongs to the veto
and to nothing else. `cross_relation` (11) and `unprepared_dissonance` (31) were identical in
all three runs too.

| module | was | now |
|---|---|---|
| `figuration_spun_cell.py` | 201 | 53, + `_rosalia` (36), `_vertical` (23), `_support` (33), `_peer` (56) |
| `device_schedule_model.py` | 167 | 66, + `_geometry` (71), `_texture` (16), `_tree` (15) |
| `figuration_spun_gesture.py` | 96 | 35, + `_seat` (34), `_bar` (28) |

The seams are the engine's own: cell TILED vs cell MARCHED (the fork `_bar_fig_notes` already
dispatches on); the HELD drone vs the MOVING counter-line; WHERE the lines sit vs WHICH octave
one bar lands in; the pipeline's seams vs the deterministic geometry every seam re-derives.
`figuration_spun_vertical` is the third module for the names both halves needed -- neither
sibling imports the other, so no cycle.

lawcheck exits 0 over all 32 changed files, and again under `SERENDA_LAWCHECK_NEW="src/;tests/"`,
which forces M008/M006 down the post-cutoff branch so the new modules are judged on their own
merits rather than falling open on a file git cannot date.

Three things the split surfaced: a DEAD import in `figuration_spun_cell`
(`_nearest_chord_tone`, plus a docstring sentence asserting it was reused) which is what made
the shrunk module a true leaf; `_ROTATION_OFFSETS` and `_SUPPORT_OFFSETS` both spelled `(0,2,4)`
-- one concept twice, which would have become a cross-file L002 duplicate had they been split
apart; and a `build_spans` parameter literally named `key_journey` that would have shadowed the
geometry function of the same name at the one call site.

### What this finding does NOT close

The four surviving `parallel_perfect` faults are three different defects, each at a different
layer, and each is named in the code rather than left to be rediscovered: `42/Am` and `42/Em`
are created by the grid SPELLER after the veto runs (raw tritone, spelled fifth -- no
pre-spelling veto can ever see them, per the #0008 seam convention); `2024/Am` has no clean
support candidate at all (draw-time feasibility, L021); `2024/D` is at the figuration -> cadence
seam, outside the spun engine.
