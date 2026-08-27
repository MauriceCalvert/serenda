# lawcheck: M008 analysis tool
"""M3 -- the bass-function line (register-frame mine, S0).

Per harmonic window, which chord member (root / third / fifth / seventh / other) the lowest
sounding voice anchors on, split by context (arrival vs sequence-interior). The load-bearing
sec 4.3 prior, and the direct test of Bob's functional rule. Pre-registration:
`planner_authority_measurements.md` sec 11.3.

"The bass never testifies for itself" (spec sec 3.2): the chord ROOT is called from the UPPER
voice over the window (`interpret_chords.call_root`), NOT `tHarmony.root_pc` (which is
derived from all notes, the bass included -- measuring "is the bass the root" against a root
the bass helped fix is circular). `tHarmony` is kept only as a cross-check. Where the upper
voice does not determine a root, the window is WITHHELD (a 2-voice texture genuinely cannot
always fix the harmony without the bass -- that withholding is the honest cost of
non-circularity, reported per context).
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.interpret_chords import call_root
from mine_register_common import TwoVoice
from mine_register_harmony import HRow, chord_member

_EPS = 1e-6
_ROOT_MARGIN = 0.05       # upper-root call is confident when score - rival exceeds this


@dataclass(frozen=True)
class WinObs:
    context: str          # "arrival" | "interior"
    member: str | None    # bass member vs the UPPER-derived root; None if withheld
    withheld: bool        # upper voice did not determine a root
    tharm_member: str | None   # bass member vs tHarmony's root (the circular cross-check)
    upper_root: int | None
    tharm_root: int | None


def _bass_pc_at(lower_rows, onset: float, span: float) -> int | None:
    inside = [r for r in lower_rows if onset - _EPS <= r.offset < onset + span]
    if inside:
        return min(inside, key=lambda r: r.offset).midi % 12  # lawcheck: L028 pitch-class of a MIDI note
    before = [r for r in lower_rows if r.offset < onset]
    return before[-1].midi % 12 if before else None  # lawcheck: L028 pitch-class of a MIDI note


def _upper_root(upper_rows, hrow: HRow) -> int | None:
    """The root called from the UPPER voice's pc profile over the window; None if the upper
    voice is too sparse or the call is not confident (score - rival <= margin)."""
    profile: dict[int, float] = {}
    for r in upper_rows:
        if hrow.onset - _EPS <= r.offset < hrow.onset + hrow.span:
            profile[r.midi % 12] = profile.get(r.midi % 12, 0.0) + 1.0
    if len(profile) < 2:
        return None
    call = call_root(profile)
    if call is None or call.score <= 0.0 or (call.score - call.rival) <= _ROOT_MARGIN:
        return None
    return call.root_pc


def _arrival_windows(hrows: list[HRow], cadence_onsets: list[float],
                     key_area_starts: list[int]) -> set[int]:
    idx: set[int] = set()
    if hrows:
        idx.add(0)
    for kb in key_area_starts:
        for i, h in enumerate(hrows):
            if h.bar == kb:
                idx.add(i)
                break
    for co in cadence_onsets:
        inside = [i for i, h in enumerate(hrows) if h.onset - _EPS <= co < h.onset + h.span]
        if inside:
            idx.add(inside[-1])
        else:
            before = [i for i, h in enumerate(hrows) if h.onset <= co + _EPS]
            if before:
                idx.add(before[-1])
    return idx


def observe(tv: TwoVoice, hrows: list[HRow], cadence_onsets: list[float],
            key_area_starts: list[int]) -> list[WinObs]:
    """One movement's per-window bass-member observations (upper-derived root primary,
    tHarmony cross-check). The driver aggregates and runs the within-movement shuffle null."""
    arrivals = _arrival_windows(hrows, cadence_onsets, key_area_starts)
    out: list[WinObs] = []
    for i, h in enumerate(hrows):
        context = "arrival" if i in arrivals else "interior"
        bass_pc = _bass_pc_at(tv.lower, h.onset, h.span)
        if bass_pc is None:
            continue
        u_root = _upper_root(tv.upper, h)
        member = None if u_root is None else chord_member(u_root, h.quality, bass_pc)
        tharm_member = (None if h.root_pc is None
                        else chord_member(h.root_pc, h.quality, bass_pc))
        out.append(WinObs(context=context, member=member, withheld=(u_root is None),
                          tharm_member=tharm_member, upper_root=u_root, tharm_root=h.root_pc))
    return out
