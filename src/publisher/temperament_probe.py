"""The temperament probe: a chromatic signal a consort plays once, so that the consort's PATCHES,
not each piece, carry the evidence that every voice sounds the declared temperament (#0412).

Why not the piece. A piece is too thin to read a voice whose samples tune themselves: every VPO
string patch and the flute set ``pitch_random=12`` (a fresh 0..+12-cent detune on every note --
unipolar in ARIA/Sforzando), and a real harpsichord's deep bass is hand-tuned in its samples. Both
are the size of Werckmeister III itself, so a piece's per-pitch-class reading cannot separate the
two hypotheses (#0409). The probe is rendered TWICE through the consort's own tracks -- once
through each voice's patch tuned to the declared temperament, once through the library's own
(#0469) -- and each note is compared with its twin, so everything the samples do on their own
cancels and only the tuning is left to measure
(``publisher.probe_shift``).

The design, sized from that noise before any render:

- **Registers.** Each voice's sounding compass (its instrument's compass, cut to the keys its
  patch has samples for: ``publisher.certificate_key``) is tiled by octave bands of 12
  consecutive keys from its lowest key, the last band anchored on its highest; every key the
  voice can sound is in a band, and each band holds every pitch class once, so it carries a fit
  of its own. The harpsichord's sounding [29, 89] is 29-40, 41-52, 53-64, 65-76, 77-88 and
  78-89: its deep bass is judged on its own.
- **Passes.** Each key sounds ``PROBE_PASSES`` times IN A ROW, so a note's reading window only
  ever overlaps the tails of its own key's earlier notes.
- **Size.** The paired difference of two independent 0..12-cent draws is triangular on +/-12 cents,
  SD 4.90. The mean of 40 pairs is good to 0.77 cents; a band's through-origin slope on the 12
  declared offsets (sum of squares 443 cents^2) to 0.037. The certificate needs the slope within
  0.25 of 1 by three standard errors (``publisher.temperament_certificate``): a full-size tuning
  clears that with 3.8 standard errors to spare, and a half-size one would need a
  9.8-standard-error accident to pass.
- **Timing.** One note a beat at 120 bpm, 0.5 s, velocity 80 and no controllers; the reading
  window opens ``SETTLE_SECONDS`` after the onset, past the VPO patches' onset delay and attack.
  Voices play one after another, each on its own channel -- its consort index, the channel a
  piece's voice sounds on.
"""
from collections.abc import Sequence
from dataclasses import dataclass

import mido

PROBE_PASSES: int = 40            # notes per key per band (the sizing above)
NOTE_SECONDS: float = 0.5         # one beat at the probe's tempo
SETTLE_SECONDS: float = 0.1       # the reading window opens this long after each onset
BAND_KEYS: int = 12               # one octave: every pitch class once
_PPQ: int = 480
_TEMPO_US: int = 500_000          # 120 bpm, so a beat is NOTE_SECONDS
_LEAD_IN_BEATS: int = 2           # silence before the first note
_VOICE_GAP_BEATS: int = 4         # silence between voices, for the last tails to die away
_VELOCITY: int = 80
_ALL_SOUND_OFF: int = 120  # stop release tails before measuring the next isolated note
_MIDI_CHANNELS: int = 16


@dataclass(frozen=True)
class ProbeNote:
    """One probe note: the consort voice (and MIDI channel) that plays it, the lowest key of its
    band, the key, which of the key's passes it is, and its onset in ticks."""
    voice: int
    band_low: int
    key: int
    pass_index: int
    onset_tick: int

    @property
    def onset_seconds(self) -> float:
        return self.onset_tick / _PPQ * NOTE_SECONDS


def band_lows(compass: tuple[int, int]) -> tuple[int, ...]:
    """The lowest key of each octave band tiling *compass* (lo, hi) inclusive."""
    lo, hi = compass
    assert hi - lo + 1 >= BAND_KEYS, (
        f"compass {compass} is narrower than an octave, so no band holds all 12 pitch classes "
        f"and the temperament fit has nothing to stand on; widen the instrument's range")
    lows: list[int] = list(range(lo, hi - BAND_KEYS + 2, BAND_KEYS))
    return tuple(lows) if lows[-1] + BAND_KEYS - 1 == hi else (*lows, hi - BAND_KEYS + 1)


def probe_notes(*, compasses: Sequence[tuple[int, int]], passes: int) -> list[ProbeNote]:
    """Every probe note, voice by voice (index = position in *compasses*), band by band, key by
    key, *passes* times each."""
    assert 1 <= len(compasses) <= _MIDI_CHANNELS, (
        f"{len(compasses)} voices: a probe plays each voice on its own MIDI channel (1-16)")
    assert passes >= 2, f"{passes} passes per key: a key's spread needs at least two"
    notes: list[ProbeNote] = []
    tick: int = _LEAD_IN_BEATS * _PPQ
    for voice, compass in enumerate(compasses):
        for low in band_lows(compass):
            for key in range(low, low + BAND_KEYS):
                notes += [ProbeNote(voice=voice, band_low=low, key=key, pass_index=p,
                                    onset_tick=tick + p * _PPQ) for p in range(passes)]
                tick += passes * _PPQ
        tick += _VOICE_GAP_BEATS * _PPQ
    return notes


def probe_midi(notes: Sequence[ProbeNote]) -> mido.MidiFile:
    """The probe as a multitrack MIDI file: a tempo track, then one track per voice in index
    order, each note on its voice's channel. Stop its release tail before the next attack."""
    voices: int = max(n.voice for n in notes) + 1
    mid: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=_PPQ)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US, time=0)]))
    for voice in range(voices):
        track: mido.MidiTrack = mido.MidiTrack()
        tick: int = 0
        for note in (n for n in notes if n.voice == voice):
            track.append(mido.Message("note_on", channel=voice, note=note.key,
                                      velocity=_VELOCITY, time=note.onset_tick - tick))
            track.append(mido.Message("note_off", channel=voice, note=note.key, velocity=0,
                                      time=_PPQ - 1))
            track.append(mido.Message("control_change", channel=voice, control=_ALL_SOUND_OFF, value=0, time=0))
            tick = note.onset_tick + _PPQ - 1
        assert track, f"voice {voice + 1} has no probe notes; the voices must be 0..{voices - 1}"
        mid.tracks.append(track)
    return mid
