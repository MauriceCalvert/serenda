"""A GIVEN TUNE read from its source (docs/Tier3_Design/partite_genre.md S13): the pick-up carried to the end of the
frame, the refusals each with a line it must reject, the brief's `tune` and the key its source declares, and
what the cantus variation
Form does with a pick-up (the arrival its harmonisation reads, the last statement without it). The committed
"Non piu andrai" source is read as the partite reads it.
"""
from fractions import Fraction

import mido
import pytest

from brief.brief_resolver_tune import resolve_tune
from composition_model.cantus_variation_render import without_pickup
from composition_model.cantus_variation_rows import _harmonisations
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_bridge import arrival_degrees_for
from subject_generator.subject_dcp_harmony import enumerate_harmonic_skeletons
from subject_generator.subject_import_read import ImportedLine, declared_key
from subject_generator.subject_import_tune import read_tune, rotated, tune_path
from weave.weave_note import Placed

_METRE: tuple[int, int] = (4, 4)
_C4, _E4, _G4 = 60, 64, 67
Q, H = Fraction(1, 4), Fraction(1, 2)


def _line(pitches: list[int], onsets: list[Fraction], releases: list[Fraction]) -> ImportedLine:
    return ImportedLine(pitches=tuple(pitches), onsets=tuple(onsets), releases=tuple(releases), metre=_METRE)


# --- the rotation ------------------------------------------------------------------------------------------

def check_a_pickup_is_carried_to_the_end_of_the_frame() -> None:
    """G on beat 4 of the padded bar, then C (minim) E (crotchet) in a 1-bar frame: the G sounds on beat 4."""
    line, pickup = rotated(line=_line([_G4, _C4, _E4], [3 * Q, Fraction(1), Fraction(3, 2)],
                                      [Fraction(1), Fraction(3, 2), Fraction(7, 4)]), metre=_METRE, bars=1)
    assert pickup == 1
    assert line.pitches == (_C4, _E4, _G4)
    assert line.onsets == (0, H, 3 * Q)
    assert line.releases == (H, 3 * Q, Fraction(1))


def check_a_tune_on_the_downbeat_is_unchanged() -> None:
    plain = _line([_C4, _E4], [Fraction(0), H], [H, Fraction(1)])
    assert rotated(line=plain, metre=_METRE, bars=1) == (plain, 0)


def check_a_pickup_of_a_bar_or_more_is_refused() -> None:
    with pytest.raises(AssertionError, match="a bar or more in"):
        rotated(line=_line([_G4, _C4], [Fraction(1), Fraction(2)], [Fraction(2), Fraction(3)]), metre=_METRE, bars=1)


def check_a_pickup_tied_over_the_downbeat_is_refused() -> None:
    with pytest.raises(AssertionError, match="without attacking the downbeat"):
        rotated(line=_line([_G4, _C4], [3 * Q, Fraction(5, 4)], [Fraction(5, 4), Fraction(2)]), metre=_METRE, bars=1)


def check_a_last_note_sounding_into_the_pickup_span_is_refused() -> None:
    with pytest.raises(AssertionError, match="where its 1/4 pick-up must sound"):
        rotated(line=_line([_G4, _C4], [3 * Q, Fraction(1)], [Fraction(1), Fraction(2)]), metre=_METRE, bars=1)


@pytest.mark.parametrize("name", ["../nonpiu", "a/b", "a\\b", "non.piu", "c:x", ""])
def check_a_tune_name_that_is_a_path_is_refused(name: str) -> None:
    with pytest.raises(AssertionError):
        tune_path(name)


# --- the brief ---------------------------------------------------------------------------------------------

def check_the_brief_names_a_tune() -> None:
    assert resolve_tune({"tune": "nonpiu"}) == "nonpiu"
    assert resolve_tune({}) is None


def check_a_doubly_sourced_tune_is_refused() -> None:
    with pytest.raises(AssertionError, match="one source"):
        resolve_tune({"tune": "nonpiu", "subject_stem": "import_scarborough8_00"})


# --- the key the source declares ---------------------------------------------------------------------------

def _mid(path, *, key: str | None) -> None:
    track = mido.MidiTrack([mido.MetaMessage("key_signature", key=key)] if key else [])
    track += [mido.Message("note_on", note=_C4, velocity=80, time=0),
              mido.Message("note_off", note=_C4, velocity=0, time=480)]
    mid = mido.MidiFile(ticks_per_beat=480)
    mid.tracks.append(track)
    mid.save(str(path))


def check_the_key_is_the_one_the_source_declares(tmp_path) -> None:
    _mid(tmp_path / "a.mid", key="Am")
    _mid(tmp_path / "b.mid", key=None)
    assert declared_key(tmp_path / "a.mid") == "Am"
    assert declared_key(tmp_path / "b.mid") is None


# --- "Non piu andrai" as the partite reads it ------------------------------------------------------------

@pytest.fixture(name="nonpiu", scope="module")
def _nonpiu():
    return read_tune(name="nonpiu", metre=_METRE, bars=8)


def check_non_piu_opens_on_its_third_and_ends_on_its_pickup(nonpiu) -> None:
    subject = nonpiu.subject
    assert nonpiu.pickup == 2 and subject.degrees[0] == 3 and subject.degrees[-2:] == (5, 5)
    assert sum(subject.durations, Fraction(0)) == 8
    assert subject.durations[-2:] == (Fraction(3, 16), Fraction(1, 16))


def check_non_piu_is_harmonised_to_arrive_on_its_last_note_before_the_pickup(nonpiu) -> None:
    s = nonpiu.subject
    found = _harmonisations(degrees=s.degrees, levels=s.pitch_levels, durations=s.durations, alteration=s.alteration,
                            mode="major", metre=_METRE, bars=8, harmonic_rhythm="bar", pickup=nonpiu.pickup,
                            prolong=True)
    arrival: int = s.degrees[-1 - nonpiu.pickup]
    assert arrival == 1 and found
    assert all(arrival in arrival_degrees_for(skeleton[-1]) for skeleton in found)


def check_non_piu_needs_its_harmony_to_stand_across_a_bar_line(nonpiu) -> None:
    """The subject graph never holds a chord, and Mozart's bars 3-4 (D, then F on the downbeat) are reachable only
    by holding one: without `prolong` no skeleton admits the tune."""
    s = nonpiu.subject
    with pytest.raises(AssertionError, match="no harmonisation admits this tune"):
        _harmonisations(degrees=s.degrees, levels=s.pitch_levels, durations=s.durations, alteration=s.alteration,
                        mode="major", metre=_METRE, bars=8, harmonic_rhythm="bar", pickup=nonpiu.pickup,
                        prolong=False)


def check_prolong_admits_a_held_chord_and_the_subject_graph_never_does() -> None:
    brief = build_search_brief(mode="major", seed=0, length_bars=4, metre=_METRE, harmonic_rhythm="bar")
    plain = enumerate_harmonic_skeletons(brief=brief, length_bars=4, draw_final=True)
    held = enumerate_harmonic_skeletons(brief=brief, length_bars=4, draw_final=True, prolong=True)
    assert not any(a == b for s in plain for a, b in zip(s, s[1:]))
    assert any(a == b for s in held for a, b in zip(s, s[1:])) and set(plain) < set(held)


# --- the last statement ------------------------------------------------------------------------------------

def _placed(pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=0, degree=1, role="tune", prov="test",
                  local_key="C")


def check_the_last_statement_holds_its_arrival_where_the_pickup_was() -> None:
    line = [_placed(_C4, Fraction(0), H), _placed(_E4, H, Q), _placed(_G4, 3 * Q, Q)]
    held = without_pickup(line=line, pickup=1, end=Fraction(1))
    assert [p.pitch for p in held] == [_C4, _E4] and held[-1].duration == H
    assert without_pickup(line=line, pickup=0, end=Fraction(1)) == line
