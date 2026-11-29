"""F7, echo at N=2 owner changes (figure_memory.md sec 2.1): the census ruler laid on texture_2v's owner changes,
through the census's own piece -- each shown REFUSING what it must refuse (E007).

No corpus: a piece is built twice from one set of hand-written notes, on texture_2v's path (`stream_of` +
`_assemble`) and on the census's (`read_canonical` stubbed with a `SourceMovement` of the same rows), exactly as
`parts_piece` builds it off canonical.db.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Sequence

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f3_hand_carry as f3           # noqa: E402
import figure_memory_f7_echo as f7                 # noqa: E402
import nvoice_corpus as nc                         # noqa: E402
import texture_grammar_clock as clk                # noqa: E402
from figure_memory_item import Corpus, ItemCheck, ItemResult   # noqa: E402
from nvoice_formation import TOPOLOGY_BODIES       # noqa: E402
from nvoice_part_map import REVIEW_AUTO, MappedPart, PartMapEntry   # noqa: E402
from nvoice_parts_address import CANONICAL_DB, PartsAddress        # noqa: E402
from nvoice_parts_piece import PartsPiece, build_piece              # noqa: E402
from nvoice_parts_source import SourceMovement                      # noqa: E402

PPQ = 480
WHOLE = 4 * PPQ
KEY = nc.MovementKey("BWV", "9003", 1)
FIGURE = [72, 74, 76, 77, 79, 77, 76, 74] * 2          # intervals 2, 2, 1, 2, -2, -1, -2, -2, ...
ECHOED = [48, 50, 52, 53, 55, 53, 52, 50] * 2          # opens 2, 2, 1, 2: in the figure
FRESH = [48, 47, 45, 44, 42, 44, 45, 47] * 2           # opens -1, -2, -1, -2: nowhere in the figure
HELD_TOP, HELD_BASS = [84], [36]
RULER = {"source": "tools/research/nvoice_parts_lead.handoff_marks", "echo_intervals": 4, "semitone_exact": True}


def rows(bars: Sequence[Sequence[int]]) -> list[nc.TickNote]:
    """Each bar sixteen sixteenths (sixteen pitches), one whole note (one pitch), or a rest (none); 4/4."""
    out = []
    for b, pitches in enumerate(bars):
        step = 1 / len(pitches) if pitches else 1.0
        out += [nc.TickNote(b + i * step, round((b + i * step) * WHOLE), round((b + (i + 1) * step) * WHOLE), p, b + 1)
                for i, p in enumerate(pitches)]
    return out


def two_voices(top: Sequence[Sequence[int]], bass: Sequence[Sequence[int]]) -> tuple[nc.NVoicePiece, SourceMovement]:
    """(texture_2v's piece, the census source of the same notes): actuator 1 the top, 2 the bass."""
    by_actuator = {1: tuple(rows(top)), 2: tuple(rows(bass))}
    streams = [nc.stream_of(o, list(r), PPQ) for o, r in by_actuator.items()]
    piece, _, _ = nc._assemble(KEY, 0, nc.FAMILY_STREAMS, (4, 4), streams)
    source = SourceMovement(PartsAddress(CANONICAL_DB, KEY, ""), "Bach", (4, 4), (), PPQ, tuple(by_actuator.items()),
                            {}, "", {})
    return piece, source


def census(monkeypatch: pytest.MonkeyPatch, piece: nc.NVoicePiece, source: SourceMovement) -> PartsPiece:
    monkeypatch.setattr(f7, "read_canonical", lambda conn, address: source)
    return f7.parts_piece(Corpus(sqlite3.connect(":memory:"), ":memory:", {}), piece)


def check_ruler_is_the_census_parameters() -> None:
    assert f7.ruler({"ruler": RULER}).echo_intervals == 4


@pytest.mark.parametrize("field,value,match", [("echo_intervals", 3, "stale"), ("semitone_exact", False, "semitone")])
def check_ruler_refuses_a_registration_that_is_not_the_census_ruler(field: str, value: object, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        f7.ruler({"ruler": {**RULER, field: value}})


@pytest.mark.parametrize("incoming,echoed", [(ECHOED, True), (FRESH, False)], ids=["echo", "fresh"])
def check_marks_at_an_owner_change(monkeypatch: pytest.MonkeyPatch, incoming: list[int], echoed: bool) -> None:
    piece, source = two_voices([FIGURE, FIGURE, HELD_TOP], [HELD_BASS, HELD_BASS, incoming])
    (change,) = f3.owner_changes(piece)
    assert (change.outgoing.owner, change.incoming.owner, change.incoming.start) == (0, 1, 2)
    marks = f7.marks_at(census(monkeypatch, piece, source), change, f7.ruler({"ruler": RULER}))
    assert ("echo" in marks) == echoed and "yield" in marks, marks


def check_marks_at_refuses_an_echo_from_outside_the_outgoing_turn(monkeypatch: pytest.MonkeyPatch) -> None:
    """The ruler reads the outgoing TURN: the figure in bar 1 echoes only if the turn starts there."""
    piece, source = two_voices([FIGURE, [79] * 16, HELD_TOP], [HELD_BASS, HELD_BASS, ECHOED])
    built, params = census(monkeypatch, piece, source), f7.ruler({"ruler": RULER})
    (change,) = f3.owner_changes(piece)
    late = f3.OwnerChange(outgoing=clk.Turn(0, 1, 1), incoming=change.incoming)
    assert "echo" in f7.marks_at(built, change, params) and "echo" not in f7.marks_at(built, late, params)


def check_parts_piece_refuses_a_count_in_bar(monkeypatch: pytest.MonkeyPatch) -> None:
    """The census drops a bar no part sounds in; texture_2v counts it -- the two bar indices would disagree."""
    piece, source = two_voices([[], FIGURE, HELD_TOP], [[], HELD_BASS, ECHOED])
    with pytest.raises(AssertionError, match="bar clock"):
        census(monkeypatch, piece, source)


def check_same_reading_refuses_parts_bound_to_the_wrong_rank() -> None:
    piece, source = two_voices([FIGURE, FIGURE, HELD_TOP], [HELD_BASS, HELD_BASS, ECHOED])
    swapped = tuple(MappedPart(n, a, n, "", "", False) for n, a in (("top", 2), ("bass", 1)))
    entry = PartMapEntry(source.address, "texture_2v", REVIEW_AUTO, swapped, (), "", (), "")
    built = build_piece(entry, source.rows(), PPQ, (4, 4), (), "Bach", TOPOLOGY_BODIES)
    with pytest.raises(AssertionError, match="rank order"):
        f7.assert_same_reading(built, piece)


def check_measure_stages_plain_yaml(monkeypatch: pytest.MonkeyPatch) -> None:
    piece, source = two_voices([FIGURE, FIGURE, HELD_TOP], [HELD_BASS, HELD_BASS, ECHOED])
    counts = {"members": 1, "read": 1, "refusing": [], "refused": []}
    monkeypatch.setattr(f7, "texture_pieces", lambda corpus, name: ((piece,), counts))
    monkeypatch.setattr(f7, "reproduced", lambda name, pieces: ItemCheck("r", True, "stub", True))
    monkeypatch.setattr(f7, "read_canonical", lambda conn, address: source)
    registration = {"populations": {"read": "prel2fig"}, "ruler": RULER,
                    "prior": {"source": "census.yaml:8171", "referent": "the N=3/4 baseline", "value": 0.139, "band": None}}
    result = f7.measure(corpus=Corpus(sqlite3.connect(":memory:"), ":memory:", {}), registration=registration)
    assert isinstance(result, ItemResult)
    assert result.artefact["summary"]["echo"] == {"count": 1, "share": 1.0}
    assert not result.checks[1].stop and "0.139" in result.checks[1].detail
    text = yaml.safe_dump(result.artefact, sort_keys=False)
    assert "&id" not in text and yaml.safe_load(text) == result.artefact
