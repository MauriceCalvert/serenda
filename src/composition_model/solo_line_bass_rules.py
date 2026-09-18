"""The solo line's bass anchors: what the ARCHITECTURE fixes, bar by bar (S3d, cello_prelude.md S8.13).

The anchors are drawn as one chain over SEGMENTS: a pedal run is one segment (every bar of it on one
pitch), the arch's close is one (every bar on the final bass), every other bar is its own. Each segment
offers its pitches inside the band, with an emission weight:

- the CLOSE: the tonic on its lowest seat in the band, the final bass (3 of 3 in the family);
- a pedal BLOCK whose pitch class is an open string: that string (5 of 5 in the major models);
- any other pedal: its pitch class in every octave of the band;
- a bar of a chain whose bass is its ROOT: the bar's root in every octave;
- a FREE bar: every member of the bar's chord in every octave, weighted by how often the model's own free
  anchors take that member (and reached, in `solo_line_bass`, as the family reaches that member).

A bar's chord is the grid's `(root pitch class, chord pitch classes)` at its downbeat.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby

from common.domain import ModelPlan
from common.domain_bass import NON_CHORD
from composition_model.solo_line_bass_grammar import BassGrammar
from theory.harmony_scale import parse_key

_PITCH_CLASSES = 12
_CLOSE = "close"
# A chord pitch class's member by its interval above the root (a diminished or augmented fifth, a
# diminished seventh included); an interval no chord builds names no member.
_MEMBER_OF = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth", 8: "fifth",
              9: "seventh", 10: "seventh", 11: "seventh"}

Chord = tuple[int, frozenset[int]]


@dataclass(frozen=True)
class Segment:
    """Bars `first_bar`-`last_bar` on one anchor; `options` are its pitches (MIDI, ascending), each with
    its emission weight and the member of the bar's chord it sounds; `kind` is what decided it
    (common.domain_bass ANCHOR_KINDS)."""
    first_bar: int
    last_bar:  int
    kind:      str
    options:   tuple[tuple[int, float, str], ...]


def member_of(*, pitch: int, chord: Chord) -> str:
    """The member of `chord` the pitch sounds, or `non_chord`."""
    root, pcs = chord
    if pitch % _PITCH_CLASSES not in pcs:
        return NON_CHORD
    member = _MEMBER_OF.get((pitch - root) % _PITCH_CLASSES)
    assert member is not None, f"chord pitch class {pitch % _PITCH_CLASSES} over root {root} is no chord member"
    return member


def segments(*, plan: ModelPlan, chords: tuple[Chord, ...], grammar: BassGrammar) -> tuple[Segment, ...]:
    """Every bar in exactly one segment, in order, each offering at least one pitch."""
    assert len(chords) == plan.bars, f"{plan.model}: {len(chords)} chords for {plan.bars} bars"
    close = next(a.first_bar for a in plan.arch if a.name == _CLOSE)
    assert all(p.last_bar < close or p.first_bar >= close for p in plan.pedals), (
        f"{plan.model}: a pedal run straddles the close at bar {close}; which of them holds its bass is undecided")
    out = []
    for owner, bars in groupby(range(1, plan.bars + 1), key=lambda bar: _owner(plan=plan, bar=bar, close=close)):
        found = tuple(bars)
        options = _options(plan=plan, owner=owner, chord=chords[found[0] - 1], grammar=grammar)
        assert options, f"{plan.model} bars {found[0]}-{found[-1]}: no {owner[0]} anchor fits the band {grammar.band}"
        out.append(Segment(first_bar=found[0], last_bar=found[-1], kind=owner[0], options=options))
    return tuple(out)


def _owner(*, plan: ModelPlan, bar: int, close: int) -> tuple[str, int]:
    """What decides the bar's anchor, and which instance of it: bars sharing an owner are one segment."""
    if bar >= close:
        return _CLOSE, 0
    pedal = next((i for i, p in enumerate(plan.pedals) if p.first_bar <= bar <= p.last_bar), None)
    if pedal is not None:
        return "pedal", pedal
    rooted = any(d.bass == "root" and d.first_bar <= bar <= d.last_bar for d in plan.devices)
    return ("root" if rooted else "free"), bar


def _options(*, plan: ModelPlan, owner: tuple[str, int], chord: Chord,
             grammar: BassGrammar) -> tuple[tuple[int, float, str], ...]:
    band = range(grammar.band[0], grammar.band[1] + 1)
    if owner[0] == "free":
        members = ((m, member_of(pitch=m, chord=chord)) for m in band)
        weighed = ((m, float(plan.bass.member(name)), name) for m, name in members if name != NON_CHORD)
        return tuple(option for option in weighed if option[1] > 0)
    return tuple((m, 1.0, member_of(pitch=m, chord=chord))
                 for m in _seats(plan=plan, owner=owner, chord=chord, band=band, grammar=grammar))


def _seats(*, plan: ModelPlan, owner: tuple[str, int], chord: Chord, band: range,
           grammar: BassGrammar) -> tuple[int, ...]:
    """The pitches a FIXED segment may stand on."""
    kind, which = owner
    if kind == _CLOSE:
        return tuple(m for m in band if m % _PITCH_CLASSES == parse_key(plan.home_key)[0])[:1]
    if kind == "root":
        return tuple(m for m in band if m % _PITCH_CLASSES == chord[0])
    pedal = plan.pedals[which]
    seats = tuple(m for m in band if m % _PITCH_CLASSES == pedal.pitch_class)
    opens = tuple(m for m in seats if m in grammar.open_strings)
    return opens if pedal.block and opens else seats
