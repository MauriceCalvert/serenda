"""Idiom -> figure-family routing on the figuration Form (IDIOM_FIGURE_FAMILY,
src/brief/brief_resolver_genre.py::_resolve_figure_family) plus the figuration-Form
idiom legality (data/taxonomy/legality.yaml, resolved by vector_resolver).

The built figure idioms map to a family; a legal-but-unbuilt idiom
(dialogue / batterie) is a HARD, named error -- never a silent fall-through to
arpeggio. These fixtures ship WITH the pedal/chordal/suspension wiring: the
reject case (an unbuilt idiom must still throw) is the falsifiable guard.
"""

from pathlib import Path

import pytest

from brief.brief_resolver_genre import _resolve_figure_family
from brief.vector_resolver import resolve_vectors
from composition_model import get_model
from driver_scoring import GENRES_DIR


def _family(idiom: str) -> str:
    """The figure family the figuration Form derives for *idiom*."""
    return _resolve_figure_family(
        merged={"idiom": idiom}, model=get_model("figuration"),
    )


def check_built_idioms_map_to_their_families() -> None:
    """Every built figure idiom resolves to its family; pedal and chordal are the
    newly wired pair. Falsifiable: a missing IDIOM_FIGURE_FAMILY entry would raise
    instead of returning the family."""
    assert _family("pedal") == "pedal"
    assert _family("chordal") == "chordal"
    assert _family("broken_chord") == "arpeggio"
    assert _family("scalar") == "scalar"
    assert _family("bariolage") == "bariolage"
    assert _family("suspension_chain") == "suspension"


def check_unbuilt_idiom_is_a_hard_error() -> None:
    """A legal-but-unbuilt figuration idiom has NO figure realisation, so deriving
    its family throws (obvious-default-or-throw, never a silent arpeggio). This is
    the falsifiable reject fixture: were pedal/chordal wired by widening the map to
    swallow everything, this would stop raising."""
    for idiom in ("dialogue", "batterie"):
        with pytest.raises(ValueError, match="no figure realisation"):
            _family(idiom)


def check_chordal_is_now_legal_on_figuration() -> None:
    """chordal is admitted on the figuration Form (legality widened for the
    audition), so a prelude may pin `idiom: chordal`. Falsifiable: before the
    legality edit this raised 'illegal for Form figuration'."""
    v = resolve_vectors(
        brief={"occasion": "prelude", "form": "figuration",
               "idiom": "chordal", "seed": 1},
        genres_dir=Path(GENRES_DIR),
    )
    assert v.idiom == "chordal"
    assert v.form == "figuration"


def check_pedal_genre_resolves_to_the_pedal_idiom() -> None:
    """The `pedal` genre preset pins the pedal idiom on the figuration Form.
    Falsifiable: a mis-declared preset triple would resolve to another idiom."""
    v = resolve_vectors(
        brief={"genre": "pedal", "seed": 1}, genres_dir=Path(GENRES_DIR),
    )
    assert (v.occasion, v.form, v.idiom) == ("prelude", "figuration", "pedal")
