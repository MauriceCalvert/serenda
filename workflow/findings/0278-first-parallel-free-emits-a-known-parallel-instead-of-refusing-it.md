---
id: 0278
slug: first-parallel-free-emits-a-known-parallel-instead-of-refusing-it
severity: high
disposition: open
scope: src/figuration/figuration_spun_vertical.py, src/figuration/figuration_spun_peer.py, src/figuration/figuration_spun_support.py, src/figuration/figuration_spun_suspension.py
rules: [L021, D013, D008]
blocked_by: []
---

# `_first_parallel_free` RETURNS a parallel it has just detected, instead of refusing to construct one

## Repro

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tools/compose.py --genre prelude_figural --home-key C --seed 1000 --seed 1001 --seed 1002 \
  --seed 1003 --seed 1004 --seed 1005 --seed 1006 --seed 1007 --seed 1008 --seed 1009 \
  --seed 1010 --seed 1011 --workers 4 --mechanical --no-pdf --out output/f0278
```

On `master` @ 30709c32 this emits **2 hard `parallel_perfect` faults** (seeds 1002 and 1003, both
parallel octaves at a span seam: `76/52 -> 65/41` and `74/50 -> 65/41`). They are not warnings and
they are not new to any one change — they are on the integration line today.

## The defect

`figuration_spun_vertical._first_parallel_free` is the D013 authority every spun second voice
consults. It walks the ranked candidate positions, asks the checker's own `find_pair_parallels`
whether each one adds a parallel perfect, and returns the first that does not. Its last line is:

```python
    return ranked[0]
```

Its docstring calls this "falls back to the best-ranked position if every candidate parallels
(rare; the checker then logs it and generation continues, D012/D015)".

**That is an illegal fallback.** L021 forbids degrading to avoid failure and CLAUDE.md states it as
"fallback is a sin"; D008 requires fixing at source rather than repairing downstream; D010 requires
the generator to REFUSE TO CONSTRUCT what the checker hard-rejects. This line does the exact
opposite of all three: it emits a note the function has *already proved* creates a parallel
perfect, and defers the consequence to the checker. The fault then surfaces as a hard error in the
piece report instead of being refused upstream where the constraint belongs.

It is also not a sanctioned relaxation. The genuine sanctioned relaxation in this family is
`figuration_spun_seat._support_octave`'s "no seat clears the figure, take the widest gap and SAY
so" — which is logged, is a choice among a complete candidate set, and has no non-degraded
alternative. Here there IS an alternative: widen the candidate set so it cannot empty.

## Why "rare" is wrong

The candidate set is built by `figuration_spun_peer._ranked_peer_positions` and is narrow by
construction: positions within a 6th of the previous note (`_PEER_MAX_STEP = 5`), within an octave
of the register seat (`_PEER_BAND = 7`), inside the instrument compass, and strictly on the peer's
own side of the figure's whole-bar extreme. Under a sustaining peer at half the figure's currency,
or under a peer attacking on every figure onset, that set empties often enough to be a routine
outcome rather than an edge case.

Measured on the 12-seed `prelude_figural` C sweep (campaign section 5.24):

| peer configuration | hard faults |
|---|---|
| shipped fixed 1/8 grid, symmetric swap | 2 (master's own) |
| grid bounded by the figure, asymmetric swap, busy shape 1 bar in 7 | 1 |
| busy shape 1 bar in 4 (note-against-note on slow-figure bars) | 3 |
| peer takes the figure's own onsets (full rhythmic unison) | 3 |

Every increase in the density of coincident attacks adds a parallel octave. That is the signature of
an emptying candidate set, not of a texture choice.

## What it blocks

**Bach's "equal" bar.** Section 5.24 measured that 13.6% of his two-voice clavier bars carry the
same note count in both voices (per-piece median 0.094, p10 0.000, p90 0.320, overdispersion 11.35 —
so a per-piece draw, not a rate), and that **52.0% of those bars are in full rhythmic unison**
(1,966 equal bars; pooled onset coincidence 0.7377; per-bar median 1.0000). The class is corpus-real
and its realisation is corpus-real. The per-piece draw was written and measured against this
mechanism and **withdrawn**, because rhythmic unison is first-species counterpoint — every vertical
exposed, no passing notes to hide the motion — and that is precisely the density at which this
fallback fires.

The engine's texture consequently sits at an `equal` share of 0.233 against Bach's 0.136, and the
peer's seven-bar shape schedule is **a floor around this defect rather than a musical result** — one
busy bar in seven costs no parallel where one in four costs one. That schedule is documented in
`figuration_spun_peer` as provisional and must be re-derived once this is fixed, not kept.

It will also be met head-on by the mined `conversation`-table peer scheduling being built on
`s/invgram2`, which draws the peer's bar rhythm from a corpus conditional and can therefore land on
a busy class at any density.

## The fix, and what it must NOT be

The candidate set must be unable to empty, so the return is always a real choice:

* widen or tier the candidate window when the parallel-free set is empty — e.g. relax
  `_PEER_MAX_STEP` before relaxing D013, since a wider leap is a lesser fault than a parallel
  perfect and the physical-leap bound is a separate, explicit gate;
* or admit the figure's own side-clearance as a ranked preference at that point rather than a
  filter (`clears_the_figure` is already documented as "a PREFERENCE everywhere it is consulted --
  ranked, never a filter", and `on_own_side` is the harder L004 constraint that must stay);
* or refuse the BAR upstream and re-seat, which is the D010 shape.

What it must not be: deleting the check, weakening `find_pair_parallels`, or keeping the fallback
and suppressing the fault. The three red tests this family already carries
(`spun_applied_dominant_test`, `check_prelude_arch_spin_does_not_repeat_bars_verbatim`) are not to
be touched by this work.

## Why its own session

It is a contrapuntal-capability change to the shared D013 authority that all four spun second voices
consult (`spun_gesture`'s held support, `spun_dialogue`'s moving peer, `spun_parallel`'s shadow,
`spun_suspension`'s support), so its blast radius is every spun genre and its gate is an audition,
not a metric. Folding it into a texture-scheduling change would make both unreviewable — which is
what the 2026-08-03 issue-triage ruling forbids.
