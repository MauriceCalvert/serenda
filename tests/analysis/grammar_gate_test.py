"""Falsifiable tests for the gate on the DEVICE-SCHEDULE GRAMMAR PRODUCER (#0201, #0204).

`piece_membership_test.py` covers the gate itself (`assert_pieces_present`); this covers the
one producer that writes a COMMITTED artefact through it -- `extract_type_grammars`, whose
output `data/grammars/device_schedule/*.yaml` composition then runs on. The distinction is
the reason for the split: a gate that is right and a producer that does not call it are
different defects, and #0204 is the second kind. The committed grammars carry ids 45..1877
with no stamp while `vMovement` spans 1..1976, so every stale id RESOLVES -- a wrong answer,
not an error, and only the identity half can see it.

Every check is synthetic (no corpus DB), so they run everywhere rather than skipping.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from analysis.device.discovery_io import write_discovery
from analysis.device.extract_type_grammars import build_grammar
from analysis.io.corpus_provenance import stamp_of
from analysis.io.corpus_reader import open_ro
from tests.analysis.provenance_fixture import make_canonical, make_legacy

_PIECE: dict = {"piece_id": 1, "mode": "major",
                "devices": [{"name": "D.imitate", "bars": "1-4"}]}
# The COMPOSER's half of the mine, which the CLI reads from base_recipes.yaml and the model's
# reserved opening head and hands down (nothing under src/analysis imports either). A literal
# here keeps these gate fixtures off the composer's import graph, and the values cannot affect
# them: every gate below fires before a span is mined.
_BASE_SPANS: dict[str, int] = {
    "D.imitate": 4, "D.trade": 4, "D.modulate": 4, "D.sequence.down": 6,
    "D.sequence.up": 6, "D.pedal": 3, "D.solo": 6, "D.close": 2}


def _build(**kw):
    """`build_grammar` with the composer-supplied arguments filled in."""
    return build_grammar(base_spans=_BASE_SPANS, reserved_bars=1, **kw)


def check_gates_membership_before_mining(tmp_path: Path) -> None:
    """REJECT: a discovery covering a piece the target corpus filtered out.

    Discriminating, not merely raising: ungated, piece 99 reaches `total_bars`, which fails
    with "missing/bad metre". Requiring the MEMBERSHIP wording rejects that path, so the
    check fails if the gate is removed OR moved after the mining loop.
    """
    db = make_legacy(tmp_path / "fixture.db", [1, 2])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text(json.dumps(
        [_PIECE, dict(_PIECE, piece_id=99, mode="minor")]), encoding="utf-8")
    with pytest.raises(AssertionError) as e:
        _build(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
               out_dir=tmp_path / "out", slice_name="gate")
    msg = str(e.value)
    assert "99" in msg and "MEMBERSHIP" in msg, f"gate did not fire first: {msg}"
    assert not (tmp_path / "out").exists(), "grammars were written despite the failed gate"


def check_empty_discovery_is_rejected(tmp_path: Path) -> None:
    """REJECT: an empty discovery would emit zero grammars and report success."""
    db = make_legacy(tmp_path / "fixture.db", [1])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text("[]", encoding="utf-8")
    with pytest.raises(AssertionError, match="no pieces"):
        _build(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
               out_dir=tmp_path / "out", slice_name="gate")


def check_unstamped_discovery_on_canonical_is_rejected(tmp_path: Path) -> None:
    """REJECT: the #0204 misjoin, caught at the producer that would bake it into a
    committed file.

    Not the membership case: id 1 is PRESENT here, so the join succeeds and a grammar would
    be written naming a movement the discovery never described. Only the stamp sees it,
    which is why the producer reads through `read_discovery` rather than `json.loads` -- a
    bare list is the LEGACY shape and yields a `None` stamp deliberately.
    """
    db = make_canonical(tmp_path / "canonical.db", [1, 2],
                        notes={1: [(1, False)], 2: [(1, False)]})
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text(json.dumps([_PIECE]), encoding="utf-8")
    with pytest.raises(AssertionError) as e:
        _build(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
               out_dir=tmp_path / "out", slice_name="gate")
    msg = str(e.value)
    assert "no corpus stamp" in msg, f"identity gate did not fire: {msg}"
    assert not (tmp_path / "out").exists(), "grammars were written despite the failed gate"


def check_discovery_from_an_earlier_canonical_build_is_rejected(tmp_path: Path) -> None:
    """REJECT: the case ONLY `artefact=` can catch, and the one a REBUILD produces.

    This discovery IS stamped, so the check above still passes if the stamp is read and then
    dropped on the floor. What separates them is that this stamp names a different BUILD of
    the same corpus (`ran_at` is in the identity precisely because a rebuild reassigns
    movement ids at an unchanged pass version), and id 1 is present in both.
    """
    (tmp_path / "old").mkdir()
    old = make_canonical(tmp_path / "old" / "canonical.db", [1],
                         derivations=(("load", "1.0.0", "2026-01-01T00:00:00"),),
                         notes={1: [(1, False)]})
    db = make_canonical(tmp_path / "canonical.db", [1],
                        derivations=(("load", "1.0.0", "2026-07-31T19:08:43"),),
                        notes={1: [(1, False), (12, False)]})
    discovery = tmp_path / "detected_raw.json"
    write_discovery(discovery, stamp=stamp_of(open_ro(old), old), pieces=[_PIECE])
    with pytest.raises(AssertionError) as e:
        _build(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
               out_dir=tmp_path / "out", slice_name="gate")
    assert "corpus mismatch" in str(e.value), \
        f"the artefact stamp was not compared: {e.value}"
    assert not (tmp_path / "out").exists(), "grammars were written despite the failed gate"


def check_stamped_discovery_on_canonical_mines(tmp_path: Path) -> None:
    """The happy path the rejects must not have cost: a discovery carrying THIS corpus's
    stamp mines, and the member's `bars` is the corpus's own `MAX(tNote.bar)` (12) rather
    than a re-derivation from a single metre."""
    db = make_canonical(tmp_path / "canonical.db", [1],
                        notes={1: [(1, False), (12, False)]})
    discovery = tmp_path / "detected_raw.json"
    write_discovery(discovery, stamp=stamp_of(open_ro(db), db), pieces=[_PIECE])
    _build(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
           out_dir=tmp_path / "out", slice_name="gate")
    written = (tmp_path / "out" / "gate.yaml").read_text(encoding="utf-8")
    assert "bars: 12" in written, f"member bars not read from the corpus: {written}"


def check_out_dir_outside_the_repo_is_reported_not_thrown(tmp_path: Path) -> None:
    """REJECT: the reporting line must not fail a run whose work is already done.

    `--out-dir` pointed at a SCRATCH dir is how a regeneration is made inspectable before it
    replaces the live grammars, and `Path.relative_to(_REPO)` throws on exactly that -- after
    the first file was written. The summary must carry the absolute path instead.
    """
    db = make_canonical(tmp_path / "canonical.db", [1], notes={1: [(1, False)]})
    discovery = tmp_path / "detected_raw.json"
    write_discovery(discovery, stamp=stamp_of(open_ro(db), db), pieces=[_PIECE])
    summary = _build(discovery=discovery, corpus_dir=str(tmp_path),
                     db=Path(db).name, out_dir=tmp_path / "out", slice_name="gate")
    assert any(str(tmp_path) in line for line in summary), \
        f"an out-of-repo out-dir was not reported by its own path: {summary}"
