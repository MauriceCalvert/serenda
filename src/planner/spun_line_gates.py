"""The second voice's candidate and breath GATES (stage M1w, the design C3's S2.2, S5.1, S5.2): the APEX CAP (an
upper second voice never sounds above its part's planned apex, `RegisterFrame.breaks_apex`; G, the solve and L read
the same filtered set; an emptied onset refuses, L030), BR's in-filter role preference (the solve's `role` tier), and
BR's own veto made a hard transition of the solve."""
from __future__ import annotations

from dataclasses import replace

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD, BREATH_ROLE_LAND
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import Note
from common.domain_register import RegisterFrame
from planner.phrase_breath_line import BreathAdapter
from realizer.spun_breath_veto import breath_vetoed
from realizer.spun_peer_rank import peer_candidates
from realizer.spun_request import SpunOnset


def capped_candidates(onset: SpunOnset, *, frame: RegisterFrame) -> list[int]:
    """The peer's candidates (`peer_candidates`) under the apex cap (module docstring)."""
    window = onset.window
    cands: list[int] = approach_chord_tones(onset, list(peer_candidates(onset)))
    if window.runner_above:
        return cands
    bar: int = window.key[0]
    assert window.part in frame.apex.midi_by_voice, (
        f"the upper second voice v{window.part} at bar {bar} has no planned apex in the register frame "
        f"({sorted(frame.apex.midi_by_voice)}): the register plan seats every voice's apex (register_authority S4.1)")
    keep: list[int] = [p for p in cands if not frame.breaks_apex(voice=window.part, bar=bar, hi=window.seat.pos_midi(p))]
    assert keep, (f"the apex cap empties v{window.part}'s onset at {onset.onset} (bar {bar}): every candidate lies "
                  f"above the planned apex {frame.apex.midi_by_voice[window.part]} (L030)")
    return keep


def approach_chord_tones(onset: SpunOnset, cands: list[int]) -> list[int]:
    """BR S7.2 at source (C3 S17): over a phrase breath's approach [P, t) a second-voice note sounding a felt beat or
    more is one of its window's chord tones -- BR's gesture assert refuses a long approach note off the triad that is
    dissonant and unprepared (`phrase_breath_assert._approach`); the solve cannot see that judgement, so the long
    approach note keeps to the chord (prelude_drawn_7 b11 on BR.1b). An empty filter refuses (L030)."""
    touch = onset.window.breath
    if touch is None or not touch.breath.approach <= onset.onset < touch.breath.landing:
        return cands
    if onset.end - onset.onset < touch.breath.felt:
        return cands
    pos_midi, chord = onset.window.seat.pos_midi, onset.window.chord.chord_pcs
    keep: list[int] = [p for p in cands if pos_midi(p) % PIECE_OCTAVE_SEMITONES in chord]  # lawcheck: L028 midi -> pitch class
    assert keep, (f"window {onset.window.key} onset {onset.onset}: no chord tone for a felt-beat approach note of the "
                  f"breath at bar {touch.breath.bar} among {cands} (L030)")
    return keep


def role_rank(*, walk: BreathAdapter, onset: SpunOnset, pos: int) -> int:
    """C3 S5.2: 1 for a candidate off its breath role's preferred class -- a landing's first member (the root under a
    runner above, or where the upper landing is the root; else the third), a carried on-beat note sounding the
    landing's own tone -- else 0; 0 off a breath."""
    role = walk.role_of(onset=onset) if onset.window.breath is not None else None
    if role is None:
        return 0
    window = onset.window
    breath = window.breath.breath
    if role.kind == BREATH_ROLE_LAND:
        first: int = (BREATH_MEMBER_ROOT if window.runner_above or breath.upper_landing_pc == breath.root_pc
                      else BREATH_MEMBER_THIRD)
        return int((pos - window.seat.base_pos) % DIATONIC_DEGREE_COUNT != first)  # lawcheck: L028 diatonic-octave residue
    if role.chord:
        return int(window.seat.pos_midi(pos) % PIECE_OCTAVE_SEMITONES == breath.upper_landing_pc)  # lawcheck: L028 midi -> pitch class
    return 0


def breath_refused(*, walk: BreathAdapter, prev: SpunOnset, onset: SpunOnset, prev_midi: int, prev_pos: int,
                   pos: int) -> bool:
    """C3 S5.1: BR's own veto (`breath_vetoed`) as a hard transition, its previous note the solve's: G's pick in the
    window, or -- across a window seam -- the solve's previous note as the window's seed. A carried on-beat note's
    metric member is the class tier's, made hard by the solve (it reads every grid point through the memo)."""
    if onset.window.breath is None:
        return False
    role = walk.role_of(onset=onset)
    if role is None or role.chord:
        return False
    if prev.window is onset.window:
        return breath_vetoed(onset=onset, role=role, picks=((prev, prev_pos),), pos=pos)
    seed: Note = Note(pitch=prev_midi, onset=prev.onset, duration=prev.end - prev.onset, voice=onset.window.part,
                      degree=0)
    seeded = replace(onset, window=replace(onset.window, prev_second=(seed,)))
    return breath_vetoed(onset=seeded, role=role, picks=(), pos=pos)
