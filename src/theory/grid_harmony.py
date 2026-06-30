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


def raised_from_chord(
    chord_pcs: frozenset[int],
    local_key: str,
) -> frozenset[int]:
    """Natural pcs of *local_key* that the chord requires raised.

    Every chord pc must be diatonic to local_key or one semitone above
    a diatonic pc (the B2 warrant); anything else is a construction
    error."""
    scale: frozenset[int] = frozenset(natural_scale_pcs(key=local_key))
    raised: set[int] = set()
    for pc in chord_pcs:
        if pc in scale:
            continue
        natural: int = (pc - 1) % 12
        assert natural in scale, (
            f"chord pc {pc} is neither diatonic nor a raised diatonic "
            f"in {local_key!r} (chord {sorted(chord_pcs)})"
        )
        raised.add(natural)
    return frozenset(raised)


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


def spell_line(
    midis: list[int],
    onsets: list[Fraction],
    grid: HarmonicGrid,
) -> list[int]:
    """Chromatic spelling for ONE voice line in onset order (OD-1/B2).

    This is the raise component of L025 pitch computation, applied at
    line scope because the melodic-minor convention needs neighbours:

    - Pass 1, chord raises: a natural pc listed in the slot's
      raised_natural_pcs is raised one semitone, EXCEPT when the line
      falls away from it by step (descending lines keep the natural
      form; a falling leading tone is no leading tone).
    - Pass 2, ascending submediant: a natural 6th stepping up into a
      raised leading tone is raised too, removing the augmented
      second pass 1 would otherwise create.
    """
    assert len(midis) == len(onsets), (
        f"spell_line: {len(midis)} midis vs {len(onsets)} onsets"
    )
    slots: list[HarmonicSlot] = [
        slot_at(grid=grid, onset=o) for o in onsets
    ]
    out: list[int] = list(midis)
    for i, (midi, slot) in enumerate(zip(midis, slots)):
        pc: int = midi % 12
        if pc not in slot.raised_natural_pcs:
            continue
        if i + 1 < len(midis):
            nxt: int = midis[i + 1]
            if nxt < midi and midi - nxt <= 2:
                continue  # stepwise descent: natural form
        out[i] = midi + 1
    for i in range(len(out) - 1):
        if out[i] != midis[i]:
            continue  # already raised
        if out[i + 1] == midis[i + 1]:
            # The next note was NOT raised by pass 1 -- without that
            # there is no augmented second to remove. (In major keys
            # the raised-7th pc equals the tonic pc, so an innocent
            # 6 -> 1 minor third would otherwise be mangled.)
            continue
        if out[i + 1] - out[i] != 3:
            continue  # not an augmented second
        scale: tuple[int, ...] = natural_scale_pcs(key=slots[i].local_key)
        if (
            midis[i] % 12 == scale[5]
            and out[i + 1] % 12 == (scale[6] + 1) % 12
        ):
            out[i] = midis[i] + 1
    return out


def spell_lines(
    lines: list[tuple[list[int], list[Fraction]]],
    grid: HarmonicGrid,
) -> list[list[int]]:
    """Coordinated chromatic spelling for ALL voices of a section
    (v1_3_plan item 4, OD-3 ruled "suppress").

    Each line is spelled provisionally by spell_line, then raises are
    SUPPRESSED wherever another voice emits the natural form of the
    same pc inside the same slot window -- one mode per slot, the
    natural line stands (no simultaneous or near false relations).
    Suppressing a raised 7th cascades: a melodic 6th raised only to
    meet it reverts too (no augmented second left behind)."""
    provisional: list[list[int]] = [
        spell_line(midis=midis, onsets=onsets, grid=grid)
        for midis, onsets in lines
    ]
    slot_keys: list[list[Fraction]] = [
        [slot_at(grid=grid, onset=o).start for o in onsets]
        for _midis, onsets in lines
    ]

    # Natural pcs each voice emits per slot (post-provisional: a note
    # the voice did NOT raise).
    naturals_by_slot: dict[Fraction, set[int]] = {}
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if provisional[li][i] == nat:
                naturals_by_slot.setdefault(slot_keys[li][i], set()).add(
                    nat % 12
                )

    out: list[list[int]] = [list(p) for p in provisional]
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if out[li][i] == nat:
                continue  # not raised
            conflict: bool = False
            for lj, (mj, _oj) in enumerate(lines):
                if lj == li:
                    continue
                for j, nj in enumerate(mj):
                    if (
                        slot_keys[lj][j] == slot_keys[li][i]
                        and provisional[lj][j] == nj
                        and nj % 12 == nat % 12
                    ):
                        conflict = True
                        break
                if conflict:
                    break
            if conflict:
                out[li][i] = nat
        # Cascade: suppression must not leave augmented seconds
        # behind -- wherever an adjacent pair now spans 3 semitones and
        # exactly one side is raised, that raise reverts too (the
        # ascent falls back to the natural form as a whole). Reverts
        # only, so the loop terminates.
        changed: bool = True
        while changed:
            changed = False
            for i in range(len(out[li]) - 1):
                gap: int = abs(out[li][i + 1] - out[li][i])
                if gap != 3:
                    continue
                if out[li][i] != midis[i] and out[li][i + 1] == midis[i + 1]:
                    out[li][i] = midis[i]
                    changed = True
                elif out[li][i + 1] != midis[i + 1] and out[li][i] == midis[i]:
                    out[li][i + 1] = midis[i + 1]
                    changed = True
    return out
