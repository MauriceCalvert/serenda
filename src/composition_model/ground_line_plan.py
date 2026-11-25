"""The PLAN of a ground line: every statement's key, bass path, windows and chords, drawn before a note is written
(`docs/Tier3_Design/chaconne/_readme.md` S8.1).

The planner reads the slice's form and ground: each arc row draws one option of its family that serves its
statement's mode, the reprise takes its source statement's option, and the harmony is derived over every window
(`ground_line_harmony`). A statement enters on its entry beat and covers whole bars from there; its windows run from
that beat to the next downbeat, then from the downbeat to the entry beat, alternately.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from composition_model.ground_line_harmony import window_chords
from composition_model.ground_line_rules import GroundLineRules
from rng import RngSource
from theory.harmony_scale import parse_key

_PITCH_CLASSES = 12


@dataclass(frozen=True)
class Window:
    start: Fraction
    end: Fraction
    bass_pc: int
    chord_pcs: frozenset[int]


@dataclass(frozen=True)
class Statement:
    number: int
    key: str
    family: str
    path: tuple[int, ...]
    windows: tuple[Window, ...]
    rate: str
    texture: str
    high_point: str | None

    @property
    def start(self) -> Fraction:
        return self.windows[0].start

    @property
    def end(self) -> Fraction:
        return self.windows[-1].end


def plan_statements(*, rules: GroundLineRules, section_keys: tuple[str, ...], rng: RngSource) -> tuple[Statement, ...]:
    """Every statement of the piece, its ground drawn and its harmony derived."""
    sections = rules.value("form", "sections")
    assert len(section_keys) == len(sections), f"{len(sections)} sections need {len(sections)} keys, got {section_keys}"
    keys = [key for section, key in zip(sections, section_keys) for _ in range(section["statements"])]
    arc = rules.value("form", "arc")
    reprise = rules.value("form", "reprise")
    families = rules.docs["ground"]["families"]
    paths: list[tuple[int, ...]] = []
    for row, key in zip(arc, keys):
        if row["statement"] == reprise["statement"]:
            paths.append(paths[reprise["sounds"] - 1])
            continue
        mode = parse_key(key)[1]
        paths.append(tuple(rng.choice([o["value"]["path"] for o in families[row["family"]]
                                       if mode in o["value"]["modes"]])))
    return tuple(_statement(rules=rules, row=row, key=key, following=keys[min(i + 1, len(keys) - 1)], path=path)
                 for i, (row, key, path) in enumerate(zip(arc, keys, paths)))


def _statement(*, rules: GroundLineRules, row: dict, key: str, following: str, path: tuple[int, ...]) -> Statement:
    tonic, mode = parse_key(key)
    chords = window_chords(path=path, mode=mode, cadence_mode=parse_key(following)[1], rules=rules)
    beats_per_bar, beat_unit = rules.value("form", "metre")
    beat = Fraction(1, beat_unit)
    entry = rules.value("form", "statement", "entry_beat")
    lengths = ((beats_per_bar - entry + 1) * beat, (entry - 1) * beat)
    onset = (entry - 1) * beat + (row["statement"] - 1) * rules.value("form", "statement", "bars") * beats_per_bar * beat
    windows = []
    for index, (bass, chord) in enumerate(zip(path, chords)):
        length = lengths[index % len(lengths)]  # lawcheck: L028 windows alternate entry-to-downbeat and downbeat-to-entry
        windows.append(Window(start=onset, end=onset + length, bass_pc=(tonic + bass) % _PITCH_CLASSES,  # lawcheck: L028 pitch-class fold
                              chord_pcs=frozenset((tonic + pc) % _PITCH_CLASSES for pc in chord)))  # lawcheck: L028 pitch-class fold
        onset += length
    # An arpeggiated statement holds one chord per window at the arc's rate and breaks it at the arpeggiation's.
    rate = rules.value("texture", "arpeggiation")["rate"] if row["texture"] == "arpeggiated" else row["rate"]
    return Statement(number=row["statement"], key=key, family=row["family"], path=path, windows=tuple(windows),
                     rate=rate, texture=row["texture"], high_point=row.get("high_point"))
