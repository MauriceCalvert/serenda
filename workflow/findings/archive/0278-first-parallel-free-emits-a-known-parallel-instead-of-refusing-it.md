---
id: 0278
slug: first-parallel-free-emits-a-known-parallel-instead-of-refusing-it
severity: high
disposition: implemented
scope: src/realizer/spun_vertical.py, src/realizer/spun_peer.py, src/realizer/spun_support.py, src/realizer/spun_suspension.py
rules: [L021, D013, D008]
blocked_by: []
---

# `_first_parallel_free` RETURNS a parallel it has just detected, instead of refusing to construct one

## Repro

`prelude_figural` is GONE (VM migration). The spun engine is now reached under the VM: a `F.subject`
span delegates whole to `render_spun_span` (`realize_span.spun_span_notes`), so `--genre prelude`
(which resolves `realizer: vm`) exercises `spin_bar_peer` / `_first_parallel_free` on its subject
spans. The pure-legacy route is excised (`--realizer legacy` on a `device_schedule` genre now
hard-stops: "the budget figure engine is excised (T10)").

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tools/compose.py --genre prelude --home-key Dm --seed 1005 --mechanical --no-pdf --out output/f0278
```

**Note on observability (2026-08-14):** at the shipped 1-in-7 peer schedule the `_first_parallel_free`
emptying-set path is *deliberately unreachable* (the schedule is a measured floor around exactly this
defect). The `parallel_perfect` faults that DO surface on the live `prelude` genre come from a
different engine (`realize_emit` VM within-span) and from cross-span **seam** pairs the peer's
within-bar veto never checks (the peer passes no `seed_objs`) — neither is the #0278 emptying-set
mechanism. The defect below is therefore demonstrated in isolation (see Resolution), not by a
surfaced fault count on the default schedule.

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

## Resolution (2026-08-14, disposition stays `open`)

**Fix route: (a) widen the peer candidate generation, and delete the illegal fallback.**

* `spun_peer._ranked_peer_positions` no longer hard-caps candidates to a 6th (`_PEER_MAX_STEP`) of the
  previous note. It now generates the **whole register band** (`_PEER_BAND`, an octave either side of
  the seat) on the peer's own side, and the near-a-6th window becomes a ranked **tier** — the
  outermost key in `key()` (`tier = 0 if step <= _PEER_MAX_STEP else 1`). Tier-0 is exactly the old
  candidate set in exactly the old order, so a near parallel-free choice is still chosen byte-for-byte;
  the wider band positions are a tail the walk reaches only when every near candidate would parallel.
* `spun_vertical._first_parallel_free` replaces `return ranked[0]` with a **hard-stop `assert`** carrying
  a named, actionable message (widen the generator / re-seat). It can no longer emit a note it has just
  proved makes a parallel perfect (L021/D008/D010). The shared authority is untouched; `clears_the_figure`
  stays the ranked preference it already was; `on_own_side` (L004) stays the hard filter. The support /
  suspension callers already search every chord-tone octave, so their set is wide by construction too.

**Isolation proof (compose is not a suite; probed via `python -c` on the two functions):**
`_ranked_peer_positions` returns 14 band-spanning candidates, near-first, max step 7 > old cap 5;
`_first_parallel_free([50,51],…)` skips the proven parallel octave (50) and returns 51; and
`_first_parallel_free([50],…)` (every candidate parallels) **raises** instead of emitting. Captured as
three new falsifiable fixtures in `tests/spun_peer_test.py`
(`check_first_parallel_free_hard_stops_instead_of_emitting_a_known_parallel`,
`…reaches_a_free_candidate_beyond_the_near_window`,
`check_peer_candidates_span_the_whole_band_not_just_a_sixth_of_prev`).

**Before/after fault counts** — genre `prelude` (vm), fixed set {Dm, C, G} × {1005, 1006, 1009},
`--mechanical`:

| | before | after |
|---|---|---|
| hard `parallel_perfect` | 3 | 3 |
| all nine `.note` files | — | **byte-identical to before** |
| new fault class | — | none |

The count is **unchanged and that is expected**: all three residual parallels are *not* the #0278
mechanism (Dm/1006 is `realize_emit` VM within-span; Dm/1005 & Dm/1009 are cross-span **seam** pairs
the peer's within-bar veto never sees — the peer passes no `seed_objs`). A wider vm sweep (12 composes
across C/Dm/G/Em) confirms **zero** `_first_parallel_free` asserts, **zero** new `physical_leap`, and no
new fault class. The fix removes a *latent* illegal fallback and is correct by construction; its audible
value only appears once the peer is driven to first-species density, which the shipped schedule
suppresses on purpose.

**Floor constants — REQUIRED FOLLOW-UP, not done here.** `spun_peer._PEER_CURRENCY_RATIO` (=1) and the
seven-bar `_PEER_SHAPE_CYCLE` are documented as floors *around this defect*, to be re-derived once the
candidate set cannot empty. That precondition is now met, but re-deriving them (ratio→2, busier shape
schedule) is an **ear-gated texture change** (doubles peer sustain, changes the `equal`-bar share) that
needs its own audition and is out of this session's safe scope. Left unchanged; flagged here and in the
module comments.

**Disposition: `implemented` (2026-08-14, revised from the sub-agent's `open`).** The CITED defect —
the illegal `return ranked[0]` fallback emitting a note it proved parallels (L021 "fallback is a sin",
D008) — is fixed AT SOURCE: it is now a named hard-stop, and the finding's own reject property (refuse,
never emit a known parallel) holds, isolation-proven. Nothing audible changed (byte-identical), so no
ear gate is required for the fix itself. The two reasons an earlier draft kept this open are about the
BENEFIT being latent, not the defect being unfixed: (1) fault counts are unchanged because the emptying-
set path is unreachable at the shipped schedule — there is nothing there to improve, by design; (2) the
only ear-gated work left is the SEPARATE enhancement of re-deriving the floor constants
(`_PEER_CURRENCY_RATIO`, `_PEER_SHAPE_CYCLE`) to actually exercise the now-safe capability. That
enhancement is logged to `workflow/todo.md` and is not part of this defect's fix.
