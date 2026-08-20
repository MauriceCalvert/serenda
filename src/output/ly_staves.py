"""LilyPond staff/voice assembly blocks (S6.1-6.3; split from
lilypond_writer, M008): the named-Staff wrapper with its voices, the
whole-bar filler for vacated staves, the shared-staff voice slots, and the
token line-wrapper."""

from output.bar_geometry import BarGeometry
from output.layout_types import LayoutTag
from output.ly_pitch import duration_token
from output.ly_score_frame import VOICE_PREAMBLE
from output.rhythm_split import split_symbols
from output.score_types import NotatedNote


def _wrap(tokens: list[str], indent: int) -> list[str]:
    lines: list[str] = []
    current: list[str] = []
    for token in tokens:
        current.append(token)
        if token == "|" or sum(len(t) + 1 for t in current) > 72:
            lines.append(" " * indent + " ".join(current))
            current = []
    if current:
        lines.append(" " * indent + " ".join(current))
    return lines


def filler_tokens(vacant: set[int], geometry: BarGeometry) -> list[str]:
    """Whole-bar rests on the bars both voices migrated away from; spacer
    skips elsewhere (a blank staff is not engraving, S3.9)."""
    tokens: list[str] = []
    for bar in range(geometry.first_bar, geometry.total_bars + 1):
        length = geometry.bar_length_of(bar)
        if bar in vacant:
            tokens.append(f"R{duration_token(length)}")
        else:
            tokens.extend(
                f"s{duration_token(piece)}" for piece in split_symbols(length)
            )
        tokens.append("|")
    return tokens


def shared_voice_slots(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    sounding_only: bool = False,
) -> dict[int, int]:
    """Global note-index -> LilyPond voice slot (1..4) on a SHARED staff.

    A staff-bar cell is SHARED when two voices render there -- a native voice
    plus a migrated visitor, the invertible-counterpoint case staff_assign's
    ``voice_number`` scheme exists for (S3.3). The LilyPond backend must then
    set ``\\voiceOne``/``\\voiceTwo`` so the cohabiting Voice contexts offset
    instead of colliding (finding 0143); MusicXML already realises the same
    ``voice_number`` as ``<voice>``, so this is the one A007 datum, not a
    re-derivation. The slot is the voice's rank by ``voice_number`` within its
    cell (1 = ``\\voiceOne``, upper-register-first); an index absent from the
    map is alone on its staff (``\\oneVoice``).

    ``sounding_only`` (single_staff): a voice counts as present in a cell only
    where it SOUNDS, never where it merely rests -- so a solo line with a tacet
    companion is ``\\oneVoice`` (auto stems), and only the cadence, where both
    voices sound, opens ``\\voiceOne``/``\\voiceTwo``. Off (the default) the
    grand staff still shares a cell whenever both voices render there."""
    present: dict[tuple[int, int], dict[int, int]] = {}
    for n, t in zip(notes, tags):
        if sounding_only and n.is_rest:
            continue
        present.setdefault((t.staff_index, n.bar), {})[n.voice] = t.voice_number
    slot: dict[int, int] = {}
    for i, (n, t) in enumerate(zip(notes, tags)):
        numbers: list[int] = sorted(present.get((t.staff_index, n.bar), {}).values())
        if len(numbers) < 2 or t.voice_number not in numbers:
            continue
        rank: int = numbers.index(t.voice_number) + 1
        assert rank <= 4, f"{len(numbers)} voices share one staff (S12 rung-4)"
        slot[i] = rank
    return slot


def staff_block(
    name: str, voice_blocks: list[list[str]], clef: str | None,
    filler: list[str] | None = None,
) -> list[str]:
    """The named ``\\new Staff`` with its Voice blocks. The shared-staff voice
    numbering is realised per-note inside each voice (``shared_voice_slots`` ->
    ``ly_voice``), never here: a migrated visitor arrives from its home Voice
    context, so it is never a second native block, and one mechanism must cover
    native AND migrated cohabitation alike (A002/A007, finding 0143)."""
    lines: list[str] = [f'    \\new Staff = "{name}" <<', "      \\global"]
    for k, tokens in enumerate(voice_blocks):
        body: list[str] = list(VOICE_PREAMBLE)
        if clef is not None:
            body.append(f'\\clef "{clef}"')
        body.extend(tokens)
        lines.append(f'      \\new Voice = "{name}v{k}" {{')
        lines.extend(_wrap(body, indent=8))
        lines.append("      }")
    if filler is not None:
        lines.append(f'      \\new Voice = "{name}fill" {{')
        lines.extend(_wrap(filler, indent=8))
        lines.append("      }")
    lines.append("    >>")
    return lines
