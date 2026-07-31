"""Shared IO for a discovery pass's two artefacts: the discovery JSON and the decorated `.txt` set.

One home (L017) for the reads the figure-recipe miner and the DETECT evaluator both need. IO
shell (A008); the callers' cores stay pure.

**Both paths are CALLER ARGUMENTS.** They used to be resolved from a work-set NAME against
`analysis/discovery/<workset>/` inside this package, but those committed trees were deleted with
the corpus rebuild -- their piece ids addressed the retired `bach.db`, so the corpus-provenance
gate refused them outright. A package-relative default would now name a path that can never
exist, which is a silent trap rather than a convenience (L021).
"""
from __future__ import annotations

import json
from pathlib import Path

from analysis.device.decorated_read import DecoratedPiece, parse
from analysis.io.corpus_provenance import CorpusStamp, from_json, to_json

# What to run when either artefact is missing. Named in both asserts so the message carries the
# fix rather than only the symptom.
_REGENERATE = ("`python tools/analysis/analyse.py --name <label> [--catalog BWV --numbers ...]` "
               "DETECTs a slice of canonical.db and writes "
               "src/analysis/runs/<label>/detected_raw.json (the same schema)")


def load_decorated(decorated_dir: Path) -> dict:
    """{piece_id: DecoratedPiece} parsed from every decorated `.txt` in `decorated_dir`."""
    assert decorated_dir.is_dir(), (
        f"no decorated-piece directory at {decorated_dir}. The committed "
        f"analysis/discovery/<workset>/decorated/ sets were deleted with the corpus rebuild "
        f"(bach.db ids). Decorate a slice against canonical.db "
        f"(tools/analysis/device_probe_cli.py) and pass the directory holding the .txt files.")
    files = sorted(decorated_dir.glob("*.txt"))
    assert files, (
        f"{decorated_dir} holds no *.txt decorated pieces. An empty set mines nothing while "
        f"reporting success; point --decorated at the directory the decorate pass wrote.")
    decos: dict = {}
    for f in files:
        deco = parse(f.read_text(encoding="utf-8"))
        decos[deco.piece_id] = deco
    return decos


def write_discovery(discovery: Path, *, pieces: list, stamp: CorpusStamp) -> None:
    """Write a discovery STAMPED with the corpus its ids came from (SPEC section 13).

    The ids in this file are movement ids, and movement ids are assigned by the build. An
    UNSTAMPED discovery read against a later corpus does not fail -- its ids are all present,
    pointing at different music -- so the stamp is what makes the mismatch detectable at all.
    Measured 2026-08-01: the committed grammar members span 45..1877 and `vMovement` spans
    1..1976, so every stale id resolves. That is a wrong answer, not an error (#0204).
    """
    payload = {"corpus": to_json(stamp), "pieces": pieces}
    discovery.write_text(json.dumps(payload, indent=1), encoding="utf-8")


def read_discovery(discovery: Path) -> tuple[CorpusStamp | None, list]:
    """`(stamp, pieces)` from a discovery JSON. A BARE LIST is the legacy shape and yields a
    `None` stamp -- deliberately, so an unstamped artefact fails at the provenance GATE, which
    names the problem, rather than at a KeyError here, which does not."""
    assert discovery.is_file(), (
        f"discovery JSON not found: {discovery}. The committed "
        f"analysis/discovery/<workset>/discovery_raw.json files were deleted with the corpus "
        f"rebuild -- their piece ids addressed the retired bach.db and the corpus-provenance "
        f"gate refuses them. Regenerate one against canonical.db: {_REGENERATE}.")
    raw = json.loads(discovery.read_text(encoding="utf-8"))
    stamp = (None if isinstance(raw, list)
         else from_json(raw["corpus"], source=str(discovery)))
    pieces = raw if isinstance(raw, list) else raw["pieces"]
    assert pieces, (
        f"{discovery} holds no pieces. An empty discovery evaluates nothing while reporting "
        f"success; re-run the pass that wrote it.")
    return stamp, pieces


def load_discovery(discovery: Path) -> list:
    """The discovery pieces alone, for a caller that has already gated the stamp."""
    return read_discovery(discovery)[1]
