"""The bariolage figure family: a varied single-carrier toccata over a held bass.

The moto-perpetuo surface of the Telemann keyboard fantaisie's single-carrier
archetype (telemann_fantaisie_grammar.md S2/S4/S5): the upper voice never yields
the running figure, but -- unlike the pure `scalar` passaggi -- it ROTATES a small
repertoire of figures per bar so the line stops repeating one contour (the "just
repeated scales" monotony). The repertoire spans scale arches, a broken-triad
spin, and two BARIOLAGE figures -- a reiterated chord-tone axis on the weak
subdivisions against a moving line on the strong ones, so one hand projects an
implied inner voice (the "2.5 voices" the single-carrier toccata gets its body
from; grammar S4 bariolage inner-axis).

Held-bass frame, shared with the scalar/chromatic families (register.span_frame),
so it is consonant by construction and parallel-clean (see the two import-time
asserts). Deterministic (A005): the per-bar figure is a pure function of the bar
index and the bass degree -- no RNG in the executor.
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

# Diatonic-position offsets above the bar's chord root (0 = root, 1 = 2nd, ...),
# rotated per bar. INVARIANTS (asserted below): (a) every EVEN index (a strong,
# beat-aligned subdivision) is a chord-tone offset {0, 2, 4} (root/3rd/5th), so
# strong beats stay consonant over the held root; (b) no figure ENDS on a root/5th
# (offsets 0/4 -- the perfects with the bass root): the bass moves root->root only
# across a bar-line, so a figure ending on a perfect and the next opening on one
# would sound PARALLEL octaves/fifths (D013). Ending on a 2nd/3rd/4th breaks it.
# The two bariolage figures keep their reiterated axis STATIC (a pedal), so they
# can never make parallel fifths.
_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2, 3, 4, 3, 2, 1),   # arch up-and-down (the classic passaggio)
    (4, 3, 2, 1, 0, 1, 2, 3),   # inverted arch: reach high, fall, recover
    (0, 2, 4, 2, 0, 2, 4, 2),   # broken-triad spin (all chord tones -- an arpeggio)
    (0, 1, 2, 1, 0, 1, 2, 3),   # low turning run (double-neighbour launch)
    (0, 0, 2, 0, 4, 0, 2, 1),   # bariolage on the root axis (2.5 voices)
    (4, 4, 2, 4, 0, 4, 2, 3),   # bariolage on the fifth axis (a higher pedal)
)
_MAX_OFFSET: int = max(o for pat in _PATTERNS for o in pat)

for _pat in _PATTERNS:
    assert all(_pat[i] in (0, 2, 4) for i in range(0, len(_pat), 2)), (
        f"bariolage figure {_pat} has a non-chord-tone on a strong (even) index; "
        f"strong beats must land root/3rd/5th to stay consonant over the held root"
    )
    assert _pat[-1] not in (0, 4), (
        f"bariolage figure {_pat} ends on a root/5th (a perfect with the bass "
        f"root); end on a 2nd/3rd/4th so the bar-line motion is never a parallel "
        f"perfect"
    )


def _render_bariolage_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The bariolage family: a per-bar-rotated single-carrier figure (upper voice)
    over a held bass (lower voice). Held-bass, so lead_role must be soprano."""
    assert spec.lead_role == "soprano", (
        f"the bariolage family has a held bass, not a trading walk; lead_role must "
        f"be 'soprano', got {spec.lead_role!r}. Fix the figuration model."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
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
            max_offset=_MAX_OFFSET,
            fig_target=fig_register_target(spec=spec, roles=roles, bar=bar),
        )
        # Rotate the figure per bar, keyed to bar index + the bass degree, PHASED by
        # the seed-drawn figure_variant (seed_must_vary_everything), so two seeds
        # take different figure sequences over the same bars; figure_variant 0 keeps
        # the historical rotation. A held bass (no walking complement), so the
        # register contour and the phase never destabilise a bass rhythm.
        pattern: tuple[int, ...] = _PATTERNS[
            (bar - spec.start_bar + lower_base_pos % 7 + spec.figure_variant)
            % len(_PATTERNS)
        ]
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
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: bariolage (rotated "
        f"passaggi/spin/axis figures, v{upper_voice}) over held bass (v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
