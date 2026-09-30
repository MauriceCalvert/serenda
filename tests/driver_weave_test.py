"""Guards for the woven body's substitute-on-refuse loop and the weave material (finding #0376).

The pool's answer-clean walk can hand several draw offsets the same subject, and the weave is
deterministic (A005): a subject whose weave MATERIAL already refused must not be woven again.
REJECT halves (E007): a draw with DIFFERENT material after a refusal IS woven, and two pairs that
differ in a line have different material.
"""
import dataclasses
from fractions import Fraction

import driver_weave
from common.constants import FULL_MIDI_RANGE
from common.domain import GeneratedSubjectPair, Note, SubjectZones
from weave.weave_complex import from_pair, pair_material
from weave.weave_parts import WeaveParts

_METRE: tuple[int, int] = (4, 4)


def _dur(ss: tuple[str, ...]) -> list[Fraction]:
    return [Fraction(s) for s in ss]


def _triple() -> GeneratedSubjectPair:
    """A minor S + CS1 + CS2 triple (the committed cs2 reference's lines)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        subject_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                                "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        subject_pitch_levels=[0, -4, -3, -5, -2, -1, 0, -1, -2, -3, -2, -1, 0],
        answer_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        answer_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                               "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        answer_type="real",
        cs1_degrees=[1, 2, 3, 5, 6, 5, 6, 7, 6, 5],
        cs1_durations=_dur(("1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8")),
        cs1_pitch_levels=[0, 1, 2, 4, 5, 4, 5, 6, 5, 4],
        cs2_degrees=[3, 2, 1, 7, 6, 7, 1, 2, 1, 7],
        cs2_durations=_dur(("1/16", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8", "1/8", "1/16", "1/8")),
        cs2_pitch_levels=[0, -1, -2, -3, -4, -3, -2, -1, -2, -3],
        zones=SubjectZones(kopfmotiv_end=5, fortspinnung_end=9, kadenz_end=13, codetta_end=None),
        home_key="Am", metre=_METRE,
    )


def _other_cs2(pair: GeneratedSubjectPair, last_level: int) -> GeneratedSubjectPair:
    return dataclasses.replace(pair, cs2_pitch_levels=pair.cs2_pitch_levels[:-1] + [last_level])


def check_pair_material_ignores_what_the_weave_does_not_read() -> None:
    pair = _triple()
    other = dataclasses.replace(pair, answer_type="tonal", cs1_transform="retrograde",
                                stretto_offset=Fraction(1, 8), subject_alteration=[0] * 13)
    assert pair_material(pair) == pair_material(other)


def check_pair_material_differs_when_a_line_differs() -> None:
    pair = _triple()
    assert pair_material(pair) != pair_material(_other_cs2(pair, -2))
    assert pair_material(pair) != pair_material(dataclasses.replace(pair, home_key="Dm"))


def check_from_pair_builds_the_complex_from_the_material() -> None:
    pair = _triple()
    lines, key, metre = pair_material(pair)
    band = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
    cx = from_pair(pair=pair, compass=band, bands=band, centres={0: 72, 1: 60, 2: 48},
                   parts=WeaveParts(order=(0, 1, 2), first=0, foundation=2))
    assert [(ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines] == list(lines)
    assert (cx.key, cx.metre) == (key, metre)


@dataclasses.dataclass(frozen=True)
class _Brief:
    seed: int
    draw_offset: int = 0


def _substitute(monkeypatch, draws: list[GeneratedSubjectPair], plays: GeneratedSubjectPair):
    """Run the loop over ``draws`` (the first is the pair passed in, the rest the re-draws) with a weave
    that refuses every pair but ``plays``; return (the pair that played, the pairs actually woven)."""
    woven: list[GeneratedSubjectPair] = []
    redraws = iter(draws[1:])
    monkeypatch.setattr(driver_weave, "_draw_pair", lambda *, model, brief, tracer: next(redraws))

    def realise(*, pair, scoring, plan):
        woven.append(pair)
        return [Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)] \
            if pair is plays else None
    monkeypatch.setattr(driver_weave.weave_realise, "realise_notes", realise)
    played = driver_weave._weave_body_substituting(
        brief=_Brief(seed=7), plan=None, pair=draws[0], scoring=None, model=None, all_notes=[],
        tracer=None)
    return played, woven


def check_a_repeated_refused_subject_is_not_woven_again(monkeypatch) -> None:
    refused, plays = _triple(), _other_cs2(_triple(), -2)
    repeat = dataclasses.replace(refused)          # a fresh object, the same material
    played, woven = _substitute(monkeypatch, [refused, repeat, repeat, plays], plays)
    assert played is plays
    assert woven == [refused, plays], [pair_material(p)[0][2] for p in woven]


def check_a_different_subject_after_a_refusal_is_woven(monkeypatch) -> None:
    first, second, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    played, woven = _substitute(monkeypatch, [first, second, plays], plays)
    assert played is plays
    assert len(woven) == 3, woven
