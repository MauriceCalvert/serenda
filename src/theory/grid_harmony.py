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
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key


# ---------------------------------------------------------------------------
# Pitch-class helpers
# ---------------------------------------------------------------------------


def natural_scale_pcs(key: str) -> tuple[int, ...]:
    """The seven natural-scale pitch classes of *key*, by degree."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return tuple((root_pc + s) % 12 for s in scale)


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


def alterations_from_chord(
    chord_pcs: frozenset[int],
    local_key: str,
    lowers: frozenset[int] = frozenset(),
) -> tuple[frozenset[int], frozenset[int]]:
    """The natural pcs of *local_key* this chord raises and lowers, as `(raised, lowered)`.

    **This replaced `raised_from_chord`, a checker that could not fail** (planner_authority.md
    S10.3a). That function read every non-diatonic pc as `(pc - 1) % 12` raised and asserted
    the result was diatonic -- but a FLAT-side pc is always a semitone above some diatonic pc,
    so the assert passed on the entire flat side and filed it under the wrong name. In C,
    A-flat became "G raised", engraved G-sharp, and reverted to a plain G wherever a line
    descended into it. It could not reject what it existed to reject.

    **The alteration is DECLARED, never inferred, and that is the repair.** A chord alone cannot
    say which reading is meant: pc 8 in C is "G raised" and "A lowered" equally, and no amount
    of looking at `chord_pcs` separates them. So *lowers* carries the caller's intent -- the
    natural pcs this chord means to lower -- and **a declared lowering wins over the raised
    reading**. Inferring it here would be a function that "fixes" what its caller failed to say
    (D010: the guard detects what construction prevents).

    **What this does NOT do, stated because the obvious reading is wrong.** It does not make the
    undeclared case detectable, and the surviving assert below is **unfalsifiable in every key**:
    measured over all twelve pcs in C, Am, G and Fm, *every* chromatic pc is a semitone above
    some diatonic pc, so `natural in scale` always holds. That is not an oversight to fix here --
    the ambiguity is irreducible. Pc 8 in C is "G raised" and "A lowered" equally, and pc 8 in Am
    is the leading tone of a genuine dominant, which must keep working with nothing declared.
    **A chord cannot be asked which it meant; only its author can.**

    So the repair is not "the checker now fails". It is that **the inference the checker was
    pretending to validate is gone**: raised is now a documented DEFAULT for an undeclared
    non-diatonic pc, not a deduction, and the flat side has a way to say so. The full repair --
    every caller declaring BOTH sides, so this validates rather than infers and an undeclared
    alteration is rejectable -- is real and is follow-on work (planner_authority.md S10.3a); it
    touches the forced-dominant and secondary-dominant branches, which is why it is not folded in
    here.
    """
    scale: frozenset[int] = frozenset(natural_scale_pcs(key=local_key))
    assert lowers <= scale, (
        f"lowers {sorted(lowers - scale)} are not diatonic to {local_key!r}. A lowering is "
        f"declared against the NATURAL degree it alters, so the caller has passed pitch "
        f"classes in the wrong frame -- probably the altered pcs rather than their naturals."
    )
    raised: set[int] = set()
    lowered: set[int] = set()
    for pc in chord_pcs:
        if pc in scale:
            continue
        # The declared lowering is tested FIRST. Both readings are arithmetically available for
        # most flat-side pcs, and preferring the raised one is precisely the old defect.
        above: int = (pc + 1) % 12
        if above in lowers:
            lowered.add(above)
            continue
        natural: int = (pc - 1) % 12
        assert natural in scale, (
            f"chord pc {pc} in {local_key!r} is neither diatonic, nor a declared lowering "
            f"(lowers={sorted(lowers)}), nor a semitone above a diatonic pc "
            f"(chord {sorted(chord_pcs)}). Declare the lowering at the planner, or the chord "
            f"is wrong."
        )
        raised.add(natural)
    return frozenset(raised), frozenset(lowered)


def slot_at(grid: HarmonicGrid, onset: Fraction) -> HarmonicSlot:
    """The slot sounding at *onset*. Asserts coverage."""
    for s in grid.slots:
        if s.start <= onset < s.end:
            return s
    assert False, (
        f"onset {onset} not covered by the harmonic grid "
        f"[{grid.slots[0].start}, {grid.slots[-1].end})"
    )


def chord_degrees_in_frame(
    slot: HarmonicSlot,
    frame_key: str,
) -> frozenset[int]:
    """The slot chord as 1-based degrees of *frame_key*'s natural scale.

    A chord pc one semitone above a natural pc maps to that natural
    degree: the solver then favours the leading tone's DEGREE, and the
    renderer raises the pitch at emission (spell_line)."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: set[int] = set()
    for d in range(1, 8):
        nat: int = pcs[d - 1]
        if nat in slot.chord_pcs or (nat + 1) % 12 in slot.chord_pcs:
            out.add(d)
    return frozenset(out)


def chord_context_at_onsets(
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    onsets: list[Fraction],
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
# spell_line / spell_lines live in theory.grid_harmony_spelling (M008 size
# split) and are re-imported here so external callers keep importing them from
# theory.grid_harmony unchanged. The back-import is last so grid_harmony's own
# natural_scale_pcs / slot_at are bound before the spelling module reads them.
from theory.grid_harmony_spelling import spell_line, spell_lines  # noqa: E402
