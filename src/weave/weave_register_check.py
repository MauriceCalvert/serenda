# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Register-plan perforation check: the lines whose composed excursion pierces the arch in EVERY
voice (the operator's "warn on huge excursions that perforate apexes" ruling, 2026-08-31).

The register plan gives each voice a dramaturgic APEX -- the top note the arch reaches there. A line
normally seats UNDER its voice's apex; a line with a huge composed head-body span (a countersubject
whose head is a tenth above its body, load-bearing counterpoint that no octave seat can compact)
cannot: in every voice it can sound, its best apex-fitting seat still pokes above the apex. That is
a PERFORATION -- the line sounds above the arch wherever it is deployed, no seat or voice choice
avoids it. It is NOT a fault (the overshoots are accepted, ruling 2026-08-31); it is a WARNING the
operator sees when he chooses such a subject, so piercing the register drama's ceiling is his
informed choice, not a silent surprise.
"""
from dataclasses import dataclass

from weave.weave_complex import WeaveComplex
from weave.weave_apex_excursion import min_apex_excursion
from weave.weave_place import seatable

# A line whose best seat pokes even ONE semitone above the apex in every voice cannot be placed under
# the arch anywhere -- that is the perforation. Below this a voice still fits it under its apex and
# the deployment can choose that voice, so it is not flagged.
MIN_APEX_PERFORATION: int = 1


@dataclass(frozen=True)
class Perforation:
    """One line that perforates the register plan: ``line`` pokes ``excess`` semitones above the
    apex even in ``voice`` -- its best-fitting register position, so no seat avoids it."""
    line: str
    voice: int
    excess: int


def apex_perforations(*, cx: WeaveComplex, apex: dict[int, int]) -> list[Perforation]:
    """The lines that perforate the arch in EVERY voice. For each line, walk the voices it can seat
    in, take the minimal top-excursion above that voice's apex (its best register position); a line
    whose minimum is at least ``MIN_APEX_PERFORATION`` cannot sound under the arch anywhere. Ordered
    by descending excess (the worst perforation first). Report-only -- the caller warns."""
    out: list[Perforation] = []
    for line in cx.lines:
        best: Perforation | None = None
        for voice in cx.parts.order:
            if not seatable(line=line, key=cx.key, level=0, band=cx.compass[voice]):
                continue
            excess: int = min_apex_excursion(line=line, key=cx.key, level=0,
                                             compass=cx.compass[voice], apex=apex[voice])
            if best is None or excess < best.excess:
                best = Perforation(line=line.name, voice=voice, excess=excess)
        if best is not None and best.excess >= MIN_APEX_PERFORATION:
            out.append(best)
    out.sort(key=lambda p: -p.excess)
    return out
