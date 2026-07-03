"""LilyPond backend -- the finish (notation_output.md S6, S9).

Direct emission from the SAME (NotatedNote, LayoutTag) stream as the
MusicXML floor -- never via musicxml2ly, which fragments cross-staff beams
and normalises enharmonics. The score frame (version, header, \\global
spine) is ly_score_frame; per-voice music is ly_voice; this module owns the
staff/voice topology: PianoStaff with named staves for the keyboard, a
bracketed StaffGroup for a consort, `\\voiceOne`/`\\voiceTwo` where two
voices are native to one staff.
"""

from pathlib import Path

from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig, LayoutTag
from output.ly_score_frame import (
    LAYOUT_BLOCK,
    VOICE_PREAMBLE,
    file_preamble,
    global_spine,
)
from output.ly_voice import voice_music
from output.score_types import NotatedNote, ScoreHeader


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


def _staff_block(
    name: str, voice_blocks: list[list[str]], clef: str | None,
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
    lines.append("    >>")
    return lines


def write_lilypond(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    path: Path,
) -> None:
    assert len(notes) == len(tags) and notes, "empty or mismatched stream"
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    grand: bool = config.policy == "grand_staff"
    voices: list[int] = sorted(header.scoring.assignments)
    homes: dict[int, int] = {}
    for v in voices:
        staves: list[int] = [
            tags[i].staff_index for i, n in enumerate(notes) if n.voice == v
        ]
        homes[v] = max(set(staves), key=staves.count) if staves else 1
    skip_clef: set[int] = set()
    opening_clefs: dict[int, str] = {}
    if not grand:
        for v in voices:
            first: int | None = next(
                (i for i, n in enumerate(notes)
                 if n.voice == v and not n.is_rest), None,
            )
            opening_clefs[v] = "treble"
            if first is not None and tags[first].clef_here is not None:
                opening_clefs[v] = tags[first].clef_here
                skip_clef.add(first)
    music: dict[int, list[str]] = {
        v: voice_music(
            notes=notes, tags=tags,
            indices=[i for i, n in enumerate(notes) if n.voice == v],
            geometry=geometry, home_staff=homes[v], grand_staff=grand,
            skip_clef=skip_clef,
        )
        for v in voices
    }
    lines: list[str] = file_preamble(header)
    lines.extend(global_spine(header, geometry))
    lines.extend(["", "\\score {"])
    if grand:
        lines.append("  \\new PianoStaff <<")
        for staff, name, clef in ((1, "up", "treble"), (2, "down", "bass")):
            blocks: list[list[str]] = [music[v] for v in voices if homes[v] == staff]
            if blocks:
                lines.extend(_staff_block(name, blocks, clef))
        lines.append("  >>")
    else:
        lines.append("  \\new StaffGroup <<")
        for v in voices:
            lines.extend(_staff_block(f"p{v}", [music[v]], opening_clefs[v]))
        lines.append("  >>")
    lines.append("  " + LAYOUT_BLOCK.replace("\n", "\n  "))
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
