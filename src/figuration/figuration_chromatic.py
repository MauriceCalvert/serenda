"""The chromatic figuration family: a chromatic-neighbour figure over a held bass.

Split out of figuration_renderer for M008 (module <=80 / function <=30). The
span renderer (``_render_chromatic_span``) and its two private helpers
(``_bar_figure_positions``, ``_spell_chord_tone``) moved here verbatim; the
original module re-imports ``_render_chromatic_span`` so ``render_figuration``
dispatches to it unchanged.
"""

from fractions import Fraction

from common.constants import (
    FIGURATION_CHROMATIC_PATTERN,
    FIGURATION_FIGURE_NOTE_VALUE,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from common import voice_layout
from figuration.figuration_span_frame import (
    SpanRoles,
    _bar_base_positions,
    span_roles,
    fig_register_target,
)
from figuration._skeleton import PosMidi, key_pos_midi
from tracer import NULL_TRACER, Tracer

# The seed-selectable chromatic figures (seed_must_vary_everything); index 0 is the
# historical pattern verbatim, so figure_variant 0 is byte-identical. Each is a
# stream of (diatonic-offset, is_chromatic_lower_neighbour) pairs: a landing chord
# tone, then [neighbour, landing] cells, then a closing landing. INVARIANTS
# (asserted below, falsifiable): the figure OPENS and CLOSES on a landing (the
# endpoints are the third, offset 2 -- an imperfect chord tone, so the bar seam is
# never a parallel perfect); every landing offset is a chord tone {2,4,7}
# (3rd/5th/octave); every chromatic neighbour sits a semitone below the NEXT
# landing and resolves UP to it (the amended-L010 figural chromatic warrant).
_CHROMATIC_PATTERNS: tuple[tuple[tuple[int, bool], ...], ...] = (
    FIGURATION_CHROMATIC_PATTERN,  # V0 -- third/fifth/octave arch (today)
    (
        (2, False), (7, True), (7, False), (4, True),
        (4, False), (7, True), (7, False), (2, False),
    ),  # V1 -- reaches the octave twice: a brighter, higher chromatic climb
    (
        (2, False), (4, True), (4, False), (2, True),
        (2, False), (4, True), (4, False), (2, False),
    ),  # V2 -- tight third/fifth axis: a lower, closer chromatic figure
)
_CHROMATIC_VARIANT_COUNT: int = len(_CHROMATIC_PATTERNS)


def assert_chromatic_pattern_valid(pat: tuple[tuple[int, bool], ...]) -> None:
    """Falsifiable guard (E007) for a chromatic figure: it must OPEN and CLOSE on a
    landing (the endpoints the third, offset 2 -- an imperfect chord tone, so the bar
    seam is never a parallel perfect); every landing offset is a chord tone {2,4,7}
    (3rd/5th/octave); and every chromatic neighbour sits a semitone below the NEXT
    landing and resolves UP to it (the amended-L010 figural chromatic warrant). Raised
    at import over the repertoire AND driven by rejecting fixtures in the tests."""
    assert pat and not pat[0][1] and not pat[-1][1], (
        f"a chromatic figure must open and close on a landing chord tone, got {pat}"
    )
    assert pat[0][0] == 2 and pat[-1][0] == 2, (
        f"a chromatic figure's endpoints must land the third (an imperfect chord "
        f"tone) so the bar seam is never a parallel perfect, got {pat}"
    )
    for i, (off, is_nbr) in enumerate(pat):
        if is_nbr:
            assert i + 1 < len(pat) and not pat[i + 1][1] and pat[i + 1][0] == off, (
                f"a chromatic neighbour must sit a semitone below the NEXT landing "
                f"and resolve up to it (L010), violated at index {i} of {pat}"
            )
        else:
            assert off in (2, 4, 7), (
                f"a chromatic landing must be a chord tone (3rd/5th/octave), got "
                f"offset {off} in {pat}"
            )


for _pat in _CHROMATIC_PATTERNS:
    assert_chromatic_pattern_valid(_pat)


def _bar_figure_positions(
    bar_start: Fraction,
    bar_end: Fraction,
) -> list[Fraction]:
    """Onsets of the broken-chord stream filling one bar: a steady
    FIGURATION_FIGURE_NOTE_VALUE subdivision. The final note is shortened
    if the bar length is not an exact multiple (defensive: odd metres)."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    while t < bar_end:
        onsets.append(t)
        t += FIGURATION_FIGURE_NOTE_VALUE
    return onsets


def _spell_chord_tone(natural_midi: int, slot: HarmonicSlot) -> int:
    """Raise a natural chord-tone MIDI by a semitone where the slot warrants
    it (a leading tone under a functioning dominant -- the OD-1/B2 chord
    raise). Inline equivalent of spell_lines' chord-raise pass for a leaping
    figure (no stepwise-descent exception applies to an arpeggio); used by
    the chromatic path, which computes final MIDI directly so its explicit
    chromatic neighbours bypass spell_lines."""
    if natural_midi % 12 in slot.raised_natural_pcs:
        return natural_midi + 1
    return natural_midi


def _render_chromatic_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The chromatic family (Probe 2, S5.2): each weak eighth is the
    chromatic LOWER NEIGHBOUR of the next chord tone (a semitone below it,
    resolving up by step). Final MIDI is computed directly -- the explicit
    chromatic neighbours bypass spell_lines (whose chord-raise pass is
    applied inline to chord tones via _spell_chord_tone). Every chromatic
    neighbour resolves by a semitone to a licit chord tone, so the figural
    chromatic warrant (amended L010) licenses it; the neighbours fall on
    weak beats, so no strong-beat dissonance arises."""
    # The chromatic family is a held-bass texture (one bass note per bar): it has
    # no walking line to trade with, so figure-trading (finding #0072) does not
    # apply. A "bass"-led request here is a planning error -- the figure would
    # cross a static bass -- so assert rather than silently mis-voice.
    assert spec.lead_role == "soprano", (
        f"the chromatic figure family has a held bass, not a trading walk; "
        f"lead_role must be 'soprano', got {spec.lead_role!r} -- only the "
        f"arpeggio family trades (finding #0072). Fix the figuration model."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    # The seed-drawn chromatic figure (seed_must_vary_everything); variant 0 == today.
    pattern: tuple[tuple[int, bool], ...] = _CHROMATIC_PATTERNS[
        spec.figure_variant % _CHROMATIC_VARIANT_COUNT
    ]
    max_offset: int = max(off for off, _n in pattern)

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=max_offset,
            fig_target=fig_register_target(spec=spec, roles=roles, bar=bar),
        )

        onsets: list[Fraction] = _bar_figure_positions(
            bar_start=bar_start, bar_end=bar_end,
        )
        for i, onset in enumerate(onsets):
            dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
            offset, is_neighbour = pattern[i % len(pattern)]
            pos: int = upper_base_pos + offset
            chord_tone: int = _spell_chord_tone(
                natural_midi=pos_midi(pos),
                slot=slot,
            )
            midi: int = chord_tone - 1 if is_neighbour else chord_tone
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(pos % 7) + 1,
            ))

        bass_midi: int = _spell_chord_tone(
            natural_midi=pos_midi(lower_base_pos),
            slot=slot,
        )
        notes.append(Note(
            pitch=bass_midi, onset=bar_start, duration=bar_end - bar_start,
            voice=lower_voice, degree=(lower_base_pos % 7) + 1,
        ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: chromatic-neighbour "
        f"figure (v{upper_voice}) over held bass (v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
