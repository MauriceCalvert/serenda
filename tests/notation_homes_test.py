"""A1's home is the ONE home (notation_output.md S3.1, S3.3; prelude_voices.md S4.10, S1.0 C23).

`staff_assign` homes EVERY voice of the stream -- a sounding voice by its planned or median register, a voice
that only rests on the staff its body seats it on (`part_staff`), where its rests already sat -- and the resolver returns those
homes beside the tags (`ResolvedLayout`). The writers read them: the LilyPond Voice's host staff and the
MusicXML direction staff are A1's home, never re-derived from the tags (the majority staff, the first note's
staff). Must-rejects (E007): a writer handed no home for a scored voice.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain_formation import Formation
from common.formation_load import load_formation
from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from output import annotation_mx
from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig
from output.lilypond_writer import write_lilypond
from output.score_source import build_score_source
from output.score_types import NotatedNote
from output.staff_assign import assign_staves
from output.staff_layout import config_for, resolve_layout
from tests.annotation_fixtures import build_sample_annotation
from tests.formed_scoring import formed, with_bodies_reversed, with_staff_of_undeclared

_CONFIG = LayoutConfig(policy="grand_staff")
_GEOMETRY = BarGeometry(metre=(4, 4), total_bars=2, anacrusis=Fraction(0))


def _n(*, voice: int, midi: int, bar: int) -> NotatedNote:
    return NotatedNote(onset=Fraction(bar - 1), duration=Fraction(1), bar=bar, voice=voice, is_rest=False, midi=midi,
                       letter="C", alter=0, octave=midi // 12 - 1, tie_start=False, tie_stop=False, degree=1)


def _rest(*, voice: int, bar: int) -> NotatedNote:
    return NotatedNote(onset=Fraction(bar - 1), duration=Fraction(1), bar=bar, voice=voice, is_rest=True, midi=-1,
                       letter="", alter=0, octave=0, tie_start=False, tie_stop=False, degree=0)


@pytest.mark.parametrize("formation, staff", [
    (load_formation("keyboard_2"), 2),
    (with_bodies_reversed(load_formation("keyboard_2")), 1),
], ids=["the lower part", "the body's first part"])
def check_a_voice_that_only_rests_is_homed_on_its_body_staff(formation: Formation, staff: int) -> None:
    """Voice 1 rests throughout: A1 homes it where its rests sit, on the staff its body seats it on (the body's
    first part upper, every other part lower; nvoice_parts.md S10.6 item 90) -- so every voice of the stream has a
    home and no writer invents one. Falsifiable: reverse the body's order and the silent part is its top."""
    notes = (_n(voice=0, midi=72, bar=1), _rest(voice=1, bar=1))
    scoring = replace(a_scoring(), formation=formation)
    assignment = assign_staves(notes=notes, scoring=scoring,
                               policy="grand_staff", split=_CONFIG.split_point, hysteresis=_CONFIG.hysteresis,
                               min_dwell=_CONFIG.min_dwell, ledger_limit=_CONFIG.ledger_limit, geometry=_GEOMETRY,
                               planned_homes=None)
    assert assignment.homes == {0: 1, 1: staff}
    assert assignment.staff_index[1] == staff


_LETTERS: tuple[tuple[str, int], ...] = (("C", 0), ("C", 1), ("D", 0), ("D", 1), ("E", 0), ("F", 0), ("F", 1),
                                         ("G", 0), ("G", 1), ("A", 0), ("A", 1), ("B", 0))


def _note(*, voice: int, midi: int, onset: Fraction = Fraction(0), duration: Fraction = Fraction(1)) -> NotatedNote:
    """A sounding note at any pitch, spelt with sharps (`_n` spells every note C)."""
    letter, alter = _LETTERS[midi % 12]
    return NotatedNote(onset=onset, duration=duration, bar=int(onset) + 1, voice=voice, is_rest=False, midi=midi,
                       letter=letter, alter=alter, octave=midi // 12 - 1, tie_start=False, tie_stop=False, degree=1)


def _assign(notes: tuple, formation: str | Formation, planned_homes: dict[int, int] | None = None):
    shipped: Formation = load_formation(formation) if isinstance(formation, str) else formation
    return assign_staves(notes=notes, scoring=replace(a_scoring(), formation=shipped),
                         policy="grand_staff", split=_CONFIG.split_point, hysteresis=_CONFIG.hysteresis,
                         min_dwell=_CONFIG.min_dwell, ledger_limit=_CONFIG.ledger_limit, geometry=_GEOMETRY,
                         planned_homes=planned_homes)


# Four parts in one bar, the alto's median BELOW middle C (57): by median, alto, tenor and bass are all native to
# the lower staff (capriccio D/1004 on harpsichord4_hands, 2026-10-07).
_LOW_ALTO: tuple = tuple(_note(voice=v, midi=m) for v, m in enumerate((76, 57, 52, 40)))


def check_a_declared_staff_of_homes_each_part_on_its_staff() -> None:
    """keyboard_4_hands declares {S, A} / {T, B}: the low alto is homed upper by its body, not lower by its median
    (nvoice_parts.md S10.6 item 90), so each staff holds two natives."""
    assignment = _assign(_LOW_ALTO, "keyboard_4_hands")
    assert assignment.homes == {0: 1, 1: 1, 2: 2, 3: 2} and assignment.staff_index == [1, 1, 2, 2]


def check_the_declared_home_wins_over_a_planned_home() -> None:
    """A texture preset's planned home is a register fact; a declared `staff_of` is the body's, and wins."""
    assert _assign(_LOW_ALTO, "keyboard_4_hands", planned_homes={0: 1, 1: 2, 2: 2, 3: 2}).homes == {
        0: 1, 1: 1, 2: 2, 3: 2}


def check_an_undeclared_body_still_homes_by_median_and_refuses_three_natives() -> None:
    """Falsifiable: the same notes on keyboard_4_rh with its `staff_of` emptied (it now declares the {S, A} / {T, B}
    split itself) home by median, and three natives on the lower staff are refused (rung 4) -- the declaration, not a
    changed median rule, is what seats the alto."""
    with pytest.raises(AssertionError, match="3 voices are native to staff 2"):
        _assign(_LOW_ALTO, with_staff_of_undeclared(load_formation("keyboard_4_rh")))


def check_a_declared_home_still_makes_excursions() -> None:
    """The alto (declared upper) plays a sustained passage around A2 while the tenor and bass rest: the lower
    staff is free, so the run migrates there -- its HOME stays the upper staff."""
    quarter = Fraction(1, 4)
    notes = ((_note(voice=0, midi=76, onset=Fraction(0), duration=Fraction(2)),)
             + tuple(_note(voice=1, midi=45, onset=i * quarter, duration=quarter) for i in range(8))
             + (_rest(voice=2, bar=1), _rest(voice=2, bar=2), _rest(voice=3, bar=1), _rest(voice=3, bar=2)))
    assignment = _assign(notes, "keyboard_4_hands")
    assert assignment.homes == {0: 1, 1: 1, 2: 2, 3: 2}
    assert {assignment.staff_index[i] for i, n in enumerate(notes) if n.voice == 1} == {2}


def _stream(notes: list) -> tuple:
    return build_score_source(notes=notes, grid=a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(8)),)),
                              brief=a_brief(), scoring=formed(a_scoring(), formation="keyboard_2"), total_bars=2, tempo_bpm=96)


def check_the_resolver_homes_a_silent_scored_voice_too() -> None:
    """Voice 1 is scored but plays nothing: the rest filler gives it rests, and the resolver homes it on its
    body's staff (keyboard_2's lower part -> 2) beside the sounding voice."""
    stream, header = _stream([a_note(pitch=72, onset=Fraction(0), voice=0)])
    layout = resolve_layout(notes=stream, header=header, config=config_for(formed(a_scoring(), formation="keyboard_2")), planned_homes=None)
    assert layout.homes == {0: 1, 1: 2} and len(layout.tags) == len(stream)


def check_the_lilypond_voice_lives_on_its_home_not_its_majority_staff(tmp_path) -> None:
    """Both voices planned native to the upper staff; voice 1 sounds C2 throughout, so every note of it
    migrates to the free lower staff -- its MAJORITY staff is the lower, its HOME the upper. Its Voice is
    hosted on "up" (HEAD's majority rule hosted it on "down"), and the lower staff, homing no voice, still
    exists in its clef for the visitor to change into (the staff was dropped when no voice was hosted)."""
    stream, header = _stream([a_note(pitch=72, onset=Fraction(b), duration=Fraction(1), voice=0) for b in (0, 1)]
                             + [a_note(pitch=36, onset=Fraction(b), duration=Fraction(1), voice=1) for b in (0, 1)])
    config = config_for(formed(a_scoring(), formation="keyboard_2"))
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes={0: 1, 1: 1})
    assert layout.homes == {0: 1, 1: 1}
    assert {layout.tags[i].staff_index for i, n in enumerate(stream) if n.voice == 1 and not n.is_rest} == {2}
    path = tmp_path / "homes.ly"
    write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=path, homes=layout.homes)
    text = path.read_text(encoding="utf-8")
    assert '\\new Voice = "upv1"' in text and '\\new Voice = "downv0"' not in text
    assert '\\new Staff = "down"' in text and '\\clef "bass"' in text.split('\\new Staff = "down"')[1]


def check_a_rest_after_an_excursion_prints_on_its_home_staff(tmp_path) -> None:
    """S1.0 C27: voice 1 (home the lower staff: its median is C2) climbs to C5 for bars 1-2 while voice 0 rests,
    so the run migrates to the free upper staff; its bar-3 rest is tagged HOME. The LilyPond voice changes
    back to "down" BEFORE that rest -- the writer used to change staff only before a sounding note, so the
    rest printed on the upper staff and the lower staff was blank in bar 3."""
    notes = ([a_note(pitch=72, onset=Fraction(b), duration=Fraction(1), voice=1) for b in (0, 1)]
             + [a_note(pitch=36, onset=Fraction(b), duration=Fraction(1), voice=1) for b in (3, 4, 5)]
             + [a_note(pitch=84, onset=Fraction(b), duration=Fraction(1), voice=0) for b in (3, 4, 5)])
    stream, header = build_score_source(notes=notes, grid=a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(8)),)),
                                        brief=a_brief(), scoring=formed(a_scoring(), formation="keyboard_2"), total_bars=6, tempo_bpm=96)
    config = config_for(formed(a_scoring(), formation="keyboard_2"))
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    rest = next(i for i, n in enumerate(stream) if n.voice == 1 and n.is_rest and n.bar == 3)
    assert layout.homes[1] == 2 and layout.tags[rest].staff_index == 2
    assert {layout.tags[i].staff_index for i, n in enumerate(stream) if n.voice == 1 and n.bar in (1, 2)} == {1}
    path = tmp_path / "rest.ly"
    write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=path, homes=layout.homes)
    voice = path.read_text(encoding="utf-8").split('\\new Voice = "downv0"')[1].split("}")[0]
    to_up, back_down, rest_at = (voice.index('\\change Staff = "up"'), voice.index('\\change Staff = "down"'),
                                 voice.index("R1"))
    assert to_up < back_down < rest_at, voice


def check_the_lilypond_writer_refuses_a_voice_with_no_home(tmp_path) -> None:
    """Must-reject: the writer reads A1's homes and invents none."""
    notes = [a_note(pitch=72, onset=Fraction(0), voice=0), a_note(pitch=48, onset=Fraction(0), voice=1)]
    scoring = formed(a_scoring(), formation="keyboard_2")
    stream, header = build_score_source(notes=notes, grid=a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(8)),)),
                                        brief=a_brief(), scoring=scoring, total_bars=2, tempo_bpm=96)
    config = config_for(scoring)
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    with pytest.raises(AssertionError, match=r"voices \[1\] have no home staff"):
        write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=tmp_path / "x.ly",
                       homes={0: 1})


def check_the_musicxml_directions_sit_on_the_given_home() -> None:
    """A voice's span sits on the staff its HOME names -- swapping the homes swaps the spans' staves, where the
    first-note rule would have read the stream."""
    annotation = build_sample_annotation()
    assert annotation.spans, "the sample annotation carries no span: the check compares nothing"
    placed = annotation_mx.bar_directions(annotation=annotation, geometry=_GEOMETRY, homes={0: 1, 1: 2})
    swapped = annotation_mx.bar_directions(annotation=annotation, geometry=_GEOMETRY, homes={0: 2, 1: 1})
    voice_of = {s.text: s.voice for s in annotation.spans}
    staves = {(text, staff) for entries in placed.values() for _p, staff, text, _m in entries if text in voice_of}
    swapped_staves = {(t, s) for entries in swapped.values() for _p, s, t, _m in entries if t in voice_of}
    assert staves and staves != swapped_staves
    assert all(staff == {0: 1, 1: 2}[voice_of[text]] for text, staff in staves if voice_of[text] in (0, 1))


def check_no_annotation_means_no_directions() -> None:
    assert annotation_mx.bar_directions(annotation=None, geometry=_GEOMETRY, homes={0: 1}) is None

