"""Per-chunk note pairing -- SPEC section 8 clauses 2, 4, 5, 6, 8.

Note identity at load is (channel, midiNote) WITHIN one chunk; chunks never share
state (SPEC section 8 clause 4: two chunks that both use channel 0 must not truncate
each other's unisons). A re-onset of a sounding identity closes the previous note at
the new onset (`overlap_truncated`); a note-off with nothing sounding is an
`orphan_note_off` tEvent row; a note still open at the chunk's end is closed there
(`hanging`).

Junk versus release-doubt (SPEC section 5): junk = the note should not sound
(percussion / out_of_range / file-given zero_duration); release-doubt = a real note
whose GATE is unreliable. They are mutually exclusive (schema CHECK) and junk wins:
the gate of a note that should not sound at all is moot. `zero_duration` is only ever
FILE-GIVEN (its note-off at its own onset tick); a zero length the loader synthesizes
(same-tick truncation, chunk-end closure) is release-doubt only (SPEC section 8
clause 6).
"""
from __future__ import annotations

from corpus.tools.canonical.midi_load.load_rows import EventRow, NoteRow

_PERCUSSION_CHANNEL = 9          # the GM drum channel (SPEC section 5; operator-
                                 #   confirmed caveat)
_PITCH_LO = 1                    # junk window: MIDI 0 or > 108 is a fixed absurdity,
_PITCH_HI = 108                  # NOT a per-actuator compass (SPEC section 5)


def _junk_reason(*, channel: int, pitch: int, file_given_zero: bool) -> str | None:
    if channel == _PERCUSSION_CHANNEL:
        return "percussion"
    if pitch < _PITCH_LO or pitch > _PITCH_HI:
        return "out_of_range"
    if file_given_zero:
        return "zero_duration"
    return None


class NotePairer:
    """Pairing state for ONE chunk; feed messages in file order, then ``finish``."""

    def __init__(self, *, number: int) -> None:
        self._number = number
        self._open: dict[tuple[int, int], tuple[int, int]] = {}
        self.notes: list[NoteRow] = []
        self.orphans: list[EventRow] = []

    def note_on(self, *, tick: int, channel: int, pitch: int, velocity: int) -> None:
        key = (channel, pitch)
        if key in self._open:
            self._close(key=key, release_tick=tick, doubt="overlap_truncated",
                        file_given_zero=False)
        self._open[key] = (tick, velocity)

    def note_off(self, *, seq: int, tick: int, channel: int, pitch: int) -> None:
        key = (channel, pitch)
        if key not in self._open:
            self.orphans.append(EventRow(
                number=self._number, seq=seq, at_tick=tick, kind="orphan_note_off",
                channel=channel, num=pitch, num2=None, text=None))
            return
        zero = tick == self._open[key][0]
        self._close(key=key, release_tick=tick, doubt=None, file_given_zero=zero)

    def finish(self, *, end_tick: int) -> None:
        """Close every still-sounding note at the chunk's end, in (channel, pitch)
        order.

        The order is SORTED, not insertion order: these notes share one release
        tick, so nothing in the file orders them, and a dict's insertion order is an
        implementation artefact another conforming loader would not reproduce. SPEC
        section 7 demands exactly that determinism of `seq`; the same reasoning
        binds here, and invariant 10 compares row for row. (Measured: one source of
        1,884 -- the Wq.117 No.39 piece -- has two hanging notes in one chunk, so
        the difference is real, rare, and would surface as a false gate failure.)
        """
        for key in sorted(self._open):
            self._close(key=key, release_tick=end_tick, doubt="hanging",
                        file_given_zero=False)

    def _close(self, *, key: tuple[int, int], release_tick: int, doubt: str | None,
               file_given_zero: bool) -> None:
        onset_tick, velocity = self._open.pop(key)
        channel, pitch = key
        assert release_tick >= onset_tick, (
            f"release tick {release_tick} precedes onset {onset_tick} for "
            f"(channel {channel}, pitch {pitch}) -- the chunk walk fed ticks out of "
            f"file order; fix the walk, never reorder here."
        )
        junk = _junk_reason(channel=channel, pitch=pitch, file_given_zero=file_given_zero)
        self.notes.append(NoteRow(
            number=self._number, midi_note=pitch, channel=channel, velocity=velocity,
            onset_tick=onset_tick, release_tick=release_tick, junk_reason=junk,
            release_doubt=None if junk else doubt))
