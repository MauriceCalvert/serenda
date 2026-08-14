"""The per-cell figure PARTITION -- the item-1 attributor AND the item-3 DETECT figure layer.

`classify(toks)` assigns every note of ONE voice-bar to exactly one figure (or 'unclaimed') by a
fixed precedence, so a note is never double-attributed (v1's bug): suspension > hold > oscillate
family (osc_axis/trill/turn/neighbour) > arpeggio > scale. The figuration-band floor keeps the
sustained frame out of arpeggio/scale. Deterministic; no RNG.

A run is the group a claim pass actually BUILT, returned as-is -- NOT re-derived by token
contiguity. The figuration passes gate at RUN_MIN over the NON-contiguous figuration residue, so a
3-note arpeggio claimed at token indices 0,2,5 is one run of 3; re-grouping by contiguity split it
into three length-1 fragments (#0293). Each pass records its groups; `classify` emits exactly those.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import Tok
from analysis.device.figure_run import FRAME_DENOM, RUN_MIN, in_figuration, is_leap, is_step
from analysis.device.figure_shapes_osc import osc_mask, osc_subtype

Group = tuple[str, list[int]]


def _contiguous(indices: list[int]) -> list[list[int]]:
    """Split a sorted index list into its maximal runs of consecutive integers."""
    out: list[list[int]] = []
    cur: list[int] = []
    for i in indices:
        if cur and i == cur[-1] + 1:
            cur.append(i)
            continue
        if cur:
            out.append(cur)
        cur = [i]
    if cur:
        out.append(cur)
    return out


def _claim_frame(toks: tuple[Tok, ...], claimed: list, groups: list[Group]) -> None:
    """Precedence 1-2: s-flagged suspensions, then the sustained frame (rhy <= FRAME_DENOM).

    Frame runs are contiguous same-figure notes (a suspension interrupts a hold, and vice versa)."""
    susp = [i for i, t in enumerate(toks) if t.susp]
    for i in susp:
        claimed[i] = "F.suspension"
    for run in _contiguous(susp):
        groups.append(("F.suspension", run))
    hold = [i for i, t in enumerate(toks)
            if claimed[i] is None and t.rhy_denom and t.rhy_denom <= FRAME_DENOM]
    for i in hold:
        claimed[i] = "F.hold"
    for run in _contiguous(hold):
        groups.append(("F.hold", run))


def _claim_osc(toks: tuple[Tok, ...], claimed: list, groups: list[Group]) -> None:
    """Precedence 3-6: oscillation runs over the unclaimed figuration notes, sub-typed per run."""
    mask = osc_mask(toks)
    run: list[int] = []
    for i in range(len(toks) + 1):
        hot = i < len(toks) and mask[i] and claimed[i] is None and in_figuration(toks[i])
        if hot:
            run.append(i)
            continue
        if run:
            figure = osc_subtype([toks[j] for j in run])
            for j in run:
                claimed[j] = figure
            groups.append((figure, run))
            run = []


def _arp_ok(a: Tok, b: Tok) -> bool:
    """An arpeggio step: a chord-tone leap between two chord tones."""
    return a.chordtone and b.chordtone and is_leap(a, b)


def _run_claim(toks: tuple[Tok, ...], resid: list, ok, figure: str,
               claimed: list, groups: list[Group]) -> None:
    """Claim maximal residue runs (>= RUN_MIN) whose adjacent pairs satisfy ok, in residue order."""
    group: list[int] = []
    for idx in resid:
        if group and ok(toks[group[-1]], toks[idx]):
            group.append(idx)
            continue
        _commit(group, figure, claimed, groups)
        group = [idx]
    _commit(group, figure, claimed, groups)


def _commit(group: list, figure: str, claimed: list, groups: list[Group]) -> None:
    """Record a claimed run (>= RUN_MIN) -- marking the notes AND emitting the group as one run."""
    if len(group) < RUN_MIN:
        return
    for i in group:
        claimed[i] = figure
    groups.append((figure, list(group)))


def _claim_figuration(toks: tuple[Tok, ...], claimed: list, groups: list[Group]) -> None:
    """Precedence 7-8: arpeggio (chord-tone leaps) then scale (steps) on the figuration residue."""
    resid = [i for i in range(len(toks)) if claimed[i] is None and in_figuration(toks[i])]
    _run_claim(toks, resid, _arp_ok, "F.arpeggio", claimed, groups)
    resid = [i for i in resid if claimed[i] is None]
    _run_claim(toks, resid, is_step, "F.scale", claimed, groups)


def _claim_unclaimed(toks: tuple[Tok, ...], claimed: list, groups: list[Group]) -> None:
    """Whatever no predicate took, grouped by token contiguity, is explicitly 'unclaimed'."""
    for run in _contiguous([i for i in range(len(toks)) if claimed[i] is None]):
        groups.append(("unclaimed", run))


def classify(toks: tuple[Tok, ...]) -> dict[str, list[list[Tok]]]:
    """Partition one voice-bar's notes into {figure: [runs]} + 'unclaimed' (every note claimed once).

    Runs are the groups the claim passes BUILT, never re-derived by token contiguity (#0293)."""
    claimed: list = [None] * len(toks)
    groups: list[Group] = []
    _claim_frame(toks, claimed, groups)
    _claim_osc(toks, claimed, groups)
    _claim_figuration(toks, claimed, groups)
    _claim_unclaimed(toks, claimed, groups)
    out: dict[str, list[list[Tok]]] = collections.defaultdict(list)
    for figure, idxs in groups:
        out[figure].append([toks[i] for i in idxs])
    return dict(out)
