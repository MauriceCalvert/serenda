"""theory.grid_harmony -- pure HarmonicGrid query and chromatic spelling.

The pitch-class / triad / chord-context / leading-tone / chromatic-spelling
helpers, hoisted out of planner.harmonic_planner (component_refactor_plan.md
Phase 1, the "one real leak" component_map.md S3.4 flagged). They are pure
functions of a HarmonicGrid plus theory.harmony arithmetic -- no RNG, no tracer,
no planner state -- so they belong in the neutral theory layer where the
executor (entry/cadence/episode) and checker may read them without an
executor->planner edge (A009). planner.harmonic_planner keeps the GRID BUILDER
(plan_harmonic_grid) and imports these back for its own use.
"""
from bisect import bisect_right
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from common.ticks import Ticks, time_ticks
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key


# ---------------------------------------------------------------------------
# Pitch-class helpers
# ---------------------------------------------------------------------------


def natural_scale_pcs(key: str) -> tuple[int, ...]:
    """The seven natural-scale pitch classes of *key*, by degree."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return tuple((root_pc + s) % 12 for s in scale)


def degree_of_pc(*, pc: int, key: str) -> int:
    """The 1-based degree of pitch class *pc* in *key*'s natural scale. A natural pc is its own
    degree; any other pc is a raised natural and maps to the degree one semitone below it.

    The natural reading is tried across the WHOLE scale before any raised one. A single loop that
    tested "natural or raised" degree by degree let a raised lower degree win wherever two naturals
    sit a semitone apart: F in C read as a raised E (degree 3, spelled E#), and G# in D# read as a
    raised F## that the speller refuses (#0480). Every pc of every major or natural-minor key is
    either a natural or a raised natural, so a miss is a malformed key, not a default."""
    assert 0 <= pc < 12, f"pitch class {pc} outside [0, 12)"  # lawcheck: L028 a pitch class is 0..11
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    if pc in pcs:
        return pcs.index(pc) + 1
    raised: tuple[int, ...] = tuple((n + 1) % 12 for n in pcs)  # lawcheck: L028 a raised natural's pitch class
    assert pc in raised, (
        f"pitch class {pc} is neither a natural nor a raised natural of {key!r}; natural_scale_pcs "
        f"returned {pcs}, which covers every pc for a well-formed major or minor key -- fix the key")
    return raised.index(pc) + 1


def triad_pcs(key: str, root_degree: int) -> frozenset[int]:
    """Natural-scale triad pitch classes on *root_degree* of *key*."""
    assert 1 <= root_degree <= 7, f"root_degree {root_degree} outside [1, 7]"
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    return frozenset(pcs[(root_degree - 1 + i) % 7] for i in (0, 2, 4))


def dominant_triad_pcs(key: str) -> frozenset[int]:
    """The TRUE dominant triad of *key*: major third (leading tone)
    regardless of mode."""
    tonic_pc: int = parse_key(key=key)[0]
    return frozenset({
        (tonic_pc + 7) % 12,
        (tonic_pc + 11) % 12,
        (tonic_pc + 2) % 12,
    })


_OCTAVE: int = 12
_HALF_OCTAVE: int = 6      # folds a pc difference into -5..6, so direction is signed


def alterations_from_chord(
    chord_pcs: frozenset[int],
    local_key: str,
) -> frozenset[int]:
    """The natural pcs of *local_key* this chord RAISES -- the only alteration the engine
    states internally.

    **There is no flat side, and that is the point** (operator ruling 2026-09-14). The engine's
    internal spelling is sharp-only (CLAUDE.md "Musical Notation"; definitions.md S9, L026): a
    non-diatonic pitch class is a RAISED natural, always, and the flat reading of the same pitch
    class is an ENGRAVING decision taken downstream against context. The direction question this
    function used to put to its caller -- through a `lowers` set, because "pc 8 in C is 'G raised'
    and 'A lowered' equally" -- has exactly one internal answer, so there is nothing to declare
    and no ambiguity to resolve.

    **What the flat side cost** (finding #0360). `lowered_natural_pcs` let a slot declare a pitch
    class one way while `pitch_name` -- an unconditional sharp table -- named it the other, with
    nothing reconciling the two. A G-minor prelude slot declared pc 6 a "lowered G"; the note
    engraved as F-sharp; and the chromatic checker licensed it through the flat reading. An
    unwarranted F-sharp passed as a warranted G-flat and the piece reported error-clean.

    **This does NOT remove modal mixture.** A lowered-7 in C is pitch class 10, which the
    sharp-only reading states as a RAISED A. Same pitch class; only the label changes.

    **The assert below is unfalsifiable, and is kept as a construction contract rather than sold
    as a safety net.** Measured over all twelve pcs in C, Am, G and Fm, every chromatic pc is a
    semitone above some diatonic pc, so `natural in scale` always holds. It exists for a widened
    chord vocabulary (planner_authority.md S10.3a)."""
    scale: frozenset[int] = frozenset(natural_scale_pcs(key=local_key))
    raised: set[int] = set()
    for pc in chord_pcs:
        if pc in scale:
            continue
        natural: int = (pc - 1) % 12
        assert natural in scale, (
            f"chord pc {pc} in {local_key!r} is neither diatonic nor a semitone above a diatonic "
            f"pc (chord {sorted(chord_pcs)}). The chord is wrong, or the alteration alphabet has "
            f"to widen -- it is one semitone, sharp-side only."
        )
        raised.add(natural)
    return frozenset(raised)


def slot_at(grid: HarmonicGrid, onset: Fraction | Ticks) -> HarmonicSlot:
    """The slot sounding at *onset* -- a bisection of the grid's ascending starts, on raw ticks. Asserts coverage."""
    t: int = time_ticks(onset)
    i: int = bisect_right(grid.start_ticks, t) - 1
    assert i >= 0 and t < grid.end_ticks[i], (
        f"onset {onset} not covered by the harmonic grid "
        f"[{grid.slots[0].start}, {grid.slots[-1].end})"
    )
    return grid.slots[i]


def chord_degrees_in_frame(
    slot: HarmonicSlot,
    frame_key: str,
    declared_only: bool = False,
) -> frozenset[int]:
    """The slot chord as 1-based degrees of *frame_key*'s natural scale.

    A chord pc one semitone above a natural pc maps to that natural
    degree: the solver then favours the leading tone's DEGREE, and the
    renderer raises the pitch at emission (spell_line).

    That second reading OVER-ADMITS when it is used as a target rather than as a
    permission (canon_breathing_solution.md brief section 4.9). In C, a plain tonic
    triad {0, 4, 7} makes degree 7 a "chord tone" -- because B is a semitone below C --
    so a voice pulled toward chord tones is pulled onto the leading tone under a chord
    that does not contain it, and the harmony it states goes vague. With
    *declared_only* the semitone-below reading applies ONLY where the slot actually
    declares that raise (`raised_natural_pcs`), which is exactly where `spell_line`
    will raise the note: target and realisation then agree by construction.

    Default False, so every existing caller is byte-identical."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: set[int] = set()
    for d in range(1, 8):
        nat: int = pcs[d - 1]
        raised_here: bool = (nat + 1) % 12 in slot.chord_pcs and (
            not declared_only or nat in slot.raised_natural_pcs)
        if nat in slot.chord_pcs or raised_here:
            out.add(d)
    return frozenset(out)


def chord_context_at_onsets(
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    onsets: list[Fraction],
    declared_only: bool = False,
) -> list[frozenset[int]]:
    """Chord-tone degrees (in *frame_key*) at each onset, read from the
    HarmonicGrid slot sounding there. The onset-addressable form of the
    per-grid chord context (`episode.render_knots._grid_chord_context`, which
    delegates here). The F4b function realisers query it to build a COMPUTED
    attack grid's chord context at onsets that need not lie on any voice's own
    rhythm grid (FD-10) -- re-sampling the voice's own `chord_tones_per_beat`
    (itself this query sampled at the voice's onsets) would inherit a stale
    chord across an in-gap harmonic change, so the realiser goes to the source."""
    return [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=o), frame_key=frame_key,
            declared_only=declared_only,
        )
        for o in onsets
    ]


def leading_tone_context_at_onsets(
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    onsets: list[Fraction],
) -> list[int | None]:
    """Leading-tone degree (in *frame_key*) at each onset, or None where no
    functioning dominant warrants a raise (#0046/#0047). The onset-addressable
    form of `episode.render_knots._grid_leading_tone_context` (which delegates
    here). A functioning-dominant slot (function 'D' with a raised natural pc
    diatonic to the frame) contributes its leading-tone degree; otherwise None
    (the bonus stays inert, or the raised pc is cross-frame -- skip rather than
    misassign)."""
    frame_pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: list[int | None] = []
    for o in onsets:
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=o)
        lt: int | None = None
        if slot.function == "D":
            for pc in sorted(slot.raised_natural_pcs):
                if pc in frame_pcs:
                    lt = frame_pcs.index(pc) + 1
                    break
        out.append(lt)
    return out


# ---------------------------------------------------------------------------
# Chromatic spelling
# ---------------------------------------------------------------------------
# spell_line / spell_lines / leading_tone_pc live in theory.grid_harmony_spelling (M008 size
# split) and are re-imported here so external callers keep importing them from
# theory.grid_harmony unchanged. The back-import is last so grid_harmony's own
# natural_scale_pcs / slot_at are bound before the spelling module reads them.
from theory.grid_harmony_spelling import leading_tone_pc, spell_line, spell_lines  # noqa: E402
