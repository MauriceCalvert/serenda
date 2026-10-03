# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""R1's SCOPE for the countersubjects (operator ruling 2026-09-29, "in the LIBRARY SWEEP only";
subject_quality_first.md P7): the two sweep gates refuse an over-cap countersubject with the one counter
(counterpoint.line_restrikes), and the REQUIRED `restrike_max` (L031) reaches every maker and gate from exactly the
entries that decide it -- the library sweep's cap on every sweep path (the 2-voice and layered sweeps' pool tasks
and the committed-frame rerank), None on the import path and the compose-time inversion counter-line.

The wiring is read with spies that capture what each entry hands on and stop there, so nothing is solved; the
gates' verdicts are read with the statement walk stubbed clean, so the cap alone decides.
"""
import inspect
import random
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from common.domain import GeneratedSubjectPair, Subject, SubjectZones
from counterpoint.cs_build_compose import compose_countersubject
from counterpoint.cs_build_pairs import constructed_pairs
from counterpoint.cs_build_state import LineState
from counterpoint.cs_build_walk import walk
from counterpoint.library import fill_library
from counterpoint.pair_export import subject_zones
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import solve_layered
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_bridge import collect_pairs_via_solver, layer_cs2_on_survivor
from subject_generator.subject_dcp_complex import collect_complex_pairs
from subject_generator.subject_dcp_pool import layer_one, search_one
from subject_generator.subject_dcp_search import _statement_clean, collect_pairs, evaluate_pair, search_seed
from subject_generator.subject_dcp_triple_gate import _cs2_statement_clean, triple_admitted

_EIGHTHS: list[Fraction] = [Fraction(1, 8)] * 8
_SUBJECT_LEVELS: list[int] = [0, 2, 4, 3, 2, 1, 0, -1]
# CS1 lines of eight quavers inside every span ceiling: re-struck twice, once, and twice by level of which one pair is
# G then G-sharp (the second note raised), so only once by MIDI.
_CS1_TWICE: list[int] = [0, -1, -1, -2, -2, -3, -2, -1]
_CS1_ONCE: list[int] = [0, -1, -1, -2, -3, -2, -1, 0]
_RAISED_SECOND_OF_FIRST_PAIR: list[int] = [0, 0, 1, 0, 0, 0, 0, 0]
_CS2_TWICE: list[int] = [0, 1, 1, 2, 2, 3, 2, 1]
# A distinct sentinel cap: a hop that dropped the caller's cap for the library constant or None is caught.
_SENTINEL: int = 7


def _pair(*, cs1_levels: list[int], cs1_alteration: list[int] | None = None,
          cs2_levels: list[int] | None = None) -> GeneratedSubjectPair:
    degrees: list[int] = [1, 3, 5, 4, 3, 2, 1, 7]
    return GeneratedSubjectPair(
        subject_degrees=degrees, subject_durations=_EIGHTHS, answer_degrees=degrees, answer_durations=_EIGHTHS,
        answer_type="real", cs1_degrees=[3] * 8, cs1_durations=_EIGHTHS,
        cs2_degrees=[1] * 8 if cs2_levels else None, cs2_durations=_EIGHTHS if cs2_levels else None,
        subject_pitch_levels=_SUBJECT_LEVELS, cs1_pitch_levels=cs1_levels, cs2_pitch_levels=cs2_levels,
        zones=subject_zones(8, head_notes=3), home_key="C", metre=(4, 4), cs1_alteration=cs1_alteration)


# ---- the sweep gates: the cap alone deciding ---------------------------------------------------------------

def check_the_pair_gate_refuses_a_twice_restruck_cs1_at_the_cap_and_admits_it_uncapped(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: CS1 re-struck twice is refused at LIBRARY_LINE_RESTRIKE_MAX and admitted at None; once is
    admitted at the cap."""
    import subject_generator.subject_dcp_search as search
    monkeypatch.setattr(search, "statement_pair_faults", lambda **_kw: [])
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    twice, once = _pair(cs1_levels=_CS1_TWICE), _pair(cs1_levels=_CS1_ONCE)
    assert not _statement_clean(pair=twice, brief=brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    assert _statement_clean(pair=twice, brief=brief, restrike_max=None)
    assert _statement_clean(pair=once, brief=brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    assert evaluate_pair(pair=twice, brief=brief, seed=1, restrike_max=LIBRARY_LINE_RESTRIKE_MAX) is None


def check_the_pair_gate_counts_a_same_letter_chromatic_step_as_a_move(monkeypatch: pytest.MonkeyPatch) -> None:
    """The gate reads MIDI, not the staff: the same twice-equal levels with one pair stepping to its raised form
    re-strike once, and are admitted at the cap."""
    import subject_generator.subject_dcp_search as search
    monkeypatch.setattr(search, "statement_pair_faults", lambda **_kw: [])
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    pair = _pair(cs1_levels=_CS1_TWICE, cs1_alteration=_RAISED_SECOND_OF_FIRST_PAIR)
    assert _statement_clean(pair=pair, brief=brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)


def check_the_triple_gate_refuses_a_twice_restruck_cs2_at_the_cap_and_admits_it_uncapped(
        monkeypatch: pytest.MonkeyPatch) -> None:
    import subject_generator.subject_dcp_triple_gate as triple
    monkeypatch.setattr(triple, "statement_pair_faults", lambda **_kw: [])
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                               voice_count=3)
    pair = _pair(cs1_levels=_CS1_ONCE, cs2_levels=_CS2_TWICE)
    assert not _cs2_statement_clean(pair=pair, brief=brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    assert _cs2_statement_clean(pair=pair, brief=brief, restrike_max=None)
    assert not triple_admitted(pair=pair, brief=brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)


# ---- the cap is REQUIRED everywhere it is threaded (L031) ---------------------------------------------------

_THREADED: tuple[Callable, ...] = (
    fill_library, solve_frozen_subject, solve_layered, compose_countersubject, constructed_pairs, walk, LineState,
    collect_complex_pairs, collect_pairs_via_solver, layer_cs2_on_survivor, collect_pairs, search_seed,
    evaluate_pair, _statement_clean, triple_admitted, _cs2_statement_clean, search_one, layer_one,
)


@pytest.mark.parametrize("entry", _THREADED, ids=lambda f: f.__name__)
def check_omitting_restrike_max_is_a_type_error(entry: Callable) -> None:
    """MUST-REJECT: every other required argument given, restrike_max omitted -- a TypeError naming it, never a
    default (L031: 'nobody said' is not 'off')."""
    params = inspect.signature(entry).parameters
    assert params["restrike_max"].default is inspect.Parameter.empty, f"{entry.__name__} defaults restrike_max"
    required = [p for p in params.values() if p.default is inspect.Parameter.empty and p.name != "restrike_max"]
    positional = [None for p in required if p.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD]
    keywords = {p.name: None for p in required if p.kind is inspect.Parameter.KEYWORD_ONLY}
    with pytest.raises(TypeError, match="restrike_max"):
        entry(*positional, **keywords)


# ---- None: the import path and the compose-time counter-line -----------------------------------------------

def _subject() -> Subject:
    return Subject(degrees=(1, 3, 5, 4, 3, 2, 1, 7), pitch_levels=tuple(_SUBJECT_LEVELS), durations=tuple(_EIGHTHS),
                   alteration=None, zones=subject_zones(8, head_notes=3), gesture="fixture", home_key="C",
                   metre=(4, 4))


def _capture(captured: list, result: object) -> Callable:
    def spy(*_args: object, **kwargs: object) -> object:
        captured.append(kwargs["restrike_max"])
        return result
    return spy


@pytest.mark.parametrize("invertible, maker", [(True, "fill_library"), (False, "constructed_pairs")])
def check_an_imported_subjects_countersubjects_are_uncapped(monkeypatch: pytest.MonkeyPatch, invertible: bool,
                                                            maker: str) -> None:
    """frozen_subject_pairs (the import's fill) hands None to the solved and to the constructed maker."""
    import subject_generator.subject_dcp_bridge as bridge
    captured: list = []
    monkeypatch.setattr(bridge, maker, _capture(captured, []))
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                               invertible=invertible)
    bridge.frozen_subject_pairs(brief=brief, subject=_subject(), skeleton=["I"], seed=1, per_mode_limit=1)
    assert captured == [None]


def check_the_import_gates_its_pairs_uncapped(monkeypatch: pytest.MonkeyPatch) -> None:
    import subject_generator.subject_dcp_import as imported
    captured: list = []
    monkeypatch.setattr(imported, "frozen_subject_pairs", lambda **_kw: [_pair(cs1_levels=_CS1_TWICE)])
    monkeypatch.setattr(imported, "evaluate_pair", _capture(captured, None))
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    imported.solve_imported(subject=_subject(), brief=brief, skeletons=[("I",)], seed=1)
    assert captured == [None]


def check_the_import_layer_is_uncapped(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import subject_generator.subject_dcp_import_layer as import_layer
    captured: list = []
    monkeypatch.setattr(import_layer, "rows_of_import", lambda **_kw: [{"stem": "fixture"}])
    monkeypatch.setattr(import_layer, "layer_one", _capture(captured, (0, [])))
    import_layer.layer_import(frame_dir=tmp_path, name="fixture", metre=(4, 4), bars=1, harmonic_rhythm="bar",
                              rows=1)
    assert captured == [None]


def check_the_inversion_counter_line_is_uncapped(monkeypatch: pytest.MonkeyPatch,
                                                 request: pytest.FixtureRequest) -> None:
    """The compose-time counter-line (R1 exempts it): every draw hands None to the composer. The cache is cleared
    either side, so the spy's refusal is never served to another test."""
    import counterpoint.inversion_counter as counter
    counter._construct.cache_clear()
    request.addfinalizer(counter._construct.cache_clear)
    captured: list = []
    monkeypatch.setattr(counter, "compose_countersubject", _capture(captured, None))
    assert counter.inversion_counter(_pair(cs1_levels=_CS1_ONCE)) is None
    assert captured and set(captured) == {None}


# ---- the cap: every library-sweep path -------------------------------------------------------------------

class _Stop(Exception):
    """Raised by a pool spy once the task it was handed is captured: nothing is solved."""


def _pool_spy(captured: dict) -> Callable:
    def run_pool(**kwargs: object) -> None:
        captured["task"] = kwargs["task"]
        raise _Stop
    return run_pool


def check_the_two_voice_sweep_binds_the_library_cap(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """One binding for the stamp and the gates (addendum A10): the manifest's stamp records the cap the pool task
    hands its makers and gate."""
    import subject_generator.subject_dcp_run as run
    captured: dict = {}
    stamps: list[dict] = []
    real_stamp: Callable = run.sweep_subject_source

    def recorded_stamp(**kwargs: object) -> dict:
        stamps.append(real_stamp(**kwargs))
        return stamps[-1]
    monkeypatch.setattr(run, "sweep_subject_source", recorded_stamp)
    monkeypatch.setattr(run, "run_pool", _pool_spy(captured))
    with pytest.raises(_Stop):
        run.run_search(mode="major", length_bars=1, metre=(4, 4), harmonic_rhythm="bar", seeds=1, seed_base=0,
                       n=0, tempo=60, out=tmp_path, workers=1, log_file=None, skeletons=False, max_units=1,
                       manifest_limit=1, setup_logging=False)
    assert captured["task"].keywords["restrike_max"] == LIBRARY_LINE_RESTRIKE_MAX
    assert [stamp["restrike_max"] for stamp in stamps] == [LIBRARY_LINE_RESTRIKE_MAX]


def _layered_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, stamp: dict | None, captured: dict) -> None:
    """The layered sweep over a committed 2-voice manifest carrying *stamp* (None: a manifest that predates it)."""
    import yaml

    import subject_generator.subject_dcp_layered as layered
    from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname
    source: Path = tmp_path / "library" / frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", voice_count=2,
                                                        invertible=True)
    source.mkdir(parents=True)
    manifest: dict = {} if stamp is None else {"subject_source": stamp}
    (source / PRIZES_MANIFEST).write_text(yaml.safe_dump(manifest), encoding="ascii")
    monkeypatch.setattr(layered, "LIBRARY_ROOT", tmp_path / "library")
    monkeypatch.setattr(layered, "_select_layer_survivors", lambda **_kw: [{"home_mode": "major"}])
    monkeypatch.setattr(layered, "run_pool", _pool_spy(captured))
    layered.run_layered_sweep(mode="major", length_bars=1, metre=(4, 4), harmonic_rhythm="bar", n=0, tempo=60,
                              out=tmp_path / "out", workers=1, log_file=None, max_units=1, manifest_limit=1,
                              setup_logging=False)


def check_the_layered_sweep_binds_the_library_cap(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Over a 2-voice frame swept under the library cap, the layering hands that cap to its pool task."""
    captured: dict = {}
    with pytest.raises(_Stop):
        _layered_run(monkeypatch, tmp_path, {"product": "complex", "restrike_max": LIBRARY_LINE_RESTRIKE_MAX},
                     captured)
    assert captured["task"].keywords["restrike_max"] == LIBRARY_LINE_RESTRIKE_MAX


@pytest.mark.parametrize("stamp", [
    None, {"product": "complex"}, {"product": "complex", "restrike_max": LIBRARY_LINE_RESTRIKE_MAX + 1},
    {"product": "complex", "restrike_max": 0}], ids=["unstamped", "no_cap", "a_looser_cap", "a_stricter_cap"])
def check_the_layered_sweep_refuses_a_frame_not_swept_under_its_cap(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, stamp: dict | None,
) -> None:
    """MUST-REJECT (addendum A10, D003): the triples inherit the 2-voice frame's subjects and CS1 lines, so a frame
    whose stamp records no restrike_max (it predates the cap) or another value is refused before any unit runs,
    naming the 2-voice re-sweep."""
    captured: dict = {}
    with pytest.raises(AssertionError, match="Re-sweep the 2-voice frame"):
        _layered_run(monkeypatch, tmp_path, stamp, captured)
    assert captured == {}


def check_the_committed_frame_rerank_regates_under_the_library_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    # A tool script imports its siblings flat (blas_caps), so it is importable once tools/ is on the path.
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tools"))
    import dcp_rerank_manifest as rerank
    captured: list = []
    monkeypatch.setattr(rerank, "pair_from_survivor", lambda _row, _frame: (None, None))
    monkeypatch.setattr(rerank, "evaluate_pair", _capture(captured, None))
    rerank._reevaluate(rows=[{"seed": 1}], frame={})
    assert captured == [LIBRARY_LINE_RESTRIKE_MAX]


def check_a_sweep_unit_hands_its_cap_to_the_makers_and_the_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    """search_one -> search_seed -> (collect_pairs -> collect_pairs_via_solver) and evaluate_pair each hand on the
    cap they were given -- a sentinel, so a hop that substituted the constant or None is caught."""
    import subject_generator.subject_dcp_bridge as bridge
    import subject_generator.subject_dcp_pool as pool
    import subject_generator.subject_dcp_search as search
    seed_caps: list = []
    real_search_seed: Callable = search.search_seed

    def search_seed_spy(**kwargs: object) -> object:
        seed_caps.append(kwargs["restrike_max"])
        return real_search_seed(**kwargs)

    maker_caps: list = []
    gate_caps: list = []
    monkeypatch.setattr(pool, "search_seed", search_seed_spy)
    monkeypatch.setattr(bridge, "collect_complex_pairs", _capture(maker_caps, [_pair(cs1_levels=_CS1_ONCE)]))
    monkeypatch.setattr(search, "evaluate_pair", _capture(gate_caps, None))
    pool.search_one(1, ("major", 1, None), length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                    restrike_max=_SENTINEL)
    assert seed_caps == maker_caps == gate_caps == [_SENTINEL]


_LAYER_ROW: dict = {"home_mode": "major", "subject_degrees": [1, 2, 3, 4], "subject_durations": ["1/4"] * 4,
                    "subject_pitch_levels": [0, 1, 2, 3], "cs_degrees": [3, 2, 1, 7], "cs_durations": ["1/4"] * 4,
                    "cs_pitch_levels": [0, -1, -2, -3], "harmonic_skeleton": ["I"]}


def check_a_layered_unit_hands_its_cap_to_the_layering_and_the_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    import subject_generator.subject_dcp_bridge as bridge
    import subject_generator.subject_dcp_search as search
    layer_caps: list = []
    gate_caps: list = []
    triple = _pair(cs1_levels=_CS1_ONCE, cs2_levels=_CS2_TWICE)
    monkeypatch.setattr(bridge, "layer_cs2_on_survivor", _capture(layer_caps, [triple]))
    monkeypatch.setattr(search, "evaluate_pair", _capture(gate_caps, None))
    layer_one(1000, _LAYER_ROW, length_bars=1, metre=(4, 4), harmonic_rhythm="bar", distances=(7, 7), limit=1,
              restrike_max=_SENTINEL, price_shadow=False)
    assert layer_caps == gate_caps == [_SENTINEL]


def check_the_layering_hands_its_cap_to_the_cs2_solve(monkeypatch: pytest.MonkeyPatch) -> None:
    import subject_generator.subject_dcp_bridge as bridge
    from counterpoint.solve_layered import FrozenVoice
    solve_caps: list = []
    monkeypatch.setattr(bridge, "solve_layered", _capture(solve_caps, []))
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                               voice_count=3)
    quarters: list[Fraction] = [Fraction(1, 4)] * 4
    bridge.layer_cs2_on_survivor(
        brief=brief, subject=FrozenVoice(degrees=[1, 2, 3, 4], durations=quarters, pitch_levels=[0, 1, 2, 3]),
        cs1=FrozenVoice(degrees=[3, 2, 1, 7], durations=quarters, pitch_levels=[0, -1, -2, -3]),
        skeleton=["I"], distances=(7, 7), seed=1, limit=1, restrike_max=_SENTINEL, price_shadow=False)
    assert solve_caps == [_SENTINEL]


def check_the_makers_hand_their_cap_down_to_the_solve_and_the_walk(monkeypatch: pytest.MonkeyPatch) -> None:
    """fill_library -> solve_frozen_subject, and constructed_pairs -> compose_countersubject -> walk, each with the
    cap they were given."""
    import counterpoint.cs_build_compose as compose
    import counterpoint.cs_build_pairs as pairs
    import counterpoint.library as library
    from counterpoint.cs_build_table import cs_figure_table
    from counterpoint.duration_window import default_window
    from counterpoint.frame import MODE_PLAIN, SolveFrame
    from subject_generator.subject_dcp_bridge import resolve_slots
    frame = SolveFrame(metre=(4, 4), window=default_window(),
                       slots=resolve_slots(home_key="C", skeleton=["I"], n_bars=1, metre=(4, 4)),
                       voice_ranges={0: (29, 97), 1: (29, 97)}, n_bars=1, invertibility=MODE_PLAIN)
    solve_caps: list = []
    monkeypatch.setattr(library, "solve_frozen_subject", _capture(solve_caps, []))
    library.fill_library(frame_for_mode=lambda _mode: frame, subject=_subject(), per_mode_limit=1,
                         rng=random.Random(1), restrike_max=_SENTINEL, price_class=False,
                         modes=(MODE_PLAIN,))
    assert solve_caps == [_SENTINEL]
    walk_caps: list = []
    monkeypatch.setattr(compose, "walk", _capture(walk_caps, None))
    assert pairs.constructed_pairs(subject=_subject(), frame=frame, draws=1, arrival_degrees=frozenset({1, 3, 5}),
                                   table=cs_figure_table(), rng=random.Random(1), restrike_max=_SENTINEL) == []
    assert walk_caps and set(walk_caps) == {_SENTINEL}
