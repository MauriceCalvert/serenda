"""The RANK vocabulary (prelude_voices.md S4.3): the named register seats of an N-voice texture, top down.

One home (A007) for the names every rank-keyed artefact, loader and census spells: the register hull artefact's
`ranks` list (`planner.register_rank_rows`), the S0 census tools (`tools/nvoice_rank.py` re-exports these), and the
figuration's outer ranks (the register frame's top and bass; the figuration's own rank-keyed seat targets moved
to Form data at the parts core's K4, `data/seat_targets/`). Declaration order is register order, so `names[0]` and
`names[-1]` are the outer pair at any N.
"""
RANK_TOP: str = "top"
RANK_MID: str = "mid"
RANK_BASS: str = "bass"
# voice count -> the ranks of that texture, top down; a count nothing has named is refused by its reader.
RANK_NAMES: dict[int, tuple[str, ...]] = {
    2: (RANK_TOP, RANK_BASS),
    3: (RANK_TOP, RANK_MID, RANK_BASS),
}
RANK_ORDERS: tuple[tuple[str, ...], ...] = tuple(RANK_NAMES[n] for n in sorted(RANK_NAMES))
