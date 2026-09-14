"""theory.grid_harmony_spelling -- coordinated chromatic spelling.

The line- and span-scope chromatic-spelling helpers, split out of
theory.grid_harmony to keep every module and function under the M008 size
caps. Pure functions of a HarmonicGrid plus theory.grid_harmony's pitch-class
queries -- no RNG, no tracer, no planner state. theory.grid_harmony imports
`spell_line` and `spell_lines` back so external callers keep importing them
from `theory.grid_harmony` unchanged.
"""
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import natural_scale_pcs, slot_at

_AUGMENTED_SECOND_ST: int = 3
# The widest a SECOND is in natural form: C-D is two semitones, E-F is one. Three semitones
# between two naturals is already a minor third, which is why the altered gap alone cannot
# identify an augmented second -- see `_revert_augmented_seconds`.
_DIATONIC_SECOND_MAX_ST: int = 2


def spell_line(
    midis: list[int],
    onsets: list[Fraction],
    grid: HarmonicGrid,
) -> list[int]:
    """Chromatic spelling for ONE voice line in onset order (OD-1/B2).

    This is the raise component of L025 pitch computation, applied at
    line scope because the melodic-minor convention needs neighbours:

    - Pass 1, chord raises: a natural pc listed in the slot's
      raised_natural_pcs is raised one semitone. The old exception --
      keep the natural form when the line falls away by step, because
      "a falling leading tone is no leading tone" -- now yields to the
      harmony, and applies only where the RAISED form is not a chord
      tone of the slot (#0360).

    **Why the exception had to yield.** It was deleting chord tones. A
    G-minor slot planning the melodic `vi` (E / G / B-flat) declares
    E-flat raised; a descending figure passing E-flat to D took the
    exception, kept E-flat, and the chord's own ROOT never sounded --
    `chord_not_stated`, with the planner and the speller each locally
    right. Over a chord that CONTAINS the raised degree, the natural
    form is not a melodic-minor inflection but a non-chord tone
    clashing with the harmony underneath.

    **Under the current producers this makes the exception unreachable,
    and that is stated rather than hidden.** `raised_natural_pcs` has
    one producer, `alterations_from_chord`, which derives it as
    `{(cp - 1) % 12 for cp in chord_pcs if cp not in scale}` -- so for
    every pc it lists, the raised form IS a chord pc by construction.
    The condition is kept explicit instead of deleted because a test
    builder can construct a slot the producers cannot, and because a
    future producer that declares a raise NOT backed by a chord tone
    would want exactly this behaviour.
    - Pass 2, ascending submediant: a natural 6th stepping up into a
      raised leading tone is raised too, removing the augmented
      second pass 1 would otherwise create.
    There is no third, LOWERING pass. It existed to drop a natural pc
    listed in the slot's `lowered_natural_pcs`, and that channel is gone
    (operator ruling 2026-09-14, #0360): internal spelling is sharp-only,
    so a non-diatonic pitch class is a raised natural, never a lowered
    one, and the flat reading is an engraving decision taken downstream.

    Modal mixture is unaffected in PITCH -- a lowered-7 in C is pitch
    class 10, which the sharp-only reading reaches as a raised A -- but
    it now passes through pass 1 and so inherits pass 1's descent
    exception, which the lowering pass deliberately did not have.
    Whether that exception should apply to every raise, or only to the
    leading tone it was written for, is the open question #0360 leaves.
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
        if i + 1 < len(midis) and (pc + 1) % 12 not in slot.chord_pcs:  # lawcheck: L028 pitch-class wrap
            nxt: int = midis[i + 1]
            if nxt < midi and midi - nxt <= 2:
                continue  # stepwise descent, and the harmony does not ask: natural form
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


def _naturals_by_slot(
    *,
    lines: list[tuple[list[int], list[Fraction]]],
    provisional: list[list[int]],
    slot_keys: list[list[Fraction]],
) -> dict[Fraction, set[int]]:
    """Natural pcs each voice emits per slot (post-provisional: a note
    the voice did NOT raise)."""
    naturals_by_slot: dict[Fraction, set[int]] = {}
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if provisional[li][i] == nat:
                naturals_by_slot.setdefault(slot_keys[li][i], set()).add(
                    nat % 12
                )
    return naturals_by_slot


def _revert_augmented_seconds(
    *,
    out_line: list[int],
    midis: list[int],
) -> None:
    """Cascade: suppression must not leave augmented seconds behind --
    wherever an adjacent pair now spans an augmented second and exactly
    one side is RAISED, that raise reverts too (the ascent falls back to
    the natural form as a whole). Reverts only, so the loop terminates.
    Mutates *out_line* in place.

    **Both of its tests were PROXIES, safe on the raise channel and false
    once the flat side went live** (planner_authority.md S11.7b):

    - ``out != midis`` proxied "was RAISED"; a LOWERED note satisfies it
      too. The direction is now read from the SIGN of the difference,
      which is exact: pass 1 and 2 only ever add a semitone and pass 3
      only ever subtracts one, so ``out > midis`` IS "raised". Read from
      the line itself rather than from the slot, because this function is
      handed no slot and needs none -- the alteration it must judge is
      already in front of it.
    - ``gap == 3 semitones`` proxied "is an augmented second"; a MINOR
      THIRD is also three semitones. An augmented second is a SECOND
      stretched to three semitones, so the interval is tested in its
      NATURAL form, where a second is one or two semitones.

    Proxy 2 was safe only because proxy 1 constrained it: a raised note
    three semitones from a natural one, inside a diatonic line, genuinely
    is the raised-7th-against-natural-6th case. Admit lowerings and three
    semitones is usually just a minor third -- measured on prelude/C/1000,
    G -> Bb and C -> Eb, both ordinary minor thirds, both reverted, which
    silently deleted the seventh the planner had asked for.

    Lowerings are never reverted here, matching pass 3's own rule: modal
    mixture is 61% of Bach's major-mode chromatic content and a revert
    would delete it exactly where the corpus puts it."""
    changed: bool = True
    while changed:
        changed = False
        for i in range(len(out_line) - 1):
            if abs(midis[i + 1] - midis[i]) > _DIATONIC_SECOND_MAX_ST:
                continue        # a third or wider in natural form: never an augmented second
            if abs(out_line[i + 1] - out_line[i]) != _AUGMENTED_SECOND_ST:
                continue
            if out_line[i] > midis[i] and out_line[i + 1] == midis[i + 1]:
                out_line[i] = midis[i]
                changed = True
            elif out_line[i + 1] > midis[i + 1] and out_line[i] == midis[i]:
                out_line[i + 1] = midis[i + 1]
                changed = True


def spell_lines(
    lines: list[tuple[list[int], list[Fraction]]],
    grid: HarmonicGrid,
) -> list[list[int]]:
    """Coordinated chromatic spelling for ALL voices of a span
    (v1_3_plan item 4, OD-3 ruled "suppress").

    Each line is spelled provisionally by spell_line, then raises are
    SUPPRESSED wherever the natural form of the same pc is emitted
    inside the same slot window -- one mode per slot, the natural
    reading stands (no simultaneous or near false relations).
    Suppressing a raised 7th cascades: a melodic 6th raised only to
    meet it reverts too (no augmented second left behind).

    INCLUDING THE LINE'S OWN (#0245). This used to skip the voice being
    spelled, so a false relation was suppressed between two hands and
    permitted inside one. That is the wrong way round: a raised and a
    lowered form of one degree a semiquaver apart in the SAME hand is
    the harder clash to hear away, not the easier one, and it is what
    broke a spun cell -- `spell_line` spared the raise where the line
    fell away by step and applied it where it did not, so two
    occurrences of ONE diatonic position came out a semitone apart and
    a neighbour figure stopped returning to its axis.

    A note cannot suppress itself: the match requires the other note to
    be UNRAISED (`provisional == natural`), which the raised note under
    test never is. An arpeggiated dominant is untouched for the same
    reason -- there the leading tone appears only in its raised form,
    so there is no natural beside it to stand."""
    provisional: list[list[int]] = [
        spell_line(midis=midis, onsets=onsets, grid=grid)
        for midis, onsets in lines
    ]
    slot_keys: list[list[Fraction]] = [
        [slot_at(grid=grid, onset=o).start for o in onsets]
        for _midis, onsets in lines
    ]
    naturals_by_slot: dict[Fraction, set[int]] = _naturals_by_slot(
        lines=lines, provisional=provisional, slot_keys=slot_keys,
    )
    out: list[list[int]] = [list(p) for p in provisional]
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if out[li][i] == nat:
                continue  # not raised
            conflict: bool = False
            for lj, (mj, _oj) in enumerate(lines):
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
        _revert_augmented_seconds(out_line=out[li], midis=midis)
    return out
