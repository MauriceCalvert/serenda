"""The ANTI-COPY GATE (`src/analysis/anticopy/`; `docs/Tier3_Design/cello_prelude_passage.md` S7.8): what it must
reject, report and accept.

MUST REJECT (HARD), each built from Bach's own bars read from canonical.db: BWV 1007/1 bars 1-4 re-laid in C (contour
and roots equal, a fifth down); 1009/1 bars 45-49 with their own roots; a four-bar contour run against a source with
no roots (1006/1 bars 3-6), which fails closed. The root grid's guards (Chaz fix 9): a truncated root list is refused,
against the positions chains.yaml publishes and against today's bars of the movement. The readers' guards: a
malformed landmark row, a trace the landmark reader cannot place, a bar with no root, a non-movement witness and a
population without its form or idiom are all refused.

MUST REPORT: a 14-interval exact run, flagged (a 13-interval one is not); the landmark cases
(`tests/fixtures/anticopy/landmark_cases.yaml`): the first draft's G minor as four hits, E-flat major's four with
1010/1, F-sharp minor's two with 1012/1, E major's one, and C2's shape (S11): F minor's M3 with 1010/1 and F-sharp
minor's three, its M4 with 1007/1 -- the middle's later keys read as DEPARTURE-class passages, bars chosen by class;
MUST NOT REPORT F minor. The reader refuses a departure-class passage over a pinned bass and any other class over a
free bass. MUST ACCEPT: every passage-engine
genre's registered lines (`tests/fixtures/anticopy/lines/`), 0 HARD, with exactly their longest exact run, their
cleared contour runs and their landmark report.

The DB-backed checks read canonical.db read-only through the `canonical_db` fixture; from a worktree set SERENDA_CORPUS
to the main checkout's corpus/ (a skip at a gate is hard stop 15, never a green). The root grid is the one the CLI
builds (`tools/analysis/anticopy_cli.py`, loaded by path as it is run), so its loader is exercised too.
"""
from __future__ import annotations

import copy
import importlib.util
from functools import cache
from pathlib import Path
from types import ModuleType

import pytest
import yaml

from analysis.anticopy.anticopy_gate import Run, trace_roots, verdict
from analysis.anticopy.anticopy_landmarks import Hit, landmark_hits, landmarks_from, load_landmarks
from analysis.anticopy.anticopy_line import Line, note_line
from analysis.anticopy.anticopy_sources import RootGrid, Source, load_source, root_grid, slice_sources, sources_in
from analysis.io.corpus_reader import open_ro
from tests.solo_line_frame_fixtures import GENRES

_REPO = Path(__file__).resolve().parents[2]
_FIXTURES = _REPO / "tests" / "fixtures" / "anticopy"
_LINES = _FIXTURES / "lines"
_CASES: dict = yaml.safe_load((_FIXTURES / "landmark_cases.yaml").read_text(encoding="utf-8"))["cases"]
_FIFTH = 7          # G to C, a fifth down: "1007/1 bars 1-4 re-laid in C"
_OCTAVE = 12
_THIRD = 3          # the 14-interval fixture is Bach's opening a minor third up: exact intervals survive transposition
_ROW = {"source": "BWV 1007/1", "role": "tonic", "bars": [1, 5], "pitch": "G2", "key": "G major", "from": "S1"}


def _cli() -> ModuleType:
    spec = importlib.util.spec_from_file_location("anticopy_cli", _REPO / "tools" / "analysis" / "anticopy_cli.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_CLI = _cli()


@cache
def _grid() -> RootGrid:
    return _CLI.chains_grid()


@cache
def _source(db: str, name: str) -> Source:
    return load_source(open_ro(db), name=name, grid=_grid())


def _chains() -> tuple[dict, dict]:
    """(chains.yaml, the miner's tables) as the CLI reads them, for the root-grid rejects to cut."""
    miner = _CLI.chains_miner()
    with open(miner._OUT, encoding="utf-8") as handle:
        chains = yaml.safe_load(handle)
    return chains, {n: miner._grid(n) for n in chains["meta"]["slice"]["numbers"]}


def _written(hit: Hit) -> str:
    return f"{hit.role} {hit.ours[0]}-{hit.ours[1]} {hit.source} " + " ".join(f"{a}-{b}" for a, b in hit.theirs)


# ------------------------------------------------------------------------------------------ must reject: HARD
def check_1007_bars_1_to_4_relaid_in_c_are_hard(canonical_db: str) -> None:
    source = _source(canonical_db, "BWV 1007/1")
    assert None not in source.roots[:4], "the hand grid reads 1007/1's first bars"
    ours = Line(bars=tuple(tuple(p - _FIFTH for p in bar) for bar in source.line.bars[:4]))
    roots = tuple((r - _FIFTH) % _OCTAVE for r in source.roots[:4] if r is not None)
    found = verdict(line=ours, roots=roots, sources=(source,))
    assert Run(source="BWV 1007/1", ours=1, theirs=1, bars=4, rooted=True) in found.hard


def check_1009_bars_45_to_49_with_their_own_roots_are_hard(canonical_db: str) -> None:
    source = _source(canonical_db, "BWV 1009/1")
    roots = tuple(r for r in source.roots[44:49] if r is not None)
    assert len(roots) == 5, "the hand grid reads 1009/1 45-49"
    found = verdict(line=Line(bars=source.line.bars[44:49]), roots=roots, sources=(source,))
    assert Run(source="BWV 1009/1", ours=1, theirs=45, bars=5, rooted=True) in found.hard


def check_a_contour_run_against_a_rootless_source_fails_closed(canonical_db: str) -> None:
    source = _source(canonical_db, "BWV 1006/1")
    assert set(source.roots) == {None}, "no grid reads 1006/1"
    found = verdict(line=Line(bars=source.line.bars[2:6]), roots=(0, 0, 0, 0), sources=(source,))
    assert Run(source="BWV 1006/1", ours=1, theirs=3, bars=4, rooted=False) in found.hard


def check_a_root_list_shorter_than_chains_publishes_is_refused() -> None:
    chains, tables = _chains()
    assert root_grid(tables=tables, chains=chains).spans["BWV 1007/1"] == (1, 42)
    truncated = {**tables, "1007": tables["1007"][:-1]}
    with pytest.raises(AssertionError, match="publishes 33 root positions but the miner's table holds 32"):
        root_grid(tables=truncated, chains=chains)


def check_a_root_grid_over_other_bars_than_todays_is_refused(canonical_db: str) -> None:
    chains, tables = _chains()
    short = copy.deepcopy(chains)
    short["parts"]["BWV 1007"]["bars"] = [1, 41]
    grid = root_grid(tables=tables, chains=short)
    with pytest.raises(AssertionError, match="re-mine chains.yaml"):
        load_source(open_ro(canonical_db), name="BWV 1007/1", grid=grid)


# ------------------------------------------------------------------------------------------ must report
@pytest.mark.parametrize(("notes", "flagged"), [(15, True), (14, False)], ids=["14 intervals", "13 intervals"])
def check_an_exact_run_longer_than_13_is_reported_and_flagged(notes: int, flagged: bool, canonical_db: str) -> None:
    source = _source(canonical_db, "BWV 1007/1")
    ours = Line(bars=(tuple(p + _THIRD for p in source.line.pitches[:notes]),))
    found = verdict(line=ours, roots=(0,), sources=(source,))
    row = ("BWV 1007/1", notes - 1, 1, 1)
    assert found.hard == () and found.longest == (row,) and (row in found.flagged) == flagged


@pytest.mark.parametrize("case", sorted(_CASES))
def check_the_landmark_report_of_each_constructed_placement(case: str) -> None:
    table = load_landmarks()
    found = landmark_hits(trace=_CASES[case]["trace"], table=table, sources=frozenset(r.source for r in table))
    assert [_written(hit) for hit in found] == _CASES[case]["hits"]


def check_a_landmark_needs_its_source_among_the_slices() -> None:
    table = load_landmarks()
    case = next(c for c in _CASES.values() if c["hits"])
    assert landmark_hits(trace=case["trace"], table=table, sources=frozenset()) == ()


# ------------------------------------------------------------------------------------------ the readers' guards
def check_the_committed_landmark_table_holds_only_hand_read_cello_rows() -> None:
    table = load_landmarks()
    assert {row.source for row in table} == {f"BWV {n}/1" for n in range(1007, 1013)}
    assert landmarks_from({"landmarks": [_ROW]})[0].bars == (1, 5)


@pytest.mark.parametrize("change", [{"role": "subdominant"}, {"pitch": "Eb2"}, {"from": " "}, {"bars": [5, 1]},
                                    {"key": "G"}, {"source": "1007/1"}, {"extra": 1}],
                         ids=["role", "flat pitch", "no provenance", "bars reversed", "key", "source", "stray key"])
def check_a_malformed_landmark_row_is_refused(change: dict) -> None:
    with pytest.raises(AssertionError):
        landmarks_from({"landmarks": [{**_ROW, **change}]})


def check_a_trace_the_landmark_reader_cannot_place_is_refused() -> None:
    table = load_landmarks()
    trace = next(c["trace"] for c in _CASES.values() if not c["hits"])
    sources = frozenset(r.source for r in table)
    with pytest.raises(AssertionError, match="only a departure-class passage"):
        landmark_hits(trace=trace.replace("fall over a free bass", "fall over G2"), table=table, sources=sources)
    with pytest.raises(AssertionError, match="V pedal does not begin with the approach"):
        landmark_hits(trace=trace.replace("V bars 16-19", "V bars 17-19"), table=table, sources=sources)
    with pytest.raises(AssertionError, match="not one"):
        landmark_hits(trace=trace.replace("L1 Surface", "L1 Surfaces"), table=table, sources=sources)


def check_the_landmark_reader_reads_a_passage_by_its_class() -> None:
    """C2's middle keys M3 and M4 are departures: over a PINNED bass the reader refuses them, as it refuses M1; and
    a class that is not a departure (the approach's dominant pedal) over a FREE bass refuses too."""
    table = load_landmarks()
    sources = frozenset(r.source for r in table)
    trace = next(c["trace"] for c in _CASES.values() if "M3 bars 15-16 fall over a free bass" in c["trace"])
    assert [hit.role for hit in landmark_hits(trace=trace, table=table, sources=sources)] == ["M3"]
    for doctored in (trace.replace("M3 bars 15-16 fall over a free bass", "M3 bars 15-16 fall over A2"),
                     trace.replace("approach bars 17-19 fall over C3", "approach bars 17-19 fall over a free bass")):
        with pytest.raises(AssertionError, match="only a departure-class passage"):
            landmark_hits(trace=doctored, table=table, sources=sources)


def check_our_roots_are_read_at_every_downbeat_and_a_missing_one_is_refused() -> None:
    trace = ("L2h Harmony bar 1 G I T\nL2h Harmony bar 2 G V D\nL2h Harmony bar 2+1/4 G I T prep\n"
             "L2h Harmony bar 3 Gm iv PD\n")
    assert trace_roots(trace, bars=3) == (7, 2, 0)
    with pytest.raises(AssertionError, match=r"bars \[4\]"):
        trace_roots(trace, bars=4)
    with pytest.raises(AssertionError, match="bare degree numeral"):
        trace_roots("L2h Harmony bar 1 G V7 D\n", bars=1)


def check_an_applied_dominant_is_read_at_its_root_and_any_other_applied_form_is_refused() -> None:
    """The passage engine writes its applied dominants `V/X` (solo_line_quality.applied_chord): the root lies a fifth
    above X's. Must accept V/V in G (A) and V/iii in A minor (G); must reject every other applied form."""
    assert trace_roots("L2h Harmony bar 1 G V/V D\nL2h Harmony bar 2 Am V/iii D\n", bars=2) == (9, 7)
    for other in ("V7/V", "V/bVII", "vii/V"):
        with pytest.raises(AssertionError, match="applied dominant"):
            trace_roots(f"L2h Harmony bar 1 G {other} D\n", bars=1)


def check_a_slices_sources_are_its_witnesses_and_its_population(tmp_path: Path) -> None:
    population = "population:\n  form: [BWV 1007/1]\n  idiom: [BWV 1001/4]\n"
    (tmp_path / "frame.yaml").write_text("a:\n  witnesses: [BWV 1009/1 bar 1, BWV 1006/1 bars 3-7]\n", encoding="utf-8")
    (tmp_path / "_population.yaml").write_text(population, encoding="utf-8")
    assert sources_in(str(tmp_path)) == ("BWV 1001/4", "BWV 1006/1", "BWV 1007/1", "BWV 1009/1")
    (tmp_path / "_population.yaml").write_text("population:\n  form: [BWV 1007/1]\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="idiom"):
        sources_in(str(tmp_path))
    (tmp_path / "_population.yaml").write_text(population, encoding="utf-8")
    (tmp_path / "passages.yaml").write_text("witnesses: [study_frame S3]\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="names no movement"):
        sources_in(str(tmp_path))


# ------------------------------------------------------------------------------------------ must accept
def _registered() -> list[tuple[str, str]]:
    """(slice, stem) of every registered line; each directory must be a passage-engine genre's slice (M010)."""
    slices = {genre.slice for genre in GENRES}
    found = sorted(d.name for d in _LINES.iterdir() if d.is_dir())
    assert found and set(found) <= slices, (
        f"tests/fixtures/anticopy/lines/ holds {found}; each must be the slice of a passage-engine genre, "
        f"{sorted(slices)}")
    pairs = []
    for name in found:
        stems = sorted(yaml.safe_load((_LINES / name / "expected.yaml").read_text(encoding="utf-8"))["lines"])
        files = sorted(p.name for p in (_LINES / name).iterdir() if p.name != "expected.yaml")
        assert files == sorted(f"{s}{x}" for s in stems for x in (".note", ".trace")), f"{name}: {files} vs {stems}"
        pairs.extend((name, stem) for stem in stems)
    return pairs


@pytest.mark.parametrize(("slice_name", "stem"), _registered())
def check_each_registered_line_is_accepted(slice_name: str, stem: str, canonical_db: str) -> None:
    expected = yaml.safe_load((_LINES / slice_name / "expected.yaml").read_text(encoding="utf-8"))["lines"][stem]
    names = slice_sources(slice_name=slice_name)
    line = note_line(str(_LINES / slice_name / f"{stem}.note"))
    trace = (_LINES / slice_name / f"{stem}.trace").read_text(encoding="utf-8")
    found = verdict(line=line, roots=trace_roots(trace, bars=len(line.bars)),
                    sources=tuple(_source(canonical_db, name) for name in names))
    assert found.hard == (), f"{slice_name} {stem}: HARD {found.hard}"
    assert max(size for _name, size, _ours, _theirs in found.longest) == expected["longest"]
    assert [f"{r.source} ours {r.ours}-{r.ours + r.bars - 1} source {r.theirs}-{r.theirs + r.bars - 1}"
            for r in found.cleared] == expected["cleared"]
    hits = landmark_hits(trace=trace, table=load_landmarks(), sources=frozenset(names))
    assert [_written(hit) for hit in hits] == expected["landmarks"]
