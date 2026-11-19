"""Per-note LilyPond token vocabulary (S6.3-6.7; split from ly_voice, M008).

Every decision is INPUT: A5's glyph arrives as `!`/`?`, A2's stem as an
explicit direction command, A3's per-level roles as stem beam counts, the
composed ornament sign as a post-event. Nothing is re-decided here.
"""

from fractions import Fraction

from output.layout_types import BeamLevel, LayoutTag
from output.ly_pitch import duration_token, pitch_token
from output.rhythm_split import FLAGS, symbol_for
from output.score_types import NotatedNote

# Beam-count roles: which side of the stem each level role occupies.
_LEFT_ROLES: frozenset[str] = frozenset({"continue", "end", "backward-hook"})
_RIGHT_ROLES: frozenset[str] = frozenset({"begin", "continue", "forward-hook"})


def beam_counts(levels: tuple[BeamLevel, ...]) -> tuple[int, int]:
    left: int = sum(1 for bl in levels if bl.role in _LEFT_ROLES)
    right: int = sum(1 for bl in levels if bl.role in _RIGHT_ROLES)
    return left, right


def flags_of(note: NotatedNote) -> int:
    return FLAGS[symbol_for(note.duration)[0]]


def beam_count_tokens(
    note: NotatedNote, tag: LayoutTag, first: bool, last: bool,
) -> list[str]:
    """The secondary-subdivision `\\set stem*BeamCount` commands (S6.7)."""
    left, right = beam_counts(tag.beam_levels)
    flags: int = flags_of(note)
    tokens: list[str] = []
    if not first and left != flags:
        tokens.append(f"\\set stemLeftBeamCount = #{left}")
    if not last and right != flags:
        tokens.append(f"\\set stemRightBeamCount = #{right}")
    return tokens


def positions_override(positions: tuple[Fraction, Fraction]) -> str:
    left, right = (float(v) for v in positions)
    return f"\\once \\override Beam.positions = #'({left} . {right})"


def glyph_mark(tag: LayoutTag) -> str:
    """A5's printed glyph on one note as LilyPond's mark: `!` forced, `?` cautionary, "" none."""
    if tag.accidental is None:
        return ""
    return "?" if tag.courtesy else "!"


def note_token(
    note: NotatedNote, tag: LayoutTag, chord: list[tuple[NotatedNote, LayoutTag]],
) -> str:
    """One note/chord event with glyph, ornament, and tie post-events.

    *chord* holds the anchor's members with their OWN tags: each pitch of a `< ... >` carries the glyph A5
    decided for IT (`autoAccidentals` is off, ly_score_frame), never the anchor's -- a raised member over an
    unaltered anchor prints its sharp (notation_output.md S3.10; G3d design S7.2 item 1)."""
    dur: str = duration_token(note.duration)
    if chord:
        inner: str = " ".join(
            pitch_token(m.letter, m.alter, m.octave) + glyph_mark(t) for m, t in [(note, tag)] + chord
        )
        token: str = f"<{inner}>{dur}"
    else:
        token = pitch_token(note.letter, note.alter, note.octave) + glyph_mark(tag) + dur
    if note.ornament is not None or any(m.ornament is not None for m, _t in chord):
        sign = note.ornament or next(m.ornament for m, _t in chord if m.ornament is not None)
        glyph = {"trill": "trill", "turn": "turn", "mordent": "mordent", "upper_mordent": "prall",
                 "inverted_turn": "reverseturn"}.get(sign)
        assert glyph is not None, (
            f"no LilyPond mapping for ornament {note.ornament!r} yet"
        )
        token += "\\" + glyph
    if note.tie_start:
        token += "~"
    return token
