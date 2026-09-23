"""Resolve pass: proto slots -> HarmonicSlots.

Each Proto becomes a HarmonicSlot with chord pcs, raised pcs and a numeral.
A diatonic degree-5 D slot is upgraded to the true dominant (B2: the leading
tone exists where the dominant functions) -- in MINOR unconditionally, and in
MAJOR when it resolves down a fifth into a T slot. The minor half is L010 as
amended 2026-09-22 (#0411); see `_should_force_dominant`. Hoisted out of
harmonic_planner (M008); the force-detection and the chord selection are split
into keyword-only helpers so the loop stays under the M008 function cap.

**This is where chord QUALITY is decided** (S18, #0290). The diatonic branch
used to take `triad_pcs` unconditionally -- one quality per degree, which is
the whole of the 8-types-against-Bach's-18 defect. It now DRAWS a quality
when the caller supplies a `QualityContext`, and takes the plain triad exactly
as before when it does not. The gate is the context's presence and nothing
else, so a model that has not adopted a profile is bit-for-bit unchanged.
"""

from dataclasses import dataclass
import random

from common.domain import HarmonicSlot
from planner.harmonic_planner_functions import _load_function_table
from planner.harmonic_planner_proto import Proto
from planner.quality_draw import draw_quality
from planner.quality_table import QualityTable
from theory.chord_spelling import quality_pcs
from theory.locally_complete import unstatable_members
from theory.grid_harmony import (
    dominant_triad_pcs,
    natural_scale_pcs,
    alterations_from_chord,
    triad_pcs,
)
from theory.harmony import parse_key

# The grid speaks T / PD / D; the mined table speaks the corpus's own function names, and
# S18's Q2 veto is stated over the latter. One mapping, here, rather than either vocabulary
# leaking into the other.
_FUNCTION_NAMES: dict[str, str] = {
    "T": "tonic", "PD": "predominant", "D": "dominant",
}
# A forced or secondary dominant is built by `dominant_triad_pcs`, which is a MAJOR triad
# by construction (B2: the leading tone exists where the dominant functions). Those two
# branches do not draw -- see `_resolve_chord` -- but Q3 still has to know what they
# played, or the chord after one could repeat it.
_DOMINANT_BRANCH_QUALITY: str = "major"
# The mode whose plain diatonic degree-5 triad does NOT contain its own leading tone, so
# the upgrade below is the only thing that can give a minor key area's dominant one.
_MINOR: str = "minor"


@dataclass(frozen=True)
class QualityContext:
    """What a piece needs to draw qualities: the mined table, its own drawn profile
    (S18 Q1a, stamped once per piece) and its RNG stream.

    Its PRESENCE is the adoption gate. A model that passes none takes the plain diatonic
    triad on every slot, exactly as before S18 -- which is what keeps this change confined
    to the figuration path while the mechanism stays single and central.
    """

    table: QualityTable
    profile: dict[str, float]
    rng: random.Random


def _should_force_dominant(
    *,
    proto: Proto,
    protos: list[Proto],
    i: int,
    table: dict[str, dict[int, tuple[str, str]]],
    function: str,
) -> bool:
    """True when a degree-5 D slot is a FUNCTIONING dominant, so B2 gives it its
    leading tone.

    A slot already flagged force_dominant stays forced; a secondary dominant, a
    non-D function or a non-fifth degree never upgrades here.

    **In a MINOR local key the upgrade is UNCONDITIONAL** -- L010 as amended by
    the operator on 2026-09-22 (#0411): a minor key area's dominant carries its
    leading tone whether or not it resolves down a fifth. The struck clause
    ("a sequence-interior minor v that resolves nowhere is not a functioning
    dominant and stays natural") is refuted by Bach's 15 Sinfonias, where a minor
    key area of >= 3 bars sounds its own leading tone in 33 of 36 cases (91.7%)
    while ours sounded it in 0, and where the raised degree is a property of the
    station INTERIOR (91.7%) rather than of its boundary (6.1%) -- exactly what
    the clause forbade. It is a CONSTANT and not a draw: no discriminator exists
    (the successor chord, the position in the key area and the metric position
    all fail) and "always raise" beat every conditional tested, 95/126 against
    93/126. So do NOT re-introduce a successor condition here, and in particular
    not the deceptive V -> VI -- measured at 58%, BELOW the base rate, and
    explicitly outside the ruling.

    In a MAJOR local key the plain diatonic degree-5 triad already IS the
    dominant, so the mode test changes nothing there and the fifth-resolution
    test below is unamended: the successor is a T slot a fifth below (V -> I).
    A last slot in major therefore still never upgrades.

    Degree 7 is D-function in both modes and is NOT touched: the ruling names the
    minor key area's DOMINANT, and the minor VII is the subtonic."""
    p: Proto = proto
    if (
        p.force_dominant
        or p.secondary_target is not None
        or function != "D"
        or p.root_degree != 5
    ):
        return p.force_dominant
    if parse_key(key=p.local_key)[1] == _MINOR:
        return True
    if i + 1 >= len(protos):
        return False
    nxt: Proto = protos[i + 1]
    nxt_mode: str = parse_key(key=nxt.local_key)[1]
    nxt_function: str = table[nxt_mode][nxt.root_degree][1]
    root_pc: int = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
    nxt_root_pc: int = natural_scale_pcs(
        key=nxt.local_key,
    )[nxt.root_degree - 1]
    # 5 semitones above a pc IS the pc a fifth below it -- the same coordinate fold
    # _drawn_chord justifies below.
    fifth_below: int = (root_pc + 5) % 12  # lawcheck: L028 pitch-class wrap
    return nxt_function == "T" and nxt_root_pc == fifth_below


def _next_authored_quality(
    *,
    protos: list[Proto],
    i: int,
    table: dict[str, dict[int, tuple[str, str]]],
) -> frozenset[str]:
    """What the NEXT slot will play if it is authored rather than drawn.

    The forced and secondary dominants take `dominant_triad_pcs` -- a major triad by the
    B2 contract -- and never draw, so a drawn `major` immediately before one is a Q3
    repeat the draw could not see coming. Returning it as a forward veto is what makes Q3
    true of the whole emitted grid instead of only of the drawn subsequence. Empty when
    the next slot draws (it will honour Q3 itself) or when there is no next slot.
    """
    if i + 1 >= len(protos):
        return frozenset()
    nxt: Proto = protos[i + 1]
    if nxt.secondary_target is not None:
        return frozenset({_DOMINANT_BRANCH_QUALITY})
    nxt_mode: str = parse_key(key=nxt.local_key)[1]
    nxt_function: str = table[nxt_mode][nxt.root_degree][1]
    forced: bool = _should_force_dominant(
        proto=nxt, protos=protos, i=i + 1, table=table, function=nxt_function,
    )
    return frozenset({_DOMINANT_BRANCH_QUALITY}) if forced else frozenset()


def _drawn_chord(
    *,
    proto: Proto,
    root_pc: int,
    function: str,
    previous: str | None,
    forbid: frozenset[str],
    quality: QualityContext,
) -> tuple[frozenset[int], str, int]:
    """The diatonic slot's chord pcs, the quality drawn for it, and the ROOT it is
    stacked on (S18 Q1b/Q2/Q3).

    Only the DIATONIC branch draws. The forced and secondary dominants are the B2
    leading-tone contract -- a deliberate major triad on a chromatic root -- and a drawn
    `diminished` or `halfdim7` there would delete the leading tone the cadence and
    `alterations_from_chord` both depend on. Their qualities are not mined against their roots
    either: the mined rows are keyed by scale degree in the LOCAL key, and a secondary
    dominant's root is not a degree of it.

    **The root is the drawn quality's, not the degree's** (#0360). `locally_complete_qualities`
    unions the third-stack of each of the mode's scale FORMS, and in minor two of those forms
    RAISE the degree the stack is built on -- harmonic minor raises 7, melodic raises 6. A
    quality that reaches the palette only through such a form stacks correctly on the RAISED
    pitch and not on the natural one: `vii` in G minor is F-sharp/A/C, and rooting it on the
    natural degree 7 gives F/A-flat/C-flat, whose third and fifth both sit a semitone BELOW
    their own stack references. Sharp-only internal spelling (definitions.md S9, L026) has no
    way to write that, so the chord had no internal representation -- it was merely DESCRIBED,
    by the flat-side alteration channel that has since been removed.

    So when the natural root leaves a member unstatable, the root goes up a semitone, which is
    exactly the alteration that put the quality in the palette. Three combinations in minor are
    affected and none in major, so 34 of the 37 locally-complete combinations are untouched.
    """
    drawn: str = draw_quality(
        degree=str(proto.root_degree),
        mode=parse_key(key=proto.local_key)[1],
        previous=previous,
        function=_FUNCTION_NAMES[function],
        profile=quality.profile,
        table=quality.table,
        rng=quality.rng,
        # The chord's own length in the note stream (whole notes): a seventh is drawn only when the
        # chord lasts long enough for a voice to sound it, metre-free (operator ruling 2026-08-24).
        span=proto.end - proto.start,
        forbid=forbid,
    )
    stacked_root: int = root_pc
    if unstatable_members(mode=parse_key(key=proto.local_key)[1],
                          degree=proto.root_degree, quality=drawn):
        stacked_root = (root_pc + 1) % 12  # lawcheck: L028 pitch-class wrap -- a coordinate fold
    return (quality_pcs(root_pc=stacked_root, quality=drawn), drawn, stacked_root)


def _resolve_chord(
    *,
    proto: Proto,
    force: bool,
    numeral: str,
    function: str,
) -> tuple[frozenset[int], str, str, int]:
    """The slot's (chord pcs, numeral, function, root pc) by branch:
    secondary dominant, forced dominant, or plain diatonic triad. The
    diatonic branch keeps the table function and numeral (numeral_override
    substituting the numeral where present)."""
    p: Proto = proto
    if p.secondary_target is not None:
        chord: frozenset[int] = dominant_triad_pcs(key=p.secondary_target)
        assert p.numeral_override is not None, (
            "secondary dominant slot needs a numeral override"
        )
        root_pc: int = (parse_key(key=p.secondary_target)[0] + 7) % 12
        return chord, p.numeral_override, "D", root_pc
    if force:
        chord = dominant_triad_pcs(key=p.local_key)
        root_pc = (parse_key(key=p.local_key)[0] + 7) % 12
        return chord, "V", "D", root_pc
    if p.picardy_third:
        # A minor-key Picardy final: a fixed MAJOR tonic triad (I) whose raised third
        # declares its own alteration, so the checker warrants it (cadence_redesign.md
        # sec 7.4). Like the forced dominant, a fixed quality -- it does not draw.
        root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
        return quality_pcs(root_pc=root_pc, quality="major"), (p.numeral_override or "I"), function, root_pc
    chord = triad_pcs(key=p.local_key, root_degree=p.root_degree)
    out_numeral: str = numeral
    if p.numeral_override is not None:
        out_numeral = p.numeral_override
    root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
    return chord, out_numeral, function, root_pc


def _forward_raises(*, proto: Proto, chord: frozenset[int]) -> frozenset[int]:
    """The raises a W3 approach's FIRST half declares for the chord it moves into -- L010 as
    amended 2026-09-23 (charter S5.1 item 17, W3 Q1: ALLOW).

    The approach is V/dominant-of-incoming -> V/incoming over the outgoing bar, and the first half
    declared only its own chord's raises. So a support voice under V/II in C spelled F natural (D
    MINOR's collection) and the second half's F# reversed it inside a beat -- blind Bob on invention
    C/1000 bar 12: *"the promise is broken inside a single beat"*. The first half therefore ALSO
    declares V/incoming's raises (F#), the incoming key's leading tone, not only the tonicised
    degree's own.

    **A raise the first half's own chord would contradict is not declared.** Where V/incoming raises
    a natural that the first chord SOUNDS (Dm -> Em: V/Em raises the B-flat that V/Bm's A# is,
    sharp-only), declaring it would re-spell a chord tone and break the chord; the chord it sounds
    wins, and the incoming chord's own slot still raises it. None of *proto*'s own raises is taken
    away. A proto that leads into nothing -- every one but an approach's first half -- declares
    nothing more."""
    if proto.leads_into is None:
        return frozenset()
    ahead: frozenset[int] = alterations_from_chord(
        chord_pcs=dominant_triad_pcs(key=proto.leads_into), local_key=proto.local_key)
    return ahead - chord


def resolve_protos(
    protos: list[Proto], quality: QualityContext | None = None,
) -> list[HarmonicSlot]:
    """Proto slots -> HarmonicSlots with chord pcs, raised pcs, numerals.

    A diatonic degree-5 D slot is upgraded to the true dominant (B2: the
    leading tone exists where the dominant functions): in a MINOR local key
    unconditionally (L010 as amended 2026-09-22, #0411), in a MAJOR one when
    it resolves down a fifth into a T slot.

    With `quality` (S18) each diatonic slot DRAWS its quality from the mined
    table instead of taking the one diatonic triad its degree implies; without
    it -- the default, and every model that has not adopted a profile -- the
    behaviour is unchanged down to the pitch class."""
    table: dict[str, dict[int, tuple[str, str]]] = _load_function_table()
    slots: list[HarmonicSlot] = []
    previous: str | None = None
    for i, p in enumerate(protos):
        mode: str = parse_key(key=p.local_key)[1]
        numeral, function = table[mode][p.root_degree]
        force: bool = _should_force_dominant(
            proto=p, protos=protos, i=i, table=table, function=function,
        )
        chord, numeral, function, root_pc = _resolve_chord(
            proto=p, force=force, numeral=numeral, function=function,
        )
        # The two dominant branches keep their B2 major triad and do not draw; they still
        # set `previous`, so Q3 alternates ACROSS them rather than resetting at each one.
        is_diatonic: bool = p.secondary_target is None and not force
        # The Picardy tonic is a FIXED major triad (like the forced dominant): it does
        # not draw its quality, so the raised third survives the S18 draw.
        if quality is not None and is_diatonic and not p.picardy_third:
            chord, previous, root_pc = _drawn_chord(
                proto=p, root_pc=root_pc, function=function, previous=previous,
                forbid=_next_authored_quality(protos=protos, i=i, table=table),
                quality=quality,
            )
        if quality is not None and (not is_diatonic or p.picardy_third):
            previous = _DOMINANT_BRANCH_QUALITY
        # WHICH naturals this chord raises. ONE reader for every branch (#0360): internal
        # spelling is sharp-only, so a non-diatonic pc is a raised natural and the direction
        # question has a single answer. The diatonic branch used to read the chord's tertian
        # stack (`declared_alterations`, S10.3d) to decide raised-vs-lowered; that function is
        # gone with the flat side it fed. It was the engine's only producer of a lowering, and
        # what it produced was wrong: on a G-minor VI whose third sits on pc 6 it declared "G
        # lowered", so the slot called F-sharp a G-flat while `pitch_name` -- an unconditional
        # sharp table -- named it F-sharp, and the chromatic checker licensed an unwarranted
        # note through the flat reading (#0360). The sharp reading of the same chord declares
        # F raised, which is what the note actually is.
        # An approach's first half also declares the chord it moves into (`_forward_raises`).
        raised = alterations_from_chord(chord_pcs=chord, local_key=p.local_key) | _forward_raises(
            proto=p, chord=chord)
        slots.append(HarmonicSlot(
            start=p.start,
            end=p.end,
            local_key=p.local_key,
            function=function,
            numeral=numeral,
            root_pc=root_pc,
            chord_pcs=chord,
            raised_natural_pcs=raised,
            is_dominant_prep=p.is_dominant_prep,
            seam_grade=p.seam_grade,
        ))
    return slots
