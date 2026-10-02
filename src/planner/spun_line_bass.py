"""The LEAPING BASS under a drawn Bach bar, as fill 2 reads it once its span is SOLVED (stage M1w, the design C3's
S6.3, S8). LIVE since design C (`output/nvoice_parts/bass/design_c.md`, 2026-10-02): every 2/4, 3/4 and 4/4 praeludium's leaping-bass spans carry a drawn bar (one Bach model per
run, its rhythm restated at the model's own rate), so `spun_lines._lines` builds this adapter for them; a 6/8
praeludium (under the hull floor) walks BWV 850's (`spun_line_families`). The solve prices a ROCKING bass -- a
pitch-class see-saw or pivot, Bob's 2026-10-01 fault -- on its `seesaw` tier (`spun_line_rock.rock_step`).

Where the span carries a drawn bar (`common.domain_leapbass`, stamped by `planner.leapbass_rhythm`), the bass's
gesture is its Bach model bar's: the bar's onsets (`realizer.spun_leapbass.drawn_onsets`), each with its model's
contour (the solve's `contour` tier), re-fitted to our harmony by the same solve as the peer's
(`planner.spun_line_skeleton`). Its candidates lie in the second voice's register band (`peer_candidates`: an octave
either side of the planned seat, #0278) -- a skeleton onset one of the support's chord tones (`support_candidates`)
inside the band, a fill onset any position of the band -- and its planned low root stays its FLOOR (the solve's
`floor` tier: the plan's register fact for the family, never BWV 850's gesture). BWV 850's `leap` order is gone with
850. A pinned onset keeps today's pick (`spun_leapbass.leap_ordered`'s first, read at the span start).

L's prefix: the pinned row the held support's own (root owed, cons, clear | a leap beyond the octave); the beat and
fill rows the peer's solved-line rule (`spun_line_peer.skeleton_prefix`, no tritone key: today's bass has none).
"""
from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

from common.domain import HarmonicGrid
from planner.spun_line_facts import ROW_WEAK, row_of
from planner.spun_line_families import Prefix, SpunAdapter, _held_prefix
from planner.spun_line_peer import LineState, local_key, skeleton_prefix
from planner.spun_line_profile import TURN_EVERY, LineProfile
from planner.spun_line_tiers import BASS_MAX_STEP
from realizer.spun_leapbass import drawn_move, drawn_onset, drawn_onsets, leap_ordered
from realizer.spun_peer_rank import peer_candidates
from realizer.spun_request import SpunOnset
from realizer.spun_support import HeldState, held_advance, held_start, support_candidates


def bass_candidates(onset: SpunOnset) -> list[int]:
    """The drawn bass's candidates (module docstring); a skeleton onset with no chord tone in the band refuses."""
    band: set[int] = set(peer_candidates(onset))
    if row_of(onset) == ROW_WEAK:
        return sorted(band)
    tones: list[int] = [p for p in support_candidates(onset) if p in band]
    assert tones, (f"window {onset.window.key} onset {onset.onset}: no chord tone of the leaping bass lies in its "
                   f"register band {sorted(band)} -- the seat and the band disagree upstream (L030)")
    return tones


def bass_pinned(onset: SpunOnset) -> int:
    """A pinned onset's note: the support's root pick at the span start (`leap_ordered` with no previous strike)."""
    return leap_ordered(onset, HeldState(prev_pos=None))[0]


def bass_order(onset: SpunOnset, state: HeldState, *, picks: Mapping[Fraction, int]) -> list[int]:
    """The solved note first, the rest by the peer's `local_key`."""
    planned: int = picks[onset.onset]
    rest = sorted((p for p in bass_candidates(onset) if p != planned), key=lambda p: local_key(onset, state.prev_pos, p))
    return [planned, *rest]


def bass_prefix(onset: SpunOnset, state: HeldState, pos: int) -> Prefix:
    """The drawn bass's prefix (module docstring)."""
    if onset.states_root:
        prev: int | None = state.prev_pos
        return _held_prefix(onset, state, pos)[0], (int(prev is not None and abs(pos - prev) > BASS_MAX_STEP),)
    return skeleton_prefix(onset, LineState(prev_pos=state.prev_pos), pos, skeleton=row_of(onset) != ROW_WEAK,
                           tritone=False)


def bass_adapter(*, grid: HarmonicGrid) -> SpunAdapter:
    """The drawn bass's adapter before its span is solved: its order is bound per span."""
    return SpunAdapter(onsets_of=drawn_onsets, onset_at=drawn_onset, cands=bass_candidates, order=_unsolved,
                       begin=held_start, step=held_advance, prefix=bass_prefix, neutral=HeldState(prev_pos=None),
                       seeded=True, grid=grid, profile=BASS_PROFILE)


# The drawn bass's line profile: M1w's bass branch, restated (`planner.spun_line_profile`).
BASS_PROFILE: LineProfile = LineProfile(
    name="drawn_bass", pinned=bass_pinned, drawn=drawn_move, binder=bass_order, max_step=BASS_MAX_STEP, compound=False,
    octave_carry=False, turn=TURN_EVERY, tritone_change=False, tritone_every=False, tritone_seam=False, floor=True, lane=False, attack=False, rocks=True, chordal_free=False)


def _unsolved(onset: SpunOnset, state: HeldState) -> list[int]:
    raise AssertionError(f"window {onset.window.key}: the drawn bass is walked only after its span is solved")
