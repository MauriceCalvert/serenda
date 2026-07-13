"""Realisation bodies for the material verbs STATE/SPIN/SWAP (build step 9).

All three spin the drawn mined cell over the phase's harmonic stations, so they
share ONE body -- the verbs differ only by the phase data: STATE carries the
tonic-prolongation stations soprano-led, SPIN the descending-fifths stations
soprano-led, SWAP the same stations BASS-led (the carrier-swap). The surface is
the bound cell (cell-derived-surface, doc SS1), never an arpeggiator. Registered
into the verb-body registry at import (the composition_model MODELS pattern).
"""
from common.constants_figuration import VALID_FIGURE_FAMILIES
from common.domain import FigurationSpec, GestureCell

from baroque_grammar.phase import Phase
from baroque_grammar.verb_contract import register_body
from baroque_grammar.verb_name import Verb

_SPUN_FAMILY = "spun_gesture"
assert _SPUN_FAMILY in VALID_FIGURE_FAMILIES, f"{_SPUN_FAMILY!r} is not a known figure family"
_LEAD_VOICE = 0


def _tiled(*, stations: tuple[int, ...], bars: int) -> tuple[int, ...]:
    """Tile the station pattern to one root degree per bar (matches prelude_arch)."""
    return tuple(stations[i % len(stations)] for i in range(bars))


def _spun_body(
    *, phase: Phase, start_bar: int, bars: int, from_key: str, cell: GestureCell,
) -> FigurationSpec:
    """Build a spun_gesture span carrying the bound cell over the phase's stations."""
    stations = phase.get(key="stations")
    lead_role = phase.get(key="lead_role")
    assert stations is not None and lead_role is not None, (
        f"phase {phase.id!r} lacks stations/lead_role for a spun body")
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=_LEAD_VOICE,
        progression=_tiled(stations=stations, bars=bars), figure_family=_SPUN_FAMILY,
        lead_role=lead_role, spun_cell=cell)


register_body(verb=Verb.STATE, body=_spun_body)
register_body(verb=Verb.SPIN, body=_spun_body)
register_body(verb=Verb.SWAP, body=_spun_body)
