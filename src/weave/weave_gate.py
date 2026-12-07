# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The realizer's one full-surface gate: ``check_piece`` at pair-gate strictness.

The method's authority is the SAME gate that certifies the complex. ``check_piece`` filtered to
``PAIR_GATE_HARD_KINDS`` is exactly the recipe ``counterpoint.certify`` uses (parallel perfects,
unprepared dissonance, masked resolution, exposed 2nd over a sustain, range,
literal repeat), and unconditional -- stricter than the piece-level error tier, so a surface
clean here also passes the E010 audition gate. ``check_piece`` is reused verbatim, never
modified; the realizer only reads the faults it names.

The gate reads HARD kinds only. W4's ``beat_octaves`` (octaves on consecutive beats with a voice
moving, a piece-level WARNING) is not in ``PAIR_GATE_HARD_KINDS``, so this gate never refuses a
woven surface for it: ``check_piece`` reports it as a warning, and pricing it inside the weave is
W8's, not this gate's.
"""
from fractions import Fraction
from typing import TypeVar

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants_piece import PAIR_GATE_HARD_KINDS, PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import Note

Band = tuple[int, int]

Span = tuple[Fraction, Fraction]   # an interior cadence's [start, end), whole notes

# The PIECE standard off a cadence (fugue4, step 5 of nvoice_remaining, 2026-10-03): masked resolution and unprepared
# dissonance are SILENT on a composed piece outside an authentic cadence (PIECE_CADENCE_SILENT_OFF_KINDS, operator
# ruling 2026-08-24: "no warning for what Bach does regularly" -- a two-voice ruling, extended to the weaves by
# inference). The pair gate refuses them everywhere, to steer the two-voice seat searches; at FOUR parts that refused
# 6-10 grail rows a piece, most in the exposition, for what J. S. Bach writes at 2.48 / 1.87 per 100 notes in his
# four-voice WTC fugues (this same gate over canonical.db). So a weave's BLOCK and FINAL gates admit them off its
# interior cadences; inside one they stay hard, as the checker errors there. Admitting those two alone left minor
# seeds refusing every row that sounds its tonic, refused in bars 2-4 by the exposed 2nd over a sustain (#0313: a
# WARNING off a cadence, not silent; Bach 0.41 per 100 notes), so it is admitted off a cadence too -- the checker
# still warns each one. EVERY weave since 2026-10-06 (plan_fidelity_spec.md S20): the three-part weaves kept the strict
# gate and refused ~79 of 80 pool subjects in organ_trio C 2 / C 5, ~90% of them in bars 2-3 by masked resolutions and
# exposed 2nds, while Bach's three-part sinfonias write them at 1.92 / 1.46 / 0.61 per 100 notes (22 masked in bars
# 1-4) through this same gate.
_OFF_CADENCE: frozenset[str] = PIECE_CADENCE_SILENT_OFF_KINDS | {"exposed_second_over_sustain"}
# The weave's own hard set: the pair gate's, plus a 2nd struck in two voices that neither resolves -- an ERROR kind
# Bach never writes (0 in 1,018 bars), so no relaxation off a cadence admits it. Kept OUT of PAIR_GATE_HARD_KINDS, which
# also certifies the frozen subject library (counterpoint.certify).
WEAVE_HARD_KINDS: frozenset[str] = frozenset(PAIR_GATE_HARD_KINDS) | {"unresolved_struck_second"}


def relaxed_kinds() -> frozenset[str]:
    """The hard kinds a weave's block and final gates admit OFF an interior cadence: the piece standard's
    cadence-scoped kinds (silent or a warning off a cadence). The two-voice generation gates pass none."""
    return _OFF_CADENCE


def gate_faults(
    *, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band],
    relaxed: frozenset[str] = frozenset(), cadences: tuple[Span, ...] = (),
    kinds: frozenset[str] = WEAVE_HARD_KINDS,
) -> list:
    """The surface's hard faults (``WEAVE_HARD_KINDS``, or the subset *kinds* a caller reads: the rest pass reads
    parallels and repeats on whole lines, never on its window). Empty == admissible. *compass*
    bounds every voice sounding (the checker holds no default range, nvoice_parts.md S10.6 item 159;
    every caller passes its complex's or its canon's full compass, or the weave's unbounded one): the
    weave gate is scoring-free, judged on the named default pair input (nvoice_parts.md S8.2). A fault of a *relaxed*
    kind (``relaxed_kinds``) is admitted unless its onset lies in one of the *cadences* (``[start, end)``)."""
    faults = check_piece(notes=notes, metre=metre, voice_ranges=compass, pairs=PAIR_DEFAULT,
                         kinds=kinds)
    return [f for f in faults
            if (f.kind not in relaxed or any(start <= f.onset < end for start, end in cadences))]


def clean_tier(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> int | None:
    """The COST TIER of a CONTEXT-FREE read -- a certified table's entry (an entry level, an orbit, a displacement, a
    sequence model, a stretto delay) or a support tone drawn before its block is gated: 0 clean strict, 1 clean only
    as the BLOCK gate reads a surface off a cadence (its faults all ``relaxed_kinds``), None refused.

    A context-free read cannot know whether what it certifies will sound inside an interior cadence, where those kinds
    are hard, so the strict-clean is CHEAPER and is tried first (``cheapest_first``; a cost, never a veto).
    Keeping the cheaper tier ALONE was a cut: it dropped relaxed-only entries the block gate admits, and where the
    strict ones died in context the executor had none (S7.3.4: three march/stamp and R16 deaths). Reading the relaxed verdict alone refused nothing the block gate admits
    (plan_execute.md S7.3.3: trio_sonata Bm/1013 refused 92 subjects, nine in ten "no feasible level" on a masked
    resolution or an exposed 2nd) but took the relaxed entry wherever it came first, the strict one behind it unread:
    exposed 2nds rose 12 -> 209 in trio_sonata's 24 seeds and two BLOCKERs sounded (S7.3.4)."""
    faults = gate_faults(notes=notes, metre=metre, compass=compass)
    if any(f.kind not in relaxed_kinds() for f in faults):
        return None
    return 1 if faults else 0


T = TypeVar("T")


def cheapest_first(tiered: list[tuple[T, int | None]]) -> list[T]:
    """The admitted items of *tiered* ``(item, clean_tier)`` pairs, CHEAPEST tier first, each tier in its given
    order -- a certified table's entries (``clean_tier``): every strict-clean, then every relaxed-only; the refused
    dropped. The executor commits the first candidate that gates clean, so the order is the preference."""
    return [item for item, t in sorted(((i, t) for i, t in tiered if t is not None), key=lambda it: it[1])]


def fault_keys(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> frozenset[tuple]:
    """The surface's hard faults (every kind, strict), keyed (kind, onset, voices)."""
    return frozenset((f.kind, f.onset, tuple(f.voices)) for f in gate_faults(notes=notes, metre=metre, compass=compass))


def standing_faults(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> frozenset[tuple]:
    """The faults a whole-surface EDIT (a demud lift) may leave standing -- the ones the weave's block gate admitted off
    a cadence; it stays strict on what it ADDS. (A breath's clip reads the same kinds on its window,
    ``weave_rest_window``, S8.13.20 C3.)"""
    return fault_keys(notes=notes, metre=metre, compass=compass)


def is_clean(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> bool:
    """True iff the surface carries no hard fault."""
    return not gate_faults(notes=notes, metre=metre, compass=compass)
