"""Checks for consort note phrasing + voicing (perf-render, BFO ear 2026-06-26;
render_mix M1/M2). The lead voice plays its instrument's fills crisp and detached;
a ducked voice cushions under it (longer/legato, softer attack); staccato is short
and hits harder. Played-length is a note-LENGTH/velocity change, not a keyswitch,
so it applies to ANY consort render (operator 2026-07-09); with no `curves`
(labels) or no `mix` the composed lengths are left untouched (the keyboard
byte-identity path). The fill/boost numbers are data now (the instrument mix + the
consort duck); these pin the structural behaviour, sourcing the values from the
shipped BFO wind-trio consort so they cannot drift."""
from fractions import Fraction

from exordium.exordium_writer import _Event, _apply_played_length
from humanisation.target import VoiceCurves
from mix.consort import load_consort
from mix.resolve import static_mix_plan

_, _CONSORT_MIX = load_consort("baroque_recorder_duo", voice_count=2)
# voice 0 leads, voice 1 ducks -- the M1/M2 static role.
_MIX = static_mix_plan(_CONSORT_MIX, lead_voice=0, total=Fraction(4))


def _ev(onset: Fraction, duration: Fraction, velocity: int, channel: int) -> _Event:
    return _Event(onset=onset, duration=duration, pitch=72,
                  channel=channel, velocity=velocity)


def _tick(onset: Fraction) -> int:
    return int(onset * 1920)


def _two(channel: int) -> list[_Event]:
    return [_ev(Fraction(0), Fraction(1, 4), 80, channel),
            _ev(Fraction(1, 4), Fraction(1, 4), 80, channel)]


def check_accompaniment_is_longer_and_softer_than_lead() -> None:
    events: list[_Event] = _two(0) + _two(1)
    labels: dict[int, str] = {_tick(Fraction(0)): "non_legato",
                              _tick(Fraction(1, 4)): "non_legato"}
    curves = {0: VoiceCurves(articulation=dict(labels)),
              1: VoiceCurves(articulation=dict(labels))}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    first: dict[int, _Event] = {e.channel: e for e in out if e.onset == Fraction(0)}
    lead, accomp = first[0], first[1]
    assert accomp.duration > lead.duration, (
        "the accompaniment cushions (more legato) than the detached lead"
    )
    # The duck's attack is trimmed BELOW the lead; the lead is never trimmed (it
    # may be boosted by its instrument's per-label bite -- the recorder's tongue
    # tuning, operator 2026-07-09 -- so pin the ordering, not a literal velocity).
    assert accomp.velocity < lead.velocity, "the duck attack is trimmed below the lead"
    assert lead.velocity >= 80, "the lead is not trimmed (it leads)"


def check_staccato_lead_is_short_and_boosted() -> None:
    events: list[_Event] = _two(0)
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): "staccato",
                                           _tick(Fraction(1, 4)): "non_legato"})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    stacc = next(e for e in out if e.onset == Fraction(0))
    assert stacc.velocity > 80, "the staccato lead lifts velocity for a harder attack"
    assert stacc.duration < Fraction(1, 8), "the staccato note is short"


def check_rest_preserves_the_natural_attack() -> None:
    # a short note with a long gap before the next is a real rest -> left alone
    events: list[_Event] = [_ev(Fraction(0), Fraction(1, 8), 80, 0),
                            _ev(Fraction(1), Fraction(1, 4), 80, 0)]
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato",
                                           _tick(Fraction(1)): "non_legato"})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    assert out[0].duration == Fraction(1, 8), "a rest-followed note keeps its length"


def check_no_curves_leaves_lengths_untouched() -> None:
    # No articulation labels/curves -> the played-length pass leaves the composed
    # lengths (the bare keyboard corpus path, byte-identical).
    events: list[_Event] = _two(0)
    out = _apply_played_length(events=events, curves=None, mix=_MIX)
    assert out == events, "no curves -> no played-length phrasing (byte-identity)"


def check_no_mix_leaves_lengths_untouched() -> None:
    # A render with no consort keeps note lengths; the fill phrasing needs a mix.
    events: list[_Event] = _two(0)
    out = _apply_played_length(
        events=events,
        curves={0: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato"})},
        mix=None)
    assert out == events, "no mix -> no fill phrasing (byte-identity)"


# --- A ducked note never sounds past the next onset (#0382) ----------------
#
# Every fill is at most 1, refused above it at load: a note held past the next
# onset in its own voice puts two sounding notes on that voice's MIDI channel,
# which the render's one-bend-per-channel temperament cannot tune. The sustained
# consorts' duck sits at exactly 1.0 (it was 1.02, a glide the loaded patches have
# no trigger for). These read the shipped sinfonia_trio duck, voice 1 ducking.

_, _TRIO = load_consort("sinfonia_trio", voice_count=3)
_TRIO_MIX = static_mix_plan(_TRIO, lead_voice=0, total=Fraction(4))


def _pitched(onset: Fraction, pitch: int, channel: int) -> _Event:
    return _Event(onset=onset, duration=Fraction(1, 4), pitch=pitch,
                  channel=channel, velocity=80)


def _ducked(first_pitch: int, second_pitch: int) -> list[_Event]:
    return [_pitched(Fraction(0), first_pitch, 1),
            _pitched(Fraction(1, 4), second_pitch, 1)]


_LABELLED = {1: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato",
                                          _tick(Fraction(1, 4)): "non_legato"})}


def check_a_ducked_repeated_pitch_releases_by_its_re_attack() -> None:
    out = _apply_played_length(events=_ducked(72, 72), curves=_LABELLED, mix=_TRIO_MIX)
    first = next(e for e in out if e.onset == Fraction(0))
    assert first.onset + first.duration <= Fraction(1, 4), (
        "a repeated pitch must release by the re-attack, else the note_off "
        "silences the new note"
    )


def check_a_ducked_pitch_change_releases_exactly_at_the_next_onset() -> None:
    out = _apply_played_length(events=_ducked(72, 74), curves=_LABELLED, mix=_TRIO_MIX)
    first = next(e for e in out if e.onset == Fraction(0))
    assert first.onset + first.duration == Fraction(1, 4), (
        "a ducked note at fill 1.0 is held right up to the next onset: no gap, and no "
        "overlap for one channel's temperament bend to mistune (#0382)"
    )
