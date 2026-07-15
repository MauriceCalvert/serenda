"""The per-cell verb PARTITION -- the item-1 attributor AND the item-3 DETECT verb layer.

`classify(toks)` assigns every note of ONE voice-bar to exactly one verb (or 'unclaimed') by a
fixed precedence, so a note is never double-attributed (v1's bug): suspension > hold > oscillate
family (osc_axis/trill/turn/neighbour) > arpeggio > scale. The figuration-band floor keeps the
sustained frame out of arpeggio/scale. Deterministic; no RNG. Runs of one verb are grouped so the
recipe miner and the falsifiability gates see gesture-sized runs, not loose notes.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import Tok
from analysis.device.verb_run import FRAME_DENOM, RUN_MIN, in_figuration, is_leap, is_step
from analysis.device.verb_shapes_osc import osc_mask, osc_subtype


def _claim_frame(toks: tuple[Tok, ...], claimed: list) -> None:
    """Precedence 1-2: s-flagged suspensions, then the sustained frame (rhy <= FRAME_DENOM)."""
    for i, t in enumerate(toks):
        if t.susp:
            claimed[i] = "V.suspension"
    for i, t in enumerate(toks):
        if claimed[i] is None and t.rhy_denom and t.rhy_denom <= FRAME_DENOM:
            claimed[i] = "V.hold"


def _claim_osc(toks: tuple[Tok, ...], claimed: list) -> None:
    """Precedence 3-6: oscillation runs over the unclaimed figuration notes, sub-typed per run."""
    mask = osc_mask(toks)
    run: list[int] = []
    for i in range(len(toks) + 1):
        hot = i < len(toks) and mask[i] and claimed[i] is None and in_figuration(toks[i])
        if hot:
            run.append(i)
        elif run:
            verb = osc_subtype([toks[j] for j in run])
            for j in run:
                claimed[j] = verb
            run = []


def _arp_ok(a: Tok, b: Tok) -> bool:
    """An arpeggio step: a chord-tone leap between two chord tones."""
    return a.chordtone and b.chordtone and is_leap(a, b)


def _run_claim(toks: tuple[Tok, ...], resid: list, ok, verb: str, claimed: list) -> None:
    """Claim maximal residue runs (>= RUN_MIN) whose adjacent pairs satisfy ok, in residue order."""
    group: list[int] = []
    for idx in resid:
        if group and ok(toks[group[-1]], toks[idx]):
            group.append(idx)
        else:
            _commit(group, verb, claimed)
            group = [idx]
    _commit(group, verb, claimed)


def _commit(group: list, verb: str, claimed: list) -> None:
    if len(group) >= RUN_MIN:
        for i in group:
            claimed[i] = verb


def _claim_figuration(toks: tuple[Tok, ...], claimed: list) -> None:
    """Precedence 7-8: arpeggio (chord-tone leaps) then scale (steps) on the figuration residue."""
    resid = [i for i in range(len(toks)) if claimed[i] is None and in_figuration(toks[i])]
    _run_claim(toks, resid, _arp_ok, "V.arpeggio", claimed)
    resid = [i for i in resid if claimed[i] is None]
    _run_claim(toks, resid, is_step, "V.scale", claimed)


def classify(toks: tuple[Tok, ...]) -> dict[str, list[list[Tok]]]:
    """Partition one voice-bar's notes into {verb: [runs]} + 'unclaimed' (every note claimed once)."""
    claimed: list = [None] * len(toks)
    _claim_frame(toks, claimed)
    _claim_osc(toks, claimed)
    _claim_figuration(toks, claimed)
    out: dict[str, list[list[Tok]]] = collections.defaultdict(list)
    i, n = 0, len(toks)
    while i < n:
        verb = claimed[i] or "unclaimed"
        j = i
        while j < n and (claimed[j] or "unclaimed") == verb:
            j += 1
        out[verb].append(list(toks[i:j]))
        i = j
    return dict(out)
