"""One generator voice as LilyPond music (notation_output.md S6.3-6.7, S9).

Every layout decision is INPUT: explicit stem directions mirror A2 exactly
(the backend never re-decides), manual beam brackets and per-level stem beam
counts realise A3's roles (auto-beaming is off), `\\change Staff` realises
A1's migrations INSIDE a beam bracket so a cross-staff group prints as one
Beam grob, and `!`/`?` force exactly A5's glyph set. Token vocabulary lives
in ly_note_tokens (M008 split); emission state threads through plain locals
(L022: no mutable objects across call boundaries).
"""

from output.bar_geometry import BarGeometry
from output.layout_types import LayoutTag
from output.ly_note_tokens import beam_count_tokens, note_token, positions_override
from output.ly_pitch import duration_token, rest_tokens
from output.rhythm_split import SYMBOLS, split_symbols
from output.score_types import NotatedNote

_STAFF_NAMES: dict[int, str] = {1: "up", 2: "down"}
_SLOT_COMMAND: dict[int, str] = {
    1: "\\voiceOne", 2: "\\voiceTwo", 3: "\\voiceThree", 4: "\\voiceFour",
}


def _chord_members(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...], indices: list[int],
) -> dict[int, list[tuple[NotatedNote, LayoutTag]]]:
    """anchor index -> its chord members, each WITH its own tag (its own A5 glyph, ly_note_tokens.note_token)."""
    members: dict[int, list[tuple[NotatedNote, LayoutTag]]] = {}
    for i in indices:
        if not tags[i].chord_member:
            continue
        head: int = next(
            j for j in indices
            if tags[j].chord_head and notes[j].onset == notes[i].onset
        )
        members.setdefault(head, []).append((notes[i], tags[i]))
    return members


def _prelude_tokens(
    note: NotatedNote, tag: LayoutTag, stem: str | None, staff: int,
    bar: int | None, grand_staff: bool, clef_skipped: bool,
    want_slot: int | None, slot: int | None,
) -> tuple[list[str], str | None, int, int | None]:
    """(tokens, new stem state, new staff state, new voice slot) before a
    note's event."""
    tokens: list[str] = []
    if bar is not None and note.bar != bar:
        tokens.append("|")
    # A REST changes staff too: A1 tags a whole-bar rest inside an excursion, and a rest after one, on the
    # voice's HOME staff ("the vacated staff shows them", staff_assign._migrating) -- a rest left in the
    # visited staff's context printed there, blanking the home staff for that bar (S1.0 C27; the MusicXML
    # writer already places each rest by its tag).
    if grand_staff and tag.staff_index != staff:
        tokens.append(f'\\change Staff = "{_STAFF_NAMES[tag.staff_index]}"')
        staff = tag.staff_index
    if want_slot != slot:
        tokens.append("\\oneVoice" if want_slot is None else _SLOT_COMMAND[want_slot])
        stem = None  # the voice setting re-defaults the stem; re-assert A2 below
        slot = want_slot
    if tag.clef_here is not None and not clef_skipped:
        tokens.append(f'\\clef "{tag.clef_here}"')
    if not note.is_rest and tag.stem in ("up", "down") and tag.stem != stem:
        tokens.append("\\stemUp" if tag.stem == "up" else "\\stemDown")
        stem = tag.stem
    return tokens, stem, staff, slot


def _rest_event(note: NotatedNote, geometry: BarGeometry) -> list[str]:
    whole_bar: bool = note.duration == geometry.bar_length_of(note.bar)
    if whole_bar and note.duration in {v for v, _n, _d in SYMBOLS}:
        return [f"R{duration_token(note.duration)}"]
    return rest_tokens(note.duration)


def _skip_event(note: NotatedNote) -> list[str]:
    """Invisible spacer(s) covering a rest's duration -- a single_staff solo
    line shows no phantom rest where the companion voice is tacet (the rest
    consumes its musical time as a printless ``s`` skip, S3.9)."""
    return [f"s{duration_token(piece)}" for piece in split_symbols(note.duration)]


def _beam_event(
    note: NotatedNote, tag: LayoutTag, group: list[int], i: int,
    chord: list[tuple[NotatedNote, LayoutTag]],
) -> list[str]:
    """Beam-count commands plus the bracketed note event itself."""
    tokens: list[str] = []
    if group and i == group[0] and tag.beam_positions is not None:
        tokens.append(positions_override(tag.beam_positions))
    if group:
        tokens.extend(
            beam_count_tokens(note, tag, first=i == group[0], last=i == group[-1]),
        )
    token: str = note_token(note, tag, chord)
    if group:
        if i == group[0]:
            token += "["
        if i == group[-1]:
            token += "]"
    tokens.append(token)
    return tokens


def voice_music(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    indices: list[int],
    geometry: BarGeometry,
    home_staff: int,
    grand_staff: bool,
    skip_clef: set[int],
    slots: dict[int, int],
    hide_rests: frozenset[int] = frozenset(),
) -> list[str]:
    """Token stream for one voice, bar checks included. *slots* is the
    shared-staff voice numbering (ly_staves.shared_voice_slots): a
    ``\\voiceOne``/``\\voiceTwo`` span opens where this voice cohabits a staff
    and closes (``\\oneVoice``) where it is alone again (S3.3, finding 0143).
    *hide_rests* (single_staff) names rest indices to render as invisible
    ``s`` skips instead of printed rests -- a tacet companion's filler silence
    (staff_layout.hidden_rest_indices)."""
    members_of: dict[int, list[int]] = {}
    for i in indices:
        if tags[i].beam_group is not None and not tags[i].chord_member:
            members_of.setdefault(tags[i].beam_group, []).append(i)
    chords: dict[int, list[tuple[NotatedNote, LayoutTag]]] = _chord_members(notes, tags, indices)
    tokens: list[str] = []
    stem: str | None = None
    staff: int = home_staff
    bar: int | None = None
    slot: int | None = None
    for i in indices:
        if tags[i].chord_member:
            continue
        n, t = notes[i], tags[i]
        prefix, stem, staff, slot = _prelude_tokens(
            n, t, stem, staff, bar, grand_staff, i in skip_clef,
            slots.get(i), slot,
        )
        tokens.extend(prefix)
        bar = n.bar
        if n.is_rest:
            tokens.extend(
                _skip_event(n) if i in hide_rests else _rest_event(n, geometry)
            )
            continue
        group: list[int] = (
            members_of.get(t.beam_group, []) if t.beam_group is not None else []
        )
        tokens.extend(_beam_event(n, t, group, i, chords.get(i, [])))
    tokens.append("|")
    return tokens
