"""The frozen writer input records (notation_output.md S2.7).

`NotatedNote` carries the baked spelling (letter/alter/octave, owned by
`output.spelling`) plus the tie chain the beat-revealing split produced --
the tie state MUST ride the shared stream: re-deriving it in a backend from
pitch adjacency would fork logic (A007) and falsely tie re-struck repeated
pitches. Construction is defensive: the rest sentinel and the pitch
invariant (midi == sounding pitch of the spelling) are asserted on every
instance, so a malformed record never reaches a writer.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import VALID_ORNAMENTS
from common.domain import Scoring
from output.pitch_letters import midi_of


@dataclass(frozen=True)
class KeyRegion:
    """One printed key-signature span (S10.2), bars inclusive."""
    start_bar: int
    end_bar:   int
    key:       str


@dataclass(frozen=True)
class NotatedNote:
    onset:     Fraction  # whole-note units from piece start
    duration:  Fraction  # notated symbol value (post beat-revealing split)
    bar:       int       # 1-based; 0 = anacrusis pickup (S10.5)
    voice:     int       # 0-based generator voice identity
    is_rest:   bool
    midi:      int       # concert-pitch MIDI; -1 if is_rest
    letter:    str       # A-G; "" if is_rest
    alter:     int       # -2..+2; 0 if is_rest
    octave:    int       # scientific, middle C = C4 (L025); 0 if is_rest
    tie_start: bool      # tied INTO the next NotatedNote (same voice/pitch)
    tie_stop:  bool      # tied FROM the previous one
    degree:    int = 0   # 1-based degree in the local key (analytical lyric
                         # line 1, S5.11); 0 if is_rest
    ornament:  str | None = None  # composed sign (VALID_ORNAMENTS); engraved
                                  # at the sound's attack, never on a rest

    def __post_init__(self) -> None:
        assert self.duration > 0, (
            f"NotatedNote at onset {self.onset} (voice {self.voice}) has "
            f"non-positive duration {self.duration}"
        )
        if self.is_rest:
            assert (
                self.midi == -1 and self.letter == ""
                and self.alter == 0 and self.octave == 0 and self.degree == 0
                and not self.tie_start and not self.tie_stop
                and self.ornament is None
            ), (
                f"rest at onset {self.onset} (voice {self.voice}) carries "
                f"pitch/tie fields -- rests use the sentinel midi=-1, "
                f"letter='', alter=0, octave=0, degree=0, no ties"
            )
            return
        assert self.ornament is None or self.ornament in VALID_ORNAMENTS, (
            f"note at onset {self.onset} (voice {self.voice}): unknown "
            f"ornament {self.ornament!r}; expected one of {sorted(VALID_ORNAMENTS)}"
        )
        assert 1 <= self.degree <= 7, (
            f"note at onset {self.onset} (voice {self.voice}): degree "
            f"{self.degree} outside [1, 7]"
        )
        sounding: int = midi_of(self.letter, self.alter, self.octave)
        assert sounding == self.midi, (
            f"note at onset {self.onset} (voice {self.voice}): spelling "
            f"{self.letter}{self.alter:+d} octave {self.octave} sounds "
            f"{sounding}, not midi {self.midi} -- an enharmonic respelling "
            f"never changes the pitch"
        )


@dataclass(frozen=True)
class ScoreHeader:
    home_key:      str
    metre:         tuple[int, int]
    total_bars:    int
    anacrusis:     Fraction              # whole-note pickup; 0 = none
    scoring:       Scoring               # voice -> Instrument body (D008 dispatch)
    genre:         str
    tempo_term:    str | None            # None = no tempo WORD (#0065)
    tempo_bpm:     int
    composer:      str                   # page credit, "Serenda yy/mm/dd" (operator ruling 2026-07-03)
    key_regions:   tuple[KeyRegion, ...] # printed signature spans, contiguous
    span_marks: tuple[int, ...]       # bars whose CLOSING barline is the
                                         # light-light double (span ends)
    # The engraved display title (PDF/MusicXML). None = derive it from genre +
    # home key (the historical default), so a score with no title set is
    # byte-identical. Set -- via the genre YAML `title:` or the --title CLI flag,
    # carried here off ResolvedBrief.title -- it is the operator's human name for
    # the piece, engraved verbatim with underscores read as spaces (the house
    # convention publisher.naming.piece_title already uses). See display_title().
    title:      str | None = None

    def __post_init__(self) -> None:
        assert self.total_bars >= 1, f"total_bars {self.total_bars} < 1"
        assert self.tempo_bpm > 0, f"tempo_bpm {self.tempo_bpm} must be positive"
        assert self.key_regions, "key_regions must cover the piece (S10.2)"
        assert self.key_regions[0].start_bar <= 1, (
            f"first key region starts at bar {self.key_regions[0].start_bar}, "
            f"leaving the opening uncovered"
        )
        assert self.key_regions[-1].end_bar >= self.total_bars, (
            f"last key region ends at bar {self.key_regions[-1].end_bar} < "
            f"total_bars {self.total_bars}"
        )
        for a, b in zip(self.key_regions, self.key_regions[1:]):
            assert b.start_bar == a.end_bar + 1, (
                f"key regions must be contiguous: {a} then {b}"
            )

    def instrument_label(self) -> str:
        """The instrument line under the composer credit (operator ruling
        2026-07-03): the instrument of a piece ONE player plays (its file stem, title-cased:
        the body is a formation id, never printed, nvoice_parts.md S8.1), or the distinct
        instrument names of a consort."""
        bodies: dict[int, str] = self.scoring.voice_bodies()
        if len(set(bodies.values())) == 1:
            stems: set[str] = {inst.stem for inst in self.scoring.assignments.values()}
            assert len(stems) == 1, f"one player plays one instrument, but its parts name {sorted(stems)}"
            return stems.pop().title()
        names: list[str] = sorted({
            inst.name for inst in self.scoring.assignments.values()
        })
        return ", ".join(name.title() for name in names)

    def display_title(self) -> str:
        """The title engraved on the page: "<name> in <Home key>", where <name> is the
        explicit `title` (underscores read as spaces, the house convention) when set, else
        the genre name. The " in <Key>" tail is ALWAYS appended, so a genre that names a
        clean title ("Goldberg_Aria" in place of the raw genre id) still reads
        "<name> in <Key>" and follows a transposition.
        Both notation backends read it HERE so the derivation lives in one place, never
        re-spelled per backend (A007)."""
        name: str = self.title.replace("_", " ") if self.title is not None else self.genre.title()
        return f"{name} in {self.home_key}"

    def key_at_bar(self, bar: int) -> str:
        """The printed key signature in force at *bar* (bar 0 = the first)."""
        for region in self.key_regions:
            if region.start_bar <= max(bar, 1) <= region.end_bar:
                return region.key
        assert False, f"bar {bar} not covered by key_regions {self.key_regions}"
