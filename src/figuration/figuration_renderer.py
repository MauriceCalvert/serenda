"""Figuration content generator -- the prelude body (figure over bass).

The non-imitative sibling of episode_renderer. Where the episode
renderer sequences a subject-derived PairedSkeleton into co-equal
counterpoint, this realises a single generic broken-chord figure over a
supporting bass directly from the progression-driven harmonic grid
(docs/Tier3_Design/prelude_probe.md S4.5, PD-6). The two fairness fixes
of Probe 1 live here and in harmonic_planner._figuration_bar_proto: the
harmony is a goal-directed progression (not #0061's transposition
sequence) and the texture is figure/accompaniment (not the
invention-episode co-equal pair).

Determinism (A005): every pitch is a direct function of the grid and the
fixed figure constants -- no RNG. Chromatic spelling is the same grid-
driven spell_lines the other renderers use, so dominant-prep leading
tones and secondary dominants colour the figure for free.

This module is a FACADE (M008 split): the arpeggio family lives in
figuration_arpeggio, the chromatic family in figuration_chromatic, the
walking-bass subsystem in figuration_walk_line, and the shared register-role
frame in figuration_span_frame. The public entry ``render_figuration`` stays
here and dispatches; the family-cross imports (``_walk_parallel``,
``_first_legal_bass``) are re-exported so external callers resolve unchanged.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.constants import VALID_FIGURE_FAMILIES
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from figuration.figuration_arpeggio import _render_arpeggio_span
from figuration.figuration_bariolage import _render_bariolage_span
from figuration.figuration_chordal import _render_chordal_span
from figuration.figuration_chromatic import _render_chromatic_span
from figuration.figuration_head_descent import _render_head_descent_span
from figuration.figuration_pedal import _render_pedal_span
from figuration.figuration_scalar import _render_scalar_span
from figuration.figuration_spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from figuration.figuration_spun_dialogue import _render_spun_dialogue_span
from figuration.figuration_spun_gesture import _render_spun_gesture_span
from figuration.figuration_spun_parallel import _render_spun_parallel_span
from figuration.figuration_spun_suspension import _render_spun_suspension_span
from figuration.figuration_spun_thread import _render_spun_thread_span
from figuration.figuration_suspension import _render_suspension_span
from figuration.figuration_walk import _render_walk_span
from figuration.figuration_walk_line import _first_legal_bass, _walk_parallel
from tracer import NULL_TRACER, Tracer

# render_figuration is the public entry. _walk_parallel is a private helper but
# is imported by name from the sibling figuration-family renderers (gait,
# ground) and a delegation test; __all__ governs only `import *`, so those
# explicit cross-module imports are unaffected. The per-bar register primitives
# (_root_degree_in_frame, _voice_octave) now live in _skeleton. _walk_parallel
# and _first_legal_bass are re-exported from figuration_walk_line so their
# original import paths (figuration.figuration_renderer) still resolve.
__all__: list[str] = ["render_figuration"]

logger: logging.Logger = logging.getLogger(__name__)

# The held-bass / held-upper figure families, keyed by figure_family. Each takes
# the same (spec, scoring, bar_length, harmonic_grid, tracer) signature. The
# arpeggio and pedal families are dispatched separately (they need the metre for
# their walking bass); this map covers the others (genre_taxonomy.md idioms
# chromatic, scalar, walking_bass).
_FIGURE_FAMILIES = {
    "chromatic": _render_chromatic_span,
    "scalar": _render_scalar_span,
    "walk": _render_walk_span,
    "chordal": _render_chordal_span,
    "bariolage": _render_bariolage_span,
    "suspension": _render_suspension_span,
}
# The metre-aware families (they need the metre to place the strong beats their
# bass rides): the arpeggio family, the pedal idiom (a continuous arpeggio figure
# over an alternating drone/walk bass), and the spun_gesture cell (a mined head
# gesture tiled per chord over a strong-beat support voice -- the prelude-arch SPIN).
_METRE_FAMILIES = {
    "arpeggio": _render_arpeggio_span,
    "pedal": _render_pedal_span,
    # head_descent needs the metre to size its per-beat crotchets (the descending-tetrachord
    # opening announcement, operator ear 2026-07-15).
    "head_descent": _render_head_descent_span,
}
# The families that consume the cross-span SEAM CARRY: metre-aware like the above, plus the
# previous span's close, so a span's opening bar is parallel-vetoed against it (finding 0177).
#
# spun_thread used to be excluded, on the reasoning that it "runs its own orchestrator (an
# unbroken threaded ladder, no per-bar seam) and takes none". The premise was right and the
# conclusion wrong: it has no seam WITHIN a span precisely because each bar threads out of the
# last -- and it therefore had nothing at all to thread out of at a SPAN boundary, so it opened
# every span at its role target. That is the 26-semitone leap `fortspinnung` G/1001 left at bar
# 26, which `reseat_span_seam` could not close because both its stages were compass-blocked. It
# consumes the carry for CONTINUITY rather than for a parallel veto, which is the same seam fact
# read for a different purpose.
_SPUN_FAMILIES = {
    "spun_gesture": _render_spun_gesture_span,
    "spun_dialogue": _render_spun_dialogue_span,
    "spun_parallel": _render_spun_parallel_span,
    "spun_suspension": _render_spun_suspension_span,
    "spun_thread": _render_spun_thread_span,
}


def render_figuration(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    figure_family: str,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one figuration span to Notes (figure over bass), in the
    family the lock selects (Probe 2 / prelude_probe.md S5).

    Per bar the slot chord (from the progression grid) is realised as a
    figure in the upper voice over a voice-led bass in the lower voice. The
    "arpeggio" family arpeggiates chord tones in a COMPUTED rhythm (the budget
    engine, finding #0073); the "chromatic" family threads chromatic lower
    neighbours between them.

    Parallel-clean by construction: see _render_arpeggio_span.

    ``spun_carry`` is the previous span's closing notes per voice; only the SPUN families
    consume it (their seam veto, finding 0177). The default empty carry leaves every caller
    that does not thread a seam byte-identical.
    """
    assert figure_family in VALID_FIGURE_FAMILIES, (
        f"unknown figure_family {figure_family!r}"
    )
    # The held-bass/held-upper families take a common signature; the metre-aware
    # families (arpeggio, pedal) additionally need the metre for their walking bass, and
    # the spun families additionally the seam carry.
    # Declarative dispatch (A001: no if-chain) -- adding a family is one entry.
    if figure_family in _SPUN_FAMILIES:
        notes: list[Note] = _SPUN_FAMILIES[figure_family](
            spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=harmonic_grid, tracer=tracer, spun_carry=spun_carry,
        )
    elif figure_family in _METRE_FAMILIES:
        notes = _METRE_FAMILIES[figure_family](
            spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=harmonic_grid, tracer=tracer,
        )
    else:
        notes = _FIGURE_FAMILIES[figure_family](
            spec=spec, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, tracer=tracer,
        )
    # Stamp each note with the KEY its degree is expressed in -- this span's from_key --
    # so the speller reads the frame off the note and never re-derives it from the grid
    # (finding 0179). A whole figuration span sounds in one key (from_key == the grid key
    # for the span, so spelling is unchanged); a note a family renderer already keyed
    # (a per-note tonicisation) is left as it set it.
    return [
        n if n.local_key is not None else replace(n, local_key=spec.from_key)
        for n in notes
    ]
