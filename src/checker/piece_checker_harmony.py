"""Harmonic-realisation checks -- the notes against the PLANNED chord.

Every other rule in this checker polices the two voices against EACH OTHER:
parallels, crossing, dissonance, exposed seconds, leaps. The only rule that
reads the grid at all (`piece_checker_chromatic`) asks *is this note in the
KEY* and never *is this note in the CHORD* -- `slot.chord_pcs` was read by no
rule anywhere. So a piece that rocks between two tones of the wrong chord
scores zero faults: contrapuntally spotless and harmonically empty (operator
ruling, 2026-08-07, on the seed-1000 prelude).

Two rules close it.

  * **The chord is STATED** -- every pitch class the planner put in the slot
    must actually sound in it, save the omissible PERFECT fifth. The fifth is
    redundant over the root (a root+third dyad fixes identity and quality), so a
    two-voice line states a triad without spelling it whole; a bare fifth (third
    absent) or a rootless voicing still faults. This is what makes #0291
    falsifiable: a drawn seventh that never reaches the page is an error on every
    run, not a defect found by hand-diffing bytes.
  * **The arrival is ROOTED** -- at a structural moment (the piece's first
    sonority and each cadence) the lowest sounding note carries the slot's
    root. Operator ruling 2026-08-07: hard at structural points ONLY, so an
    interior inversion stays legal -- 100% root position measured worse
    (campaign S5.15). A tonicisation ONSET is NOT such a point: measured on the
    15 two-part inventions (canonical.db BWV 772-786), the first sonority of a
    structural key area (>= 6 bars) plants the new tonic in the bass in only
    2/26 = 8% of modulations -- the root is planted by the CONFIRMING cadence,
    not by the first note in the new key (finals: 15/15 = 100% rooted). So the
    arrival set is the piece start plus the caller-named cadences ONLY; a bare
    `local_key` change is not an arrival (was over-firing; corpus revision of
    the 2026-08-07 "each key arrival" clause). A MONOPHONIC arrival -- one voice
    sounding, the universal solo subject entry, which may idiomatically open on
    the dominant -- is exempt too: a single note is not a chord and cannot be
    inverted, so rootedness is undefined (finding 0320).

Both are errors that LOG AND CONTINUE (D015). The cure is in the generator,
never here (D010: guards detect, generators prevent).
"""

from fractions import Fraction

from annotation.vocab import key_words, pc_name

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import pcs, window
from common.domain import HarmonicGrid, HarmonicSlot, Note


def _pc(note: Note) -> int:
    """A note's pitch class -- the fold `slot.chord_pcs` and `slot.root_pc` are stated in."""
    return note.pitch % 12  # lawcheck: L028 pitch-class wrap -- an identity, not a clock


def _end(note: Note) -> Fraction:
    """When the note stops sounding."""
    return note.onset + note.duration  # lawcheck: L028 onset + duration, both TIME, one unit


def _sounding(notes: list[Note], start: Fraction, end: Fraction) -> list[Note]:
    """Every note sounding anywhere in [start, end) -- attacked inside it or
    sustained across it. What the EAR has in the window, not what attacks."""
    return [n for n in notes if n.onset < end and _end(n) > start]


def _missing(slot: HarmonicSlot, notes: list[Note]) -> frozenset[int]:
    """The slot's chord tones that never sound in it."""
    heard: frozenset[int] = frozenset(
        _pc(n) for n in _sounding(notes, slot.start, slot.end))
    return slot.chord_pcs - heard


def _monophonic(slot: HarmonicSlot, notes: list[Note]) -> bool:
    """Only ONE voice sounds across the slot -- a deliberately monophonic passage (a `D.solo`
    with one voice tacet -- either one, #0359). A single line cannot sound a triad, only
    arpeggiate one over time, so
    its harmony is IMPLIED, not stated (finding 0329, operator ruling 2026-08-25). The same
    exemption `check_rooted_arrivals` already makes for a monophonic arrival. A genuine TWO-voice
    slot that merely omits the root is NOT scoped out (two voices sound), so a rootless
    two-voice texture still faults -- this exempts monophony, never a thin harmony."""
    return len({n.voice for n in _sounding(notes, slot.start, slot.end)}) <= 1


def _in_spans(onset: Fraction, spans: tuple[tuple[Fraction, Fraction], ...]) -> bool:
    """Whether *onset* falls in any half-open [lo, hi) span. The spans name bars
    owned by a RETRIEVED cadence gesture -- a verbatim real-Bach final transplanted
    whole (cadence_gesture_render.render_retrieved), not harmony this engine
    generated. `check_chord_stated` and `check_rooted_arrivals` exist to catch a
    GENERATOR fabricating a chord it never sounds (D010: guards detect, generators
    prevent); a transplanted gesture fabricates nothing, so over its span the stamped
    grid is a functional annotation, not a plan to police, and these two checks are
    scoped out. Three siblings read it too: unprepared_dissonance and masked_resolution
    skip the gesture's INTERIOR (the seam is kept), exposed_second_over_sustain skips the
    span, and the chromatic warrant adds the gesture's own key contract there
    (piece_checker_chromatic, L010's retrieved-gesture clause) rather than holding Bach's
    tones to the annotation alone. Every OTHER check (parallels, crossing, exposed
    seconds, leaps, range) runs over the gesture unchanged."""
    return any(lo <= onset < hi for lo, hi in spans)


def _omissible_fifth(slot: HarmonicSlot) -> int:
    """The pitch class a PERFECT fifth above the root -- the one triad tone the
    ear supplies for free. It is redundant over the root: a root+third dyad
    already fixes the chord's identity AND its quality, so an absent perfect
    fifth is not a hole (this is how a two-voice texture states a triad -- bare
    fifths and rootless voicings still fault, an omitted fifth does not). A
    diminished (root+6) or augmented (root+8) fifth is NOT at root+7, so it never
    matches here and stays essential -- it is the very tone that names that
    chord's quality."""
    return (slot.root_pc + 7) % 12  # lawcheck: L028 pitch-class wrap -- an identity, not a clock


def _omissible_third(slot: HarmonicSlot) -> int | None:
    """The pitch class a MAJOR or MINOR third above the root -- omissible EVERYWHERE, as
    the perfect fifth is. A tonal line implies rather than spells its harmony: Bach omits
    the chordal third in ~11-18% of strict-2-voice windows (the root 0%, measured
    2026-08-23), so the third is as implied as the perfect fifth (operator ruling
    2026-08-24, retiring the accumulating per-span exemptions -- free-tail, episode -- in
    favour of one rule: "if Bach does it, so can we"). A DIMINISHED (root+6) or augmented
    (root+8) third-above is not at root+3/4, so it never matches here and stays essential
    -- as with the fifth, only the perfect interval that names no quality is spared. None
    when the chord has no such tone."""
    return next(
        (pc for pc in slot.chord_pcs if (pc - slot.root_pc) % 12 in (3, 4)),  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
        None,
    )


def check_chord_stated(
    *, notes: list[Note], grid: HarmonicGrid, metre: tuple[int, int],
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[PieceFault]:
    """A planned slot must sound its ROOT and any quality-naming tone (a diminished or
    augmented fifth); the perfect fifth (`_omissible_fifth`) and the perfect third
    (`_omissible_third`) are IMPLIED by the tonal line and omissible. The fault fires
    only when the root -- or a quality-defining dim/aug fifth -- is absent: the planned
    chord's IDENTITY (its root) is silent, so the chord heard is not the chord planned.

    This is the whole harmonic-plan check: the ONE checker that reads the notes against
    the planned chord (2026-08-07 ruling). It stays because without it the tonal journey
    is unfalsifiable -- the plan can say V/V and the surface play tonic with nothing
    noticing (the dominant-pedal abdication). But it no longer demands the third: Bach
    omits the chordal third in ~11-18% of strict-2-voice windows (the root 0%, measured
    2026-08-23), so requiring it forced an accumulating pile of per-span exemptions
    (retrieved, free-tail, episode). The operator retired them (ruling 2026-08-24) for
    one rule -- the root is essential, the third is implied -- "if Bach does it, so can
    we". A wrong-quality (dim/aug fifth absent) or rootless slot still faults everywhere.

    *metre* is the piece's, and buys the REPORT only: it turns the slot window into
    the bars the operator reads (piece_checker_render), and reaches no decision.

    *retrieved_spans* names bars owned by a verbatim retrieved cadence gesture, which
    is not generated harmony and is scoped out (`_in_spans`).

    A MONOPHONIC slot -- only one voice sounding across it (`_monophonic`) -- is scoped out
    too: a single line cannot sound a triad, only arpeggiate one over time, so its harmony
    is IMPLIED, not stated (finding 0329, the D.solo dominant-prep case; operator ruling
    2026-08-25). This is the same exemption `check_rooted_arrivals` already makes for a
    monophonic arrival -- "a single note is not a chord to root or invert". A genuine
    TWO-voice slot that omits the root still faults everywhere: this scopes out monophony,
    never a thin harmony (the sub-case 1 exemption the operator refused was a two-voice
    parallel span, not a solo)."""
    faults: list[PieceFault] = []
    for slot in grid.slots:
        if _in_spans(slot.start, retrieved_spans) or _monophonic(slot, notes):
            continue
        gap: frozenset[int] = _missing(slot, notes)
        # The root and any quality-naming tone (a dim/aug fifth) must sound; the perfect
        # fifth AND the perfect third are omissible -- the tonal line implies them
        # (corpus: Bach omits the third 11-18% in 2-voice, the root 0%). The report lists only missing required tones.
        omissible: set[int] = {_omissible_fifth(slot)}
        third: int | None = _omissible_third(slot)
        if third is not None:
            omissible.add(third)
        missing_required = gap - omissible
        if not missing_required:
            continue
        faults.append(PieceFault(
            kind="chord_not_stated", onset=slot.start, voices=(),
            detail=(
                f"the {slot.numeral} of {key_words(slot.local_key)} plans "
                f"{pcs(slot.chord_pcs)}, but {pcs(missing_required)} "
                f"{'never sounds' if len(missing_required) == 1 else 'never sound'} in "
                f"{window(start=slot.start, end=slot.end, metre=metre)} -- "
                f"the planned chord is not the chord heard"
            ),
        ))
    return faults


def _arrival_onsets(grid: HarmonicGrid, cadences: tuple[Fraction, ...]) -> frozenset[Fraction]:
    """The structural moments: the piece's start and each cadence the caller
    names. A bare `local_key` change is deliberately NOT here -- a tonicisation
    onset is inverted in the bass 92% of the time in real inventions (module
    docstring); the key is confirmed rooted by its cadence, which the caller
    passes in `cadences`, not by the first note in the new key."""
    return frozenset({grid.slots[0].start} | set(cadences))


def check_rooted_arrivals(
    *, notes: list[Note], grid: HarmonicGrid, cadences: tuple[Fraction, ...] = (),
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[PieceFault]:
    """At each structural onset the lowest sounding note must be the root. A
    retrieved-gesture span is scoped out (`_in_spans`): its bass is real Bach's,
    seated on a grounded low tonic, not a rooting this engine chose. A MONOPHONIC
    arrival (one voice sounding) is scoped out too: a single note is not a chord to
    root or invert -- the solo subject entry, which may open on the dominant, is not
    an unrooted arrival (finding 0320)."""
    arrivals: frozenset[Fraction] = _arrival_onsets(grid, cadences)
    faults: list[PieceFault] = []
    for slot in grid.slots:
        if slot.start not in arrivals:
            continue
        if _in_spans(slot.start, retrieved_spans):
            continue
        # What is sounding AT the arrival instant -- the sonority the ear meets.
        # A note attacked later in the slot does not plant the arrival.
        at_onset: list[Note] = [
            n for n in notes if n.onset <= slot.start < _end(n)
        ]
        if not at_onset:
            continue
        # A single sounding voice is not a chord: a MONOPHONIC opening statement --
        # the universal fugue/invention subject entry, which may idiomatically open on
        # the dominant -- has no verticality to root or invert, so rootedness is
        # undefined. The key is established across the opening and confirmed at its
        # cadence (the same reason a tonicisation onset is exempt), not by the first
        # note. Only a genuine chord (>= 2 voices sounding) can be an inverted arrival.
        if len({n.voice for n in at_onset}) < 2:
            continue
        low: Note = min(at_onset, key=lambda n: n.pitch)
        if _pc(low) == slot.root_pc:
            continue
        faults.append(PieceFault(
            kind="unrooted_arrival", onset=slot.start, voices=(low.voice,),
            detail=(
                f"structural arrival on the {slot.numeral} of {key_words(slot.local_key)}: "
                f"the lowest sounding note is {pc_name(_pc(low))}, not the root "
                f"{pc_name(slot.root_pc)} -- the arrival is inverted and does not "
                f"plant its chord"
            ),
        ))
    return faults
