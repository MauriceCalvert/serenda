"""The corpus-RANK vocabulary of the kept S0/S2 tools (prelude_voices.md S4.3; nvoice_parts.md S9.1 S42): the named
register ranks of an N-voice corpus texture, top down.

One home (A007) for the names the rank tools spell: the register-frame miners (`tools/research/mine_register_frame.py`,
`tools/research/mine_register_frame_ranks.py`), the S0 census tools (`tools/research/nvoice_rank.py` re-exports these,
`census_nvoice_seats.py`, `nvoice_finals_census.py`). The ENGINE reads none of it since the parts core's K7: the
register hull artefacts are keyed by ROW name (`planner.register_rank_rows`), the rows a formation's parts name
their homes by, and a miner writes each rank under its row (`ROW_OF_RANK`). Declaration order is register order,
so `names[0]` and `names[-1]` are the outer pair at any N.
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
# The artefact ROW a miner writes each rank under (nvoice_parts.md S10.6 item 70): the keyboard formations' part
# names, which their `artefact_row` homes read (`data/formations/keyboard_2.yaml`, `keyboard_3_rh.yaml`).
ROW_OF_RANK: dict[str, str] = {RANK_TOP: "upper", RANK_MID: "middle", RANK_BASS: "lower"}
