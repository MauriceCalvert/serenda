"""Per-bar harmony prototypes for cadence-owned bars.

WHICH harmonies a cadence plans is decided here, by cadence type: a full cadence (PAC/IAC/DC) plans
IV -> V -> I (vi for a DC; the MAJOR tonic for a minor Picardy close), a one-bar full cadence V -> I,
a half cadence I -> V, the Phrygian iv6 -> V, and the 3-bar grand final IV -> ii -> V -> I.

A one-bar interior stamp whose bass is a single degree -- a DOWNBEAT ARRIVAL -- plans that degree's harmony alone: its
approach is the span's last bar, which the span's own progression closes on (`periodic.build_spans`).

WHEN each harmony starts is not decided here. It is the stamped template's own harmonic rhythm --
the onsets at which its bass moves to a new degree (`cadence_template.bass_harmonic_rhythm`) -- so
the grid a stamp is spelled against states the rhythm the stamp plays, authored once, in
data/cadences/templates.yaml (L017, #0393). The k planned harmonies take the bass's LAST k degree
runs; a bass that moves inside the opening harmony (composta's 4-2, the grande's 4-3) stays in it.
The fixed half-bar split this replaced put `final_neighbour`'s beat-2 dominant, and the leading tone
over it, into the pre-dominant slot in every triple metre, and planned a held dominant under the
downbeat tonic of every downbeat-landing final.

A RETRIEVED final (a verbatim Bach gesture, cadence_redesign.md sec 11) has no template. Its slots
stay the half-bar functional annotation they always were: its gesture is transposed, never spelled
from the grid, and the checker scopes the chord checks out of a retrieved span and holds its
chromatics to the gesture's own key contract as well as to this annotation (L010's retrieved-gesture
clause). The annotation does NOT follow the gesture's harmonic rhythm (BWV 945 sounds V6 on beat 2
of the planned iv half) nor its Picardy third; that is recorded, unbuilt, in sec 11.

Hoisted out of harmonic_planner (M008).
"""

from dataclasses import dataclass
from fractions import Fraction

from cadence.cadence_template import (
    CadenceTemplate,
    bass_harmonic_rhythm,
    load_cadence_template,
    stamp_template_name,
)
from common.constants import CADENCE_SLOT_FINAL, CADENCE_TEMPLATES_PATH, CADENCE_THIRD_MAJOR
from common.domain import CadenceSpec
from planner.harmonic_planner_proto import Proto, _bar_window
from theory.harmony import parse_key
from theory.metre import bar_length

_TONIC: int = 1
_SUPERTONIC: int = 2
_SUBDOMINANT: int = 4
_DOMINANT: int = 5
_SUBMEDIANT: int = 6
_GRAND_BARS: int = 3  # the grand final (cadenza_grande), the only 3-bar template
_MAJOR_THIRD: int = 4  # semitones over the tonic: a minor final's Picardy third


@dataclass(frozen=True)
class _Harmony:
    """One planned cadence harmony: its root degree in the cadence's local key, and the two fixed
    qualities a cadence may impose (the true dominant, the Picardy major tonic)."""
    root_degree: int
    force_dominant: bool = False
    picardy_third: bool = False


_IV: _Harmony = _Harmony(root_degree=_SUBDOMINANT)
_II: _Harmony = _Harmony(root_degree=_SUPERTONIC)
_V: _Harmony = _Harmony(root_degree=_DOMINANT, force_dominant=True)
_I: _Harmony = _Harmony(root_degree=_TONIC)

# A retrieved final's annotation: (its bars, bars before the resolution bar) -> the bar's two halves.
# A retrieved final is a PAC of two or three bars (cadence_planner._retrieved_final_spec).
_RETRIEVED_HALVES: dict[tuple[int, int], tuple[_Harmony, _Harmony]] = {
    (2, 1): (_IV, _V), (2, 0): (_V, _I),
    (3, 2): (_IV, _II), (3, 1): (_V, _V), (3, 0): (_I, _I),
}


def _planned_harmonies(*, cadence: CadenceSpec) -> tuple[_Harmony, ...]:
    """The harmonies *cadence* plans, in order -- the grid's WHAT; its template gives the WHEN."""
    if cadence.cadence_type == "PHRYGIAN":
        return (_IV, _V)  # minor iv6 over the Phrygian (b)6 bass, then the open dominant (#0071)
    if cadence.cadence_type == "HC":
        # The half cadence arrives on the dominant FROM the tonic: every metre's `half_cadence` stamp sounds bass 1 -> 5
        # under soprano 3 -> 2, so the stamp's onset is a tonic sonority. A lone V owned the whole bar and labelled that
        # tonic onset a dominant -- `unrooted_arrival` at every half close (phrase plan P1 probe, 2026-10-10).
        return (_I, _V)
    if cadence.bars == _GRAND_BARS:
        # The grand final (diatonic major only, so no accidental rides on these roots): the
        # pre-dominant build IV -> ii under the parallel-thirds descent, the dominant, the tonic.
        return (_IV, _II, _V, _I)
    assert cadence.bars in (1, 2), (
        f"a {cadence.cadence_type} full cadence at bar {cadence.bar} spans {cadence.bars} bars; a "
        f"full cadence is a one-bar (V -> I) or two-bar (IV -> V -> I) stamp")
    resolution_root: int = _SUBMEDIANT if cadence.cadence_type == "DC" else _TONIC
    # A minor-key Picardy final (the tenth close's third_quality drawn major, sec 7.4): the
    # resolution is a MAJOR tonic triad, so its raised third is spelled and warranted. This slot IS
    # the raise on the driver path -- the cadence renderer adds no second one (#0387).
    picardy: bool = (
        cadence.third_quality == CADENCE_THIRD_MAJOR
        and resolution_root == _TONIC
        and parse_key(key=cadence.local_key)[1] == "minor"
    )
    tail: tuple[_Harmony, ...] = (_V, _Harmony(root_degree=resolution_root, picardy_third=picardy))
    return tail if cadence.bars == 1 else (_IV, *tail)


def _proto(*, harmony: _Harmony, start: Fraction, end: Fraction, key: str) -> Proto:
    return Proto(
        start=start, end=end, local_key=key, root_degree=harmony.root_degree,
        force_dominant=harmony.force_dominant, secondary_target=None, numeral_override=None,
        is_dominant_prep=False, picardy_third=harmony.picardy_third,
    )


def cadence_harmony_protos(
    *, bar: int, cadence: CadenceSpec, template: CadenceTemplate, bl: Fraction,
) -> list[Proto]:
    """The protos of *bar* for a template *cadence*: each planned harmony begins where *template*'s
    bass arrives on it and lasts until the next one, clipped to the bar (#0393). A harmony held
    across the barline (composta's dominant) is one proto per bar, contiguous."""
    assert cadence.bar - cadence.bars < bar <= cadence.bar, (
        f"bar {bar} is outside the {cadence.bars}-bar cadence resolving at bar {cadence.bar}")
    assert template.bars == cadence.bars, (
        f"the cadence resolving at bar {cadence.bar} spans {cadence.bars} bar(s) but its template "
        f"{template.name!r} spans {template.bars}: the grid cannot take a cadence's harmonic rhythm "
        f"from a stamp of another length")
    harmonies: tuple[_Harmony, ...] = _planned_harmonies(cadence=cadence)
    runs: tuple[Fraction, ...] = bass_harmonic_rhythm(template=template)
    # A DOWNBEAT ARRIVAL (templates.yaml `arrivo_*`): a one-bar interior stamp whose bass is ONE degree sounds the
    # arrival alone -- its approach is the span's last bar -- so it plans the cadence's last harmony only.
    if len(runs) == 1 and cadence.bars == 1 and cadence.slot != CADENCE_SLOT_FINAL:
        harmonies = harmonies[-1:]
    assert len(runs) >= len(harmonies), (
        f"template {template.name!r} moves its bass through {len(runs)} degree(s), too few for the "
        f"{len(harmonies)} harmonies a {cadence.bars}-bar {cadence.cadence_type} plans: the grid "
        f"cannot state a harmony the stamp's bass never arrives on (#0393)")
    origin: Fraction = (cadence.bar - cadence.bars) * bl
    starts: tuple[Fraction, ...] = (Fraction(0), *runs[len(runs) - len(harmonies) + 1:])
    ends: tuple[Fraction, ...] = (*starts[1:], cadence.bars * bl)
    lo, hi = _bar_window(bar=bar, bl=bl)
    return [
        _proto(harmony=h, start=max(origin + s, lo), end=min(origin + e, hi), key=cadence.local_key)
        for h, s, e in zip(harmonies, starts, ends)
        if origin + s < hi and origin + e > lo
    ]


def _ends_picardy(cadence: CadenceSpec) -> bool:
    """Whether a MINOR retrieved final ends on a major tonic: some line's last note is the tonic's major third (a
    three-or-more-voice Bach close keeps its Picardy third; the two-voice draw's key contract refuses one)."""
    assert cadence.retrieved is not None
    if parse_key(key=cadence.local_key)[1] != "minor":
        return False
    tonic: int = cadence.retrieved.source_tonic_pc
    return any((line[-1][2] - tonic) % 12 == _MAJOR_THIRD  # lawcheck: L028 pc minus pc, mod 12 = the interval over the tonic
               for line in cadence.retrieved.lines if line)


def _retrieved_protos(*, bar: int, cadence: CadenceSpec, bl: Fraction) -> list[Proto]:
    """A retrieved final's slots: the bar's two half-bar annotations (module docstring) -- the resolution half a
    Picardy tonic where the minor gesture ends on its major third (2026-10-03: the 4-voice close of trio_continuo D
    minor stamped Bach's F#4 under a minor `i` slot, and the checker refused the gesture's own third)."""
    halves: tuple[_Harmony, _Harmony] | None = _RETRIEVED_HALVES.get((cadence.bars, cadence.bar - bar))
    assert cadence.cadence_type == "PAC" and halves is not None, (
        f"a retrieved final is a 2- or 3-bar PAC, got a {cadence.bars}-bar {cadence.cadence_type} "
        f"resolving at bar {cadence.bar} (asked for bar {bar})")
    if cadence.bar == bar and halves[1] == _I and _ends_picardy(cadence):
        halves = (halves[0], _Harmony(root_degree=_TONIC, picardy_third=True))
    lo, hi = _bar_window(bar=bar, bl=bl)
    half: Fraction = lo + bl / 2
    return [
        _proto(harmony=halves[0], start=lo, end=half, key=cadence.local_key),
        _proto(harmony=halves[1], start=half, end=hi, key=cadence.local_key),
    ]


def _cadence_bar_protos(
    *, bar: int, cadence: CadenceSpec, metre: tuple[int, int],
) -> list[Proto]:
    """Slots for one bar owned by *cadence*: a template cadence's from its stamp's harmonic rhythm
    (the template is keyed by metre, so the metre is the argument), a retrieved final's from its
    half-bar annotation."""
    bl: Fraction = bar_length(metre=metre)
    if cadence.retrieved is not None:
        return _retrieved_protos(bar=bar, cadence=cadence, bl=bl)
    template: CadenceTemplate = load_cadence_template(
        templates_path=CADENCE_TEMPLATES_PATH, name=stamp_template_name(spec=cadence), metre=metre,
    )
    return cadence_harmony_protos(bar=bar, cadence=cadence, template=template, bl=bl)
