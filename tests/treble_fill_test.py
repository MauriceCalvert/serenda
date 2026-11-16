"""The treble fill: an instrument mix's `treble_fill` (mix.mix_treble_fill), a connecting fill that rises with pitch,
and its place in the consort played-length pass (exordium_played_length._performed_note). Operator, by ear,
2026-11-16: the piano's upper register "plinky", "the player lifts his finger too quickly".

MUST REJECT: a block missing a key or carrying an unknown one; a key that is not an int MIDI key (a bool, a float,
out of range); from_key at or above to_key; a fill at or below 1 (a detached length is the articulation table's); a
fill above MAX_FILL; a rise from a connecting fill ABOVE the treble fill (it would shorten the treble).
HOLD: a detached fill is untouched; a connecting fill is itself at and below from_key, the treble fill at and above
to_key, exactly linear between; the piano states one at least as long as each of its connecting fills; in the
played-length pass a treble note is held longer than a bass one, a staccato is not, and a repeated pitch still
releases at its re-attack.
"""
from fractions import Fraction

import pytest

from common.constants import ARTICULATION_LABELS
from exordium.exordium_writer import _Event, _apply_played_length
from humanisation.target import NoteArticulation, VoiceCurves
from mix.consort import load_consort
from mix.instrument_mix import build_instrument_mix, load_instrument_mix
from mix.mix_treble_fill import TrebleFill, build_treble_fill
from mix.resolve import static_mix_plan

_GOOD: dict = {"from_key": 48, "to_key": 84, "fill": 2}


@pytest.mark.parametrize("raw", [
    {"from_key": 48, "to_key": 84},                                # a key missing
    {**_GOOD, "curve": "linear"},                                  # an unknown key
    {**_GOOD, "from_key": True},                                   # a bool is no MIDI key
    {**_GOOD, "to_key": 84.0},                                     # a float is no MIDI key
    {**_GOOD, "to_key": 128},                                      # beyond MIDI
    {**_GOOD, "from_key": 84},                                     # from_key == to_key: no register
    {**_GOOD, "from_key": 90},                                     # from_key above to_key
    {**_GOOD, "fill": 1},                                          # not a connecting fill
    {**_GOOD, "fill": 0.9},                                        # a detached fill
    {**_GOOD, "fill": "5/2"},                                      # above MAX_FILL
    "48-84",                                                       # not a mapping
])
def check_refuses_a_malformed_treble_fill(raw: object) -> None:
    with pytest.raises(AssertionError):
        build_treble_fill(raw, "probe")


def check_refuses_a_rise_that_would_shorten_the_treble() -> None:
    treble = TrebleFill(from_key=48, to_key=84, fill=Fraction(5, 4))
    with pytest.raises(AssertionError, match="SHORTEN"):
        treble.fill_at(Fraction(3, 2), 70)


def check_an_absent_block_is_none_and_the_mix_refuses_a_bad_one() -> None:
    assert build_treble_fill(None, "probe") is None
    with pytest.raises(AssertionError):
        build_instrument_mix({"target": "vcsl", "treble_fill": {"from_key": 48}}, "probe")


def check_the_rise_is_linear_between_its_keys_and_flat_outside() -> None:
    treble = TrebleFill(from_key=48, to_key=84, fill=Fraction(2))
    base = Fraction(29, 25)
    assert treble.fill_at(base, 30) == base
    assert treble.fill_at(base, 48) == base
    assert treble.fill_at(base, 66) == base + (2 - base) / 2
    assert treble.fill_at(base, 84) == 2
    assert treble.fill_at(base, 100) == 2


def check_a_detached_fill_is_untouched() -> None:
    treble = TrebleFill(from_key=48, to_key=84, fill=Fraction(2))
    for fill in (Fraction(2, 5), Fraction(9, 10), Fraction(1)):
        assert treble.fill_at(fill, 96) == fill


def check_the_piano_rises_from_every_connecting_fill_it_states() -> None:
    """The shipped piano states a rise, and each connecting fill it rises from -- its own and its consort duck's --
    lies at or below the treble fill, so the treble never shortens (fill_at would refuse at render)."""
    mix = load_instrument_mix("piano")
    assert mix.treble_fill is not None
    _, consort = load_consort("piano", voice_count=2)
    duck = static_mix_plan(consort, lead_voice=0, total=Fraction(4)).duck
    fills = [*(mix.fill_for(label) for label in ARTICULATION_LABELS),
             *(duck.fill_for(label, mix) for label in ARTICULATION_LABELS)]
    assert all(f <= mix.treble_fill.fill for f in fills if f > 1)


def _ticks(onset: Fraction) -> int:
    return int(onset * 1920)


def _played(pitches: list[int], label: str) -> list[_Event]:
    """A one-voice piano line of sixteenths on the LEADING hand, each note *label*, the last before a rest."""
    _, consort = load_consort("piano", voice_count=2)
    plan = static_mix_plan(consort, lead_voice=0, total=Fraction(4))
    step = Fraction(1, 16)
    events = [_Event(onset=i * step, duration=step, pitch=p, channel=0, velocity=80) for i, p in enumerate(pitches)]
    last = events[-1].onset
    curves = VoiceCurves(articulation={
        _ticks(e.onset): NoteArticulation(label=label, shaping=Fraction(1), rest_follows=e.onset == last)
        for e in events})
    return sorted(_apply_played_length(events=events, curves={0: curves}, mix=plan), key=lambda e: e.onset)


def check_the_treble_is_held_longer_than_the_bass() -> None:
    mix = load_instrument_mix("piano")
    step = Fraction(1, 16)
    low = _played([40, 41, 40], "legato")[0]
    high = _played([96, 97, 96], "legato")[0]
    assert low.duration == step * mix.fill_for("legato")
    assert high.duration == step * mix.treble_fill.fill
    assert high.duration > low.duration


def check_a_staccato_treble_note_still_lifts() -> None:
    mix = load_instrument_mix("piano")
    assert _played([96, 97, 96], "staccato")[0].duration == Fraction(1, 16) * mix.fill_for("staccato")


def check_a_repeated_treble_pitch_releases_at_its_reattack() -> None:
    assert _played([96, 96, 97], "legato")[0].duration == Fraction(1, 16)
