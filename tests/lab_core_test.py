"""Lab core checks - knob scan, dotted-path patching, manifest build,
shadow construction, .note parsing. The shadow checks build a real
shadow tree (under output/lab/, gitignored) and assert the live files
are untouched."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "tools" / "lab"))

import lab_core  # noqa: E402

SOLVER_CFG: str = "data/episode/solver_config.yaml"


def check_scan_numeric_leaves_nested() -> None:
    doc: dict = {
        "a": 1,
        "b": {"c": 2.5, "d": "1/8", "e": True},
        "f": [10, {"g": -3}],
    }
    leaves: list[tuple[str, float]] = lab_core.scan_numeric_leaves(doc=doc)
    assert ("a", 1) in leaves
    assert ("b.c", 2.5) in leaves
    assert ("f.0", 10) in leaves
    assert ("f.1.g", -3) in leaves
    keys: list[str] = [k for k, _ in leaves]
    assert "b.d" not in keys, "strings are not numeric leaves"
    assert "b.e" not in keys, "bools are not numeric leaves"


def check_get_set_at_roundtrip() -> None:
    doc: dict = {"x": {"y": [1, 2, {"z": 3}]}}
    assert lab_core.get_at(doc=doc, dotted="x.y.2.z") == 3
    lab_core.set_at(doc=doc, dotted="x.y.2.z", value=7.0)
    assert doc["x"]["y"][2]["z"] == 7
    assert isinstance(doc["x"]["y"][2]["z"], int), "int-ness preserved"
    lab_core.set_at(doc=doc, dotted="x.y.0", value=9)
    assert doc["x"]["y"][0] == 9


def check_set_at_rejects_fractional_into_int() -> None:
    import pytest

    doc: dict = {"beam_width": 500}
    with pytest.raises(AssertionError):
        lab_core.set_at(doc=doc, dotted="beam_width", value=500.5)


def check_default_range_heuristics() -> None:
    lo, hi, step = lab_core.default_range(value=0.7)
    assert (lo, hi) == (0.0, 1.0) and step == 0.05
    lo, hi, step = lab_core.default_range(value=-18.0)
    assert lo == -72.0 and hi == 0.0
    lo, hi, _ = lab_core.default_range(value=500)
    assert lo == 0.0 and hi == 2000.0


def check_build_manifest_real_files() -> None:
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    groups: dict[str, dict] = {g["id"]: g for g in m["groups"]}
    assert "solver_dissonance" in groups
    diss: dict = groups["solver_dissonance"]
    by_key: dict[str, dict] = {k["key"]: k for k in diss["knobs"]}
    assert "suspension_reward" in by_key
    assert by_key["suspension_reward"]["curated"] is True
    assert isinstance(by_key["suspension_reward"]["value"], float)
    motion: dict = groups["solver_motion"]
    uncurated: list[dict] = [k for k in motion["knobs"] if not k["curated"]]
    assert uncurated, "solver_motion scan_rest must surface uncurated leaves"
    scanned_keys: set[str] = {k["key"] for k in uncurated}
    assert "beam_width" in scanned_keys
    assert not any(k["key"] == "suspension_reward" for k in motion["knobs"]), (
        "knobs curated in sibling groups of the same file must not reappear"
    )
    curves: dict = groups["tension_curve"]
    assert all(k["type"] == "curve" for k in curves["knobs"])
    affect: dict = groups["affect"]
    assert any(k["key"] == "interval_vocabulary.step_bias" for k in affect["knobs"])


def check_manifest_dedup_across_groups_same_file() -> None:
    m: dict = lab_core.build_manifest(affect="Klage", genre="fugue")
    solver_ids: list[str] = [
        k["id"]
        for g in m["groups"]
        if g["file"] == SOLVER_CFG
        for k in g["knobs"]
    ]
    assert len(solver_ids) == len(set(solver_ids)), (
        "the same knob id must not appear twice across solver groups"
    )


def check_manifest_dedup_by_knob_id_across_all_groups() -> None:
    # The sibling check above only inspects groups whose own file is the
    # solver config, so it cannot see a knob curated twice via a cross-file
    # `file:` entry (#0178: stepwise_weight is reachable from both the
    # subject_line and countersubject widgets and must be curated in ONE).
    # A duplicate id would render two sliders writing the same override key.
    m: dict = lab_core.build_manifest(affect="Klage", genre="fugue")
    ids: list[str] = [k["id"] for g in m["groups"] for k in g["knobs"]]
    dupes: set[str] = {i for i in ids if ids.count(i) > 1}
    assert not dupes, f"knob ids emitted more than once across widgets: {dupes}"


def check_split_overrides() -> None:
    by_file: dict = lab_core.split_overrides(overrides={
        f"{SOLVER_CFG}::suspension_reward": -30,
        f"{SOLVER_CFG}::zigzag_cost": 2.0,
        "data/rules/cs_weights.yaml::suspension_chain_bonus": 40,
    })
    assert set(by_file) == {SOLVER_CFG, "data/rules/cs_weights.yaml"}
    assert by_file[SOLVER_CFG]["suspension_reward"] == -30


def check_build_shadow_applies_overrides_and_leaves_source_alone() -> None:
    live_path: Path = lab_core.ROOT / SOLVER_CFG
    live_before: str = live_path.read_text(encoding="utf-8")
    shadow: Path = lab_core.build_shadow(overrides={
        f"{SOLVER_CFG}::suspension_reward": -33.0,
        f"{SOLVER_CFG}::beam_width": 400,
    })
    with (shadow / SOLVER_CFG).open(encoding="utf-8") as fh:
        doc: dict = yaml.safe_load(fh)
    assert doc["suspension_reward"] == -33.0
    assert doc["beam_width"] == 400
    assert isinstance(doc["beam_width"], int)
    assert live_path.read_text(encoding="utf-8") == live_before, (
        "build_shadow must never write the live tree"
    )
    assert (shadow / "tools" / "lab" / "shadow_runner.py").exists()
    assert (shadow / "src" / "driver.py").exists()
    assert not (shadow / "tools" / "lab" / "_shadow").exists(), (
        "shadow must not recurse into itself"
    )


def check_parse_note_file(tmp_path: Path) -> None:
    note: Path = tmp_path / "x.note"
    note.write_text(
        "offset,midi,duration,track,bar,beat,pitch\n"
        "0.0000,60,0.2500,0,1,1.00,C4\n"
        "0.2500,67,0.1250,1,1,2.00,G4\n",
        encoding="ascii",
    )
    notes: list[dict] = lab_core.parse_note_file(path=note)
    assert len(notes) == 2
    assert notes[0] == {
        "offset": 0.0, "midi": 60, "duration": 0.25, "track": 0,
        "bar": 1, "beat": 1.0, "pitch": "C4",
    }


def check_pair_hash_is_canonical() -> None:
    a: dict = {"x": [1, 2], "y": "s", "z": 3}
    b: dict = {"z": 3, "y": "s", "x": [1, 2]}
    assert lab_core.pair_hash(pair=a) == lab_core.pair_hash(pair=b), (
        "hash must be key-order independent"
    )
    assert lab_core.pair_hash(pair={"x": [2, 1]}) != lab_core.pair_hash(
        pair={"x": [1, 2]},
    ), "hash must see value changes"


def check_subject_save_list_delete_roundtrip() -> None:
    pair: dict = {"subject_degrees": [1, 2, 3], "metre": [4, 4]}
    payload: dict = {
        "brief": {"genre": "invention", "affect": "Freude"},
        "overrides": {},
        "seed": 999,
        "pair": pair,
        "pair_hash": lab_core.pair_hash(pair=pair),
        "scores": {"overall": 0.5},
        "gate": {"clean": True, "reasons": []},
        "audition_notes": [{"onset": 0.0, "duration": 0.25, "midi": 60, "voice": 0}],
    }
    path: Path = lab_core.save_subject(name="check tmp/..subject", payload=payload)
    assert path.name == "check tmpsubject.subject.yaml", (
        f"name must be sanitised, got {path.name}"
    )
    names: list[str] = [s["name"] for s in lab_core.list_subjects()]
    assert "check tmpsubject" in names
    lab_core.delete_subject(name="check tmpsubject")
    assert "check tmpsubject" not in [s["name"] for s in lab_core.list_subjects()]


def check_save_subject_rejects_hash_mismatch() -> None:
    import pytest

    payload: dict = {
        "brief": {}, "overrides": {}, "seed": 1,
        "pair": {"subject_degrees": [1]},
        "pair_hash": "0" * 64,
        "scores": {}, "gate": {}, "audition_notes": [],
    }
    with pytest.raises(AssertionError):
        lab_core.save_subject(name="never-written", payload=payload)


def check_manifest_subject_groups() -> None:
    # The old single "subject generator" widget was split into three
    # subject groups (kopfmotiv / line / pair scoring); the CS knobs
    # moved to the countersubject widget.
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    groups: dict[str, dict] = {g["id"]: g for g in m["groups"]}
    assert "sg_tunables" not in groups, "the monolithic sg widget must be gone"
    for gid in ("subject_kopfmotiv", "subject_line", "subject_pair"):
        assert gid in groups, f"{gid} group missing"
    line_keys: set[str] = {k["key"] for k in groups["subject_line"]["knobs"]}
    assert "figure_weight" in line_keys
    pair_keys: set[str] = {k["key"] for k in groups["subject_pair"]["knobs"]}
    # The knob diet (2026-07-21) moved the fugue/invention weight vectors out
    # of sg_tunables.yaml into subject_scorer.py literals, so the scan_rest
    # remainder of the pair widget is now the line-span trio. Assert it is
    # genuinely SCANNED (curated False), or the check would still pass if the
    # widget curated it and scan_rest had quietly stopped working.
    assert "line_span_soft_target" in pair_keys, (
        "uncurated sg_tunables leaves must surface via scan_rest"
    )
    by_key: dict[str, dict] = {k["key"]: k for k in groups["subject_pair"]["knobs"]}
    assert by_key["line_span_soft_target"]["curated"] is False, (
        "line_span_soft_target must reach the pair widget through scan_rest, "
        "not as a curated entry"
    )
    # CS knobs must not linger in any subject group's show-all.
    for gid in ("subject_kopfmotiv", "subject_line", "subject_pair"):
        keys: set[str] = {k["key"] for k in groups[gid]["knobs"]}
        assert "contrary_motion_bonus" not in keys, (
            f"{gid} still shows the moved CS knob contrary_motion_bonus"
        )


def check_countersubject_gathers_both_files() -> None:
    # The countersubject widget pulls its two suspension gates from
    # cs_weights.yaml and the CS objective/span knobs from
    # sg_tunables.yaml - one widget, two files, each knob keeping its
    # own file identity in the id.
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    groups: dict[str, dict] = {g["id"]: g for g in m["groups"]}
    assert "countersubject" in groups, "countersubject widget missing"
    by_id: dict[str, dict] = {k["id"]: k for k in groups["countersubject"]["knobs"]}
    assert "data/rules/cs_weights.yaml::suspension_chain_bonus" in by_id
    moved: str = "data/rules/sg_tunables.yaml::contrary_motion_bonus"
    assert moved in by_id, "CS knob from sg_tunables.yaml not gathered"
    # Value must come from the real sg_tunables.yaml, not a default.
    tunables: dict = lab_core.load_yaml(
        path=lab_core.ROOT / "data" / "rules" / "sg_tunables.yaml",
    )
    assert by_id[moved]["value"] == tunables["contrary_motion_bonus"], (
        "cross-file curated value did not track the source file"
    )


def check_leap_diet_knobs_curated_with_audition_ranges() -> None:
    # The OD-2 audition needs both levers reachable. The knob diet
    # (2026-07-21) merged the former subject_step_weight and the CS
    # stepwise_bonus into ONE stepwise_weight driving both voices, so the
    # widgets must offer it exactly once, alongside leap_bonus, each with a
    # range wide enough for the shortlist.
    m: dict = lab_core.build_manifest(affect="Klage", genre="invention")
    groups: dict[str, dict] = {g["id"]: g for g in m["groups"]}
    by_key: dict[str, dict] = {}
    for gid in ("subject_line", "countersubject"):
        by_key.update({k["key"]: k for k in groups[gid]["knobs"]})
    for key in ("stepwise_weight", "leap_bonus"):
        assert key in by_key, f"{key} missing from the subject/CS widgets"
        assert by_key[key]["curated"] is True
        assert by_key[key]["max"] >= 60, (
            f"{key} range too small for the OD-2 shortlist"
        )
    # The retired names must not come back: either one re-curated would
    # reintroduce a knob sg_tunables.yaml no longer carries.
    for gone in ("subject_step_weight", "stepwise_bonus"):
        assert gone not in by_key, (
            f"{gone} was merged into stepwise_weight by the knob diet"
        )


def check_gesture_bias_knob_accepts_fractions() -> None:
    # Phase S S1: the audition sweeps 0..1 in 0.05 steps, and the lab
    # coerces override values to the YAML default's type - the default
    # must therefore be a FLOAT (0.0, not 0), or every fractional
    # setting dies with "Integer knob cannot take fractional value".
    import yaml as _yaml

    tunables: Path = lab_core.ROOT / "data" / "rules" / "sg_tunables.yaml"
    with tunables.open(encoding="utf-8") as fh:
        doc: dict = _yaml.safe_load(fh)
    assert isinstance(doc["gesture_pool_bias"], float), (
        "gesture_pool_bias must default to a float so the knob takes "
        "fractional values"
    )
    lab_core.set_at(doc=doc, dotted="gesture_pool_bias", value=0.5)
    assert doc["gesture_pool_bias"] == 0.5
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    groups: dict[str, dict] = {g["id"]: g for g in m["groups"]}
    by_key: dict[str, dict] = {
        k["key"]: k for k in groups["subject_kopfmotiv"]["knobs"]
    }
    assert "gesture_pool_bias" in by_key, "S1 knob missing from the kopfmotiv widget"
    assert by_key["gesture_pool_bias"]["curated"] is True
    assert by_key["gesture_pool_bias"]["step"] <= 0.05


def check_widget_knobs_sorted_by_label() -> None:
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    for g in m["groups"]:
        labels: list[str] = [k["label"].lower() for k in g["knobs"]]
        assert labels == sorted(labels), (
            f"group {g['id']!r} knobs not label-sorted: {labels}"
        )


def check_has_at_presence() -> None:
    # Falsifiable: has_at must return False for every absent / out-of-range
    # path and True only for paths that genuinely resolve.
    doc: dict = {"x": {"y": [10, {"z": 3}]}}
    assert lab_core.has_at(doc=doc, dotted="x.y.1.z") is True
    assert lab_core.has_at(doc=doc, dotted="x.y.0") is True
    assert lab_core.has_at(doc=doc, dotted="x.missing") is False
    assert lab_core.has_at(doc=doc, dotted="x.y.2") is False, "list index past end"
    assert lab_core.has_at(doc=doc, dotted="x.y.k") is False, "non-int into list"
    assert lab_core.has_at(doc=doc, dotted="x.y.1.z.deeper") is False, "scalar leaf"


def check_build_manifest_every_genre_loads() -> None:
    # Regression for #0082: the genre widget's curated subject_length_bars
    # knob is absent from figuration/variation genres by design. build_manifest
    # must omit it there, not abort - every genre must produce a manifest.
    for genre in ("chaconne", "fugue", "invention",
                  "minuet", "prelude"):
        m: dict = lab_core.build_manifest(affect="Sehnsucht", genre=genre)
        assert m["groups"], f"{genre}: build_manifest produced no groups"


def check_optional_curated_knob_omitted_when_key_absent() -> None:
    # invention defines subject_length_bars -> the genre widget exposes it;
    # prelude (figuration) does not -> the widget must simply omit it.
    inv: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    inv_genre: dict = {g["id"]: g for g in inv["groups"]}["genre"]
    assert any(k["key"] == "subject_length_bars" for k in inv_genre["knobs"]), (
        "invention defines subject_length_bars; the knob must appear"
    )
    pre: dict = lab_core.build_manifest(affect="Freude", genre="prelude")
    pre_genre: dict = {g["id"]: g for g in pre["groups"]}["genre"]
    assert not any(k["key"] == "subject_length_bars" for k in pre_genre["knobs"]), (
        "prelude carries no subject_length_bars; the optional knob must be omitted"
    )


def check_required_curated_knob_missing_key_still_throws() -> None:
    # Falsifiability: the optional escape hatch must not blanket-swallow a
    # genuine typo. A curated knob without optional whose key is absent must
    # still abort, exactly as get_at does today.
    import pytest

    doc: dict = {"present": 1}
    with pytest.raises(AssertionError):
        lab_core.get_at(doc=doc, dotted="absent_typo")


def check_meta_lists_genres_affects_curves() -> None:
    meta: dict = lab_core.meta()
    assert "invention" in meta["genres"]
    assert "Freude" in meta["affects"]
    assert meta["affects"]["Freude"]["keys"], "affect key_set must surface"
    assert "arch" in meta["curves"]


def check_archetype_applicable_tracks_composition_model() -> None:
    # #0101: the lab greys the "Family" (archetype) control where the genre's
    # Form model builds no subject to steer. Falsifiable: imitative genres are
    # applicable; figuration/periodic/variation are NOT. Tested on
    # _archetype_applicable directly so an unrelated MANUAL.md gap in
    # build_manifest cannot mask the grey wiring.
    assert lab_core._archetype_applicable(genre="invention") is True
    assert lab_core._archetype_applicable(genre="fugue") is True
    # The rejecting half: a non-imitative genre must come back inapplicable, or
    # the grey would never fire and the control would still offer a no-op.
    assert lab_core._archetype_applicable(genre="prelude") is False, "figuration"
    assert lab_core._archetype_applicable(genre="minuet") is False, "periodic"
    assert lab_core._archetype_applicable(genre="chaconne") is False, "variation"


def check_manifest_carries_archetype_applicable() -> None:
    # The manifest surfaces the flag so the UI can grey the toolbar control.
    # invention is imitative -> applicable True. The skip guard that used to
    # swallow a MANUAL.md gap here is gone (#0178): the manifest and the manual
    # now name the same post-diet knobs, so build_manifest must simply work.
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    assert m["archetype_applicable"] is True


def check_meta_lists_consorts_with_voice_counts() -> None:
    # The toolbar's consort (consort) control left of Genre offers every
    # data/consorts/<name>.yaml, keyed to the length of its voices list -- the
    # count the UI matches against the genre's voice_count.
    consorts: dict = lab_core.meta()["consorts"]
    assert isinstance(consorts, dict) and consorts, "meta() lists no consorts"
    # The shipped recorder duo is a two-voice binding.
    assert consorts.get("baroque_recorder_duo") == 2, (
        f"baroque_recorder_duo should bind 2 voices, got "
        f"{consorts.get('baroque_recorder_duo')!r}"
    )
    # The scan agrees with the file on disk for every entry (no stale count).
    for name, vc in consorts.items():
        doc: object = lab_core.load_yaml(
            path=lab_core.ROOT / "data" / "consorts" / f"{name}.yaml")
        assert isinstance(doc, dict) and len(doc["voices"]) == vc


def check_genre_consort_meta_reports_voice_count_default_and_forces() -> None:
    # The facts the consort selector filters on: a two-voice genre reports
    # voice_count 2 and NO default consort (keyboard). Tested on
    # _genre_consort_meta directly so an unrelated MANUAL.md gap in
    # build_manifest cannot mask the wiring.
    invention: dict = lab_core._genre_consort_meta(genre="invention")
    assert invention["genre_voice_count"] == 2
    assert invention["genre_consort"] is None
    assert invention["genre_has_instrumentation"] is False


def check_genre_consort_meta_rejects_unknown_genre() -> None:
    # The rejecting half: an absent genre file must trip the assertion, not
    # return silent defaults the UI would trust.
    import pytest

    with pytest.raises(AssertionError):
        lab_core._genre_consort_meta(genre="no_such_genre")


def check_manifest_carries_genre_consort_context() -> None:
    # The manifest surfaces the consort facts so the UI can populate and grey
    # the toolbar control. The MANUAL.md skip guard is gone (#0178), exactly as
    # for the archetype-flag check.
    m: dict = lab_core.build_manifest(affect="Freude", genre="invention")
    assert m["genre_voice_count"] == 2
    assert m["genre_consort"] is None
    assert m["genre_has_instrumentation"] is False
