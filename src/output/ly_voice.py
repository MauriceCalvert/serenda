"""One generator voice as LilyPond music (notation_output.md S6.3-6.7, S9).

Every layout decision is INPUT: explicit stem directions mirror A2 exactly
(the backend never re-decides), manual beam brackets and per-level stem beam
counts realise A3's roles (auto-beaming is off), `\\change Staff` realises
A1's migrations INSIDE a beam bracket so a cross-staff group prints as one
Beam grob, and `!`/`?` force exactly A5's glyph set (the automatic
accidental engraver is disabled). Ties/slur placement is left to the engine,
whose away-from-stem default IS the S5.7 rule.
"""

from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.layout_types import BeamLevel, LayoutTag
from output.ly_pitch import duration_token, pitch_token, rest_tokens
from output.rhythm_split import FLAGS, SYMBOLS, symbol_for
from output.score_types import NotatedNote

_STAFF_NAMES: dict[int, str] = {1: "up", 2: "down"}

# Beam-count roles: which side of the stem each level role occupies.
_LEFT_ROLES: frozenset[str] = frozenset({"continue", "end", "backward-hook"})
_RIGHT_ROLES: frozenset[str] = frozenset({"begin", "continue", "forward-hook"})


def _beam_counts(levels: tuple[BeamLevel, ...]) -> tuple[int, int]:
    left: int = sum(1 for bl in levels if bl.role in _LEFT_ROLES)
    right: int = sum(1 for bl in levels if bl.role in _RIGHT_ROLES)
    return left, right


def _flags_of(note: NotatedNote) -> int:
    return FLAGS[symbol_for(note.duration)[0]]


def _note_token(note: NotatedNote, tag: LayoutTag, chord: list[NotatedNote]) -> str:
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
    if note.tie_start:
        token += "~"
    return token


def _positions_override(positions: tuple[Fraction, Fraction]) -> str:
    left, right = (float(v) for v in positions)
    return f"\\once \\override Beam.positions = #'({left} . {right})"


def voice_music(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    indices: list[int],
    geometry: BarGeometry,
    home_staff: int,
    grand_staff: bool,
    skip_clef: set[int],
) -> list[str]:
    """Token stream for one voice, bar checks included."""
    tokens: list[str] = []
    members_of: dict[int, list[int]] = {}
    for i in indices:
        if tags[i].beam_group is not None and not tags[i].chord_member:
            members_of.setdefault(tags[i].beam_group, []).append(i)
    stem_state: str | None = None
    staff_state: int = home_staff
    current_bar: int | None = None
    heads: list[int] = [i for i in indices if not tags[i].chord_member]
    chord_members: dict[int, list[NotatedNote]] = {}
    for i in indices:
        if tags[i].chord_member:
            head = next(
                j for j in indices
                if tags[j].chord_head and notes[j].onset == notes[i].onset
            )
            chord_members.setdefault(head, []).append(notes[i])
    for i in heads:
        n, t = notes[i], tags[i]
        if current_bar is not None and n.bar != current_bar:
            tokens.append("|")
        current_bar = n.bar
        if grand_staff and not n.is_rest and t.staff_index != staff_state:
            tokens.append(f'\\change Staff = "{_STAFF_NAMES[t.staff_index]}"')
            staff_state = t.staff_index
        if t.clef_here is not None and i not in skip_clef:
            tokens.append(f'\\clef "{t.clef_here}"')
        if n.is_rest:
            whole_bar: bool = n.duration == geometry.bar_length_of(n.bar)
            if whole_bar and n.duration in {v for v, _n, _d in SYMBOLS}:
                tokens.append(f"R{duration_token(n.duration)}")
            else:
                tokens.extend(rest_tokens(n.duration))
            continue
        if t.stem in ("up", "down") and t.stem != stem_state:
            tokens.append("\\stemUp" if t.stem == "up" else "\\stemDown")
            stem_state = t.stem
        group: list[int] = members_of.get(t.beam_group, []) if t.beam_group is not None else []
        if group and i == group[0] and t.beam_positions is not None:
            tokens.append(_positions_override(t.beam_positions))
        left, right = _beam_counts(t.beam_levels)
        flags: int = _flags_of(n)
        if group and i != group[0] and left != flags:
            tokens.append(f"\\set stemLeftBeamCount = #{left}")
        if group and i != group[-1] and right != flags:
            tokens.append(f"\\set stemRightBeamCount = #{right}")
        token: str = _note_token(n, t, chord_members.get(i, []))
        if group:
            if i == group[0]:
                token += "["
            if i == group[-1]:
                token += "]"
        tokens.append(token)
    tokens.append("|")
    return tokens
