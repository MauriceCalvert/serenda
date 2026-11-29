"""theory.grid_harmony_spelling -- coordinated chromatic spelling.

The line- and span-scope chromatic-spelling helpers, split out of
theory.grid_harmony to keep every module and function under the M008 size
caps. Pure functions of a HarmonicGrid plus theory.grid_harmony's pitch-class
queries -- no RNG, no tracer, no planner state. theory.grid_harmony imports
`spell_line`, `spell_lines` and `leading_tone_pc` back so external callers
keep importing them from `theory.grid_harmony` unchanged (importing this
module FIRST is a cycle: it reads grid_harmony, which reads it back).
"""
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import natural_scale_pcs, slot_at

_AUGMENTED_SECOND_ST: int = 3
# The widest a SECOND is in natural form: C-D is two semitones, E-F is one. Three semitones
# between two naturals is already a minor third, which is why the altered gap alone cannot
# identify an augmented second -- see `_revert_augmented_seconds`.
_DIATONIC_SECOND_MAX_ST: int = 2
# Pitch classes in an octave -- the fold the chord-tone test needs.
_PCS: int = 12
# A chord's major third and diminished fifth above its root: what names its LEADING TONE.
_MAJOR_THIRD_ST: int = 4
_DIMINISHED_FIFTH_ST: int = 6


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

    **It is reachable through ONE producer.** `raised_natural_pcs` is
    mostly `alterations_from_chord`, which derives it as
    `{(cp - 1) % 12 for cp in chord_pcs if cp not in scale}` -- so for
    every pc it lists, the raised form IS a chord pc by construction,
    and the exception cannot fire. The second producer (2026-09-23) is
    a W3 approach's FIRST half, which also declares the raises of the
    chord it moves into (`harmonic_planner_resolve._forward_raises`,
    L010 as amended): V/II in C declares F# with no F# in its own
    chord. That raise is exactly the case this condition was kept for,
    so a stepwise-falling F natural there keeps its natural form --
    the amendment is partial by design, and the ruling says so.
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


def _is_chord_tone(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Is *pitch* a member of its slot's own chord? The one question the
    augmented-second cascade must ask before deleting a raise."""
    return pitch % _PCS in slot.chord_pcs  # lawcheck: L028 midi -> pitch class


def leading_tone_pc(*, slot: HarmonicSlot) -> int | None:
    """The pitch class of *slot*'s chord LEADING TONE -- the major third of a
    dominant-shaped triad, or the root of a diminished one (vii) -- or None
    when the chord has neither (a minor triad: no chord tone of it leads).

    The one definition of "the chord's leading tone": the speller's descent
    clause asks it of a single pitch (`_is_leading_tone`), and
    `tools/research/probe_station_dominant.py` asks which pitch a planned dominant
    sounds (#0411)."""
    root: int = slot.root_pc
    diminished: bool = (root + _DIMINISHED_FIFTH_ST) % _PCS in slot.chord_pcs  # lawcheck: L028 pitch-class wrap
    leading: int = root if diminished else (root + _MAJOR_THIRD_ST) % _PCS  # lawcheck: L028 pitch-class wrap
    return leading if leading in slot.chord_pcs else None


def _is_leading_tone(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Is *pitch* its slot chord's LEADING TONE (`leading_tone_pc`)? The one
    chord tone L007's descent clause governs: *"natural 6/7 in descent"*
    is the melodic minor's rule for the note that must rise."""
    return leading_tone_pc(slot=slot) == pitch % _PCS  # lawcheck: L028 midi -> pitch class


def _leads(*, out_line: list[int], j: int) -> bool:
    """Does the raised note at *j* LEAD -- is its line's next different pitch a semitone above it?
    A note at the end of the line cannot be seen to, and is not taken to."""
    nxt: int | None = next((p for p in out_line[j + 1:] if p != out_line[j]), None)
    return nxt is not None and nxt - out_line[j] == 1


def _revert_augmented_seconds(
    *,
    out_line: list[int],
    midis: list[int],
    slots: list[HarmonicSlot],
) -> None:
    """Cascade: suppression must not leave augmented seconds behind --
    wherever an adjacent pair now spans an augmented second and exactly
    one side is RAISED, that raise reverts too (the ascent falls back to
    the natural form as a whole) -- **unless the raise is a CHORD TONE of
    its own slot and is not that chord's LEADING TONE, or is a leading tone
    ENTERED by a rising augmented second that then LEADS (its next pitch a
    semitone up)**. Reverts only, so the loop terminates. Mutates
    *out_line* in place.

    **The exception, 2026-09-22 (#0411), and the one tone it does not cover.**
    The two branches below are the two directions, exactly: a raise
    followed by a natural three semitones off is always a DESCENT (a
    raised lower note would narrow a rising second, never widen it), and
    a natural followed by a raise is always an ASCENT. L007 names both:
    *"chord-required raises always"* and *"natural 6/7 in descent --
    never an augmented second"*.

    - **A chord-tone raise that leads stays.** `sinfonia C/1002` bar
      15+1/2 (`Dm V`, on the 644-note surface of `subject_C_1183_86`):
      two voices meet the 6th degree from opposite directions, the rising
      voice's raised 6th is suppressed against the falling voice's
      natural one (OD-3, correctly), the augmented second reappears, and
      this function then took the LEADING TONE too -- A# -- C -- D where
      the line alone spells B -- C# -- D. Bob, blind: *"the stretch is
      modal and unled."* Bob, blind, on kept raises that lead: C5 -> D#5
      -> E5 *"convincing"*, G4 -> A#4 -> B4 *"idiomatic"*. Bach takes the
      rising augmented second in 8.7% of his ascents from the 6th degree
      to the raised 7th and raises the 6th in 91.3%
      (`tools/research/probe_melodic_augmented_second.py`, 11,794 minor key areas).
    - **A LEADING TONE that does not lead reverts**, falling or at the end
      of its line -- the melodic minor raises the 7th to reach the 8th, and
      a line that never gets there has no reason to raise it. Kept there,
      the exception wrote
      `sinfonia Am/1000` bar 16's D#5 -> C5 -> ... -> C5 -> D#5 -> C5 over
      a V/v that moves on to IV: Bob, blind, *"the D# points at E and is
      then dropped ... unresolved, they are ugly"*, where the natural D5s
      of the same bar were *"clean"*. A leading tone that falls by
      augmented second does not lead, and L007 spells it natural.
    - **A chromatic ROOT or FIFTH stays either way.** Its "augmented
      second" is the sharp-only encoding's artefact, not an interval: in
      `duetto G/1005` bar 36 the `V/bIII` of E major is D-F#-A, its root D
      is encoded as a raised C#, and B4 -> D5 -> B4 reads three semitones
      over a natural second -- but D is D, and B-D is a minor third.
      Reverting it on the way up minted a natural C#5 after the
      cross-voice check, against the bass's raised D4 (the `cross_relation`
      the checker says generation prevents); reverting it on the way down
      silenced the planned chord's root (`chord_not_stated`).

    A revert can mint a natural the cross-voice suppression never saw,
    which is what `spell_lines`' fixpoint is for.

    **Under E011 this is a few notes in a thousand -- 4 of 4,068 over
    three sinfonias and three duetti against master, each one a named
    repair (a leading tone Bob heard missing, a root the plan asked for,
    two false relations the checker flagged) -- and it is made anyway
    under that law's ruled exception: where a LISTENER has named the
    fault the bar does not apply.** The test is provenance, not size.

    **Both of its tests were PROXIES, safe on the raise channel and false
    once the flat side went live** (planner_authority.md S11.7b):

    - ``out != midis`` proxied "was RAISED"; a LOWERED note satisfies it
      too. The direction is now read from the SIGN of the difference,
      which is exact: pass 1 and 2 only ever add a semitone and pass 3
      only ever subtracts one, so ``out > midis`` IS "raised". Read from
      the line itself rather than from the slot -- the alteration it must
      judge is already in front of it; the slots are read only for the
      chord-tone and leading-tone questions above.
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
                if _is_chord_tone(pitch=out_line[i], slot=slots[i]) and not _is_leading_tone(
                        pitch=out_line[i], slot=slots[i]):
                    continue        # a chromatic root or fifth: its letter moves, no aug 2nd
                out_line[i] = midis[i]      # a LEADING TONE falling by aug 2nd: natural in descent
                changed = True
            elif out_line[i + 1] > midis[i + 1] and out_line[i] == midis[i]:
                if _is_chord_tone(pitch=out_line[i + 1], slot=slots[i + 1]) and (
                        not _is_leading_tone(pitch=out_line[i + 1], slot=slots[i + 1])
                        or _leads(out_line=out_line, j=i + 1)):
                    continue        # a harmonic member ENTERED by a rising aug 2nd, and it leads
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
    `_revert_augmented_seconds` then runs per line (a suppressed melodic
    6th leaves a chord-tone leading tone standing across a RISING
    augmented second; a falling one reverts -- its docstring says why).

    **To a FIXPOINT (2026-09-22, #0411).** A revert makes a note natural,
    and a natural is exactly what suppression reads -- so a single pass
    let a revert in one voice sound a natural against another voice's
    raise it had already passed, in the same slot: the CROSS-VOICE false
    relation OD-3 exists to prevent, minted after the check (`duetto
    C/1000` bar 32, C#5 against C3). Suppression and revert therefore
    repeat, reading the CURRENT spelling, until neither moves a note; both
    only ever revert a raise, so the loop terminates.

    **The repeat passes read the OTHER voices only.** Within one line, a
    raise and then a revert-made natural is L007's own melodic convention
    -- raised ascending, natural descending: `sinfonia C/1000` bar 21's
    bass C#3 -> D3 -> C3 -> A#2 over a minor V. Read as a false relation it
    deleted the leading tone that resolves. The first pass keeps #0245's
    same-line reading, on the spelling as drawn, before any revert.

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
    sound NATURAL (`out == natural`), which the raised note under test
    never does. An arpeggiated dominant is untouched for the same
    reason -- there the leading tone appears only in its raised form,
    so there is no natural beside it to stand."""
    slots: list[list[HarmonicSlot]] = [
        [slot_at(grid=grid, onset=o) for o in onsets] for _midis, onsets in lines
    ]
    out: list[list[int]] = [
        spell_line(midis=midis, onsets=onsets, grid=grid) for midis, onsets in lines
    ]
    settled: bool = False
    first: bool = True
    while not settled:
        settled = True
        for li, (midis, _onsets) in enumerate(lines):
            for i, nat in enumerate(midis):
                if out[li][i] != nat and _sounds_natural(
                        out=out, lines=lines, slots=slots, start=slots[li][i].start, pc=nat % 12,
                        skip=None if first else li):
                    out[li][i] = nat
                    settled = False
            before: list[int] = list(out[li])
            _revert_augmented_seconds(out_line=out[li], midis=midis, slots=slots[li])
            settled = settled and out[li] == before
        first = False
    return out


def _sounds_natural(
    *, out: list[list[int]], lines: list[tuple[list[int], list[Fraction]]],
    slots: list[list[HarmonicSlot]], start: Fraction, pc: int, skip: int | None,
) -> bool:
    """Does a voice other than line *skip* (every voice, the one under test included, #0245, when
    *skip* is None) sound pitch class *pc* in its NATURAL form, as currently spelled, in the slot
    opening at *start*?"""
    return any(
        lj != skip and slots[lj][j].start == start and out[lj][j] == nj and nj % 12 == pc  # lawcheck: L028 midi -> pitch class
        for lj, (mj, _oj) in enumerate(lines) for j, nj in enumerate(mj)
    )
