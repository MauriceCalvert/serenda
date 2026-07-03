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


def note_token(note: NotatedNote, tag: LayoutTag, chord: list[NotatedNote]) -> str:
    """One note/chord event with glyph, ornament, and tie post-events."""
    dur: str = duration_token(note.duration)
    suffix: str = ""
    if tag.accidental is not None:
        suffix = "?" if tag.courtesy else "!"
    if chord:
        inner: str = " ".join(
            pitch_token(m.letter, m.alter, m.octave) + suffix for m in [note] + chord
        )
        token: str = f"<{inner}>{dur}"
    else:
        token = pitch_token(note.letter, note.alter, note.octave) + suffix + dur
    if note.ornament is not None or any(m.ornament is not None for m in chord):
        assert (note.ornament or "trill") == "trill", (
            f"no LilyPond mapping for ornament {note.ornament!r} yet"
        )
        token += "\\trill"
    if note.tie_start:
        token += "~"
    return token
