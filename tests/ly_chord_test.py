"""The shared same-voice chord path in the engraver (G3d design S7.2; notation_output.md S3.10).

A chord is ONE stemmed object: each member prints its own accidental inside `< ... >`, every member sits on its
anchor's staff, and the stem is read at the member farthest from the middle line (two voices on a staff opposed by
each chord's top). Each MUST-REJECT fixture is a case today's code got wrong before G3d: a raised member over an
unaltered anchor printed without its sharp; a chord split across an excursion edge.
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import Note
from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from output.chord_staff import align_chord_staves
from output.layout_types import StaffAssignment
from output.lilypond_writer import write_lilypond
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout
from output.stem_assign import _opposed
from tests.formed_scoring import formed

_f = Fraction


def _layout(notes: list[Note], *, total_bars: int = 2):
    scoring = formed(a_scoring(), formation="keyboard_2")
    stream, header = build_score_source(
        notes=notes, grid=a_grid(slots=(a_slot(start=_f(0), end=_f(64)),)), brief=a_brief(metre=(4, 4)),
        scoring=scoring, total_bars=total_bars, tempo_bpm=96,
    )
    config = config_for(scoring)
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    return stream, header, config, layout


def _bass_bar(start: Fraction) -> list[Note]:
    return [a_note(pitch=p, onset=start + _f(k, 4), duration=_f(1, 4), voice=1, degree=d)
            for k, (p, d) in enumerate(zip([48, 52, 55, 52], [1, 3, 5, 3]))]


def _anchor_of(stream, i: int) -> int:
    """The stream index of note i's chord anchor (its lowest co-onset same-voice sounding note)."""
    n = stream[i]
    return min((j for j, m in enumerate(stream)
                if not m.is_rest and m.voice == n.voice and m.onset == n.onset), key=lambda j: stream[j].midi)


class CheckMemberAccidentals:
    def check_a_raised_member_over_an_unaltered_anchor_prints_its_own_sharp(self, tmp_path) -> None:
        # MUST-REJECT on the pre-G3d writer: E4 + G#4 (V of A minor's third, in C) printed `<e' gis'>`, every member
        # suffixed with the ANCHOR's (empty) glyph, and with autoAccidentals off the G# engraved as G.
        notes = [a_note(pitch=64, onset=_f(0), duration=_f(1, 4), voice=0, degree=3),
                 a_note(pitch=68, onset=_f(0), duration=_f(1, 4), voice=0, degree=5),
                 a_note(pitch=69, onset=_f(1, 4), duration=_f(3, 4), voice=0, degree=6)] + _bass_bar(_f(0))
        stream, header, config, layout = _layout(notes, total_bars=1)
        path = tmp_path / "chord.ly"
        write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=path,
                       homes=layout.homes)
        text: str = path.read_text(encoding="utf-8")
        assert "<e' gis'!>4" in text, text

    def check_an_unaltered_member_over_a_raised_anchor_is_not_forced(self, tmp_path) -> None:
        # The twin: the anchor's glyph no longer leaks onto its members (G#4 + B4 printed `<gis'! b'!>`).
        notes = [a_note(pitch=68, onset=_f(0), duration=_f(1, 4), voice=0, degree=5),
                 a_note(pitch=71, onset=_f(0), duration=_f(1, 4), voice=0, degree=7),
                 a_note(pitch=69, onset=_f(1, 4), duration=_f(3, 4), voice=0, degree=6)] + _bass_bar(_f(0))
        stream, header, config, layout = _layout(notes, total_bars=1)
        path = tmp_path / "chord.ly"
        write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=path,
                       homes=layout.homes)
        assert "<gis'! b'>4" in path.read_text(encoding="utf-8")


class CheckOneStaffPerChord:
    def _excursion_from_a_chord(self) -> list[Note]:
        """The LH strikes C4 + G4 and runs on above the split (G4 A4 B4) while the RH rests: the run commits an
        excursion to the upper staff that starts at the chord's MEMBER (the anchor C4 sits in the dead band)."""
        lh = [a_note(pitch=60, onset=_f(0), duration=_f(1, 4), voice=1, degree=1),
              a_note(pitch=67, onset=_f(0), duration=_f(1, 4), voice=1, degree=5)]
        lh += [a_note(pitch=p, onset=_f(k + 1, 4), duration=_f(1, 4), voice=1, degree=d)
               for k, (p, d) in enumerate(zip([67, 69, 71], [5, 6, 7]))]
        lh += [a_note(pitch=p, onset=_f(1) + _f(k, 8), duration=_f(1, 8), voice=1, degree=d)
               for k, (p, d) in enumerate(zip([48, 50, 52, 53, 55, 53, 52, 50], [1, 2, 3, 4, 5, 4, 3, 2]))]
        rh = [a_note(pitch=p, onset=_f(1) + _f(k, 4), duration=_f(1, 4), voice=0, degree=d)
              for k, (p, d) in enumerate(zip([72, 74, 76, 77], [1, 2, 3, 4]))]
        return lh + rh

    def check_a_chord_at_an_excursion_edge_keeps_one_staff(self) -> None:
        # MUST-REJECT on the pre-G3d resolver: A1 migrated the member G4 with the run and left the anchor C4 home,
        # one chord on two staves.
        stream, _header, _config, layout = _layout(self._excursion_from_a_chord())
        chorded = [i for i, t in enumerate(layout.tags) if t.chord_member]
        assert chorded, "the fixture must hold a chord"
        assert any(layout.tags[i].staff_index == 1 for i, n in enumerate(stream)
                   if not n.is_rest and n.voice == 1 and n.midi == 69), "the run must still commit its excursion"
        for i in chorded:
            anchor = _anchor_of(stream, i)
            assert layout.tags[i].staff_index == layout.tags[anchor].staff_index
            assert layout.tags[i].voice_number == layout.tags[anchor].voice_number

    def check_align_moves_members_onto_their_anchors(self) -> None:
        split = StaffAssignment(staff_index=[2, 1, 1], clef=["bass", "treble", "treble"], clef_here=[None] * 3,
                                voice_number=[3, 2, 2], homes={1: 2})
        out = align_chord_staves(staves=split, member_of=[None, 0, None])
        assert out.staff_index == [2, 2, 1] and out.clef == ["bass", "bass", "treble"]
        assert out.voice_number == [3, 3, 2]

    def check_a_chordless_assignment_is_returned_unchanged(self) -> None:
        staves = StaffAssignment(staff_index=[1, 2], clef=["treble", "bass"], clef_here=[None, None],
                                 voice_number=[1, 3], homes={0: 1, 1: 2})
        assert align_chord_staves(staves=staves, member_of=[None, None]) is staves

    def check_a_member_map_of_another_stream_is_refused(self) -> None:
        staves = StaffAssignment(staff_index=[1, 2], clef=["treble", "bass"], clef_here=[None, None],
                                 voice_number=[1, 3], homes={0: 1, 1: 2})
        with pytest.raises(AssertionError, match="different streams"):
            align_chord_staves(staves=staves, member_of=[None])


class CheckChordStems:
    def check_a_lone_chord_stems_from_its_farthest_member(self) -> None:
        # E4 alone stems up (below the treble middle line); with A5 a sixth+ above the line it stems DOWN. The
        # pre-G3d stem read the anchor E4 only.
        notes = [a_note(pitch=64, onset=_f(0), duration=_f(1, 4), voice=0, degree=3),
                 a_note(pitch=81, onset=_f(0), duration=_f(1, 4), voice=0, degree=6),
                 a_note(pitch=72, onset=_f(1, 4), duration=_f(3, 4), voice=0, degree=1)] + _bass_bar(_f(0))
        stream, _header, _config, layout = _layout(notes, total_bars=1)
        anchor = next(i for i, n in enumerate(stream) if n.midi == 64)
        member = next(i for i, n in enumerate(stream) if n.midi == 81)
        assert layout.tags[anchor].stem == "down" and layout.tags[member].stem == "down"

    def check_the_lone_note_twin_stems_up(self) -> None:
        notes = [a_note(pitch=64, onset=_f(0), duration=_f(1, 4), voice=0, degree=3),
                 a_note(pitch=72, onset=_f(1, 4), duration=_f(3, 4), voice=0, degree=1)] + _bass_bar(_f(0))
        stream, _header, _config, layout = _layout(notes, total_bars=1)
        assert layout.tags[next(i for i, n in enumerate(stream) if n.midi == 64)].stem == "up"

    def check_shared_staff_opposition_reads_the_chord_top(self) -> None:
        # A chord C4+G4 against a lone E4 on one staff: by its TOP the chord is higher and stems up (REJECT 2's
        # reading); by its anchor C4 it would have stemmed down beside a down-stemmed E4.
        notes = [SimpleNamespace(midi=m) for m in (60, 67, 64)]
        assert _opposed(notes, 0, [2], [1, 1, 2], [0, 1]) == "up"
        assert _opposed(notes, 2, [0, 1], [1, 1, 2], [2]) == "down"
