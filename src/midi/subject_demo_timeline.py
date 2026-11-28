"""The demonstration timeline: seated sections of note events (midi.subject_demo).

``DemoTimeline`` accumulates one section at a time; each section is committed through
``seat_section`` (tessitura seating) and appended after a one-bar gap. It carries the
seated events (the MIDI/note writers serialise these), one marker per section, and the
clef each section's channels seated to (the score writer reads the clefs and labels).
"""
from dataclasses import dataclass, field
from fractions import Fraction

from common.note_event import NoteEvent
from midi.subject_demo_seat import GAP_BARS, RawEvent, seat_section
from theory.harmony import degrees_to_midi_with_octave
from theory.leading_tone import leading_tone_alterations
from theory.stack_seat import BASS_CENTRE, TREBLE_CENTRE, median
from theory.metre import bar_length as _bar_length

# channel -> [(note index in onset order, name)]: the spoken name of a line, from that note on.
Roles = dict[int, list[tuple[int, str]]]


# L022-exempt: a local-only mutable accumulator -- sections are appended one at a time.
@dataclass
class DemoTimeline:
    """Seated events, one marker per section, and each section's channel->clef map."""
    home_key: str = "C"
    metre: tuple[int, int] = (4, 4)
    events: list[NoteEvent] = field(default_factory=list)
    markers: list[tuple[Fraction, str]] = field(default_factory=list)
    section_clef: list[dict[int, str]] = field(default_factory=list)
    # Per section, per channel: [(note index in onset order, spoken name)] -- what the score
    # writer prints under the note ("Subject", "Countersubject", ...). Empty for a section a
    # caller did not name; the MIDI/note/PDF writers never read it.
    section_roles: list[Roles] = field(default_factory=list)
    pos: Fraction = Fraction(0)
    natural_minor: bool = False   # a swept subject's demo sounds the natural scale: no melodic raise

    def commit(self, label: str, raw: list[RawEvent], roles: Roles | None = None, *, seat: bool = True) -> None:
        """Seat *raw* (LOCAL onsets from 0), then place it at self.pos and advance.
        The shift is PER CHANNEL: a duet's treble voice may be octave-transposed clear
        of its partner so the two tessituras never overlap (seat_section)."""
        assert raw, f"demo section {label!r} has no notes"
        clef, shift = seat_section(raw)
        self.markers.append((self.pos, label))
        self.section_clef.append(clef)
        self.section_roles.append(roles or {})
        end: Fraction = self.pos
        for onset, dur, midi, chan, vel in raw:
            self.events.append(NoteEvent(
                onset=self.pos + onset, duration=dur, pitch=midi + (shift[chan] if seat else 0),
                channel=chan, velocity=vel))
            end = max(end, self.pos + onset + dur)
        self.pos = end + _bar_length(metre=self.metre) * GAP_BARS

    def preseated(self, label: str, raw: list[RawEvent], roles: Roles | None = None) -> None:
        """Append ALREADY-seated events (onset, dur, midi, chan, vel) at self.pos -- no
        seat_section re-centring, because the caller seated the stack (triple_demo). The
        clef map is read off the seated registers (the triple's .pdf is skipped, the PDF
        engraver being 2-voice; the MusicXML score engraves it)."""
        assert raw, f"demo section {label!r} has no notes"
        self.markers.append((self.pos, label))
        # The stack is already seated, so each line's clef is its register: above the midpoint
        # of the treble and bass centres sits on the treble staff, below it on the bass.
        mid: float = (TREBLE_CENTRE + BASS_CENTRE) / 2  # lawcheck: L028 midpoint of two MIDI centres, same unit
        self.section_clef.append({
            c: "treble" if median([e[2] for e in raw if e[3] == c]) >= mid else "bass"
            for c in sorted({e[3] for e in raw})})
        self.section_roles.append(roles or {})
        end: Fraction = self.pos
        for onset, dur, midi, chan, vel in raw:
            self.events.append(NoteEvent(
                onset=self.pos + onset, duration=dur, pitch=midi, channel=chan, velocity=vel))
            end = max(end, self.pos + onset + dur)
        self.pos = end + _bar_length(metre=self.metre) * GAP_BARS

    def solo(self, label: str, *, degrees: list[int], durations: list[Fraction],
             pitch_levels: list[int], opening_octave: int, channel: int,
             velocity: int, role: str | None = None, seat: bool = True) -> None:
        """One voice: degrees realised in the home key at *opening_octave*, spelled by the
        minor leading-tone rule (theory.leading_tone) so the demo sounds the warranted
        raise; a major line gets all-zero alterations and is byte-identical."""
        pitches: list[int] = degrees_to_midi_with_octave(
            degrees=degrees, pitch_levels=pitch_levels, home_key=self.home_key,
            opening_degree=degrees[0], opening_octave=opening_octave,
            alterations=leading_tone_alterations(degrees, pitch_levels, self.home_key,
                                                 natural_minor=self.natural_minor))
        raw: list[RawEvent] = []
        t: Fraction = Fraction(0)
        for p, d in zip(pitches, durations):
            raw.append((t, d, p, channel, velocity))
            t += d
        self.commit(label, raw, {channel: [(0, role)]} if role else None, seat=seat)

    def pair_lines(self, label: str, *, lines: list[dict]) -> None:
        """Two voices together, each a line dict (degrees/durations/pitch_levels/
        opening_octave/channel/velocity, optional offset, optional roles = the line's
        [(note index, name)] spoken names)."""
        raw: list[RawEvent] = []
        roles: Roles = {ln["channel"]: ln["roles"] for ln in lines if ln.get("roles")}
        for ln in lines:
            pitches: list[int] = degrees_to_midi_with_octave(
                degrees=ln["degrees"], pitch_levels=ln["pitch_levels"],
                home_key=self.home_key, opening_degree=ln["degrees"][0],
                opening_octave=ln["opening_octave"],
                alterations=(ln["alteration"] if "alteration" in ln else leading_tone_alterations(
                    ln["degrees"], ln["pitch_levels"], self.home_key, natural_minor=self.natural_minor)))
            t: Fraction = ln.get("offset", Fraction(0))
            for p, d in zip(pitches, ln["durations"]):
                raw.append((t, d, p, ln["channel"], ln["velocity"]))
                t += d
        self.commit(label, raw, roles)

    def realised(self, label: str, notes, *, chan_by_voice: dict[int, int],
                 vel_by_voice: dict[int, int], roles: Roles | None = None) -> None:
        """A section already realised by realise_statement_voices (voices at onset 0)."""
        raw: list[RawEvent] = [
            (n.onset, n.duration, n.pitch, chan_by_voice[n.voice], vel_by_voice[n.voice])
            for n in notes]
        self.commit(label, raw, roles)
