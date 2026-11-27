"""Tests for finalizing a killed-run DCP manifest (subject_dcp_finalize), and for the sweep
rewrite that makes a killed run finalizable.

A row's name is a pure function of the survivor and its RANK in the library order. The sweep's
incremental rewrite names every row by its rank, so a killed sweep leaves NAMED rows and no demo
files; a LEGACY killed manifest has `stem: null` rows. Finalizing must render the prize demos
under their rank names, name every null row by its rank -- never by its place in the prize span,
which under the quality-first order is not its rank -- stamp only the null lines (the header and
every row body untouched), and rewrite `_readme.csv` so its `name` column matches the rendered
files, all from the manifest, no re-solve. It refuses a name that disagrees with its rank, a
prize span that does not rise in rank, and an unlisted grail whose rank is not in the file.
"""
import csv
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_finalize import (
    _check_grails,
    _stamp_prize_stems,
    finalize_manifest,
    prize_ranks,
    stem_rank,
)
from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST, frame_dirname
from subject_generator.subject_dcp_output import rank_stems, survivor_stem, write_top_n
from subject_generator.subject_dcp_readme import README_CSV_NAME
from subject_generator.subject_dcp_render import result_from_survivor
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult

_FRAME: dict = {"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"}
_SOURCE: dict[str, str] = {"product": "complex", "archetype": "mixed", "rhythm_source": "inventions"}


def _prize_row(**over) -> dict:
    """A row that reconstructs to a GRAIL result (invertible at 10 & 12, strettable vs
    both self and inversion) -- is_prize is True."""
    base = dict(
        seed=42, home_mode="major",
        subject_degrees=[1, 5, 4, 3, 2, 1, 7, 1], subject_durations=["1/4"] * 8,
        subject_pitch_levels=[0, -3, -4, -5, -6, -7, -8, -7],
        cs_degrees=[3, 2, 1, 7, 6, 5, 4, 3], cs_durations=["1/4"] * 8,
        cs_pitch_levels=[0, -1, -2, -3, -4, -5, -6, -7],
        kopfmotiv_notes=5, harmonic_skeleton=["I", "V"],
        invertible_at=[10, 12],
        inversion_shifts=[{"distance": 10, "diatonic_shift": 16},
                          {"distance": 12, "diatonic_shift": 11}],
        stretto_offsets=[{"offset": "1/4", "overlap": 0.75, "quality": 0.8}],
        inversion_stretto_offsets=[{"offset": "3/8", "overlap": 0.62, "quality": 0.6}],
    )
    base.update(over)
    return base


def _plain_row(**over) -> dict:
    """A non-prize: invertible at the octave only, no stretto -- is_prize False. Its subject
    differs from the prize's (a different head), so the two are distinct library rows."""
    return _prize_row(
        seed=43, invertible_at=[8],
        subject_degrees=[1, 2, 3, 4, 5, 4, 3, 1], subject_pitch_levels=[0, 1, 2, 3, 4, 3, 2, 0],
        inversion_shifts=[{"distance": 8, "diatonic_shift": 14}],
        stretto_offsets=[], inversion_stretto_offsets=[], **over)


def _results(rows: list[dict]) -> list[DcpSubjectResult]:
    return [result_from_survivor(row=r, frame=_FRAME) for r in rows]


def _named_manifest(
    tmp_path: Path, rows: list[dict], stems: list[str] | None, list_limit: int = 0,
) -> Path:
    """Write a manifest of *rows* in the given (library) order through the sweep's own writer.
    *stems* None names every row by its rank, as the sweep's rewrite does; "" writes a null stem.
    *list_limit* 0 lists every row. Returns the manifest path."""
    results: list[DcpSubjectResult] = _results(rows)
    names: list[str] = (
        [survivor_stem(result=r, rank=i) for i, r in enumerate(results)] if stems is None else stems)
    path: Path = tmp_path / PRIZES_MANIFEST
    write_dcp_manifest(
        results=results, stems=names,
        completed_units=[("major", 1, int(r["seed"])) for r in rows],
        pairs_collected=100, path=path, subject_source=_SOURCE,
        skeletons_enumerated=1, list_limit=list_limit, frame=_FRAME,
    )
    return path


def _killed_manifest(tmp_path: Path, rows: list[dict], list_limit: int = 0) -> Path:
    """Write a LEGACY killed manifest: every survivor stem null, as the sweep's rewrite emitted it
    before it named rows by rank. Returns the manifest path."""
    return _named_manifest(tmp_path, rows, stems=[""] * len(rows), list_limit=list_limit)


def _stems(path: Path) -> tuple[list[str], list[str]]:
    """The (prize span, subjects span) stems of the manifest at *path*."""
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    return ([p["stem"] for p in manifest["prizes"] or []],
            [r["stem"] for r in manifest["subjects"] or []])


# ---- finalize: legacy null manifests ----------------------------------------------------------------------

def check_finalize_renders_prizes_and_names_every_row(tmp_path: Path) -> None:
    """The prize demo family is rendered with a `prize_` stem and stamped into the prize span,
    and EVERY subjects row is named by its rank -- the prize's ranked copy with the same
    `prize_` name, the plain row with a `subject_` name -- without rendering the plain row
    (operator ruling 2026-09-15: every library row is named)."""
    path: Path = _killed_manifest(tmp_path, [_prize_row(), _plain_row()])

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 1
    for suffix in (".mid", ".note", ".yaml"):
        demo: Path = tmp_path / f"prize_C_42_00{suffix}"
        assert demo.exists() and demo.stat().st_size > 0, demo
    assert not (tmp_path / "subject_C_43_01.mid").exists(), "naming a row must not render it"
    assert _stems(path) == (["prize_C_42_00"], ["prize_C_42_00", "subject_C_43_01"])


def check_finalize_names_a_listed_grail_by_its_rank_not_its_prize_span_place(tmp_path: Path) -> None:
    """The P8 regression: under the quality-first order a fault-free ordinary row precedes the
    grail, so the grail is FIRST in the prize span but SECOND in the order. A killed manifest
    with that grail listed finalizes, and the grail is named -- and rendered -- by its rank."""
    path: Path = _killed_manifest(tmp_path, [_plain_row(), _prize_row()])

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 1
    assert (tmp_path / "prize_C_42_01.mid").exists()
    assert not (tmp_path / "prize_C_42_00.mid").exists(), "a prize named by its span place"
    assert _stems(path) == (["prize_C_42_01"], ["subject_C_43_00", "prize_C_42_01"])


def check_finalize_refuses_an_unlisted_unnamed_grail(tmp_path: Path) -> None:
    """FALSIFIABLE: a legacy killed manifest whose grail sits beyond the listed span carries its
    rank nowhere -- its prize-span place is not its rank -- so it refuses, naming the fix."""
    path: Path = _killed_manifest(tmp_path, [_plain_row(), _prize_row()], list_limit=1)
    with pytest.raises(AssertionError, match="re-run the sweep"):
        finalize_manifest(manifest_path=path, tempo=110)


# ---- finalize: rank-named manifests (the sweep's own rewrite) ---------------------------------------------

def check_finalize_renders_a_rank_named_killed_manifest(tmp_path: Path) -> None:
    """A killed run under the current rewrite: every row already named by its rank, no demos. The
    listed grail's demos are rendered under its name and no line of the manifest changes."""
    path: Path = _named_manifest(tmp_path, [_plain_row(), _prize_row()], stems=None)
    before: str = path.read_text(encoding="ascii")

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 1
    assert (tmp_path / "prize_C_42_01.mid").exists()
    assert path.read_text(encoding="ascii") == before


def check_finalize_names_a_finalized_frame_without_rendering(tmp_path: Path) -> None:
    """A frame promoted before the ruling -- prizes named with their demos beside them, every other
    row null -- is only NAMED: nothing is re-rendered and the prize names stand."""
    path: Path = _named_manifest(
        tmp_path, [_prize_row(), _plain_row()], stems=["prize_C_42_00", ""])
    for suffix in (".mid", ".note", ".yaml"):
        (tmp_path / f"prize_C_42_00{suffix}").write_text("promoted demo", encoding="ascii")

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 0
    assert (tmp_path / "prize_C_42_00.mid").read_text(encoding="ascii") == "promoted demo"
    assert [p.name for p in tmp_path.glob("*.mid")] == ["prize_C_42_00.mid"]
    assert _stems(path) == (["prize_C_42_00"], ["prize_C_42_00", "subject_C_43_01"])


def check_finalize_refuses_a_name_that_disagrees_with_its_rank(tmp_path: Path) -> None:
    """FALSIFIABLE: a named row whose name is not its rank's is refused -- positional naming
    would mislabel a span that is not the ranking's top in order."""
    path: Path = _named_manifest(
        tmp_path, [_prize_row(), _plain_row()], stems=["prize_C_42_00", "subject_C_43_07"])
    with pytest.raises(AssertionError, match="disagrees with its rank"):
        finalize_manifest(manifest_path=path, tempo=110)


def check_finalize_refuses_a_listed_grail_named_by_its_prize_span_place(tmp_path: Path) -> None:
    """FALSIFIABLE: the stem the old positional finalizer stamped -- the grail second in the order
    but named `_00`, its prize-span place -- disagrees with its rank and is refused."""
    path: Path = _named_manifest(
        tmp_path, [_plain_row(), _prize_row()], stems=["subject_C_43_00", "prize_C_42_00"])
    with pytest.raises(AssertionError, match="disagrees with its rank"):
        finalize_manifest(manifest_path=path, tempo=110)


def check_finalize_refuses_an_unlisted_grail_named_inside_the_listed_span(tmp_path: Path) -> None:
    """FALSIFIABLE: an unlisted grail whose name claims a rank inside the listed span disagrees
    with its rank -- that rank belongs to a listed row -- and is refused."""
    path: Path = _named_manifest(
        tmp_path, [_plain_row(), _prize_row()], stems=["subject_C_43_00", "prize_C_42_00"],
        list_limit=1)
    with pytest.raises(AssertionError, match="disagrees with its rank"):
        finalize_manifest(manifest_path=path, tempo=110)


# ---- the pure rank and grail predicates -------------------------------------------------------------------

def _row(seed: int, stem: str | None = None) -> dict:
    """A bare manifest row: only a stem and the subject identity prize_ranks reads."""
    return {"stem": stem, "seed": seed, "home_mode": "major", "subject_degrees": [1, 2, seed],
            "subject_durations": ["1/4"] * 3, "subject_pitch_levels": [0, 1, seed]}


def check_prize_ranks_read_a_listed_prize_from_its_ranked_copy() -> None:
    """A listed prize's rank is its ranked copy's place in the subjects span (it need carry no
    name); an unlisted one's is its name's NN."""
    ranks: list[int] = prize_ranks(prizes=[_row(2), _row(5, "prize_C_5_07")],
                                   subjects=[_row(1), _row(2), _row(3)])
    assert ranks == [1, 7]


def check_prize_ranks_refuse_a_span_out_of_rank_order() -> None:
    """FALSIFIABLE: `prizes:` lists the grails in the library order, so ranks that fall refuse."""
    with pytest.raises(AssertionError, match="do not rise"):
        prize_ranks(prizes=[_row(2, "prize_C_2_07"), _row(3, "prize_C_3_05")], subjects=[_row(1)])


def check_prize_ranks_refuse_a_subject_listed_twice() -> None:
    """FALSIFIABLE: a ranking keeps one row per subject, so a span listing one twice refuses."""
    with pytest.raises(AssertionError, match="twice"):
        prize_ranks(prizes=[_row(1)], subjects=[_row(1), _row(1)])


def check_stem_rank_refuses_a_name_without_a_rank() -> None:
    """FALSIFIABLE: a name that does not end in a rank is not a sweep name."""
    assert stem_rank("prize_Am_71_05") == 5
    with pytest.raises(AssertionError, match="does not end in a rank"):
        stem_rank("import_mine")


def check_the_grail_check_refuses_a_prize_span_that_omits_or_adds() -> None:
    """FALSIFIABLE: a listed grail missing from the prize span, and a prize-span row that is not a
    grail, both refuse; a span holding exactly the grails passes."""
    _check_grails(prize_names=["prize_C_1_00", "prize_C_2_09"], subject_names=["prize_C_1_00"])
    with pytest.raises(AssertionError, match="omits"):
        _check_grails(prize_names=["prize_C_1_00"], subject_names=["prize_C_1_00", "prize_C_2_01"])
    with pytest.raises(AssertionError, match="not grails"):
        _check_grails(prize_names=["subject_C_1_00"], subject_names=["subject_C_1_00"])


def check_every_committed_frame_names_its_rows_by_rank() -> None:
    """PROPERTY on the promoted library (no golden file): every row is named, a listed row's NN is
    its place in the subjects span, and each prize's NN is the rank prize_ranks reads for it."""
    manifests: list[Path] = sorted(LIBRARY_ROOT.glob(f"*/{PRIZES_MANIFEST}"))
    assert manifests, LIBRARY_ROOT
    for path in manifests:
        manifest: dict = yaml.load(path.read_text(encoding="ascii"), Loader=yaml.CSafeLoader)
        subjects: list[dict] = manifest.get("subjects") or []
        prizes: list[dict] = manifest.get("prizes") or []
        assert all(row.get("stem") for row in subjects + prizes), f"{path}: an unnamed row"
        assert [stem_rank(r["stem"]) for r in subjects] == list(range(len(subjects))), path
        assert [stem_rank(p["stem"]) for p in prizes] == prize_ranks(prizes=prizes, subjects=subjects), path


# ---- the sweep's rewrite: the killed-run record names every row by rank -----------------------------------

class _Killed(Exception):
    """Raised by a pool spy after one incremental rewrite: the sweep dies before its final stage."""


def _killing_pool(ranked: list[DcpSubjectResult]) -> Callable[..., None]:
    """A run_pool stand-in: one incremental rewrite of *ranked*, then the kill."""
    def run_pool(**kwargs: object) -> None:
        units: list[tuple[str, int, int]] = [("major", 1, r.seed) for r in ranked]
        kwargs["on_progress"](100, units, [])
        raise _Killed
    return run_pool


def check_a_killed_sweep_keeps_progress_without_a_library_manifest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    """The sweep's progress is durable independently of candidate receipts and packing."""
    import subject_generator.subject_dcp_run as run
    ranked: list[DcpSubjectResult] = _results([_plain_row(), _prize_row()])
    monkeypatch.setattr(run, "run_pipeline", _killing_pool(ranked))
    with pytest.raises(_Killed):
        run.run_search(mode="major", length_bars=2, metre=(4, 4), harmonic_rhythm="bar", seeds=1,
                       seed_base=0, tempo=110, out=tmp_path, workers=1, log_file=None,
                       skeletons=False, max_units=1, setup_logging=False)
    record = yaml.safe_load((tmp_path / "sweep.yaml").read_text(encoding="utf-8"))
    assert record["pairs_collected"] == 100
    assert record["searched_units"] == [["major", 1, 42], ["major", 1, 43]]
    assert "prizes" not in record and "subjects" not in record
    assert not (tmp_path / PRIZES_MANIFEST).exists()


def check_a_killed_layered_sweep_keeps_source_snapshot_and_progress(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    """A resumed layered sweep uses the exact original two-voice frame."""
    import subject_generator.subject_dcp_layered as layered
    source: Path = tmp_path / "library" / frame_dirname(
        metre=(4, 4), bars=2, harmonic_rhythm="bar", voice_count=2, invertible=True)
    source.mkdir(parents=True)
    (source / PRIZES_MANIFEST).write_text("{}\n", encoding="ascii")
    monkeypatch.setattr(layered, "LIBRARY_ROOT", tmp_path / "library")
    monkeypatch.setattr(layered, "_select_layer_survivors", lambda **_kw: [{"home_mode": "major"}])
    # The 2-voice frame it layers onto was swept under the layering's own cap (addendum A10).
    monkeypatch.setattr(layered, "read_subject_source",
                        lambda _manifest: {**_SOURCE, "restrike_max": LIBRARY_LINE_RESTRIKE_MAX})
    monkeypatch.setattr(layered, "run_pool", _killing_pool(_results([_plain_row(), _prize_row()])))
    with pytest.raises(_Killed):
        layered.run_layered_sweep(mode="major", length_bars=2, metre=(4, 4), harmonic_rhythm="bar",
                                  tempo=110, out=tmp_path / "out", workers=1, log_file=None,
                                  max_units=1, setup_logging=False)
    frame_out: Path = tmp_path / "out" / frame_dirname(
        metre=(4, 4), bars=2, harmonic_rhythm="bar", voice_count=3)
    assert (frame_out / 'layer_source.yaml').read_text(encoding='utf-8') == '{}\n'
    record = yaml.safe_load((frame_out / 'sweep.yaml').read_text(encoding='utf-8'))
    assert record['frame']['voice_count'] == 3 and record['pairs_collected'] == 100
    assert not (frame_out / PRIZES_MANIFEST).exists()


# ---- the sweep's final write, the index, the header, the stamp --------------------------------------------

def check_write_top_n_names_every_survivor_but_renders_only_prizes(tmp_path: Path) -> None:
    """The sweep's final write NAMES every ranked survivor and renders only the top-n plus the
    prizes -- so no promoted row is ever null (operator ruling 2026-09-15)."""
    results = _results([_prize_row(), _plain_row()])
    stems: list[str] = write_top_n(ranked=results, n=0, out=tmp_path, tempo=110)
    assert stems == ["prize_C_42_00", "subject_C_43_01"]
    assert (tmp_path / "prize_C_42_00.mid").exists()
    assert not (tmp_path / "subject_C_43_01.mid").exists()


def check_rank_stems_names_every_row_by_its_rank() -> None:
    """rank_stems is survivor_stem at each row's rank, parallel to the ranked rows -- the one naming the
    sweep's rewrites and write_top_n share; an empty ranking names nothing."""
    results = _results([_plain_row(), _prize_row()])
    assert rank_stems(results) == [survivor_stem(result=r, rank=i) for i, r in enumerate(results)]
    assert rank_stems(results) == ["subject_C_43_00", "prize_C_42_01"]
    assert rank_stems([]) == []


def check_finalize_writes_a_matching_readme(tmp_path: Path) -> None:
    """The regenerated `_readme.csv` names every stamped row, and its prize names the rendered prize file exactly."""
    path: Path = _killed_manifest(tmp_path, [_plain_row(), _prize_row()])

    finalize_manifest(manifest_path=path, tempo=110)

    with (tmp_path / README_CSV_NAME).open(encoding="utf-8", newline="") as fh:
        rows: list[dict] = list(csv.DictReader(fh))
    prizes: list[str] = [r["name"] for r in rows if r["prize"] == "1"]
    assert prizes == ["prize_C_42_01"]
    assert (tmp_path / f"{prizes[0]}.mid").exists()
    assert all(r["name"].startswith(("prize_", "subject_")) for r in rows), rows


def check_finalize_preserves_the_header_tallies(tmp_path: Path) -> None:
    """Only the null stems change; the capability tallies and frame are byte-preserved."""
    path: Path = _killed_manifest(tmp_path, [_prize_row(), _plain_row()])
    before: dict = yaml.safe_load(path.read_text(encoding="ascii"))

    finalize_manifest(manifest_path=path, tempo=110)

    after: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    for key in ("frame", "pairs_collected", "invertible_subjects",
                "prize_count", "listed_in_manifest"):
        assert after[key] == before[key], key


def check_finalize_rejects_a_prizeless_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a manifest with an empty grail stratum has nothing to finalize."""
    path: Path = _killed_manifest(tmp_path, [_plain_row()])
    with pytest.raises(AssertionError, match="no prizes"):
        finalize_manifest(manifest_path=path, tempo=110)


def check_stamp_rejects_a_count_mismatch() -> None:
    """FALSIFIABLE: more null stem rows than rendered stems refuses to stamp (guards a
    partly-finalized or malformed manifest)."""
    text: str = (
        "header: x\n"
        "prizes:\n"
        "  - stem: null\n"
        "    seed: 1\n"
        "  - stem: null\n"
        "    seed: 2\n"
        "subjects: []\n"
    )
    with pytest.raises(AssertionError, match="refusing to stamp"):
        _stamp_prize_stems(text=text, stems=["prize_C_1_00"])


def check_stamp_leaves_the_subjects_span_untouched() -> None:
    """A `stem: null` in the subjects span is never stamped -- only the prize span is."""
    text: str = (
        "prizes:\n"
        "  - stem: null\n"
        "    seed: 1\n"
        "subjects:\n"
        "  - stem: null\n"
        "    seed: 1\n"
    )
    out: str = _stamp_prize_stems(text=text, stems=["prize_C_1_00"])
    assert "prizes:\n  - stem: prize_C_1_00\n" in out
    assert out.endswith("subjects:\n  - stem: null\n    seed: 1\n")
