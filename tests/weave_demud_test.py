"""The muddy-bass de-mud post-pass (weaver._demud).

A composed low-leap note that lands in the sub-bass (below E2) is raised one octave, kept only if the
lift stays in compass AND leaves the surface gate-clean AND veto-clean. Per-note and post-assembly. The must-reject
fixtures: a note ABOVE the floor is never touched, a lift that would exceed the compass is refused, a note of a
full subject statement (prime or inverted) or of a stamp is never lifted (his R8, 2026-10-05), and a lift that makes a
vetoed shape (three moving accented octaves, organ_trio C seed 2 bar 36) is refused.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction as F

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, to_notes
from weave.weave_parts import WeaveParts
from common.constants import MUDDY_FLOOR_MIDI
from common.pair_relations_load import load_pair_relations
from weave.weave_veto import WeaveVeto, accent_octaves
from weave.weaver import _demud


def _cx(bass_ceiling: int = 69) -> WeaveComplex:
    """A complex whose only role here is to carry key/metre/compass for the gate; the lines are a
    dummy pair (``_demud`` reads neither)."""
    ln = WeaveLine((1,), (F(1),), (0,), "x")
    return WeaveComplex(
        lines=(ln, ln), key="C", metre=(4, 4),
        compass={0: (48, 84), 2: (34, bass_ceiling)},
        bands={0: (48, 84), 2: (34, bass_ceiling)}, centres={0: 66, 2: 51},
        parts=WeaveParts(order=(0, 2), first=0, foundation=2))


def _note(pitch: int, voice: int, degree: int, role: str = "x") -> Placed:
    return Placed(pitch=pitch, onset=F(0), duration=F(1), voice=voice, degree=degree,
                  role=role, prov="x")


def _crotchets(voice: int, pitches: tuple[int, ...]) -> list[Placed]:
    return [Placed(pitch=p, onset=F(i, 4), duration=F(1, 4), voice=voice, degree=1, role="x", prov="x")
            for i, p in enumerate(pitches)]


def _bass(placed: list[Placed]) -> int:
    return next(p.pitch for p in placed if p.voice == 2)


class CheckDemud:
    def check_raises_a_sub_floor_bass_note_an_octave(self) -> None:
        # B1 (35) under the floor; G4 above forms a clean 6th-class stack before AND after the lift
        surface = [_note(67, 0, 5), _note(35, 2, 7)]
        out = _demud(surface, _cx())
        assert _bass(out) == 47, out            # B1 -> B2, gate-clean

    def check_leaves_a_note_above_the_floor_untouched(self) -> None:
        # E2 (40) is the floor exactly; MUDDY_FLOOR_MIDI is strict-less-than, so it stays
        assert MUDDY_FLOOR_MIDI == 40
        surface = [_note(67, 0, 5), _note(40, 2, 3)]
        out = _demud(surface, _cx())
        assert _bass(out) == 40, out

    def check_never_lifts_a_subject_or_stamp_note(self) -> None:
        # the same gate-clean B1 as the first check, but a statement's (or a stamp's) note sounds as written
        for role in ("S", "Sinv3", "stamp"):
            out = _demud([_note(67, 0, 5), _note(35, 2, 7, role=role)], _cx())
            assert _bass(out) == 35, (role, out)
        assert _bass(_demud([_note(67, 0, 5), _note(35, 2, 7, role="S[2:5]")], _cx())) == 47, "a CELL is lifted"

    def check_refuses_a_lift_that_would_exceed_the_compass(self) -> None:
        # bass ceiling 46: B1 (35) + 12 = 47 > 46, so the muddy note cannot rise and stays
        surface = [_note(67, 0, 5), _note(35, 2, 7)]
        out = _demud(surface, _cx(bass_ceiling=46))
        assert _bass(out) == 35, out

    def check_refuses_a_lift_that_makes_accented_octaves(self) -> None:
        # The treble D5 C5 D5 C5 G5 over the bass D2 A2 D2 A2 G2: octaves on the half-bar accents D/D, D/D, G/G, but the
        # bass's D2 is HELD in pitch across the first two, so the pair has not moved there and no chain stands. Lifting
        # either D2 to D3 makes the pair move: three moving accented octaves, the veto's hit -- refused, both stay.
        treble, bass = (74, 72, 74, 72, 79), (38, 45, 38, 45, 43)
        cx = replace(_cx(), veto=WeaveVeto(pairs=((0, 2),), fusion_max_bars=1, collision_max_beats=1,
                                           relations=load_pair_relations()))
        surface = _crotchets(0, treble) + _crotchets(2, bass)
        assert not accent_octaves(notes=to_notes(surface, "C"), metre=(4, 4)), "the fixture stands clean"
        lifted = [p.pitch for p in surface if p.voice == 2]
        lifted[0] += 12
        assert accent_octaves(notes=to_notes(_crotchets(0, treble) + _crotchets(2, tuple(lifted)), "C"), metre=(4, 4)), (
            "the lift the demud must refuse makes the chain")
        out = _demud(surface, cx)
        assert [p.pitch for p in out if p.voice == 2] == list(bass), out
        assert [p.pitch for p in _demud(surface, _cx()) if p.voice == 2][0] == 50, (
            "without the veto the first D2 is lifted: the refusal is the veto's")

    def check_is_deterministic(self) -> None:
        surface = [_note(67, 0, 5), _note(35, 2, 7)]
        runs = [_bass(_demud(list(surface), _cx())) for _ in range(3)]
        assert runs == [47, 47, 47]
