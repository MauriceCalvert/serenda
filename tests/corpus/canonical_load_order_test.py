"""Falsifiable test: sources load by ROOT RANK, never by how a root's path is spelled.

Ids are minted in load order. Sorting absolute paths put a DCML root spelled `D:` before an `E:`
played roster and one spelled `d:` after it, so the case of a drive letter renumbered every
played movement (dcml_programme.md S4, found comparing the rehearsal and main builds).
"""
from __future__ import annotations

from corpus.tools.canonical.load_pass import _load_order
from corpus.tools.canonical.source_roots import COMMITTED_TOKEN

_COMMITTED = COMMITTED_TOKEN + "bwv1001_01.mid"
_PLAYED = ["E:/Music/midi/Bach/Prelude in C_BWV846.mid", "E:/Music/midi/Bach/bwv806a.mid"]


def _order(dcml_drive: str) -> list[str]:
    dcml = [f"{dcml_drive}/downloads/serenda/sources/dcml/canonical/dcml_bwv0806_01.mid"]
    return sorted([*dcml, *reversed(_PLAYED), _COMMITTED], key=_load_order)


def check_committed_then_played_then_dcml_whatever_the_drive_case() -> None:
    for drive in ("D:", "d:"):
        order = _order(drive)
        assert order[0] == _COMMITTED
        assert order[1:3] == sorted(_PLAYED)
        assert order[3].startswith(drive) and "dcml_" in order[3]
    assert [p.lower() for p in _order("D:")] == [p.lower() for p in _order("d:")]
