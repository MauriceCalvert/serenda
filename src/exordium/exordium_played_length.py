"""The consort played-length pass (perf-render P3): each note's sounding length and lead/duck
velocity from its performance record and the consort mix (render_mix.md section 5.1).

Moved out of ``exordium_perf`` (M008 size) and rebuilt on 2026-09-29 (the Philharmonia cello
landing, phase A, the ported #0487 and #0488) around one record per note,
``humanisation.target.NoteArticulation``: the humaniser holds the written score and the player's
per-note gate, and the render needs three facts from them it cannot recover from the performed
events. The pass used to infer them and got two wrong:

- **whether a written rest follows** (#0487). It read the PERFORMED gap, which already holds the
  gate and the rubato, so a note in a ritardando -- its successor delayed, its own length kept --
  read as "a rest follows" and skipped its phrasing (13 of 295 notes in the F minor 1006 cello
  prelude, 4 of them losing their string ring). The record carries the SCORE's answer;
- **how long this note is, as the player shapes it** (#0488). ``inter x fill`` replaced the
  player's gate entire, so a consort voice played one length per label: 102 short bows of that
  prelude at one 0.85 while the humaniser had lifted every weak semiquaver. The record carries the
  gate's shaping, and a detached fill (at or below 1) plays ``min(1, fill x shaping)``. A
  connection fill above 1 -- the string ring -- is the string's physics, not the bow, and plays
  as authored.

A note before a written rest and the voice's last note keep their performed event whole, length and
velocity alike, exactly as a detected rest did before. A chord is phrased as one attack: each member
measures to the voice's next strictly later onset, so the members release together (G3d design S7.4;
before G3d every member but one kept its event whole). Every other note of a voice
that carries records is phrased; a record missing for any of them is refused (``VoiceCurves.
note_at``), never a default fill. The pass runs BEFORE the chord roll (``exordium_shape``): the records
are keyed by the humanised onsets, which the roll moves.
"""
from fractions import Fraction

from common.constants import MIDI_DATA_MAX, MIN_PLAYED_VELOCITY
from common.note_event import NoteEvent as _Event
from humanisation.target import NoteArticulation, VoiceCurves
from mix.consort import DuckTreatment
from mix.instrument_mix import InstrumentMix
from mix.resolve import MixPlan
from midi.subject_writer import _to_ticks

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
# The longest a SHAPED fill plays: touching the next onset. A detached fill shaped
# above its authored value on a strong beat stops there -- the player's lift never
# turns a detached note into a connection, which is the ring's and the data's to say.
_SHAPED_FILL_CEILING: Fraction = Fraction(1)


def _role_velocity(
    velocity: int,
    label: str,
    is_lead: bool,
    instrument: InstrumentMix,
    duck: DuckTreatment,
) -> int:
    """The note-on velocity for a phrased note (spec section 4.4, the ownership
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
    label: str,
    ev: _Event,
    nxt: _Event,
    is_lead: bool,
    instrument: InstrumentMix,
    mix: MixPlan,
) -> Fraction:
    """The authored fill for this note, before the player's shaping (`_played_fill`) and its
    own re-attack (`_connection_fill`).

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


def _played_fill(fill: Fraction, shaping: Fraction) -> Fraction:
    """The fill this note plays: a detached fill (at or below 1) scaled by the player's shaping,
    touching at most; a connection fill (above 1, the string ring) as authored."""
    if fill > 1:
        return fill
    return min(_SHAPED_FILL_CEILING, fill * shaping)


def _performed_note(
    ev: _Event,
    later: list[_Event],
    ch: int,
    curves: VoiceCurves,
    instrument: InstrumentMix,
    mix: MixPlan,
) -> _Event:
    """This note as the consort plays it. *later* is the rest of its voice in onset order.

    A written rest after it (or the voice's end) keeps its humanised event whole; otherwise it plays
    `inter x fill`, the fill being its role's authored one (`_voice_fill`) shaped by the player
    (`_played_fill`) and released at its own pitch's re-attack (`_connection_fill`), and its velocity
    follows the same role. `inter` runs to the voice's next STRICTLY later onset, so every member of a
    chord -- performed at its line note's onset with its record (`humanisation.grip_perform`) -- is
    phrased alike and the chord releases together (G3d design S7.4). (Until G3d a co-onset partner
    counted as the next onset, and every member but the last was left unphrased.) The fill reads a
    member's own pitch only where it is above 1: through a string's ring, the instrument's treble rise
    (`mix.mix_treble_fill`: on the piano the top of a chord is held longer than its bass, as its string
    dies sooner) and a connection fill's re-attack. A detached fill (at or below 1) is one per chord."""
    note: NoteArticulation = curves.note_at(_to_ticks(ev.onset))
    if note.rest_follows:
        return ev
    later = [nxt for nxt in later if nxt.onset > ev.onset]
    assert later, (
        f"voice {ch}: the note at {ev.onset} (pitch {ev.pitch}) claims no written rest follows it, but "
        f"it is the voice's last performed attack -- the humaniser's rest_follows and its events disagree")
    inter: Fraction = later[0].onset - ev.onset
    is_lead: bool = mix.is_lead(ch, ev.onset)
    authored: Fraction = _voice_fill(
        label=note.label, ev=ev, nxt=later[0], is_lead=is_lead, instrument=instrument, mix=mix)
    if instrument.treble_fill is not None:
        authored = instrument.treble_fill.fill_at(authored, ev.pitch)
    fill: Fraction = _connection_fill(_played_fill(authored, note.shaping), ev, later)
    return _Event(
        onset=ev.onset, duration=inter * fill, pitch=ev.pitch, channel=ev.channel,
        velocity=_role_velocity(ev.velocity, note.label, is_lead, instrument, mix.duck))


def _apply_played_length(
    events: list[_Event],
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
) -> list[_Event]:
    """Set each note's played length + lead/duck velocity from its performance record and the
    consort mix (perf-render P3, design 4 "overlap and keyswitch must agree"). This is a
    note-LENGTH/velocity change, not a keyswitch, so it applies to EVERY consort render -- the
    velocity/duration dialects included (operator 2026-07-09), not only keyswitch ones. A sampled
    library in Mono/legato mode glides between notes that touch or overlap and re-attacks only
    across a clear gap, so a uniform near-full length smears the whole line into one slur. The
    played length is a fraction (`fill`) of the gap to the next onset: a LEAD voice reads its
    instrument's per-label fill; a DUCKed voice the consort's cushioning override (spec section
    5.1); the player's shaping scales a detached one. Untouched entirely with no `curves` or no
    `mix`, and in a voice whose curves carry no records (the performance supplied none) or which the
    mix does not seat -- the bare keyboard corpus path stays byte-identical. The keyswitch ARMING
    is gated on each voice's dialect in the channel-track builder (`exordium_dialect`)."""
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
        ordered: list[int] = sorted(indices, key=lambda i: events[i].onset)
        voice_events: list[_Event] = [events[i] for i in ordered]
        for pos, i in enumerate(ordered):
            out[i] = _performed_note(
                ev=events[i], later=voice_events[pos + 1:], ch=ch, curves=voice_curves,
                instrument=instrument, mix=mix)
    return out
