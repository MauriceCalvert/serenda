"""Cadence selection -- the seeded family draw (cadence_redesign.md sec 6.2, 7.3).

Pure functions of the grammar (cadence_grammar) and ONE integer `variant` the
planner draws from `cadence_rng` (A005: the RNG lives in the planner, determinism
in the executor). `draw_final` picks the whole final family -- function, weight,
octave/tenth voicing, soprano clausula, and the minor Picardy third -- and
`draw_interior` picks the light interior gesture. Both return a `CadenceDraw`, which
the planner's `build_cadence_spec` turns into a fully-specified `CadenceSpec`; the
renderer stays a pure function of that spec.

The design's sec 7.3 pseudocode draws the soprano close and the voicing
independently, which is inconsistent (a perfect close cannot be a tenth). Resolved
here by making the VOICING the governing draw -- from the 2-voice sec 4.5
measurement, since 2 voices is Serenda's texture -- and then drawing the approach
clausula among those that land on the chosen degree.
"""

from dataclasses import dataclass

from cadence.cadence_grammar import FinalFamily, WeightModel
from common.constants import (
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_THIRD_MAJOR,
    CADENCE_THIRD_MINOR,
    CADENCE_VOICING_OCTAVE,
    CADENCE_VOICING_TENTH,
    CADENCE_WEIGHT_GRAND,
)


@dataclass(frozen=True)
class CadenceDraw:
    """The family the planner drew -- everything the spec needs bar octaves/tells."""
    cadence_type:  str          # PAC | IAC | HC | PHRYGIAN (the FUNCTION)
    template:      str          # the templates.yaml entry that stamps it
    weight:        str          # comma | light | full | grand (the GESTURE breadth)
    soprano_close: str | None   # neighbour | turn | descent | grand | tenth (None: half/phry)
    voicing:       str | None   # octave | tenth | None (open closes carry none)
    third_quality: str | None   # major | minor | None (only a tenth sounds a third)
    suspension_ok: bool         # whether a drawn suspension may attach to this gesture
    # The FIGURE the drawn clausula sounds, when it declares one (final_family.yaml
    # `figure`). None = the clausula does not know its interval, so the planner's
    # legacy tension table decides. Defaulted so every positional construction below
    # -- the open closes, the interior, the forced draw -- is unchanged.
    suspension_figure: str | None = None


_MASK32: int = 0xFFFFFFFF


class _Cursor:
    """A deterministic decoder over one seeded integer. Each draw takes a fresh
    xorshift32 step, so every pick has FULL entropy regardless of how many precede it
    (a mixed-radix cursor that merely divides `v` runs out of bits and biases the tail
    draws -- e.g. the Picardy roll always sees 0). Pure function of the seed variant,
    replayed identically in the executor (A005)."""

    def __init__(self, v: int) -> None:
        # Mix the seed so small consecutive variants do not give correlated streams.
        self.state: int = ((int(v) * 2654435761) ^ 0x9E3779B9) & _MASK32

    def _next(self) -> int:
        x: int = self.state
        x ^= (x << 13) & _MASK32
        x ^= (x >> 17)
        x ^= (x << 5) & _MASK32
        self.state = x & _MASK32
        return self.state

    def pick(self, seq: list) -> object:
        assert seq, "cadence draw over an empty option list"
        return seq[self._next() % len(seq)]  # lawcheck: L028 PRNG state mod option count -- dimensionless counters, no musical unit

    def weighted(self, pairs: list[tuple[str, int]]) -> str:
        assert pairs, "cadence weighted draw over an empty option list"
        total: int = sum(w for _k, w in pairs)
        assert total > 0, "cadence weighted draw: total weight is zero"
        r: int = self._next() % total  # lawcheck: L028 PRNG state mod a weight total -- dimensionless counters, no musical unit
        acc: int = 0
        for key, w in pairs:
            acc += w
            if r < acc:
                return key
        return pairs[-1][0]

    def pct(self, p: int) -> bool:
        return (self._next() % 100) < p  # lawcheck: L028 PRNG state mod 100 -- a dimensionless percentage roll, no musical unit


def draw_final(
    *,
    family: FinalFamily,
    weight_model: WeightModel,
    profile_name: str,
    mode: str,
    available: frozenset[str],
    variant: int,
) -> CadenceDraw:
    """Draw the final close for a genre profile + mode (cadence_redesign.md sec 7.3).

    `available` is the set of template names that exist for this metre; a close whose
    template is absent is not drawn (the grand flourish is simply skipped in a metre
    with no grande variant, never stamped into a load failure)."""
    assert profile_name in family.profiles, (
        f"unknown final_family profile {profile_name!r}; "
        f"known: {sorted(family.profiles)}"
    )
    profile = family.profiles[profile_name]
    cur: _Cursor = _Cursor(variant)

    # 1. Function. phrygian is the minor half-close; in a major key it falls back to
    # authentic (sec 6.2). half/phrygian close OPEN on the dominant: no
    # voicing/third/suspension draw (the existing HC/PHRYGIAN behaviour).
    func: str = cur.weighted(list(profile.functions.items()))
    if func == "phrygian" and mode != "minor":
        func = "authentic"
    if func == "half":
        return CadenceDraw("HC", "half_cadence", "full", None, None, None, False)
    if func == "phrygian":
        return CadenceDraw("PHRYGIAN", "phrygian_cadence", "full", None, None, None, False)

    # 2. Weight. The grand 3-bar flourish is a MINORITY gesture, drawn at the
    # profile's grand_pct -- and only when grand is a legal final weight (weight table)
    # AND a grand close exists in this mode (grande is major-only, #0045). Otherwise
    # the standard 2-bar full close. A grand close lands on 1 -> the octave voicing.
    grand_legal: bool = CADENCE_WEIGHT_GRAND in weight_model.by_slot[CADENCE_SLOT_FINAL]
    grand_closes: list = [
        c for c in family.soprano_by_landing.get(1, ())
        if c.weight == CADENCE_WEIGHT_GRAND and mode in c.modes and c.template in available
    ]
    if grand_legal and grand_closes and cur.pct(profile.grand_pct):
        close = cur.pick(grand_closes)
        return CadenceDraw(
            "PAC", close.template, CADENCE_WEIGHT_GRAND, close.close,
            CADENCE_VOICING_OCTAVE, None, close.suspension, close.figure,
        )

    # 3. Full close: voicing governs (octave -> perfect/land 1; tenth -> imperfect/land 3),
    # then the approach clausula is drawn among the mode-legal full closes that land there.
    voicing: str = cur.weighted(list(family.voicing_weights.items()))
    landing: int = 1 if voicing == CADENCE_VOICING_OCTAVE else 3
    candidates: list = [
        c for c in family.soprano_by_landing.get(landing, ())
        if c.weight == "full" and mode in c.modes and c.template in available
    ]
    assert candidates, (
        f"final family has no full close landing on {landing} in {mode} mode for the "
        f"metre (every mode+metre needs an octave and a tenth close; available={sorted(available)})"
    )
    close = cur.pick(candidates)
    ctype: str = "PAC" if landing == 1 else "IAC"

    # 4. Third quality. Only a TENTH sounds a third (an octave close is a bare octave,
    # no third -- the corpus 38% "no third at all", sec 4.4). A major-key tenth is a
    # major tenth; a minor-key tenth draws Picardy vs minor by the corpus rate (sec 4.4).
    third: str | None = None
    if voicing == CADENCE_VOICING_TENTH:
        third = (
            CADENCE_THIRD_MAJOR
            if mode == "major" or cur.pct(family.picardy_major_pct)
            else CADENCE_THIRD_MINOR
        )
    return CadenceDraw("PAC" if landing == 1 else ctype, close.template, "full",
                       close.close, voicing, third, close.suspension, close.figure)


# The carried interior gestures, best-known first (#0490). Every member states the same bass
# clausula -- the bass line IS the harmony (#0393), so varying it would vary what the cadence MEANS
# rather than how it is said -- and differs above it in contour, rhythm and note count. A metre
# declares as many of them as it can carry; `templates_for_metre` is what says which.
_CARRIED_FAMILY: tuple[str, ...] = ("comma_corrente", "comma_cantizans", "comma_puntata")


def _carried_gesture(*, available: frozenset[str], exclude: frozenset[str], variant: int) -> str:
    """The carried gesture for one interior: a family member this piece has not sounded yet."""
    offered: list[str] = [name for name in _CARRIED_FAMILY if name in available]
    assert offered, (
        f"a carried interior needs one of {list(_CARRIED_FAMILY)} for this metre, but none is "
        f"declared (available={sorted(available)}); add the metre to data/cadences/templates.yaml")
    fresh: list[str] = [name for name in offered if name not in exclude]
    return (fresh or offered)[variant % len(fresh or offered)]  # lawcheck: L028 a plain index into a list of gesture names, not a musical quantity


def draw_interior(
    *,
    weight_model: WeightModel,
    slot: str,
    available: frozenset[str],
    variant: int,
    carried: bool = False,
    exclude: frozenset[str] = frozenset(),
) -> CadenceDraw:
    """Draw the light interior gesture for a non-final slot (cadence_redesign.md sec 6.3).

    Every interior is `comma`/`light` (the weight table caps it, D017): a
    phrase-antecedent rests open on the dominant (a light half close), every other
    interior is a light authentic breath (the one-bar `comma`, V-I). The ceremonial
    2-bar `doppia`/`composta` are unreachable at any interior slot by construction.

    *carried* draws from the CARRIED FAMILY instead (#0490, operator ruling 2026-09-19 by ear: at
    an interior arrival "the motor should THIN, not HALT"). `comma` puts both voices on the same
    two long notes, which in a running two-part texture is a homophonic block -- the halt the
    ruling refuses. Every carried member keeps the comma's bass clausula note for note, so the
    declared harmonic rhythm is identical (#0393), and lets the SOPRANO run into the arrival.
    Opt-in per genre (`carry_interior_cadence`), so every genre without it is byte-identical. The
    half close is untouched: a phrase-antecedent resting open on the dominant is already not a halt.

    *exclude* is the gestures this piece has already sounded. Blind Bob on the first build, which
    had ONE carried template: "identical rhythm, identical contour, identical bass motion -- the
    second is not a second event, it is the first one again, a fifth up". So the family is drawn
    from without repeating a member while another is fresh -- W2's exhibition law, the same one the
    episode alphabet and the rhythm-transform schedule take. When the metre declares only one
    member, or the piece has spent them all, the excluded one stands again rather than a gesture
    being degraded to avoid it (L021)."""
    assert slot != CADENCE_SLOT_FINAL, "draw_interior called for the final slot"
    cur: _Cursor = _Cursor(variant)
    weight: str = str(cur.pick(list(weight_model.by_slot[slot])))
    authentic: str = _carried_gesture(
        available=available, exclude=exclude, variant=variant) if carried else "comma"
    template: str = "half_cadence" if slot == CADENCE_SLOT_PHRASE_ANTECEDENT else authentic
    ctype: str = "HC" if template == "half_cadence" else "PAC"
    assert template in available, (
        f"the interior {slot!r} needs the {template!r} template for this metre, but it "
        f"is absent (available={sorted(available)}); add the metre to data/cadences/templates.yaml"
    )
    return CadenceDraw(ctype, template, weight, None, None, None, False)
