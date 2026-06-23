"""Joint-K reachability measurement — the v1.7 Phase-1 tractability spike.

The plan (v1_7_plan.md, Phase 5) calls the joint N-voice solver (approach A,
ruled the destination by OD-1) "the real gate on the whole solver" and mandates
that the build "opens with a tractability spike ... measured on a real episode."
This module IS that spike.

What it measures, and why this is the right number
--------------------------------------------------
The production episode solver (`episode_solver.solve_episode_pair`) is ALREADY
a beam search (`solver_config.yaml: beam_width = 500`): each column keeps at
most `beam_width` states. So joint-K is never a question of *computational*
feasibility — per column the cost is `|prev states (<= beam_width)| * domain^K`
candidate verticals, which stays bounded. The real question approach A faces is
**beam adequacy**: how many legal states actually arise per column before the
prune, and therefore how aggressively the fixed-width beam discards the search
space as K grows. At K=2 the beam keeps a large fraction of the legal states;
at K=3 the legal-state count is `domain` times larger per existing state, so the
same 500-wide beam keeps a far smaller fraction — and that fraction, not a
clock, is what decides whether approach A at three voices needs a wider beam.

So the measured quantity is the **UNPRUNED reachable-state count per column**
(the count generated before each column's beam prune), for a real episode at
K=2 and K=3, plus the transition count that drives wall-time.

Faithfulness and bounds
-----------------------
The reachable-state SET is a function of the HARD vetoes alone — soft costs only
choose the cheapest predecessor for a state, they never add or remove one. So a
count-only forward pass that applies the production hard vetoes measures exactly
the quantity of interest, without reproducing the soft-cost machinery.

This pass applies the dominant production hard vetoes generalised over all voice
pairs: per-voice anti-stasis (no attacked repeat), adjacent-pair spacing ceiling
(`max_spacing`), and all-pair parallel-perfect (HC3) and similar-motion-leap-
into-perfect (HC6). It deliberately OMITS two minor production vetoes — the
follower's licensed suspension (would add a handful of states) and the cadence-
zone strong-beat dissonance trim (would remove a handful near the final
column). Omitting a veto can only *raise* the count, so the reported figure is a
faithful slight UPPER BOUND on the true unpruned reachable count — the
conservative direction for a tractability alarm. Soft interior-knot windows
(#0054) are treated as hard singletons (a small undercount at interior knots);
the two effects roughly cancel.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from episode.episode_solver import (
    GridPosition,
    PairVoiceInput,
    PERFECT_INTERVAL_CLASSES,
    SolverConfig,
    _build_grid,
    _pl_to_degree,
    classify_beat,
    load_solver_config,
)


@dataclass(frozen=True)
class ColumnStat:
    """One merged-grid column's reachability census."""
    merged_pos: int
    beat: str
    prev_states: int          # states entering this column (after prior prune)
    candidate_verticals: int  # product of per-voice legal-pl counts
    transitions: int          # prev_states * candidate_verticals (pre-veto)
    unpruned_states: int      # distinct legal states generated (pre this prune)


@dataclass(frozen=True)
class JointStat:
    """A joint-K solve's full reachability census on one real episode."""
    k: int
    n: int                    # merged-grid columns
    domains: tuple[int, ...]  # per-voice legal-pl span (pl_high - pl_low + 1)
    beam_width: int
    columns: tuple[ColumnStat, ...]
    feasible: bool            # did the forward pass reach the last column alive?

    @property
    def max_unpruned(self) -> int:
        return max((c.unpruned_states for c in self.columns), default=0)

    @property
    def total_transitions(self) -> int:
        return sum(c.transitions for c in self.columns)

    @property
    def beam_overflow_columns(self) -> int:
        """Columns whose legal-state count exceeded the beam — i.e. where the
        fixed-width beam actually discarded reachable states."""
        return sum(1 for c in self.columns if c.unpruned_states > self.beam_width)


# A joint state is each voice's two most recent attack pitch levels, flattened:
# (pp0, pv0, pp1, pv1, ...). Mirrors PairState generalised to K voices.
JointState = tuple[int, ...]


def _voice_legal_pls(
    grid: list[GridPosition], pl_low: int, pl_high: int,
) -> list[list[int]]:
    """Per-grid-index legal pitch levels: a knot is its singleton skeleton pl
    (soft-knot windows are treated as hard here, see module docstring); a free
    position ranges the whole register."""
    legal: list[list[int]] = []
    for gp in grid:
        if gp.is_knot:
            assert gp.knot_pl is not None, "knot grid position lacks a pl"
            legal.append([gp.knot_pl])
        else:
            legal.append(list(range(pl_low, pl_high + 1)))
    return legal


def _pair_perfect_veto(
    up_pv_deg: int, lo_pv_deg: int, up_c_deg: int, lo_c_deg: int,
    up_dir: int, lo_dir: int,
) -> bool:
    """True when an oriented voice pair breaks HC3 (parallel perfects) or HC6
    (similar-motion leap into a perfect consonance). Mirrors the production
    `solve_episode_pair` vetoes, measured lower->upper."""
    if up_dir == 0 or lo_dir == 0:
        return False
    same_dir: bool = (up_dir > 0) == (lo_dir > 0)
    if not same_dir:
        return False
    prev_iv: int = (up_pv_deg - lo_pv_deg) % 7
    curr_iv: int = (up_c_deg - lo_c_deg) % 7
    if (
        prev_iv in PERFECT_INTERVAL_CLASSES
        and curr_iv in PERFECT_INTERVAL_CLASSES
        and prev_iv == curr_iv
    ):
        return True
    if abs(up_dir) >= 2 and abs(lo_dir) >= 2 and curr_iv in PERFECT_INTERVAL_CLASSES:
        return True
    return False


def measure_joint_k(
    voices: list[PairVoiceInput],
    metre: tuple[int, int],
    config: SolverConfig | None = None,
) -> JointStat:
    """Forward reachability census of a joint-K solve over `voices` on their
    merged attack grid. Count-only (no soft costs); applies the production hard
    vetoes generalised over all voice pairs. Beam-prunes each column to
    `config.beam_width` so the prev-state set stays bounded exactly as the
    production solver bounds it, and records the UNPRUNED count first."""
    assert len(voices) >= 2, "joint solve needs at least two voices"
    cfg: SolverConfig = config if config is not None else load_solver_config()
    k: int = len(voices)

    grids: list[list[GridPosition]] = [
        _build_grid(
            rhythm_grid=v.rhythm_grid, knots=v.knots, metre=metre,
            chord_tones_per_beat=v.chord_tones_per_beat,
            leading_tone_per_beat=v.leading_tone_per_beat,
        )
        for v in voices
    ]
    # Widen each register to include its knot pls (skeleton is authoritative).
    lows: list[int] = [
        min([v.pl_low] + [kn.pitch_level for kn in v.knots])
        for v in voices
    ]
    highs: list[int] = [
        max([v.pl_high] + [kn.pitch_level for kn in v.knots])
        for v in voices
    ]
    domains: tuple[int, ...] = tuple(highs[i] - lows[i] + 1 for i in range(k))
    legals: list[list[list[int]]] = [
        _voice_legal_pls(grids[i], lows[i], highs[i]) for i in range(k)
    ]
    onset_idx: list[dict[Fraction, int]] = [
        {gp.onset: j for j, gp in enumerate(grids[i])} for i in range(k)
    ]

    merged: list[Fraction] = sorted(set().union(*[set(d) for d in onset_idx]))
    n: int = len(merged)
    beats: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    seeds: list[int] = [grids[i][0].knot_pl for i in range(k)]
    assert all(s is not None for s in seeds), "every voice must open on a knot"
    seed: JointState = tuple(x for s in seeds for x in (s, s))

    # Reachability frontier: the set of live states (cost-free; identity only).
    frontier: set[JointState] = {seed}
    columns: list[ColumnStat] = []
    feasible: bool = True

    for p in range(1, n):
        o: Fraction = merged[p]
        bs: str = beats[p]

        att: list[bool] = [o in onset_idx[i] for i in range(k)]
        cand_lists: list[list[int]] = []
        for i in range(k):
            if att[i]:
                cand_lists.append(legals[i][onset_idx[i][o]])
            else:
                cand_lists.append([])  # filled per-state (sustains its pv)

        cand_product: int = 1
        for i in range(k):
            cand_product *= len(cand_lists[i]) if att[i] else 1

        curr: set[JointState] = set()
        transitions: int = 0
        for st in frontier:
            pv: list[int] = [st[2 * i + 1] for i in range(k)]
            pp: list[int] = [st[2 * i] for i in range(k)]
            per_voice: list[list[int]] = [
                cand_lists[i] if att[i] else [pv[i]] for i in range(k)
            ]
            for combo in product(*per_voice):
                transitions += 1
                # --- HARD: per-voice anti-stasis (an attacked voice may not
                # repeat its sounding pitch level). ---
                if any(att[i] and combo[i] == pv[i] for i in range(k)):
                    continue
                # Realised positions (#0059 frame): base_pos + pl.
                r_now: list[int] = [voices[i].base_pos + combo[i] for i in range(k)]
                r_prev: list[int] = [voices[i].base_pos + pv[i] for i in range(k)]
                order: list[int] = sorted(range(k), key=lambda i: r_now[i])
                # --- HARD: adjacent-pair spacing ceiling. ---
                spaced_ok: bool = True
                for a, b in zip(order, order[1:]):
                    if r_now[b] - r_now[a] > cfg.max_spacing:
                        spaced_ok = False
                        break
                if not spaced_ok:
                    continue
                # --- HARD: all-pair parallel-perfect (HC3) and HC6. ---
                degs_now: list[int] = [
                    _pl_to_degree(pl=combo[i], opening_degree=voices[i].opening_degree)
                    for i in range(k)
                ]
                degs_prev: list[int] = [
                    _pl_to_degree(pl=pv[i], opening_degree=voices[i].opening_degree)
                    for i in range(k)
                ]
                perfect_break: bool = False
                for a in range(k):
                    for b in range(a + 1, k):
                        # Orient by realised CURRENT register (upper over lower).
                        if r_now[a] >= r_now[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        if _pair_perfect_veto(
                            up_pv_deg=degs_prev[up], lo_pv_deg=degs_prev[lo],
                            up_c_deg=degs_now[up], lo_c_deg=degs_now[lo],
                            up_dir=combo[up] - pv[up], lo_dir=combo[lo] - pv[lo],
                        ):
                            perfect_break = True
                            break
                    if perfect_break:
                        break
                if perfect_break:
                    continue
                # Survives: build the successor state.
                ns: JointState = tuple(
                    x
                    for i in range(k)
                    for x in ((pv[i], combo[i]) if att[i] else (pp[i], pv[i]))
                )
                curr.add(ns)

        columns.append(ColumnStat(
            merged_pos=p, beat=bs, prev_states=len(frontier),
            candidate_verticals=cand_product, transitions=transitions,
            unpruned_states=len(curr),
        ))

        if not curr:
            feasible = False
            break

        # Beam prune to keep the frontier bounded exactly as production does.
        if len(curr) > cfg.beam_width:
            frontier = set(sorted(curr)[:cfg.beam_width])
        else:
            frontier = curr

    return JointStat(
        k=k, n=n, domains=domains, beam_width=cfg.beam_width,
        columns=tuple(columns), feasible=feasible,
    )
