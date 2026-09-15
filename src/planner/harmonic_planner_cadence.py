"""Per-bar harmony prototypes for cadence-owned bars.

A cadence bar splits into one or more Proto slots by cadence type: Phrygian
(iv6 | V), HC (V, or I | IV on the approach), the 3-bar grand final's own
harmonic rhythm, and the 2-bar full cadences (PD | D approach, D | T/vi
resolution). Hoisted out of harmonic_planner (M008).
"""

from fractions import Fraction

from common.constants import CADENCE_THIRD_MAJOR
from common.domain import CadenceSpec
from planner.harmonic_planner_proto import Proto, _bar_window
from theory.harmony import parse_key


def _cadence_bar_protos(
    bar: int,
    cadence: CadenceSpec,
    bl: Fraction,
) -> list[Proto]:
    """Slots for one bar owned by *cadence*."""
    start, end = _bar_window(bar=bar, bl=bl)
    key: str = cadence.local_key
    is_resolution: bool = bar == cadence.bar

    if cadence.cadence_type == "PHRYGIAN":
        # Minor iv6 -> V in one bar (#0071): subdominant (PD, bass on (b)6)
        # then the dominant. is_resolution is always true (one bar); the
        # cadence ends open on V. The iv|V split is the half-bar, matching
        # the phrygian_cadence template so the leading-tone-free dominant
        # spells cleanly.
        half_p: Fraction = start + bl / 2
        return [
            Proto(start=start, end=half_p, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            Proto(start=half_p, end=end, local_key=key, root_degree=5,
                   force_dominant=True, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    if cadence.cadence_type == "HC":
        if is_resolution:
            return [Proto(
                start=start, end=end, local_key=key, root_degree=5,
                force_dominant=True, secondary_target=None,
                numeral_override=None, is_dominant_prep=False,
            )]
        half: Fraction = start + bl / 2
        return [
            Proto(start=start, end=half, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            Proto(start=half, end=end, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    # The 3-bar grand final (cadenza_grande, cadence_notes.md P3) has its own
    # harmonic rhythm, longer than the half-bar grid of the 2-bar cadences: the
    # bass shadows the soprano descent in parallel thirds, so bar 1 is the
    # pre-dominant build (IV -> ii), bar 2 the dominant (held), and bar 3 the
    # tonic, the dominant resolving AT the barline -- it does NOT hold into the
    # resolution bar (unlike the 2-bar shapes). The grande is diatonic-major only
    # (requires_major), so these coarse half-bar roots only supply spelling
    # context; no accidental rides on them. cadence.bars == 3 is the grande today
    # (the only 3-bar template); a future 3-bar shape would generalise this.
    if cadence.bars == 3:
        h3: Fraction = start + bl / 2
        offset: int = cadence.bar - bar
        if offset == 2:        # bar 1: pre-dominant build (IV | ii)
            return [
                Proto(start=start, end=h3, local_key=key, root_degree=4,
                       force_dominant=False, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
                Proto(start=h3, end=end, local_key=key, root_degree=2,
                       force_dominant=False, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
            ]
        if offset == 1:        # bar 2: the dominant, held
            return [
                Proto(start=start, end=h3, local_key=key, root_degree=5,
                       force_dominant=True, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
                Proto(start=h3, end=end, local_key=key, root_degree=5,
                       force_dominant=True, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
            ]
        # offset 0: bar 3, the tonic (the dominant resolved at the barline), full bar
        return [
            Proto(start=start, end=h3, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            Proto(start=h3, end=end, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    # Full cadences (PAC/IAC/DC): approach bar PD | D, resolution D | T/vi.
    # The 2-bar full-cadence templates hold the dominant across the
    # barline (cadenza_composta bass deg 5 spans rel 0.5-1.5), resolving
    # on beat 3 of the resolution bar. The resolution bar's first half is
    # therefore still the (true) dominant: this is where the cantizans
    # leading tone sounds, so it must carry the dominant-function warrant
    # or spell_lines leaves it natural and the checker rejects the raise
    # (#0045). The two D half-slots across the barline are contiguous, so
    # the dominant reads as one held chord.
    half = start + bl / 2
    if not is_resolution:
        return [
            Proto(start=start, end=half, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            Proto(start=half, end=end, local_key=key, root_degree=5,
                   force_dominant=True, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]
    resolution_root: int = 6 if cadence.cadence_type == "DC" else 1
    # A minor-key Picardy final (the tenth close's third_quality drawn major, sec 7.4):
    # the resolution tonic is a MAJOR tonic triad so its raised third is spelled and
    # warranted. Only the tonic resolution (root 1) in a minor key. This slot IS the
    # raise on the driver path -- the cadence renderer adds no second one (#0387).
    picardy: bool = (
        cadence.third_quality == CADENCE_THIRD_MAJOR
        and resolution_root == 1
        and parse_key(key=key)[1] == "minor"
    )
    if picardy:
        # The Picardy tenth close lands the MAJOR tonic on the downbeat for the WHOLE
        # resolution bar (its leading tone sat in the approach bar), so BOTH halves are
        # the major tonic -- the raised third is warranted across the bar and the grid
        # matches the sounded tonic, rather than the composta-style held dominant that
        # would leave the downbeat C-sharp chromatic in the dominant half.
        return [
            Proto(start=start, end=half, local_key=key, root_degree=1, force_dominant=False,
                   secondary_target=None, numeral_override=None, is_dominant_prep=False,
                   picardy_third=True),
            Proto(start=half, end=end, local_key=key, root_degree=1, force_dominant=False,
                   secondary_target=None, numeral_override=None, is_dominant_prep=False,
                   picardy_third=True),
        ]
    return [
        Proto(start=start, end=half, local_key=key, root_degree=5,
               force_dominant=True, secondary_target=None,
               numeral_override=None, is_dominant_prep=False),
        Proto(start=half, end=end, local_key=key, root_degree=resolution_root,
               force_dominant=False, secondary_target=None,
               numeral_override=None, is_dominant_prep=False),
    ]
