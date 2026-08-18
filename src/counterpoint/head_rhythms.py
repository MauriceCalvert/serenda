# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Head rhythms bound to the curated km-template catalogue (design S11.6 item 1).

The shape x free-rhythm product explodes (4^n = 290M full heads at 6 notes, S11.5);
the old SG never walked it -- it drew head rhythm from the small curated km-template
catalogue (data/rhetoric/km_rhythm_templates.yaml; the `running` family is corpus-mined
and frequency-ranked). The head is ABSTRACT (metre-free), so a template is admitted on
its durations alone: every note in the window's legal set and the note count within the
head band. The catalogue is the only rhythm source -- finite, abstract, mined.
"""

from fractions import Fraction

from theory.rhythm_km_templates import km_template_catalogue

from counterpoint.duration_window import DurationWindow
from counterpoint.head import HEAD_MAX_NOTES, HEAD_MIN_NOTES


def head_rhythms(window: DurationWindow) -> dict[int, list[tuple[Fraction, ...]]]:
    """Per note count, the window-legal template rhythms, in catalogue order
    (frequency-ranked for the mined `running` family), deduped across archetypes.

    Empty per-count lists are absent (a count with no admissible rhythm generates no
    heads); the whole map must be non-empty -- an empty catalogue-window intersection
    means the window excludes every mined head rhythm, which is a frame bug."""
    legal: frozenset[Fraction] = frozenset(window.legal_durations)
    out: dict[int, list[tuple[Fraction, ...]]] = {}
    seen: set[tuple[Fraction, ...]] = set()
    for patterns in km_template_catalogue().values():
        for pat in patterns:
            rhythm: tuple[Fraction, ...] = tuple(pat)
            if rhythm in seen:
                continue
            seen.add(rhythm)
            if not HEAD_MIN_NOTES <= len(rhythm) <= HEAD_MAX_NOTES:
                continue
            if any(d not in legal for d in rhythm):
                continue
            out.setdefault(len(rhythm), []).append(rhythm)
    assert out, (
        f"no km-template rhythm survives the duration window "
        f"(legal {sorted(legal)}) in the {HEAD_MIN_NOTES}-{HEAD_MAX_NOTES}-note band; "
        f"the window excludes every mined head rhythm -- widen the window or author "
        f"a template inside it"
    )
    return out
