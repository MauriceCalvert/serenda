"""figure_memory_f7_echo -- F7, echo at N=2 owner changes (figure_memory.md sec 2.1 F7). Report only (C4).

The owner changes are F3's, i.e. texture_2v's (`figure_memory_f3_hand_carry.owner_changes`, held equal to the
committed clock.yaml by the same STOP check). At each one the parts census's own ruler,
`nvoice_parts_lead.handoff_marks`, marks the hand-off from the outgoing turn to the incoming one: `echo` (the
incoming part's first `echo_intervals` melodic intervals occur, semitone-exact, in the outgoing part's turn) is the
statistic; `entry`, `yield` and `cross` come with the same call and are staged beside it as context.

The ruler reads a census `PartsPiece`, built the census's way (`nvoice_parts_source.read_canonical`, then
`nvoice_parts_piece.build_piece`), one part per texture_2v RANK bound to that voice's actuator (a part named for its
rank; its body likewise, as `nvoice_parts_ours` names ours: the ruler reads no body). The built streams are asserted
to be texture_2v's voices and the bar clocks to agree, so both rulers read one movement. The census parameters are
`formations.yaml`'s; the registered ruler (`echo_intervals`, semitone-exact) is asserted to be theirs, never
substituted. The .139 prior (the N=3/4 keyboard baseline) is quoted beside the reading, never judged.
"""
from __future__ import annotations

from typing import Mapping

import nvoice_corpus as nc
from figure_memory_f3_hand_carry import OwnerChange, owner_changes, reproduced, texture_pieces
from figure_memory_item import Corpus, ItemCheck, ItemResult
from nvoice_formation import TOPOLOGY_BODIES, CensusParams
from nvoice_formation_load import FORMATIONS_FILE, load_formations
from nvoice_part_map import REVIEW_AUTO, MappedPart, PartMapEntry
from nvoice_parts_address import CANONICAL_DB, PartsAddress
from nvoice_parts_lead import MARK_ECHO, MARKS, Turn, handoff_marks
from nvoice_parts_piece import PartsPiece, build_piece
from nvoice_parts_source import read_canonical
from nvoice_rank import RANK_NAMES
from nvoice_settings import EPS
import texture_grammar_stats as st

NAME = "f7_echo"
_FORMATION = "texture_2v"   # the PartMapEntry's formation label: these parts are texture_2v's ranks, not a class
DEFINITIONS: dict[str, str] = {
    "owner change": "tools/research/figure_memory_f3_hand_carry.py owner_changes (tools/research/texture_grammar_clock.py:71-99)",
    "echo (and entry, yield, cross)": "tools/research/nvoice_parts_lead.py:74-90 (handoff_marks)",
    "parts piece": "tools/research/nvoice_parts_source.py:49-59 (read_canonical), tools/research/nvoice_parts_piece.py:104-122 (build_piece)",
    "echo share": "docs/Tier3_Design/figure_memory.md:267-271",
}


def ruler(registration: Mapping[str, object]) -> CensusParams:
    """The census's parameters, held to the registered ruler."""
    reg = registration["ruler"]
    params = load_formations(FORMATIONS_FILE).params
    assert reg["semitone_exact"] is True, f"{NAME}: handoff_marks compares intervals semitone-exact only; register true"
    assert params.echo_intervals == reg["echo_intervals"], (
        f"{NAME}: the registration's ruler reads {reg['echo_intervals']} intervals, the census's ({FORMATIONS_FILE}) "
        f"{params.echo_intervals}; the ruler is the census's, so the registration or formations.yaml is stale")
    return params


def parts_piece(corpus: Corpus, piece: nc.NVoicePiece) -> PartsPiece:
    """The census's reading of a texture_2v piece: one part per rank (module docstring)."""
    address = PartsAddress(CANONICAL_DB, piece.key, "")
    source = read_canonical(corpus.conn, address)
    names = RANK_NAMES[len(piece.voices)]
    parts = tuple(MappedPart(names[r], v.source, names[r], "", "", False) for r, v in enumerate(piece.voices))
    entry = PartMapEntry(address, _FORMATION, REVIEW_AUTO, parts, (), "", (), "")
    built = build_piece(entry, source.rows(), source.ppq, source.metre, source.metre_changes, source.composer,
                        TOPOLOGY_BODIES)
    assert_same_reading(built, piece)
    return built


def assert_same_reading(built: PartsPiece, piece: nc.NVoicePiece) -> None:
    """The census's piece reads texture_2v's voices, part for rank, on texture_2v's bar clock -- or neither ruler's
    bar index names the other's bar."""
    assert built.streams == piece.voices, (
        f"{piece.key.label}: the census's part streams are not texture_2v's voices in rank order; bind each part to "
        f"its rank's actuator ({[v.source for v in piece.voices]})")
    assert abs(built.bar_start(0)) < EPS and built.n_bars == piece.n_bars and all(
        abs(built.bar_len(b) - piece.bar_len) < EPS for b in range(built.n_bars)), (
        f"{piece.key.label}: the census's bar clock ({built.n_bars} bars from {built.bar_start(0)}) is not texture_2v's "
        f"({piece.n_bars} bars of {piece.bar_len} from 0): the two rulers would read different bars")


def marks_at(built: PartsPiece, change: OwnerChange, params: CensusParams) -> tuple[str, ...]:
    """The census ruler at one owner change: the outgoing turn handing off to the incoming one."""
    x, y = change.outgoing, change.incoming
    return handoff_marks(built, Turn(x.owner, x.start, x.start + x.length - 1),
                         Turn(y.owner, y.start, y.start + y.length - 1), params)


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    params = ruler(registration)
    name = registration["populations"]["read"]
    pieces, counts = texture_pieces(corpus, name)
    rows = []
    for piece in pieces:
        built = parts_piece(corpus, piece)
        names = RANK_NAMES[len(piece.voices)]
        rows += [{"movement": piece.key.as_triple(), "bar": c.incoming.start + 1, "incoming": names[c.incoming.owner],
                  "outgoing": names[c.outgoing.owner], "marks": list(marks_at(built, c, params))}
                 for c in owner_changes(piece)]
    tally = {k: sum(1 for r in rows if k in r["marks"]) for k in MARKS}
    echo = st.share(tally[MARK_ECHO], len(rows))
    prior = registration["prior"]
    summary = {"population": counts, "owner_changes": len(rows), "echo_intervals": params.echo_intervals,
               "echo": {"count": tally[MARK_ECHO], "share": echo},
               "marks": {k: {"count": v, "share": st.share(v, len(rows))} for k, v in tally.items()},
               "unmarked": sum(1 for r in rows if not r["marks"]),
               "prior": {"value": prior["value"], "referent": prior["referent"], "source": prior["source"]}}
    quoted = ItemCheck(label="echo share beside the prior (context, no band)", ok=True, stop=False,
                       detail=f"echo {echo} ({tally[MARK_ECHO]}/{len(rows)} owner changes) beside {prior['value']}, "
                              f"{prior['referent']}: quoted, never judged")
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows},
                      checks=(reproduced(name, pieces), quoted))
