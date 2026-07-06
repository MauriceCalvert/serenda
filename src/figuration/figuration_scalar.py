"""The scalar figuration family: a diatonic scale-run figure over a held bass.

The passaggi surface (genre_taxonomy.md idiom `scalar`, S5.2 -- "scale passaggi",
needed for the toccata). Each bar the upper voice runs a diatonic scale figure
whose STRONG-beat notes are chord tones and whose weak-beat notes are diatonic
passing tones (licit figural passing, L010); the lower voice holds the chord root
for the bar (a held-bass texture, like the chromatic family). Determinism (A005):
every pitch is a direct function of the grid and the fixed pattern -- no RNG.

Modelled on figuration_chromatic (same held-bass frame), differing only in the
per-bar figure pattern: a diatonic up-and-down scale (no chromatic alteration).
"""

from fractions import Fraction

from common.constants import FIGURATION_FIGURE_NOTE_VALUE
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from figuration.figuration_chromatic import _bar_figure_positions, _spell_chord_tone
from figuration.figuration_span_frame import _LineRoles, _bar_base_positions, _line_roles
from figuration._skeleton import PosMidi, key_pos_midi
from tracer import NULL_TRACER, Tracer

# The scale-run figure as diatonic-position offsets above the bar's chord root
# (0 = root, 1 = 2nd, 2 = 3rd, ...). A rock up-and-down over the first five scale
# degrees: EVEN indices (0, 2, 4, 6) land root/3rd/5th/3rd -- all chord tones, so
# every metre's strong beats (which fall on even eighth-indices) are consonant;
# ODD indices are diatonic passing tones on weak eighths. Cycled across however
# many notes the bar holds (like the chromatic pattern).
_SCALAR_PATTERN: tuple[int, ...] = (0, 1, 2, 3, 4, 3, 2, 1)
_SCALAR_MAX_OFFSET: int = max(_SCALAR_PATTERN)


def _render_scalar_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The scalar family: a diatonic scale-run figure (upper voice) over a held
    bass (lower voice). Consonant by construction -- the pattern lands chord tones
    on the even (beat-aligned) indices and diatonic passing tones on the weak
    ones. Held-bass, so no figure-trading (like chromatic): lead_role must be
    soprano."""
    assert spec.lead_role == "soprano", (
        f"the scalar figure family has a held bass, not a trading walk; lead_role "
        f"must be 'soprano', got {spec.lead_role!r}. Fix the figuration model."
    )
    roles: _LineRoles = _line_roles(spec=spec)
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=_SCALAR_MAX_OFFSET,
        )
        onsets: list[Fraction] = _bar_figure_positions(
            bar_start=bar_start, bar_end=bar_end,
        )
        for i, onset in enumerate(onsets):
            dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
            offset: int = _SCALAR_PATTERN[i % len(_SCALAR_PATTERN)]
            pos: int = upper_base_pos + offset
            midi: int = _spell_chord_tone(natural_midi=pos_midi(pos), slot=slot)
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(pos % 7) + 1,
            ))
        bass_midi: int = _spell_chord_tone(
            natural_midi=pos_midi(lower_base_pos), slot=slot,
        )
        notes.append(Note(
            pitch=bass_midi, onset=bar_start, duration=bar_end - bar_start,
            voice=lower_voice, degree=(lower_base_pos % 7) + 1,
        ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: scalar passaggi "
        f"figure (v{upper_voice}) over held bass (v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
