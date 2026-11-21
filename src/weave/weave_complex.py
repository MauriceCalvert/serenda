# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The weave complex -- the realizer's input -- with the Example-A literal and a cs2-source adapter.

A ``WeaveComplex`` bundles the certified lines with their register plan (per-part hard compass,
soft seating band, seating centre) and their parts' vertical order (``parts``). ``certify_complex``
is the band-cleared, apex-cleared reading of it every certified TABLE is built on, and ``certified_seating`` is what
remains of the register in that reading -- the pair a table memo keys on beside the material
(weaver_algorithm.md sec 4, finding #0379). ``example_a`` is the concrete certified complex
of weave_problem_for_fable.md Example A (the demonstration input this session); ``from_pair``
adapts a cs2-source triple (a ``GeneratedSubjectPair``, design S8) into the same shape so the
production loader is a drop-in once the dep-a library lands.
"""
from dataclasses import dataclass, field, replace
from fractions import Fraction as F

from common.constants import FULL_MIDI_RANGE
from common.domain import GeneratedSubjectPair
from common.domain_presence import PresenceRest
from common.domain_realisation import is_full_subject
from counterpoint.certify import triple_lines
from weave.weave_line import WeaveLine
from weave.weave_parts import WeaveParts
from weave.weave_veto import WeaveVeto

Band = tuple[int, int]
_NAMES: tuple[str, ...] = ("S", "CS1", "CS2")
# A statement's ORDER names the line each part carries, part by part. FREE marks the part a three-line complex leaves
# without a line when it sounds over four parts (genre fugue4): `weave_free` fills it with the harmony's support.
FREE: int = -1


@dataclass(frozen=True)
class WeaveComplex:
    """Each voice key is a PART index (= its track); ``parts`` places the parts top to bottom and names
    the first part and the foundation (``weave_parts``). A "register position" in the weave's docstrings
    is that part index, placed by ``parts.order`` (part order until T1)."""
    lines: tuple[WeaveLine, ...]      # line id 0 = S, 1 = CS1, 2 = CS2
    key: str
    metre: tuple[int, int]
    compass: dict[int, Band]          # hard MIDI band per part (the gate reads it)
    bands: dict[int, Band]            # soft seating window per part
    centres: dict[int, int]           # seating target median per part
    parts: WeaveParts                 # the parts top to bottom, the first part and the foundation
    # The plan's per-part dramaturgic APEX (arc.register_apex): when set, an entry/exposition line
    # seats to the apex (top <= apex within the compass) instead of the tessitura centre -- the
    # register plan (None = the tables' unbounded certification, seated nearest the centre).
    apex: dict[int, int] | None = None
    # The woven FUSION / COLLISION veto (stage M4, `weave.weave_veto`): the pairs of players it binds and the
    # formation's bounds. None on a scoring-free complex (the certified examples, a test).
    veto: WeaveVeto | None = None
    # Each paced part's PACE (stage O.1b, the formation's `pace`): `weave_place.realize_line` seats every line in that
    # part on its grid. Empty: every part plays its lines' own rhythm (every complex but the organ trio's).
    pace: dict[int, F] = field(default_factory=dict)
    # The plan's PRESENCE RESTS (T1d.2e, set by the weaver from `FormalPlan.presence_rests` as the apex is): every
    # drawn block is silenced in their windows before it is gated (`weave.weave_presence`). Empty: no rest planned.
    rests: tuple[PresenceRest, ...] = ()
    # The OWNER of every body bar on a rotation-law plan (T1d.2f, set by the weaver from `FormalPlan.rotation_owners`):
    # a march copy's owner carries the running cell and never supports (`weave_march`). Empty: no rotation plan.
    owners: dict[int, int] = field(default_factory=dict)
    # The whole-note windows of the plan's SEQUENCED episodes (2026-10-03, set by the weaver when
    # `FormalPlan.march_follows_plan`): a march chunk inside one takes its copy levels from the planned roots
    # (`weave_march_plan`). Empty: every march is the parity march.
    march_spans: tuple[tuple[F, F], ...] = ()
    # Each part's HOME APEX (fugue4 W-3): its drawn home plus its formation's `apex_above`, the cap
    # `weave_register.planned_apex` puts on the arc's apex. Empty: every part's apex is the arc's (every formation but
    # the four-voice fugue's).
    home_apex: dict[int, int] = field(default_factory=dict)
    # Each drawn part's HOME WINDOW (his R16, `weave_home_median`): a line the arc's apex would seat with its median
    # outside it seats at its home instead (`weave_place.seat`). Empty: no part draws a home.
    home_windows: dict[int, Band] = field(default_factory=dict)

    def __post_init__(self) -> None:
        assert len(self.lines) >= 2, "a complex is at least two lines"
        assert len(self.lines) <= len(self.parts.order) <= len(self.lines) + 1, (
            f"a complex of {len(self.lines)} lines sounds over as many parts, or one more (the FREE part of a "
            f"four-part weave, weave_free); got {len(self.parts.order)} parts {self.parts.order}")
        total: F = self.lines[0].total
        for ln in self.lines:
            assert ln.total == total, f"{ln.name}: length {ln.total} != {total}"
        assert set(self.parts.order) == set(self.compass), (
            f"the complex's parts {self.parts.order} must be its voices (its compass keys "
            f"{sorted(self.compass)}): resolve them from the scoring that seats those voices (weave_parts)")

    def pace_for(self, part: int, role: str) -> F | None:
        """The pace *part* sounds a line of *role* on: its own (`pace`), except a full SUBJECT statement, which a
        paced part states in the subject's own rhythm -- Bach's pedal walks in quavers and states his subject as
        written (O.1b: its semiquaver share, median .04 a movement, is its subject statements; Bob heard the paced
        subject as a skeleton, never an entry). The subject's INVERSION is a statement too (`common.domain_realisation.is_full_subject`: an
        inversion entry, the plan's exhibited device, was paced into a skeleton on organ_trio C 1 / C 2 bar 8 until
        2026-10-05, plan_fidelity_spec.md E3/E6/E9). A cell of the subject (an episode's `S[a:b]`) keeps the pace."""
        return None if is_full_subject(role) else self.pace.get(part)

    @property
    def roles(self) -> tuple[str, ...]:
        return tuple(ln.name for ln in self.lines)

    @property
    def free_parts(self) -> int:
        """How many parts a statement leaves without a line: 0, or 1 when three lines sound over four parts."""
        return len(self.parts.order) - len(self.lines)


def home_order(cx: WeaveComplex) -> tuple[int, ...]:
    """The HOME statement's order, part by part: line i in part i -- and, over a FREE part, the last line on the
    foundation and FREE on the part above it (the foundation always carries a line; `weaver_tables.orbit`)."""
    if not cx.free_parts:
        return tuple(range(len(cx.lines)))
    order: list[int] = [FREE] * len(cx.parts.order)
    sounding: list[int] = [p for p in sorted(cx.parts.order) if p != cx.parts.order[-2]]
    for line_id, part in enumerate(sounding):
        order[part] = line_id
    return tuple(order)


def certify_complex(cx: WeaveComplex) -> WeaveComplex:
    """``cx`` as every CERTIFIED TABLE must read it: UNBOUNDED seating bands and NO register apex,
    the seating CENTRES kept so the voices still seat spread at the parts' own centres
    (weaver_algorithm.md sec 4). Every Step-1 table certifies COUNTERPOINT alone -- register fit is a DEPLOYMENT concern,
    screened later on the assembled surface -- so a wide line never asserts on a narrow consort band
    while the table is being computed, and the table never biases toward the register plan.

    It lives here, on the complex, rather than beside any one table: ALL of them need it
    (`weaver_tables.orbit`, `weave_displace.displacements`, `weave_entry._stmt_tier`), and
    `weave_displace` -- where it used to live -- imports `weave_entry`, so the transposition table
    could not have reached it there (finding #0379). The drawn HOME WINDOWS go too: they are the register plan the
    dwells draw toward (`weave_dwell`), and `certified_seating` does not key on them."""
    wide: dict[int, Band] = dict.fromkeys(cx.parts.order, FULL_MIDI_RANGE)
    return replace(cx, bands=wide, apex=None, home_windows={})


def certified_seating(cx: WeaveComplex) -> tuple:
    """Everything a table's answer depends on BESIDES the material: the seating centres, which
    `certify_complex` deliberately keeps. A table memo keys on this beside the material, so one
    process weaving the same lines under two consorts cannot reuse the first consort's answer
    (finding #0379, point 3); and the parts' PACE, which changes every paced line's surface (O.1b). The compass and the apex are NOT here -- `certify_complex` clears
    them, which is precisely why they may not key the memo."""
    return tuple(sorted(cx.centres.items())), tuple(sorted(cx.pace.items()))


# Example-A register plan (part 0 = treble, 1 = inner, 2 = bass, top to bottom), from the problem doc.
_A_COMPASS: dict[int, Band] = {0: (57, 84), 1: (50, 77), 2: (36, 67)}
_A_BANDS: dict[int, Band] = {0: (60, 84), 1: (52, 76), 2: (38, 64)}
_A_CENTRES: dict[int, int] = {0: 71, 1: 64, 2: 52}
_A_PARTS: WeaveParts = WeaveParts(order=(0, 1, 2), first=0, foundation=2)


def example_a() -> WeaveComplex:
    """The concrete certified complex of Example A (3-voice, 4/4, A minor)."""
    s = WeaveLine(
        (5, 3, 1, 5, 3, 2, 1, 7),
        (F(1, 4), F(3, 16), F(1, 16), F(1, 4), F(1, 16), F(1, 16), F(1, 16), F(1, 16)),
        (0, 5, 3, 7, 5, 4, 3, 2), "S")
    cs1 = WeaveLine(
        (3, 4, 5, 6, 5, 4, 5),
        (F(1, 8), F(1, 8), F(1, 4), F(1, 4), F(1, 16), F(1, 8), F(1, 16)),
        (0, 1, 2, 3, 2, 1, 2), "CS1")
    cs2 = WeaveLine((3, 7, 1, 2), (F(1, 2), F(1, 4), F(1, 8), F(1, 8)), (0, -3, -2, -1), "CS2")
    return WeaveComplex(
        lines=(s, cs1, cs2), key="Am", metre=(4, 4),
        compass=_A_COMPASS, bands=_A_BANDS, centres=_A_CENTRES, parts=_A_PARTS)


# Example-B register plan (4 parts: part 0 = soprano, 1 = alto, 2 = tenor, 3 = bass, top to bottom),
# from exb_data.
_B_COMPASS: dict[int, Band] = {0: (57, 84), 1: (52, 81), 2: (45, 74), 3: (33, 67)}
_B_BANDS: dict[int, Band] = {0: (60, 84), 1: (55, 79), 2: (48, 72), 3: (36, 64)}
_B_CENTRES: dict[int, int] = {0: 72, 1: 65, 2: 58, 3: 50}
_B_PARTS: WeaveParts = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)

# Example-C register plan (trio: part 0 and 1 = the two fast uppers, 2 = the slow continuo bass, top
# to bottom), from exc_data.
_C_COMPASS: dict[int, Band] = {0: (57, 86), 1: (52, 81), 2: (33, 64)}
_C_BANDS: dict[int, Band] = {0: (60, 84), 1: (55, 79), 2: (36, 62)}
_C_CENTRES: dict[int, int] = {0: 74, 1: 65, 2: 48}
_C_PARTS: WeaveParts = WeaveParts(order=(0, 1, 2), first=0, foundation=2)


def example_b() -> WeaveComplex:
    """The concrete certified complex of Example B (4-voice, 3/4, C major, fugue-shaped)."""
    s = WeaveLine(
        (1, 5, 4, 3, 1),
        (F(1, 4), F(1, 8), F(1, 16), F(1, 16), F(1, 4)),
        (0, 4, 3, 2, 0), "S")
    cs1 = WeaveLine(
        (3, 2, 1, 7, 6, 5), (F(1, 8),) * 6, (0, -1, -2, -3, -4, -5), "CS1")
    cs2 = WeaveLine(
        (3, 1, 3, 1), (F(1, 8), F(1, 4), F(1, 4), F(1, 8)), (0, -2, 0, -2), "CS2")
    cs3 = WeaveLine((3, 5, 3), (F(1, 4),) * 3, (0, 2, 0), "CS3")
    return WeaveComplex(
        lines=(s, cs1, cs2, cs3), key="C", metre=(3, 4),
        compass=_B_COMPASS, bands=_B_BANDS, centres=_B_CENTRES, parts=_B_PARTS)


def example_c() -> WeaveComplex:
    """The concrete certified complex of Example C (asymmetric trio, 6/8, A minor)."""
    s = WeaveLine(
        (1, 3, 2, 1, 5, 4, 3, 2),
        (F(1, 8), F(1, 16), F(1, 16), F(1, 8), F(1, 8), F(1, 16), F(1, 16), F(1, 8)),
        (0, 2, 1, 0, 4, 3, 2, 1), "S")
    cs1 = WeaveLine(
        (3, 2, 3, 4, 5),
        (F(1, 8), F(1, 16), F(1, 16), F(1, 8), F(3, 8)),
        (0, -1, 0, 1, 2), "CS1")
    cs2 = WeaveLine(
        (1, 7, 1, 5), (F(3, 8), F(1, 8), F(1, 8), F(1, 8)), (0, -1, 0, -3), "CS2")
    return WeaveComplex(
        lines=(s, cs1, cs2), key="Am", metre=(6, 8),
        compass=_C_COMPASS, bands=_C_BANDS, centres=_C_CENTRES, parts=_C_PARTS)


def pair_material(pair: GeneratedSubjectPair) -> tuple:
    """Everything of ``pair`` the weave reads -- its three lines (degrees, durations, pitch levels),
    its home key and its metre -- as one hashable value. ``from_pair`` builds the complex from exactly
    this, so two pairs with equal material weave identically against the same scoring and plan (A005):
    the driver's substitution loop reads it to never re-weave a subject that already refused."""
    alterations = (pair.subject_alteration, pair.cs1_alteration, pair.cs2_alteration)
    lines: tuple = tuple((tuple(deg), tuple(dur), tuple(pl), tuple(alt or ()))
                         for (deg, dur, pl), alt in zip(triple_lines(pair), alterations, strict=False))
    return lines, pair.home_key, pair.metre


def from_pair(
    *, pair: GeneratedSubjectPair, compass: dict[int, Band], bands: dict[int, Band],
    centres: dict[int, int], parts: WeaveParts, veto: WeaveVeto | None = None,
    pace: dict[int, F] | None = None, home_apex: dict[int, int] | None = None,
    home_windows: dict[int, Band] | None = None,
) -> WeaveComplex:
    """Adapt a cs2-source triple (a ``GeneratedSubjectPair``) into a ``WeaveComplex``, built from its
    weave material (``pair_material``) and its parts, and nothing else."""
    lines, key, metre = pair_material(pair)
    return WeaveComplex(
        lines=tuple(WeaveLine(deg, dur, pl, _NAMES[i], alteration=alt) for i, (deg, dur, pl, alt) in enumerate(lines)),
        key=key, metre=metre, compass=compass, bands=bands, centres=centres, parts=parts, veto=veto,
        pace=dict(pace or {}), home_apex=dict(home_apex or {}), home_windows=dict(home_windows or {}))
