"""The register RANK vocabulary: what the voices of an N-voice texture are called, top down.

A rank is a REGISTER position among N voices, not an actuator: `tActuator.ordinal` is MIDI order and
never register (CLAUDE.md), so rank is measured (`nvoice_piece` ranks by duration-weighted bar median)
and then named here.

ONE home (A007). Three S0 modules spelled this table independently -- `register_frame_ranks_load`
as `RANK_ORDERS`, and `texture_grammar_clock` and `mine_sequence_trio` as character-identical
`RANK_NAMES` dicts -- so a fourth rank could have been added to one and not the others, and the
staged tables keyed by these names would then have disagreed about what "mid" meant.

It stays CODE, with the five bar-role tokens and for the same reason: every reader switches on these
names, and the staged artefacts are keyed by them, so a YAML re-spelling could only drift. What is
DATA is which movements are read and by what criteria (`data/selection/`).

N=4 IS DELIBERATELY ABSENT. Bach's four-line textures are measured (the `lines` family, `trusted4`),
but no measurement has yet said what the two inner ranks are called or how they are told apart, and
inventing a pair of names here would put an unmeasured vocabulary into every table keyed by it. The
S5 four-voice stage adds the row when it has the measurement; until then `rank_names` refuses N=4 by
saying so, rather than returning something plausible.
"""
from __future__ import annotations

from typing import Mapping

RANK_TOP = "top"
RANK_MID = "mid"
RANK_BASS = "bass"
# voice count -> the ranks of that texture, TOP DOWN. Declaration order is the register order, which
# is what lets a reader take `names[0]` and `names[-1]` as the outer pair at any N.
RANK_NAMES: Mapping[int, tuple[str, ...]] = {
    2: (RANK_TOP, RANK_BASS),
    3: (RANK_TOP, RANK_MID, RANK_BASS),
}
RANK_ORDERS: tuple[tuple[str, ...], ...] = tuple(RANK_NAMES[n] for n in sorted(RANK_NAMES))


def rank_names(voices: int) -> tuple[str, ...]:
    """The ranks of an N-voice texture, top down. Refuses a voice count nothing has named."""
    assert voices in RANK_NAMES, (
        f"no rank vocabulary for {voices} voices; named: {sorted(RANK_NAMES)}. The inner ranks of a "
        f"four-line texture are unmeasured -- name them in `nvoice_rank` when a measurement says what "
        f"they are, never here at the call site")
    return RANK_NAMES[voices]


def outer_pair(names: tuple[str, ...]) -> tuple[str, str]:
    """The outer ranks of a texture, whatever its voice count."""
    assert len(names) >= 2, f"an outer pair needs at least two ranks, got {names}"
    return names[0], names[-1]
