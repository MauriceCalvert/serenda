"""The woven development's ROUTE LENGTH, a condition of its conditioned draw (data/mined/_readme.md, the 2026-10-09
re-mine; data/genres/fugue4.yaml, its OPEN note).

The development draw (`planner.development_draw`) is already CONDITIONED: it re-draws its walk until six conditions
hold. The route it walks over -- how many development keys the journey visits -- is drawn earlier, at brief time,
by a length prior (`imitative.imitative_journey`: the full three-key route 0.30, the one-shorter route 0.70), blind
to the body the development will have. Under the inventions' measured station shares (S4's key areas: a longer
exposition and return) a woven body cannot always seat three development keys: the walk needs 6-7 bars in ONE key
for an exchange panel or the far point's pile, a minimum never shrunk (L021). Measured, seeds 1-16 of the four woven
genres: 9 of 24 three-key routes refuse every subject, none of 40 two-key routes does, and each of the nine plans on
its two-key route.

So the route length joins the draw's conditions, ranked as the prior ranks it: the drawn route when the development
seats it, else the one-shorter route of the SAME prior -- the best-ranked route the development can seat, a ranked
search's answer, never a substitute construction. It applies to a DRAWN full-length route only: a route the brief
pins (`development_keys:`) is the brief's, and a drawn two-key route the development cannot seat is refused as before.
The shorter route is a `development_keys:` pin on the brief, so the `.brief` the compose writes records it and a
recompose reproduces it (D003).
"""
from __future__ import annotations

from common.domain import ResolvedBrief
from imitative.imitative_journey import ROUTE_LENGTHS

# The labels an imitative journey carries besides its development: the two exposition labels (tonic and dominant,
# or the tonic twice) and the closing tonic (`composition_model.imitative.ImitativeModel.journey_labels`).
_FRAME_LABELS: int = 3
_FULL_ROUTE: int = max(ROUTE_LENGTHS)


def drawn_development_keys(brief: ResolvedBrief) -> int:
    """How many development keys the brief's journey visits."""
    keys: int = len(brief.subject_key_path) - _FRAME_LABELS
    assert keys >= 1, (
        f"the journey {brief.subject_key_path} holds no development key; an imitative journey is the exposition's two "
        f"labels, at least one development key and the closing tonic")
    return keys


def shorter_route(*, brief_dict: dict, brief: ResolvedBrief) -> dict | None:
    """The brief pinning the one-shorter development route, when the development cannot seat the DRAWN full route;
    None when the route is pinned or already shorter (module docstring)."""
    if brief.woven_idioms.development_keys or drawn_development_keys(brief) != _FULL_ROUTE:
        return None
    return {**brief_dict, "development_keys": _FULL_ROUTE - 1}
