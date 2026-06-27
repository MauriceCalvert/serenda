"""Falsifiable checks for the lab YAML editor (tools/lab/yaml_editor.py).

The editor's one non-negotiable promise is that a COMMIT never silently
mangles tracked source: a value edit is byte-clean (comments, column
alignment, flow spacing, explicit null all survive) and a structural edit
preserves the comments on surviving nodes. Every check below pins one facet
of that promise AND, where the bug is subtle, demonstrates the naive
alternative FAILING — so the test is falsifiable, not self-fulfilling.
"""
from __future__ import annotations

import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import yaml  # noqa: E402

import lab_core  # noqa: E402
import yaml_editor as ye  # noqa: E402

# ---------------------------------------------------------------------------
# Fixtures + helpers
# ---------------------------------------------------------------------------

ALIGNED: str = (
    "# header comment\n"
    "name:     minuet      # inline note\n"
    "tempo:    159\n"
    "ratio:    0.6\n"
    "metre:    [3, 4]\n"
    "profile:\n"
    "  max_leap:      12\n"
    "  requires_rest: false\n"
)

QUOTED: str = (
    "a: 2\n"
    'src: "Kirnberger II.4"\n'
    "b: -5.0\n"
    "flag: false\n"
)

SEQ: str = (
    "items:\n"
    "  - a   # comment-a\n"
    "  - b   # comment-b\n"
    "  - c   # comment-c\n"
)

BLOCK: str = (
    "desc: |\n"
    "  line one\n"
    "  line two\n"
    "note: hi\n"
)


def _model(text: str) -> dict:
    tree: object = ye._rt_load(text)
    return ye.to_widget_model(
        node=tree, dotted="", text_lines=text.splitlines(keepends=True),
    )


def _find(model: dict, path: str) -> dict | None:
    if model.get("path") == path:
        return model
    for child in model.get("children", []):
        hit: dict | None = _find(model=child, path=path)
        if hit is not None:
            return hit
    return None


def _set(model: dict, path: str, value: object) -> dict:
    node: dict | None = _find(model=model, path=path)
    assert node is not None, f"no model node at {path!r}"
    node["value"] = value
    return model


def _changed_lines(diff: str) -> list[str]:
    return [
        ln for ln in diff.splitlines(keepends=True)
        if ln[:1] in "+-" and ln[:3] not in ("---", "+++")
    ]


def _raises_assert(fn) -> bool:
    try:
        fn()
    except AssertionError:
        return True
    return False


# ---------------------------------------------------------------------------
# Editable scope + path safety
# ---------------------------------------------------------------------------


def check_is_editable_rel_filter() -> None:
    include: list[str] = [
        "data/genres/minuet.genre.yaml",
        "data/rhetoric/tension_curves.yaml",
        "docs/Tier6_Reference/x.yaml",
        "tools/lab/manifest.yaml",
        "tools/lab/presets/p.yaml",
        "tools/lab/subjects/s.subject.yaml",
    ]
    exclude: list[str] = [
        "output/lab/run-0001/args.yaml",
        "output/lab/_shadow/s-1/data/genres/minuet.genre.yaml",
        "tools/lab/output/x.yaml",
        "gestures/out/g.yaml",
        "src/output/_par_test/freude.yaml",
        ".git/x.yaml",
        "src/__pycache__/x.yaml",
        ".pytest_cache/x.yaml",
        "node_modules/p/x.yaml",
        "fluidsynth/x.yaml",
        "data/genres/minuet.genre.json",
        "data/notes/x.note",
    ]
    for rel in include:
        assert ye.is_editable_rel(rel), f"should be editable: {rel}"
    for rel in exclude:
        assert not ye.is_editable_rel(rel), f"should be excluded: {rel}"


def check_resolve_editable_blocks_escape(tmp_path: Path) -> None:
    (tmp_path / "data").mkdir()
    good: Path = tmp_path / "data" / "x.yaml"
    good.write_text("a: 1\n", encoding="utf-8")
    assert ye.resolve_editable(rel="data/x.yaml", root=tmp_path) == good.resolve()
    for bad in ("../../etc/passwd.yaml", "data/../../x.yaml", "README.md",
                "data/missing.yaml"):
        assert _raises_assert(
            lambda b=bad: ye.resolve_editable(rel=b, root=tmp_path)
        ), f"{bad} should be rejected"
    # a symlink whose target escapes the root is rejected (skip where the host
    # forbids symlink creation — the '..' checks above still stand)
    outside: Path = tmp_path.parent / "outside_target.yaml"
    outside.write_text("a: 1\n", encoding="utf-8")
    link: Path = tmp_path / "data" / "evil.yaml"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        return
    assert _raises_assert(
        lambda: ye.resolve_editable(rel="data/evil.yaml", root=tmp_path)
    ), "a symlink escaping root must be rejected"


# ---------------------------------------------------------------------------
# Surgical value edits — byte-perfect on every formatting quirk
# ---------------------------------------------------------------------------


def check_surgical_value_edit_preserves_everything() -> None:
    model: dict = _set(_model(ALIGNED), "tempo", 165)
    changes, structural = ye.plan_edit(edited=model, rt_tree=ye._rt_load(ALIGNED))
    assert not structural and "tempo" in changes
    out: str | None = ye.surgical_text(text=ALIGNED, changes=changes)
    assert out is not None
    tempo_line: str = next(ln for ln in ALIGNED.splitlines() if ln.startswith("tempo:"))
    assert tempo_line.replace("159", "165") in out
    assert "# header comment" in out and "# inline note" in out
    assert _changed_lines(ye.unified_diff_text(ALIGNED, out, "x.yaml")) == [
        f"-{tempo_line}\n", f"+{tempo_line.replace('159', '165')}\n",
    ]
    assert yaml.safe_load(out) == ye.edited_to_plain(node=model)
    # FALSIFIABLE CONTRAST: a full ruamel reserialise de-aligns the file, so
    # the surgical path is genuinely load-bearing for byte-cleanliness.
    naive: object = ye._rt_load(ALIGNED)
    naive["tempo"] = 165
    assert tempo_line.replace("159", "165") not in ye.serialise(rt_tree=naive)


def check_flow_style_survives_value_edit() -> None:
    model: dict = _set(_model(ALIGNED), "metre.0", 2)
    changes, structural = ye.plan_edit(edited=model, rt_tree=ye._rt_load(ALIGNED))
    assert not structural
    out: str | None = ye.surgical_text(text=ALIGNED, changes=changes)
    assert out is not None and "metre:    [2, 4]" in out
    assert yaml.safe_load(out)["metre"] == [2, 4]
    # FALSIFIABLE: a reconcile that rebuilt the seq as a block list would fail
    assert "- 2" not in out


def check_int_float_bool_quote_roundtrip() -> None:
    model: dict = _model(QUOTED)
    _set(model, "a", 3)
    _set(model, "b", -3.0)
    _set(model, "flag", True)
    changes, structural = ye.plan_edit(edited=model, rt_tree=ye._rt_load(QUOTED))
    assert not structural
    out: str | None = ye.surgical_text(text=QUOTED, changes=changes)
    assert out is not None
    assert "a: 3" in out and "b: -3.0" in out and "flag: true" in out
    assert 'src: "Kirnberger II.4"' in out          # untouched quote survives
    assert "a: 3.0" not in out                       # int must NOT gain a .0
    assert yaml.safe_load(out) == {
        "a": 3, "src": "Kirnberger II.4", "b": -3.0, "flag": True,
    }
    # editing the double-quoted string keeps it double-quoted
    m2: dict = _set(_model(QUOTED), "src", "Fux I.10")
    c2, _ = ye.plan_edit(edited=m2, rt_tree=ye._rt_load(QUOTED))
    out2: str | None = ye.surgical_text(text=QUOTED, changes=c2)
    assert out2 is not None and 'src: "Fux I.10"' in out2


# ---------------------------------------------------------------------------
# Structural reconcile — comment-safe reorder / add / remove
# ---------------------------------------------------------------------------


def _pairs(text: str) -> list[tuple[str, str]]:
    return re.findall(r"-\s+(\w)\s+#\s*comment-(\w)", text)


def check_seq_reorder_reseats_comments() -> None:
    model: dict = _model(SEQ)
    items: dict | None = _find(model, "items")
    assert items is not None
    kids: list = items["children"]
    items["children"] = [kids[1], kids[0], kids[2]]            # -> b, a, c by oid
    tree: object = ye._rt_load(SEQ)
    _changes, structural = ye.plan_edit(edited=model, rt_tree=tree)
    assert structural, "a reorder is a structural edit"
    ye.reconcile(rt_node=tree, edited=model)
    out: str = ye.serialise(rt_tree=tree)
    assert _pairs(out) == [("b", "b"), ("a", "a"), ("c", "c")], out
    assert yaml.safe_load(out)["items"] == ["b", "a", "c"]
    # FALSIFIABLE CONTRAST: a positional swap mis-associates the index-attached
    # comment (value 'b' would wear comment-a) — the exact bug oid re-seat fixes.
    swapped: object = ye._rt_load(SEQ)["items"]
    swapped[0], swapped[1] = swapped[1], swapped[0]
    assert ("b", "a") in _pairs(ye.serialise(rt_tree={"items": swapped}))


def check_list_remove_and_add_keep_comments() -> None:
    # remove element 0 -> survivors keep their OWN comments
    model: dict = _model(SEQ)
    items: dict | None = _find(model, "items")
    assert items is not None
    items["children"] = items["children"][1:]
    tree: object = ye._rt_load(SEQ)
    _c, structural = ye.plan_edit(edited=model, rt_tree=tree)
    assert structural
    ye.reconcile(rt_node=tree, edited=model)
    out: str = ye.serialise(rt_tree=tree)
    assert _pairs(out) == [("b", "b"), ("c", "c")], out
    assert yaml.safe_load(out)["items"] == ["b", "c"]
    # add a NEW element (oid None) -> appended, survivors' comments intact
    m2: dict = _model(SEQ)
    it2: dict | None = _find(m2, "items")
    assert it2 is not None
    it2["children"] = it2["children"] + [
        {"kind": "str", "path": "items.3", "value": "d", "oid": None},
    ]
    t2: object = ye._rt_load(SEQ)
    ye.reconcile(rt_node=t2, edited=m2)
    out2: str = ye.serialise(rt_tree=t2)
    assert yaml.safe_load(out2)["items"] == ["a", "b", "c", "d"]
    assert _pairs(out2) == [("a", "a"), ("b", "b"), ("c", "c")]


def check_blockstr_style_and_chomp_survive() -> None:
    model: dict = _model(BLOCK)
    desc: dict | None = _find(model, "desc")
    assert desc is not None
    assert desc["kind"] == "blockstr" and desc["style"] == "literal"
    assert desc["chomp"] == "clip"
    # a value edit ELSEWHERE leaves the block untouched and stays surgical
    _set(model, "note", "bye")
    changes, structural = ye.plan_edit(edited=model, rt_tree=ye._rt_load(BLOCK))
    assert not structural
    out: str | None = ye.surgical_text(text=BLOCK, changes=changes)
    assert out is not None and "note: bye" in out and "line one" in out
    # editing the block body is structural; ruamel keeps the | literal style
    m2: dict = _model(BLOCK)
    _find(m2, "desc")["value"] = "line one\nLINE TWO\n"
    t2: object = ye._rt_load(BLOCK)
    _c2, st2 = ye.plan_edit(edited=m2, rt_tree=t2)
    assert st2
    ye.reconcile(rt_node=t2, edited=m2)
    out2: str = ye.serialise(rt_tree=t2)
    assert "desc: |" in out2 and "LINE TWO" in out2
    assert yaml.safe_load(out2)["desc"] == "line one\nLINE TWO\n"


# ---------------------------------------------------------------------------
# Proof gate + concurrency + atomic write (the commit safety net)
# ---------------------------------------------------------------------------


def check_proof_gate_aborts_and_leaves_file_intact(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    fp: Path = tmp_path / "data" / "x.yaml"
    fp.write_text("a: 1\nb: 2\n", encoding="utf-8")
    rec: dict = ye.build_model("data/x.yaml")
    model: dict = rec["model"]
    # a STRUCTURAL edit (append a key) routes through reconcile+serialise
    model["children"].append(
        {"kind": "int", "path": "c", "key": "c", "value": 3,
         "min": 0, "max": 10, "step": 1},
    )
    # tamper serialise to inject drift (simulates a reconcile defect)
    monkeypatch.setattr(ye, "serialise", lambda rt_tree: "a: 999\nb: 2\n")
    assert _raises_assert(
        lambda: ye.commit_to_source("data/x.yaml", model, rec["sha256"])
    ), "the proof gate must reject YAML that re-parses to the wrong model"
    assert fp.read_text(encoding="utf-8") == "a: 1\nb: 2\n", "file must be untouched"


def check_optimistic_concurrency_and_atomic_write(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    fp: Path = tmp_path / "data" / "x.yaml"
    orig: str = "# c\nname:    foo\ncost:    20\n"
    fp.write_text(orig, encoding="utf-8")
    rec: dict = ye.build_model("data/x.yaml")
    model: dict = _set(rec["model"], "cost", 25)
    # stale sha -> abort, file unchanged
    assert _raises_assert(
        lambda: ye.commit_to_source("data/x.yaml", model, "deadbeef")
    )
    assert fp.read_text(encoding="utf-8") == orig
    # valid commit -> surgical write, alignment + comment preserved
    out: dict = ye.commit_to_source("data/x.yaml", model, rec["sha256"])
    assert out["written"] and out["changed"]
    after: str = fp.read_text(encoding="utf-8")
    assert "cost:    25" in after and "# c" in after and "name:    foo" in after
    assert ye.sha256_text(after) == out["new_sha256"]
    # a second identical commit is byte-stable: no spurious rewrite
    rec2: dict = ye.build_model("data/x.yaml")
    out2: dict = ye.commit_to_source("data/x.yaml", rec2["model"], rec2["sha256"])
    assert out2["written"] is False and out2["changed"] is False


# ---------------------------------------------------------------------------
# Shadow dual path + defensive parsing
# ---------------------------------------------------------------------------


def check_plan_edit_classifies_value_vs_structural() -> None:
    text: str = "cost: 20\nmetre: [3, 4]\n"
    changes, structural = ye.plan_edit(
        edited=_set(_model(text), "cost", 25), rt_tree=ye._rt_load(text),
    )
    assert not structural and changes["cost"][2] == 25
    model: dict = _model(text)
    metre: dict | None = _find(model, "metre")
    metre["children"] = [metre["children"][1], metre["children"][0]]
    _c, structural2 = ye.plan_edit(edited=model, rt_tree=ye._rt_load(text))
    assert structural2


def check_shadow_preview_routes_through_file_patch(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    fp: Path = tmp_path / "data" / "x.yaml"
    orig: str = "# c\ncost:    20\nmetre: [3, 4]\n"
    fp.write_text(orig, encoding="utf-8")
    rec: dict = ye.build_model("data/x.yaml")
    model: dict = _set(rec["model"], "cost", 25)
    captured: dict = {}

    def _fake_batch(brief, tempo_bpm, total_bars, overrides, seeds,
                    file_patch=None):  # noqa: ANN001
        captured["overrides"] = overrides
        captured["file_patch"] = file_patch
        return [{"id": 1}]

    monkeypatch.setattr(lab_core, "compose_batch", _fake_batch)
    records: list[dict] = ye.shadow_preview(
        "data/x.yaml", model, rec["sha256"],
        {"genre": "invention", "seed": 42}, 96, None, [42],
    )
    assert captured["overrides"] == {}
    assert captured["file_patch"][0] == "data/x.yaml"
    # the patched text is byte-clean (surgical) and the REAL file is untouched
    assert "cost:    25" in captured["file_patch"][1]
    assert "# c" in captured["file_patch"][1]
    assert fp.read_text(encoding="utf-8") == orig
    assert records[0]["_yaml_file"] == "data/x.yaml"


def check_malformed_yaml_is_defensive(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "bare.yaml").write_text("just a string\n", encoding="utf-8")
    (tmp_path / "data" / "empty.yaml").write_text("", encoding="utf-8")
    for rel in ("data/bare.yaml", "data/empty.yaml"):
        assert _raises_assert(lambda r=rel: ye.build_model(r)), rel
    # shape drift: a map model against a list file aborts (never corrupts)
    map_model: dict = _model("a: 1\n")
    assert _raises_assert(
        lambda: ye.reconcile(rt_node=ye._rt_load("- 1\n- 2\n"), edited=map_model)
    )
    # map-key reorder is unsupported in v1 (closes the section-header hazard)
    mk: dict = _model("a: 1\nb: 2\n")
    mk["children"] = [mk["children"][1], mk["children"][0]]
    assert _raises_assert(
        lambda: ye.reconcile(rt_node=ye._rt_load("a: 1\nb: 2\n"), edited=mk)
    )


# ---------------------------------------------------------------------------
# Real corpus: the promise must hold on the actual files
# ---------------------------------------------------------------------------


def check_real_aligned_file_value_edit_is_byte_clean() -> None:
    """A real, manually column-aligned genre file: an unedited model diffs to
    nothing, and a one-value edit changes exactly one line (alignment kept)."""
    rel: str = "data/genres/minuet.genre.yaml"
    rec: dict = ye.build_model(rel)
    noop: dict = ye.diff_only(rel, rec["model"], rec["sha256"])
    assert noop["changed"] is False and noop["diff"] == ""
    tempo: dict | None = _find(rec["model"], "tempo")
    assert tempo is not None and isinstance(tempo["value"], int)
    tempo["value"] = tempo["value"] + 1
    d: dict = ye.diff_only(rel, rec["model"], rec["sha256"])
    changed: list[str] = _changed_lines(d["diff"])
    assert len(changed) == 2 and "tempo:" in changed[0], d["diff"]


def check_real_flowmap_file_value_edit_is_byte_clean() -> None:
    """A real file full of aligned inline flow maps (the OTHER ruamel bucket):
    a value edit inside a flow map touches exactly that one line."""
    rel: str = "data/harmony/functions.yaml"
    rec: dict = ye.build_model(rel)
    assert ye.diff_only(rel, rec["model"], rec["sha256"])["changed"] is False
    node: dict | None = _find(rec["model"], "major.1.function")
    assert node is not None and node["value"] == "T"
    node["value"] = "PD"
    d: dict = ye.diff_only(rel, rec["model"], rec["sha256"])
    changed: list[str] = _changed_lines(d["diff"])
    assert len(changed) == 2 and "function: PD" in d["diff"], d["diff"]
