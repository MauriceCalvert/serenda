"""A5 -- the accidental state machine (notation_output.md S3.8).

State is keyed per (letter, octave) per VOICE within the measure -- never
global (the dead X003 anti-pattern), never per-letter (an accidental binds
the specific line/space), never per-staff (a per-staff map would suppress a
deliberate cross-relation between voices sharing a staff). Each barline
reseeds every voice's map from the key signature in force. A5 is the SOLE
authority for glyphs: the LilyPond backend suppresses its own accidental
engraver and prints exactly these (S6.6).

A tied continuation never restates its accidental (the tie carries it), and
a cross-barline tie deliberately leaves the new bar's state untouched: a
FRESH strike of the same line later in that bar must print the glyph again.
"""

from output.key_notation import key_signature_alters
from output.score_types import NotatedNote, ScoreHeader

GLYPH: dict[int, str] = {
    -2: "flat-flat", -1: "flat", 0: "natural", 1: "sharp", 2: "double-sharp",
}


def assign_accidentals(
    *,
    notes: tuple[NotatedNote, ...],
    header: ScoreHeader,
) -> list[str | None]:
    """The printed glyph per note (None = suppressed), positionally.

    The stream arrives onset-sorted; bars are processed in order and the
    per-voice state resets at every barline to the signature's implied
    alters (an empty deviation map over the signature defaults)."""
    glyphs: list[str | None] = [None] * len(notes)
    state: dict[tuple[int, str, int], int] = {}
    current_bar: int | None = None
    sig: dict[str, int] = {}
    for i, n in enumerate(notes):
        if n.is_rest:
            continue
        if n.bar != current_bar:
            assert current_bar is None or n.bar >= current_bar, (
                f"note stream is not bar-ordered at onset {n.onset}"
            )
            current_bar = n.bar
            state = {}
            sig = key_signature_alters(header.key_at_bar(n.bar))
        if n.tie_stop:
            continue  # the tie carries the accidental across the barline
        key: tuple[int, str, int] = (n.voice, n.letter, n.octave)
        expected: int = state.get(key, sig.get(n.letter, 0))
        if n.alter != expected:
            glyphs[i] = GLYPH[n.alter]
            state[key] = n.alter
    return glyphs
