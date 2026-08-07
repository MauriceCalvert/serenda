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
from emission.spell import spell_chord_tone
from figuration.figuration_chromatic import _bar_figure_positions
from common import voice_layout
from register.span_frame import (
    SpanRoles,
    _bar_base_positions,
    span_roles,
    fig_register_target,
)
from register.skeleton import PosMidi, key_pos_midi
from tracer import NULL_TRACER, Tracer

# The scale-run figure as diatonic-position offsets above the bar's chord root
# (0 = root, 1 = 2nd, 2 = 3rd, ...). A seed-selectable repertoire (index 0 is the
# historical rock up-and-down, so figure_variant 0 is byte-identical). INVARIANTS
# (asserted below): EVEN indices (strong, beat-aligned eighths) land chord tones
# {0, 2, 4} (root/3rd/5th), so the strong beats stay consonant over the held root;
# ODD indices are diatonic passing tones on weak eighths; and no pattern ENDS on a
# root/5th (offsets 0/4 -- the perfects with the bass root), so a bar-line motion
# is never a parallel perfect (D013), matching the bariolage discipline.
_SCALAR_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2, 3, 4, 3, 2, 1),   # V0 -- the classic passaggio arch (today)
    (4, 3, 2, 1, 0, 1, 2, 3),   # V1 -- inverted arch: reach high, fall, recover
    (0, 2, 4, 3, 2, 1, 0, 1),   # V2 -- leap up the triad, then a scale descent
    (2, 3, 4, 3, 2, 1, 0, 1),   # V3 -- open on the third, arch over the octave
)
_SCALAR_MAX_OFFSET: int = max(o for pat in _SCALAR_PATTERNS for o in pat)


def assert_scalar_pattern_valid(pat: tuple[int, ...]) -> None:
    """Falsifiable guard (E007) for a scalar figure: EVEN indices (strong,
    beat-aligned eighths) must land a chord tone {0,2,4} (root/3rd/5th) so they stay
    consonant over the held root, and the pattern must not END on a root/5th (a
    perfect with the bass root, which would make the bar-line motion a parallel
    perfect, D013). Raised at import over the repertoire AND driven by a rejecting
    fixture in the tests."""
    assert all(pat[i] in (0, 2, 4) for i in range(0, len(pat), 2)), (
        f"scalar figure {pat} has a non-chord-tone on a strong (even) index; "
        f"strong beats must land root/3rd/5th to stay consonant over the held root"
    )
    assert pat and pat[-1] not in (0, 4), (
        f"scalar figure {pat} ends on a root/5th (a perfect with the bass root); "
        f"end on a 2nd/3rd/4th so the bar-line motion is never a parallel perfect"
    )


for _pat in _SCALAR_PATTERNS:
    assert_scalar_pattern_valid(_pat)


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
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    # The seed-drawn scale figure (seed_must_vary_everything); variant 0 == today.
    pattern: tuple[int, ...] = _SCALAR_PATTERNS[
        spec.figure_variant % len(_SCALAR_PATTERNS)
    ]

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=_SCALAR_MAX_OFFSET,
            fig_target=fig_register_target(spec=spec, roles=roles, bar=bar),
        )
        onsets: list[Fraction] = _bar_figure_positions(
            bar_start=bar_start, bar_end=bar_end,
        )
        for i, onset in enumerate(onsets):
            dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
            offset: int = pattern[i % len(pattern)]
            pos: int = upper_base_pos + offset
            midi: int = spell_chord_tone(natural_midi=pos_midi(pos), slot=slot)
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(pos % 7) + 1,
            ))
        bass_midi: int = spell_chord_tone(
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
