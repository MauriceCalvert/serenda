"""Performance passes on the raw event list: chord roll (P4) and consort note
phrasing (P3 -- per-instrument played-length + lead/duck velocity). Split out of
``exordium_writer`` (M008 size); both are re-imported back so ``_build_mid`` and the
perf-render tests resolve them unchanged. Every pass is byte-neutral for the keyboard
corpus path (no consort mix / no dialects)."""
from fractions import Fraction

from common.constants import MIDI_DATA_MAX, MIN_PLAYED_VELOCITY
from common.note_event import NoteEvent as _Event
from humanisation.target import RenderTarget, VoiceCurves
from mix.instrument_mix import InstrumentMix
from mix.consort import DuckTreatment
from mix.resolve import MixPlan
from midi.subject_writer import _to_ticks, TICKS_PER_QUARTER, TICKS_PER_WHOLE

# Chord roll + voicing (perf-render P4). A block chord -- a vertical of at least
# this many notes attacking at one tick -- is spread by the target's
# chord_roll_ms per note (lowest-first for direction up) and its top note's
# velocity is lifted. A 2-note contrapuntal vertical stays unrolled, so a
# non-chordal keyboard genre is byte-identical through any target; and with
# target=None (the corpus path) the roll never runs at all. The target is the one
# every voice's dialect shares (`exordium_dialect.roll_dialect`); no shipped mix
# names a target that rolls, so since 2026-09-29 the roll runs in tests alone.
_BLOCK_CHORD_MIN_NOTES: int = 3
_TOP_OF_CHORD_VELOCITY_LIFT: int = 6
_MS_PER_MINUTE: int = 60_000

# The played-length ceiling on a REPEATED PITCH. A `fill` above 1 overlaps the next
# onset on purpose: a connection into the next note. Across a re-attack of the SAME
# pitch there is nothing to connect to -- one key, one string, one finger -- and the
# overlap is actively destructive: the writer emits that key's note_on BEFORE the
# previous note_off, so the release silences the note that just started. Measured
# 2026-08-15 on `output/canon/*.human.mid`: 94 overlaps per piece, 16 of them on a
# repeated pitch, each leaving 4-12 ticks (8-25 ms) of sound -- the click the
# operator hears and cannot place. A repeated pitch therefore releases the key
# exactly at the re-attack (the writer orders note_off before note_on at one tick,
# so touching re-articulates cleanly). Deleted with #0382's fill cap, restored when
# the operator lifted it (2026-09-17).
_REPEAT_MAX_FILL: Fraction = Fraction(1)


def _apply_chord_roll(
    events: list[_Event],
    target: RenderTarget | None,
    tempo_bpm: int,
) -> list[_Event]:
    """Spread block chords (perf-render P4): a vertical of at least
    `_BLOCK_CHORD_MIN_NOTES` notes attacking at one tick is staggered by the
    target's `chord_roll_ms` per note (lowest-first for direction up, highest
    first for down), and the top note's velocity is lifted. `target=None`, a zero
    `chord_roll_ms`, or a texture with no block chords leaves the events
    untouched -- so the corpus path and every contrapuntal genre are
    byte-identical.

    Scope is deliberate: a vertical is grouped by onset tick ACROSS voices, so
    any simultaneity of 3+ attacks on a chord-roll target is treated as a chord
    to spread -- this is the harpsichord idiom (the player rolls the chord
    whatever its voice-leading origin). A consort opts out the right way, by
    seating voices whose targets carry no `chord_roll` (`chord_roll_ms` 0), so
    independent wind/string lines are never desynchronised. *target* is the one
    dialect every voice shares (`exordium_dialect.roll_dialect`, which refuses voices
    that disagree)."""
    if target is None or target.chord_roll_ms <= 0.0:
        return events
    roll_ticks: int = round(
        target.chord_roll_ms * TICKS_PER_QUARTER * tempo_bpm / _MS_PER_MINUTE)
    if roll_ticks <= 0:
        return events
    by_onset: dict[int, list[int]] = {}
    for i, ev in enumerate(events):
        by_onset.setdefault(_to_ticks(ev.onset), []).append(i)
    out: list[_Event] = list(events)
    for indices in by_onset.values():
        if len(indices) < _BLOCK_CHORD_MIN_NOTES:
            continue
        ordered: list[int] = sorted(
            indices, key=lambda i: events[i].pitch,
            reverse=not target.chord_roll_up)
        top_index: int = max(indices, key=lambda i: events[i].pitch)
        for rank, i in enumerate(ordered):
            ev: _Event = events[i]
            delay: Fraction = Fraction(rank * roll_ticks, TICKS_PER_WHOLE)
            velocity: int = (
                min(MIDI_DATA_MAX, ev.velocity + _TOP_OF_CHORD_VELOCITY_LIFT)
                if i == top_index else ev.velocity
            )
            out[i] = _Event(
                onset=ev.onset + delay, duration=ev.duration, pitch=ev.pitch,
                channel=ev.channel, velocity=velocity)
    return out


def _ks_velocity(
    velocity: int,
    label: str | None,
    is_lead: bool,
    instrument: InstrumentMix,
    duck: DuckTreatment,
) -> int:
    """The note-on velocity for a keyswitch note (spec section 4.4, the ownership
    rule): a LEAD note lifts by the instrument's per-label boost (a staccato bite);
    a DUCKed note trims by the consort's `velocity_trim` (attack bite only -- its
    loudness still rides the dynamic CC). Neither does the other's job. The trim
    floors at `MIN_PLAYED_VELOCITY`, never at 1: velocity 1 is the keyswitch arm's."""
    if not is_lead:
        return max(MIN_PLAYED_VELOCITY, velocity - duck.velocity_trim)
    return min(MIDI_DATA_MAX, velocity + instrument.boost_for(label))


def _connection_fill(fill: Fraction, ev: _Event, later: list[_Event]) -> Fraction:
    """The played-length fill with the ceiling THIS PITCH's own re-attack imposes.

    A connection fill (> 1) holds the note past the next onset; a pitch cannot be
    slurred into itself -- one key, one string, one finger -- so the note is released
    exactly when the voice takes that pitch again, however many notes later that is
    (the writer orders `note_off` before `note_on` at one tick, so touching
    re-articulates cleanly). With the ADJACENT note repeating the pitch this is
    `_REPEAT_MAX_FILL` -- the 2026-08-15 rule, whose reasons stand above -- and every
    fill at or below 1 is untouched, which is every one authored outside a ring."""
    inter: Fraction = later[0].onset - ev.onset
    for nxt in later:
        if nxt.pitch != ev.pitch:
            continue
        # The fill that releases exactly AT that re-attack, whatever its distance.
        return min(fill, _REPEAT_MAX_FILL * (nxt.onset - ev.onset) / inter)
    return fill


def _voice_fill(
    label: str | None,
    ev: _Event,
    nxt: _Event,
    is_lead: bool,
    instrument: InstrumentMix,
    mix: MixPlan,
) -> Fraction:
    """The played-length fill for this note before its own re-attack caps it
    (`_connection_fill`).

    A DUCKed voice takes the consort's cushioning override, which REPLACES the
    instrument's table entire (spec section 5.1) -- a follower's length is the mix's
    business. A LEAD voice plays its instrument's per-label fill, except where the bow
    crosses to another string: there the string it leaves goes on vibrating and the
    note is held by the instrument's `string_ring` (`mix.mix_string_ring`). A pair that
    stays on one string is no crossing -- the finger simply stops the string already
    sounding -- and keeps its label's fill."""
    if not is_lead:
        return mix.duck.fill_for(label, instrument)
    if instrument.string_ring is None:
        return instrument.fill_for(label)
    return instrument.string_ring.fill_into(
        first=ev.pitch, second=nxt.pitch, otherwise=instrument.fill_for(label))


def _phrased_note(
    ev: _Event,
    later: list[_Event],
    ch: int,
    labels: dict[int, str],
    instrument: InstrumentMix,
    mix: MixPlan,
) -> _Event | None:
    """The re-phrased note for an consort render, or None to keep *ev* as-is.

    *later* is the rest of this voice, in onset order, its first entry the next note.

    None means "leave the natural re-attack": a simultaneous onset (a chord
    member, inter <= 0), or a real rest already following (gap beyond the
    instrument's rest_threshold fraction of the inter-onset gap). Otherwise the
    played length is a `fill` fraction of the gap to the next onset (`_voice_fill`:
    the lead's per-label fill or its string ring, the duck's cushioning override),
    released at this pitch's own re-attack (`_connection_fill`) -- and the velocity
    follows the same lead/duck role."""
    nxt: _Event = later[0]
    inter: Fraction = nxt.onset - ev.onset
    if inter <= 0:
        return None   # simultaneous onset (a chord member): leave it
    gap_after: Fraction = nxt.onset - (ev.onset + ev.duration)
    if gap_after > inter * instrument.rest_threshold:
        return None   # a real rest follows; keep the natural re-attack
    label: str | None = labels.get(_to_ticks(ev.onset))
    is_lead: bool = mix.is_lead(ch, ev.onset)
    fill: Fraction = _connection_fill(
        _voice_fill(label=label, ev=ev, nxt=nxt, is_lead=is_lead,
                    instrument=instrument, mix=mix), ev, later)
    return _Event(
        onset=ev.onset, duration=inter * fill, pitch=ev.pitch,
        channel=ev.channel,
        velocity=_ks_velocity(
            ev.velocity, label, is_lead, instrument, mix.duck))


def _apply_played_length(
    events: list[_Event],
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
) -> list[_Event]:
    """Set each note's played length + lead/duck velocity from its articulation
    label and the consort mix (perf-render P3, design 4 "overlap and keyswitch
    must agree"). This is a note-LENGTH/velocity change, not a keyswitch, so it
    applies to EVERY consort render -- the Sforzando velocity/duration audition
    path included (operator 2026-07-09), not only keyswitch dialects. A sampled
    library in Mono/legato mode glides between notes that touch or overlap and
    re-attacks only across a clear gap, so a uniform near-full length smears the
    whole line into one slur. The played length is a fraction (`fill`) of the gap
    to the next onset: a LEAD voice reads its instrument's per-label fill; a DUCKed
    voice the consort's cushioning override (spec section 5.1). A note already
    followed by a real rest keeps its natural attack. Untouched entirely with no
    `curves` (no articulation labels) or no `mix` -- the bare keyboard corpus path
    stays byte-identical. The keyswitch ARMING itself is gated on each voice's
    dialect in the channel-track builder (`exordium_dialect`)."""
    if curves is None or mix is None:
        return events
    out: list[_Event] = list(events)
    by_chan: dict[int, list[int]] = {}
    for i, ev in enumerate(events):
        by_chan.setdefault(ev.channel, []).append(i)
    for ch, indices in by_chan.items():
        voice_curves: VoiceCurves | None = curves.get(ch)
        if voice_curves is None or not voice_curves.articulation:
            continue
        instrument: InstrumentMix | None = mix.instrument_for(ch)
        if instrument is None:
            continue   # this voice has no mix entry: leave its lengths
        labels: dict[int, str] = voice_curves.articulation
        ordered: list[int] = sorted(indices, key=lambda i: events[i].onset)
        voice_events: list[_Event] = [events[i] for i in ordered]
        for pos, i in enumerate(ordered):
            if pos + 1 >= len(ordered):
                continue   # last note in the voice keeps its length
            phrased: _Event | None = _phrased_note(
                ev=events[i], later=voice_events[pos + 1:], ch=ch,
                labels=labels, instrument=instrument, mix=mix)
            if phrased is not None:
                out[i] = phrased
    return out
