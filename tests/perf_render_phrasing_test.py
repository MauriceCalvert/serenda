"""Checks for consort note phrasing + voicing (perf-render, BFO ear 2026-06-26;
render_mix M1/M2; the per-note records since 2026-09-29). The lead voice plays its
instrument's fills crisp and detached; a ducked voice cushions under it (longer/legato,
softer attack); staccato is short and hits harder. Played-length is a note-LENGTH/velocity
change, not a keyswitch, so it applies to ANY consort render (operator 2026-07-09); with no
`curves` (records) or no `mix` the performed lengths are left untouched (the keyboard
byte-identity path). The fill/boost numbers are data (the instrument mix + the consort duck);
these pin the structural behaviour, sourcing the values from the shipped consorts so they
cannot drift.

Each note carries a `NoteArticulation` (label, shaping, rest_follows). The ported #0487 and
#0488 are pinned here by must-reject fixtures: a note gated short by the player with no WRITTEN
rest is phrased (the old gap test skipped it), a small written rest keeps its release (the old
test filled it), and a detached fill plays `min(1, fill x shaping)` (the old pass played one
length per label)."""
import dataclasses
from fractions import Fraction

import pytest

from common.constants import MIDI_DATA_MAX, MIN_PLAYED_VELOCITY
from common.domain import Note
from exordium.exordium_writer import _Event, _apply_played_length, _role_velocity
from humanisation import load_profile
from humanisation.analysis import PhraseSpan
from humanisation.engine import humanise_with_articulation
from humanisation.target import NoteArticulation, VoiceCurves
from mix.consort import DuckTreatment, load_consort
from mix.resolve import static_mix_plan
from playability.playability_string_geometry import on_open_string, string_left_ringing

_, _CONSORT_MIX = load_consort("recorder_duo", voice_count=2)
# voice 0 leads, voice 1 ducks -- the M1/M2 static role.
_MIX = static_mix_plan(_CONSORT_MIX, lead_voice=0, total=Fraction(4))


def _art(label: str, shaping: Fraction = Fraction(1), rest_follows: bool = False) -> NoteArticulation:
    return NoteArticulation(label=label, shaping=shaping, rest_follows=rest_follows)


def _curves(events: list[_Event], label: str = "non_legato",
            shaping: Fraction = Fraction(1)) -> VoiceCurves:
    """One record per event of a one-voice list: *label* and *shaping* throughout, the last note
    followed by the voice's end (a written rest)."""
    last: Fraction = max(e.onset for e in events)
    return VoiceCurves(articulation={
        _tick(e.onset): _art(label, shaping, rest_follows=e.onset == last) for e in events})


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
    curves = {0: _curves(_two(0)), 1: _curves(_two(1))}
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
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): _art("staccato"),
                                           _tick(Fraction(1, 4)): _art("non_legato", rest_follows=True)})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    stacc = next(e for e in out if e.onset == Fraction(0))
    assert stacc.velocity > 80, "the staccato lead lifts velocity for a harder attack"
    assert stacc.duration < Fraction(1, 8), "the staccato note is short"


def check_rest_preserves_the_natural_attack() -> None:
    # a note before a WRITTEN rest keeps its performed event whole
    events: list[_Event] = [_ev(Fraction(0), Fraction(1, 8), 80, 0),
                            _ev(Fraction(1), Fraction(1, 4), 80, 0)]
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): _art("non_legato", rest_follows=True),
                                           _tick(Fraction(1)): _art("non_legato", rest_follows=True)})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    assert out[0] == events[0], "a note before a written rest keeps its length and velocity"


def check_no_curves_leaves_lengths_untouched() -> None:
    # No records/curves -> the played-length pass leaves the performed
    # lengths (the bare keyboard corpus path, byte-identical).
    events: list[_Event] = _two(0)
    out = _apply_played_length(events=events, curves=None, mix=_MIX)
    assert out == events, "no curves -> no played-length phrasing (byte-identity)"


def check_no_mix_leaves_lengths_untouched() -> None:
    # A render with no consort keeps note lengths; the fill phrasing needs a mix.
    events: list[_Event] = _two(0)
    out = _apply_played_length(events=events, curves={0: _curves(events)}, mix=None)
    assert out == events, "no mix -> no fill phrasing (byte-identity)"


# --- The written rest (the ported #0487) -------------------------------------


def check_a_gated_note_with_no_written_rest_is_phrased() -> None:
    """MUST-REJECT the old gap test: the player gated this note to 0.6 of its gap (a ritardando
    delayed the next attack), and no rest is written. The old pass read `gap > 0.3 x inter` as a rest
    and left it; the record says no rest follows, so it plays its fill."""
    events: list[_Event] = [_ev(Fraction(0), Fraction(3, 20), 80, 0),
                            _ev(Fraction(1, 4), Fraction(1, 4), 80, 0)]
    out = _apply_played_length(events=events, curves={0: _curves(events)}, mix=_MIX)
    fill: Fraction = _CONSORT_MIX.mixes[0].fill_for("non_legato")
    assert out[0].duration == Fraction(1, 4) * fill, (
        f"a note gated short with no written rest must play its fill, got {out[0].duration}")


def check_a_written_rest_keeps_its_release_however_small() -> None:
    """MUST-REJECT the old gap test the other way: a written rest after a note played to 0.9 of its gap
    was below the 0.3 threshold, so the old pass filled it; the score says a rest follows, so the note
    keeps its performed release."""
    events: list[_Event] = [_ev(Fraction(0), Fraction(9, 40), 80, 0),
                            _ev(Fraction(1, 4), Fraction(1, 4), 80, 0)]
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): _art("non_legato", rest_follows=True),
                                           _tick(Fraction(1, 4)): _art("non_legato", rest_follows=True)})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    assert out[0] == events[0], "a written rest keeps the humanised release, whatever its size"


def check_a_ducked_note_before_a_rest_keeps_its_velocity() -> None:
    """A rest governs the whole event: a ducked note before a written rest takes neither the duck's
    fill nor its velocity trim (the render_mix 5.1 rule, unchanged)."""
    events: list[_Event] = [_ev(Fraction(0), Fraction(1, 8), 80, 1),
                            _ev(Fraction(1), Fraction(1, 4), 80, 1)]
    curves = {1: VoiceCurves(articulation={_tick(Fraction(0)): _art("non_legato", rest_follows=True),
                                           _tick(Fraction(1)): _art("non_legato", rest_follows=True)})}
    out = _apply_played_length(events=events, curves=curves, mix=_MIX)
    assert out == events


def check_a_note_claiming_a_successor_it_lacks_is_refused() -> None:
    """MUST-REJECT: the voice's last note with rest_follows False -- the records and the events
    disagree, and the pass would phrase against a next note that does not exist."""
    events: list[_Event] = _two(0)
    curves = {0: VoiceCurves(articulation={_tick(e.onset): _art("non_legato") for e in events})}
    with pytest.raises(AssertionError, match="claims no written rest follows"):
        _apply_played_length(events=events, curves=curves, mix=_MIX)


def check_a_voice_missing_one_articulation_is_refused() -> None:
    """MUST-REJECT: a voice with records that lack one note's tick. The old pass played that note the
    default fill silently."""
    events: list[_Event] = _two(0)
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): _art("non_legato")})}
    with pytest.raises(AssertionError, match="no articulation record at tick 480"):
        _apply_played_length(events=events, curves=curves, mix=_MIX)


# --- The player's shaping (the ported #0488) ----------------------------------


_, _SOLO_CONSORT = load_consort("cello_solo", voice_count=1)
_SOLO = static_mix_plan(_SOLO_CONSORT, lead_voice=0, total=Fraction(4))
_STEP: Fraction = Fraction(1, 16)


def _line(pitches: list[tuple[Fraction, int]]) -> list[_Event]:
    return [_Event(onset=onset, duration=_STEP, pitch=pitch, channel=0, velocity=80)
            for onset, pitch in pitches]


def _played(events: list[_Event], label: str = "non_legato",
            shaping: Fraction = Fraction(1)) -> list[_Event]:
    out = _apply_played_length(events=events, curves={0: _curves(events, label, shaping)}, mix=_SOLO)
    return sorted(out, key=lambda e: e.onset)


def check_the_shaping_scales_a_detached_fill() -> None:
    """MUST-REJECT #0488: the old pass played every staccato of a voice at one `inter x fill`. A cello
    staccato pair on one string (no ring) with shaping 3/4 plays 3/4 of its fill; unshaped, the fill."""
    pair = _line([(Fraction(0), 57), (_STEP, 59)])
    fill: Fraction = _SOLO_CONSORT.mixes[0].fill_for("staccato")
    assert _played(pair, "staccato", Fraction(3, 4))[0].duration == _STEP * fill * Fraction(3, 4)
    assert _played(pair, "staccato")[0].duration == _STEP * fill


def check_a_strong_beat_shaping_touches_at_most() -> None:
    """A shaping above 1 (a strong beat) lengthens a detached fill up to touching the next onset, never
    past it: the player's lift never turns a detached note into a connection."""
    pair = _line([(Fraction(0), 57), (_STEP, 59)])
    fill: Fraction = _SOLO_CONSORT.mixes[0].fill_for("staccato")
    assert _played(pair, "staccato", Fraction(11, 10))[0].duration == _STEP * fill * Fraction(11, 10)
    assert _played(pair, "tenuto", Fraction(5, 4))[0].duration == _STEP


def check_the_shaping_leaves_a_connection_fill_alone() -> None:
    """The string ring (a fill above 1) is the string's physics: an upward crossing with shaping 1/2
    still rings to 1.5 x inter. A duck's fill of exactly 1.0 is a detached fill (touching), so the
    shaping DOES scale it -- the follower lifts its weak beats too."""
    crossing = _line([(Fraction(0), 53), (_STEP, 60)])
    assert _played(crossing, "non_legato", Fraction(1, 2))[0].duration == _STEP * Fraction(3, 2)
    ducked = [_pitched(Fraction(0), 72, 1), _pitched(Fraction(1, 4), 74, 1)]
    duck_fill = _TRIO.balance.duck.default_fill_override
    assert duck_fill == 1
    out = _apply_played_length(events=ducked, curves={1: _curves(ducked, "non_legato", Fraction(1, 2))},
                               mix=static_mix_plan(_TRIO, lead_voice=0, total=Fraction(4)))
    assert out[0].duration == Fraction(1, 4) * duck_fill * Fraction(1, 2)


def check_a_bowed_line_overlaps_only_where_the_string_rings() -> None:
    """A 12-note cello line under mixed shapings: every note sounding past the next onset is a pair the
    bow leaves ringing (an upward crossing -- or, with the cello's open strings switched on, a downward
    one off an open string: A3 -> F3 here), and no pitch is re-attacked while it sounds."""
    pitches: list[int] = [41, 48, 55, 62, 60, 57, 53, 48, 55, 57, 62, 41]
    shapings: list[Fraction] = [Fraction(n, 8) for n in (9, 7, 8, 10, 6, 8, 9, 7, 10, 8, 6, 8)]
    events = _line([(i * _STEP, p) for i, p in enumerate(pitches)])
    last: Fraction = events[-1].onset
    curves = VoiceCurves(articulation={
        _tick(e.onset): _art("staccato", s, rest_follows=e.onset == last) for e, s in zip(events, shapings)})
    played = sorted(_apply_played_length(events=events, curves={0: curves}, mix=_SOLO), key=lambda e: e.onset)
    ring = _SOLO_CONSORT.mixes[0].string_ring
    assert ring is not None
    overlaps: int = 0
    for a, b in zip(played, played[1:]):
        if a.onset + a.duration > b.onset:
            overlaps += 1
            assert string_left_ringing(first=a.pitch, second=b.pitch, geometry=ring.geometry) or (
                ring.resonance() is not None and on_open_string(a.pitch, ring.geometry)), (a, b)
    assert overlaps, "the line crosses up at least once, so something must ring"
    for i, a in enumerate(played):
        for b in played[i + 1:]:
            assert b.pitch != a.pitch or a.onset + a.duration <= b.onset, (a, b)


def _humanised_run(pitches: list[int]) -> tuple[list[_Event], VoiceCurves]:
    """One 3/4 bar of cello semiquavers (and a closing crotchet) humanised as cello/cantabile at 0.4:
    the performed events and their records."""
    notes = [Note(pitch=p, onset=i * _STEP, duration=_STEP, voice=0, degree=1) for i, p in enumerate(pitches)]
    notes.append(Note(pitch=pitches[-1] + 2, onset=len(pitches) * _STEP, duration=Fraction(1, 4), voice=0,
                      degree=1))
    performed, records = humanise_with_articulation(
        notes=notes, base_velocity={0: 80}, profile=load_profile(instrument="cello", style="cantabile"),
        metre=(3, 4), tempo_bpm=59, bar_length=Fraction(3, 4),
        phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)], intensity=0.4, melody=0)
    events = [_Event(onset=n.onset, duration=n.duration, pitch=n.pitch, channel=0, velocity=n.velocity)
              for n in performed]
    return events, VoiceCurves(articulation=records[0])


def _staccato_ratios(events: list[_Event], curves: VoiceCurves) -> set[Fraction]:
    played = sorted(_apply_played_length(events=events, curves={0: curves}, mix=_SOLO), key=lambda e: e.onset)
    return {a.duration / (b.onset - a.onset) for a, b in zip(played, played[1:])
            if curves.note_at(_tick(a.onset)).label == "staccato"}


def check_a_consort_line_plays_more_than_one_length_per_label() -> None:
    """#0488 end to end: a rising scale on the A string (no crossing, so no ring; no peak before the
    last) humanised by the real humaniser plays its staccato at several lengths -- one per metric
    position -- where the old pass played them all at the fill. MUST-REJECT twin: the same records with
    the shaping forced to 1 give exactly one length."""
    events, curves = _humanised_run([57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76])
    assert len(_staccato_ratios(events, curves)) >= 4
    flat = VoiceCurves(articulation={
        tick: dataclasses.replace(note, shaping=Fraction(1)) for tick, note in curves.articulation.items()})
    assert _staccato_ratios(events, flat) == {_SOLO_CONSORT.mixes[0].fill_for("staccato")}


# --- The connection fill stops at a repeated pitch ---------------------------
#
# A duck fill above 1 connects each ducked note into the next (the sustained
# consorts sat at 1.02 before #0382; the cap was lifted 2026-09-17, #0469). A
# repeated pitch cannot be connected into -- one key, one string -- and the
# overlap makes the writer emit that key's note_on BEFORE the previous note_off,
# so the sampler's release silences the note that just started. These use the
# shipped wind_trio duck with its default fill set to a 1.02 connection,
# voice 1 ducking.

_, _TRIO = load_consort("wind_trio", voice_count=3)
_CONNECTED = dataclasses.replace(_TRIO, balance=dataclasses.replace(
    _TRIO.balance, duck=dataclasses.replace(
        _TRIO.balance.duck, default_fill_override=Fraction(51, 50))))
_TRIO_MIX = static_mix_plan(_CONNECTED, lead_voice=0, total=Fraction(4))


def _pitched(onset: Fraction, pitch: int, channel: int) -> _Event:
    return _Event(onset=onset, duration=Fraction(1, 4), pitch=pitch,
                  channel=channel, velocity=80)


def _ducked(first_pitch: int, second_pitch: int) -> list[_Event]:
    return [_pitched(Fraction(0), first_pitch, 1),
            _pitched(Fraction(1, 4), second_pitch, 1)]


_LABELLED = {1: _curves(_ducked(72, 72))}


def check_a_ducked_repeated_pitch_releases_by_its_re_attack() -> None:
    out = _apply_played_length(events=_ducked(72, 72), curves=_LABELLED, mix=_TRIO_MIX)
    first = next(e for e in out if e.onset == Fraction(0))
    assert first.onset + first.duration <= Fraction(1, 4), (
        "a repeated pitch must release by the re-attack, else the note_off "
        "silences the new note"
    )


def check_a_ducked_pitch_change_still_overlaps_for_the_connection() -> None:
    out = _apply_played_length(events=_ducked(72, 74), curves=_LABELLED, mix=_TRIO_MIX)
    first = next(e for e in out if e.onset == Fraction(0))
    assert first.onset + first.duration > Fraction(1, 4), (
        "the duck's connection fill (>1) still overlaps across a pitch change"
    )


# ---------------------------------------------------------------------------
# The bow changes strings (operator ear 2026-09-18). A note the line crosses AWAY
# FROM is held past the next onset by the instrument's `string_ring`: the string it
# left goes on vibrating under the next note. A pair on ONE string keeps its label's
# fill, and a note is always released when its own pitch is re-attacked.
# ---------------------------------------------------------------------------


def check_a_string_crossing_rings_under_the_next_note() -> None:
    # F3 -> C4: a fifth, so the bow leaves the D string and it goes on sounding.
    played = _played(_line([(Fraction(0), 53), (_STEP, 60)]))
    assert played[0].onset + played[0].duration > played[1].onset, (
        "the string the bow left must still be sounding under the next note")


def check_a_step_on_one_string_does_not_ring() -> None:
    # REJECTED fixture: a step is no crossing -- the finger stops the string already
    # sounding, so the note releases before the next attack exactly as it always did.
    played = _played(_line([(Fraction(0), 53), (_STEP, 55)]))
    assert played[0].onset + played[0].duration < played[1].onset, (
        "a step along one string must not ring: the string cannot ring under itself")


def check_the_ring_releases_at_its_own_re_attack() -> None:
    # The ring would reach past the third note, which re-takes the first note's pitch --
    # one string, one finger. The note is released exactly at that re-attack. The re-attack
    # sits INSIDE the ring (1.5 x 1/16 = 6/64), so a cap that looks only at the adjacent
    # note would let the ring run on to 6/64 and fail this.
    third: Fraction = Fraction(5, 64)
    played = _played(_line([(Fraction(0), 53), (_STEP, 60), (third, 53)]))
    assert played[0].onset + played[0].duration == third, (
        "a pitch may never be re-attacked while it is still sounding")


def check_a_ducked_note_never_trims_to_the_arm_velocity() -> None:
    """MUST-REJECT: a duck's `velocity_trim` subtracts from a soft attack; floored at 1 it would
    write a played note at the keyswitch arm's reserved velocity, which every reader of the render
    takes for an arm. It floors at MIN_PLAYED_VELOCITY. The HOLD half: a lead note is not trimmed,
    only lifted by its label's boost."""
    instrument = _SOLO.instrument_for(0)
    assert instrument is not None
    duck = DuckTreatment(velocity_trim=6)
    assert _role_velocity(3, "non_legato", False, instrument, duck) == MIN_PLAYED_VELOCITY
    assert _role_velocity(80, "staccato", True, instrument, duck) == min(
        MIDI_DATA_MAX, 80 + instrument.boost_for("staccato"))
