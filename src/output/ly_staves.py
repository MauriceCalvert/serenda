"""LilyPond staff/voice assembly blocks (S6.1-6.3; split from
lilypond_writer, M008): the named-Staff wrapper with its voices, the
whole-bar filler for vacated staves, and the token line-wrapper."""

from output.bar_geometry import BarGeometry
from output.ly_pitch import duration_token
from output.ly_score_frame import VOICE_PREAMBLE
from output.rhythm_split import split_symbols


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


def staff_block(
    name: str, voice_blocks: list[list[str]], clef: str | None,
    filler: list[str] | None = None,
) -> list[str]:
    lines: list[str] = [f'    \\new Staff = "{name}" <<', "      \\global"]
    two: bool = len(voice_blocks) == 2
    for k, tokens in enumerate(voice_blocks):
        body: list[str] = list(VOICE_PREAMBLE)
        if clef is not None:
            body.append(f'\\clef "{clef}"')
        if two:
            body.append("\\voiceOne" if k == 0 else "\\voiceTwo")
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
