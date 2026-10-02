# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Register-arch admissibility of a DCP subject row -- the Tier-1 register gate.

``register_admits(row, binding, key, metre)`` returns the reasons a committed
subject row PERFORATES the consort's register arch in every voice (empty = admitted),
computed WITHOUT composing. A line PERFORATES when its best apex-fitting seat still pokes
above the voice apex in EVERY voice it can sound in (``weave_register_check.apex_perforations``):
it will sound above the register plan wherever the imitative scheme deploys it, and no seat
or voice choice avoids it -- a composed head-body span too wide for the arch (a countersubject
whose head is an octave-plus above its body, the load-bearing invertible-counterpoint voicing
no octave seat can compact). The subject source skips such rows BEFORE the seed draw (operator
ruling 2026-08-31), so a blind seed never lands on a subject that will screech above the arch.

A PINNED ``subject_stem`` BYPASSES this gate (it never reaches the pool filter): the reference
anchors carry deliberate wide countersubjects, and pinning one is the operator's informed choice
-- exactly the case the ``weave_realise`` perforation WARNING is left to report. The gate only
narrows the RANDOM draw.

Shares ONE definition with the deployed warning so the two can never disagree: it builds the
SAME ``Scoring`` the driver resolves for the consort (``scoring_from_formation`` over the consort's
formation binding, so a part on one keyboard hand scores as that hand), the SAME register
(``weave_register.register_dicts``) and parts (``weave_parts``), the SAME per-voice apex
(``arc_planner.voice_register_apex`` clamped by ``weave_register.planned_apex``) and the SAME
perforation reader (``apex_perforations``). Key-exact: the excursion is absolute-MIDI and
octave-grid dependent (a key shift is not a whole number of octaves), so the row is realised in the
brief's HOME KEY -- the key ``weave_realise`` computes the warning in -- never a mode tonic.

NECESSARY-and-here-SUFFICIENT for the arch (unlike ``subject_source_admits``, which is a compass
necessary condition): a row this gate admits has, for every line, at least one voice that seats the
whole line under its apex; the deployment still chooses the voice by the imitative scheme, but no
line is arch-unplaceable everywhere.

A formation that DRAWS its parts' homes (`bound` / `mined`, T1d.1) is gated by the two-end rule
(nvoice_parts.md S3.4): the gate is seed-blind and memoised per binding, so it builds the complex at the
LOW and at the HIGH end of every drawn part's bound (`planner.part_home_draw.bound_end_homes`) and admits a
row only where both ends admit it -- sufficient for every draw. Every shipped binding draws none and is
gated once, as before.
"""
from fractions import Fraction
from functools import lru_cache

from common.constants_formation import HOME_KINDS_DRAWN
from common.domain_formation_binding import FormationBinding
from driver_scoring import scoring_from_formation
from planner.arc_planner import voice_register_apex
from planner.part_home_draw import bound_end_homes
from weave.weave_complex import Band, WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_parts import WeaveParts, weave_parts
from weave.weave_register import planned_apex, register_dicts
from weave.weave_register_check import apex_perforations

# The subject/counter-subject lines a row carries, as
# (weave name, degrees-key, durations-key, pitch-levels-key). A 2-voice row carries no
# cs2; an absent line is skipped. The names match ``weave_complex._NAMES`` so a reported
# perforation names the line the weaver knows it by.
_LINES: tuple[tuple[str, str, str, str], ...] = (
    ("S", "subject_degrees", "subject_durations", "subject_pitch_levels"),
    ("CS1", "cs_degrees", "cs_durations", "cs_pitch_levels"),
    ("CS2", "cs2_degrees", "cs2_durations", "cs2_pitch_levels"),
)


def _ends(binding: FormationBinding) -> tuple[bool, ...]:
    """The bound ends the gate reads: both (low, high) for a formation that draws a home, else the one frame."""
    drawn = any(p.home.kind in HOME_KINDS_DRAWN for p in binding.formation.parts)
    return (False, True) if drawn else (False,)


@lru_cache(maxsize=None)
def _register_frame(
    binding: FormationBinding, high: bool,
) -> tuple[dict[int, Band], dict[int, Band], dict[int, int], dict[int, int], WeaveParts]:
    """The consort's per-voice ``(compass, bands, centres, register_apex)`` and its ``parts`` --
    the register plan the arch gate reads. Built from the SAME ``Scoring`` the driver resolves for
    this binding: the register through ``weave_register.register_dicts`` (the one definition the
    weave seats by), the parts through ``weave_parts``, and the SAME ``voice_register_apex`` the
    arc planner uses, so the gate's apex equals the deployed apex. Memoised (the binding is frozen,
    hashable data): the pool filter reads the same consort for every row of a draw. *high* picks the bound
    end a drawn home sits at (module docstring); a binding that draws none ignores it."""
    scoring = scoring_from_formation(binding)
    voices: tuple[int, ...] = tuple(sorted(scoring.assignments))
    homes = bound_end_homes(scoring=scoring, high=high) if len(_ends(binding)) > 1 else None
    compass, bands, centres = register_dicts(scoring=scoring, voices=voices, homes=homes)
    register_apex: dict[int, int] = {
        v: voice_register_apex(scoring.assignments[v]) for v in voices
    }
    parts: WeaveParts = weave_parts(scoring)
    return compass, bands, centres, register_apex, parts


def _lines_of(row: dict) -> tuple[WeaveLine, ...]:
    """The row's present lines as ``WeaveLine``s (register-free material), in S, CS1, CS2
    order. Durations are the fraction strings the manifest stores ('1/4')."""
    out: list[WeaveLine] = []
    for name, deg_key, dur_key, lvl_key in _LINES:
        if deg_key not in row:
            continue
        out.append(WeaveLine(
            degrees=tuple(row[deg_key]),
            durations=tuple(Fraction(d) for d in row[dur_key]),
            pitch_levels=tuple(row[lvl_key]),
            name=name,
        ))
    return tuple(out)


def register_admits(
    *, row: dict, binding: FormationBinding, key: str, metre: tuple[int, int],
) -> list[str]:
    """Reasons *row* perforates the register arch of the consort *binding* scores (empty =
    admitted). Realise the row's lines in the brief's home *key*, seat them under the consort's
    per-voice apex, and report every line whose best seat pokes above the apex in EVERY voice
    (``apex_perforations``) -- the arch-unplaceable lines a blind draw must skip."""
    assert binding.instruments, "register_admits needs a consort binding naming its voices"
    reasons: list[str] = []
    for high in _ends(binding):
        compass, bands, centres, register_apex, parts = _register_frame(binding, high)
        cx = WeaveComplex(
            lines=_lines_of(row), key=key, metre=metre,
            compass=compass, bands=bands, centres=centres, parts=parts,
        )
        apex: dict[int, int] = planned_apex(cx=cx, register_apex=register_apex)
        reasons += [
            reason for reason in (
                f"{p.line} perforates the register arch by +{p.excess}st in every voice "
                f"(best register position v{p.voice})"
                for p in apex_perforations(cx=cx, apex=apex))
            if reason not in reasons]
    return reasons
