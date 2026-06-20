from typing import Dict, List, Tuple
NOTE_NAMES: Tuple[str, ...] = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
MIDI_MIN: int = 20
MIDI_MAX: int = 108
WHITE_HEIGHT: int = 13
BLACK_HEIGHT: int = 11
TOP_MARGIN: int = 2
HEADER_HEIGHT: int = 12
WHITE_X: int = 2
WHITE_WIDTH: int = 60
BLACK_X: int = 2
BLACK_WIDTH: int = 40
SVG_WIDTH: int = 350
TEXT_RIGHT_MARGIN: int = 4
# Column layout (all X are the RIGHT EDGE of the column)
COLUMN_GAP: int = 2
MIDI_COL_WIDTH: int = 25
FREQ_COL_WIDTH: int = 25
MIDI_X: int = WHITE_X + WHITE_WIDTH + COLUMN_GAP + MIDI_COL_WIDTH
FREQ_X: int = MIDI_X + COLUMN_GAP + FREQ_COL_WIDTH

def midi_to_name(midi: int) -> str:
    pc: int = midi % 12
    octave: int = midi // 12 - 1
    return f"{NOTE_NAMES[pc]}{octave}"

def midi_to_freq(midi: int) -> int:
    return int(440.0 * (2.0 ** ((midi - 69) / 12.0)))

def is_black_key(midi: int) -> bool:
    return "#" in NOTE_NAMES[midi % 12] or "b" in NOTE_NAMES[midi % 12]

def generate_svg() -> str:
    """Generate an SVG of a vertical piano keyboard with MIDI and frequency columns."""
    midis: List[int] = list(range(MIDI_MAX, MIDI_MIN - 2, -1))
    white_order: List[int] = []
    white_y: Dict[int, float] = {}
    white_index: int = 0
    first_white_y: float = TOP_MARGIN + HEADER_HEIGHT
    for midi in midis:
        if is_black_key(midi):
            continue
        y: float = first_white_y + white_index * WHITE_HEIGHT
        white_order.append(midi)
        white_y[midi] = y
        white_index += 1
    last_white_y: float = white_y[white_order[-1]]
    svg_height: float = last_white_y + WHITE_HEIGHT + TOP_MARGIN
    lines: List[str] = []
    lines.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" '
        f'height="{int(svg_height)}" viewBox="0 0 {SVG_WIDTH} {int(svg_height)}">'
    )
    lines.append("  <style>")
    lines.append('    .lab { font-family: monospace; font-size: 9px; }')
    lines.append("  </style>")
    header_y: float = TOP_MARGIN + HEADER_HEIGHT * 0.75
    pitch_header_x: float = WHITE_X + WHITE_WIDTH - TEXT_RIGHT_MARGIN
    lines.append(
        f'  <text x="{pitch_header_x:.1f}" y="{header_y:.1f}" '
        f'class="lab" fill="#000000" text-anchor="end">Pitch</text>'
    )
    lines.append(
        f'  <text x="{MIDI_X}" y="{header_y:.1f}" '
        f'class="lab" fill="#000000" text-anchor="end">Midi</text>'
    )
    lines.append(
        f'  <text x="{FREQ_X}" y="{header_y:.1f}" '
        f'class="lab" fill="#000000" text-anchor="end">Hz</text>'
    )
    for midi in white_order:
        y = white_y[midi]
        name: str = midi_to_name(midi)
        freq: int = midi_to_freq(midi)
        text_x: float = WHITE_X + WHITE_WIDTH - TEXT_RIGHT_MARGIN
        text_y: float = y + WHITE_HEIGHT * 0.7
        lines.append(
            f'  <rect x="{WHITE_X}" y="{y:.1f}" width="{WHITE_WIDTH}" height="{WHITE_HEIGHT}" '
            f'fill="#ffffff" stroke="#888888" />'
        )
        lines.append(
            f'  <text x="{text_x:.1f}" y="{text_y:.1f}" '
            f'class="lab" fill="#000000" text-anchor="end">{name}</text>'
        )
        lines.append(
            f'  <text x="{MIDI_X}" y="{text_y:.1f}" '
            f'class="lab" fill="#000000" text-anchor="end">{midi}</text>'
        )
        lines.append(
            f'  <text x="{FREQ_X}" y="{text_y:.1f}" '
            f'class="lab" fill="#000000" text-anchor="end">{freq:d}</text>'
        )
    for midi in midis:
        if not is_black_key(midi):
            continue
        lower_nat: int = midi - 1
        upper_nat: int = midi + 1
        if lower_nat in white_y:
            boundary_y: float = white_y[lower_nat]
        elif upper_nat in white_y:
            boundary_y = white_y[upper_nat] + WHITE_HEIGHT
        else:
            continue
        y_black: float = boundary_y - BLACK_HEIGHT / 2.0
        name = midi_to_name(midi)
        freq = midi_to_freq(midi)
        text_x = BLACK_X + BLACK_WIDTH - TEXT_RIGHT_MARGIN
        text_y = y_black + BLACK_HEIGHT * 0.75
        lines.append(
            f'  <rect x="{BLACK_X}" y="{y_black:.1f}" width="{BLACK_WIDTH}" height="{BLACK_HEIGHT}" '
            f'fill="#000000" stroke="#888888" />'
        )
        lines.append(
            f'  <text x="{text_x:.1f}" y="{text_y:.1f}" '
            f'class="lab" fill="#ffffff" text-anchor="end">{name}</text>'
        )
        # lines.append(
        #     f'  <text x="{MIDI_X}" y="{text_y:.1f}" '
        #     f'class="lab" fill="#000000" text-anchor="end">{midi}</text>'
        # )
        # lines.append(
        #     f'  <text x="{FREQ_X}" y="{text_y:.1f}" '
        #     f'class="lab" fill="#000000" text-anchor="end">{freq:d}</text>'
        # )
    lines.append("</svg>")
    return "\n".join(lines)

if __name__ == "__main__":
    svg: str = generate_svg()
    with open("keyboard.svg", "w", encoding="utf-8") as f:
        f.write(svg)
