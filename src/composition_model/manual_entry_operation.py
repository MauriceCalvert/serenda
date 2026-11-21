"""Operations that may own the organ opening handoff."""

from enum import Enum


class EntryOperation(str, Enum):
    PEDAL_RUN = "pedal_fragment_run"
    PEDAL_OSTINATO = "pedal_ostinato"
    CONTRARY_EXPANSION = "contrary_expansion"
    MANUAL_ECHO = "manual_echo"
    ANTIPHONAL_CHORDS = "antiphonal_chords"
    PARALLEL_FLOURISH = "parallel_flourish"
    MANUAL_SEQUENCE = "manual_sequence_link"
    OCTAVE_EXCHANGE = "octave_exchange"
    CHORDAL_REPLY = "chordal_reply"
    COMPRESSED_REPLY = "compressed_reply"
    THIRD_LED_REPLY = "third_led_reply"
    RESOLVE_SUSPENSION = "resolve_suspension"
