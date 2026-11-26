"""Falsifiable tests for the assembly container (genre_taxonomy.md Phase 5).

Every shipped suite names dance presets culled at ca21c0b0, so all three are PARKED (operator
ruling 2026-09-15, finding #0375): `compose_suite` refuses them before composing, naming what is
missing. These pin that refusal, the gate behind it (it must accept a suite of live presets and
reject a missing or path-shaped movement), the hard error for an unknown assembly, and the suite
mapping's exact keys (the retired `instrumentation:` list refused). The key-unity, movement-order,
fault-clean and contrast checks come back when a suite is rebuilt on live presets.
"""

from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from assembly import suite_composer, suite_plan
from common.domain import Note
from assembly.assembly_presets import assert_movements_composable
from assembly.suite_composer import compose_suite
from assembly.suite_plan import load_suite_plan
from assembly.suite_plan import movement_genres as _movement_genres
from driver_scoring import GENRES_DIR
from tests.genre_fixture import a_composable_genre

_SHIPPED_SUITES: tuple[str, ...] = ("suite", "partita", "florence")


def check_every_shipped_suite_is_parked_naming_its_missing_presets() -> None:
    for occasion in _SHIPPED_SUITES:
        missing = [g for g in _movement_genres(occasion)
                   if not (GENRES_DIR / f"{g}.yaml").is_file()]
        assert missing, f"{occasion} names no missing preset: un-park it and restore its checks"
        with pytest.raises(AssertionError, match="is PARKED") as refused:
            compose_suite(occasion=occasion, home_key="C", seed=42, output_dir=None,
                          trace=False, humanise_profile=None)
        for genre in missing:
            assert repr(genre) in str(refused.value), (genre, str(refused.value))


def check_the_gate_accepts_a_suite_of_live_presets() -> None:
    assert_movements_composable(genres=("prelude", "sarabande", "minuet"), occasion="fixture",
                                genres_dir=GENRES_DIR)


def check_the_gate_rejects_a_missing_preset() -> None:
    with pytest.raises(AssertionError, match="'gigue'"):
        assert_movements_composable(genres=("sarabande", "gigue"), occasion="fixture",
                                    genres_dir=GENRES_DIR)


@pytest.mark.parametrize("genre", ["../genres/minuet", "genres\\minuet", "..", ".", ""])
def check_the_gate_rejects_a_path_shaped_movement_name(genre: str) -> None:
    with pytest.raises(AssertionError, match="not a bare preset name"):
        assert_movements_composable(genres=(genre,), occasion="fixture", genres_dir=GENRES_DIR)


def check_unknown_assembly_rejected() -> None:
    with pytest.raises(AssertionError, match="no movement sequence"):
        _movement_genres("nonesuch")


def check_a_suite_mapping_carrying_instrumentation_is_refused(tmp_path: Path) -> None:
    """REJECT (L021; nvoice_parts.md S10.6 item 158): a suite mapping names only its consort and movements (or
    chains); the retired `instrumentation:` list is refused naming the key, never silently ignored."""
    suites: Path = tmp_path / "suites.yaml"
    suites.write_text(yaml.safe_dump({"suites": {"fixture": {
        "instrumentation": ["recorder_alto", "viol_bass"], "movements": [a_composable_genre()]}}}),
        encoding="utf-8")
    with pytest.raises(AssertionError, match=r"sets key\(s\) \['instrumentation'\]"):
        suite_plan.load_suite_plan("fixture", path=suites)


def check_a_suite_of_chains_draws_one_per_work_and_every_chain_is_reachable() -> None:
    """toccata_implement.md S4g: `capriccio_work` draws ONE named chain by the work's seed, the same for the same seed,
    and over seeds every chain (his "different seeds should produce toccatas with different structures")."""
    chains: dict = yaml.safe_load(suite_plan.SUITES_PATH.read_text(encoding="utf-8"))["suites"]["capriccio_work"]["chains"]
    assert {suite_plan.drawn_chain("capriccio_work", seed=s) for s in range(1000, 1060)} == set(chains)
    assert suite_plan.drawn_chain("capriccio_work", seed=1004) == suite_plan.drawn_chain("capriccio_work", seed=1004)
    assert suite_plan.drawn_chain("capriccio_fugue", seed=1004) is None, "a suite of one list draws nothing"
    for name, movements in chains.items():
        genres = [m["genre"] for m in movements]
        assert genres == ["capriccio", "sinfonia"], name  # the fugue in three parts (toccata.md S6aa, S6 item 9)
    four: dict = yaml.safe_load(suite_plan.SUITES_PATH.read_text(encoding="utf-8"))["suites"]["capriccio_work_four"]
    assert set(four["chains"]) == set(chains), "the four-part work draws the same chains"
    assert all([m["genre"] for m in ms] == ["capriccio", "fugue"] for ms in four["chains"].values())


@pytest.mark.parametrize("spec, match", [
    ({"movements": ["x"], "chains": {"a": ["x"]}}, "exactly one"),
    ({"consort": "harpsichord"}, "exactly one"),
    ({"chains": {}}, "non-empty mapping"),
])
def check_a_malformed_suite_of_chains_is_refused(spec: dict, match: str, tmp_path: Path) -> None:
    suites: Path = tmp_path / "suites.yaml"
    suites.write_text(yaml.safe_dump({"suites": {"fixture": spec}}), encoding="utf-8")
    with pytest.raises(AssertionError, match=match):
        suite_plan.load_suite_plan("fixture", seed=1, path=suites)


def check_a_suite_of_chains_needs_the_works_seed() -> None:
    with pytest.raises(AssertionError, match="seed is needed"):
        suite_plan.load_suite_plan("capriccio_work")


def check_the_capriccio_fugue_suite_is_live_and_takes_an_explicit_seed(monkeypatch: pytest.MonkeyPatch) -> None:
    """toccata.md S6o.1: the capriccio, then its fugue, one consort; an explicit seed names a movement's draw outright
    (a fugue whose salted seed its planner refuses), the other keeps the salt; a seed list of the wrong length is
    refused before anything composes."""
    assert all((GENRES_DIR / f"{g}.yaml").is_file() for g in _movement_genres("capriccio_fugue"))
    briefs: list[dict] = []
    monkeypatch.setattr(suite_composer, "compose", lambda brief_dict, **_kw: briefs.append(brief_dict) or _composed())
    compose_suite(occasion="capriccio_fugue", home_key="Dm", seed=1002, seeds=(None, 1002), trace=False,
                  humanise_profile=None)
    assert [b.get("opening_cell") for b in briefs] == [None, [2, 2, -2]], "the fugue takes the capriccio's opening cell"
    assert [(b["genre"], b["seed"], b["consort"]) for b in briefs] == [
        ("capriccio", 1002, "harpsichord"), ("fugue", 1002, "harpsichord")]
    # toccata_implement.md D1: the fugue's episodes walk; the capriccio carries no walk. The fugue preset walks too
    # since 2026-10-09 (design_fortspinnung.md S8.14.15), the same population the suite names.
    assert [b.get("episode_idiom") for b in briefs] == [None, "wtc4"]
    assert yaml.safe_load((GENRES_DIR / "fugue.yaml").read_text(encoding="utf-8"))["episode_idiom"] == "wtc4"
    # S4a V and S4c: the fugue's middle statements varied, in this suite only; the capriccio's body is the chordal one
    # (S4i: the sequence body, whose links that slice varied, retired on his ear).
    assert [b.get("restatement_variation") for b in briefs] == [None, "toccata_fugues"]
    assert [b.get("idiom") for b in briefs] == ["chordal", None]
    for genre in ("fugue", "capriccio"):
        assert "restatement_variation" not in yaml.safe_load((GENRES_DIR / f"{genre}.yaml").read_text(encoding="utf-8"))
    with pytest.raises(AssertionError, match="one entry a movement"):
        compose_suite(occasion="capriccio_fugue", home_key="Dm", seed=1002, seeds=(1002,), trace=False,
                      humanise_profile=None)
    briefs.clear()
    compose_suite(occasion="capriccio_fugue", home_key="C", seed=1000, consorts=(None, "recorder_quartet"),
                  trace=False, humanise_profile=None)
    assert [b["consort"] for b in briefs] == ["harpsichord", "recorder_quartet"]
    with pytest.raises(AssertionError, match="explicit consorts"):
        compose_suite(occasion="capriccio_fugue", home_key="C", seed=1000, consorts=("x", "y", "z"), trace=False,
                      humanise_profile=None)


def _composed(stem: str | None = None) -> SimpleNamespace:
    """A movement as composed: its opening (D F A in 16ths) is what `head_from: opening` reads (S4c item 8)."""
    opening = [Note(pitch=p, onset=Fraction(i, 16), duration=Fraction(1, 16), voice=0, degree=1, local_key="Dm")
               for i, p in enumerate((62, 65, 69, 65))]
    return SimpleNamespace(notes=opening, brief=SimpleNamespace(metre=(4, 4), home_key='Dm'), drawn_subject=stem)


def check_the_imitation_suite_hands_the_body_to_a_short_slow_section_with_its_own_subject(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """toccata_implement.md S4e: the capriccio's body is the `imitation` idiom; the slow section is short (its bars range,
    one development key), marched (no walk), at its own tempo; the fugue avoids the subject the slow section played."""
    briefs: list[dict] = []
    stems = iter((None, "prize_slow", "prize_fugue"))
    monkeypatch.setattr(suite_composer, "compose",
                        lambda brief_dict, **_kw: briefs.append(brief_dict) or _composed(next(stems)))
    compose_suite(occasion="capriccio_imitation_fugue", home_key="Dm", seed=1002, seeds=(None, None, 1002),
                  trace=False, humanise_profile=None)
    assert [b["genre"] for b in briefs] == ["capriccio", "fugue", "fugue"] and briefs[0]["idiom"] == "imitation"
    assert (briefs[1]["development_keys"], briefs[1]["body_bars_range"]) == (1, [18, 26])
    # The slow section names the march outright ("" over the walking fugue preset, the brief overlaying the file).
    assert [b.get("episode_idiom") for b in briefs] == [None, "", "wtc4"], "the slow section marches"
    assert [b.get("avoid_subjects") for b in briefs] == [None, [], ["prize_slow"]], "each its own subject"


def check_every_shipped_suite_loads_its_consort() -> None:
    """CONTROL: the exact-keys refusal keeps every shipped suite loadable, and a mapping's consort is the one its
    data names (read from the suites file, never copied from it)."""
    data: dict = yaml.safe_load(suite_plan.SUITES_PATH.read_text(encoding="utf-8"))
    suites: dict = data["suites"]
    assert any(isinstance(spec, dict) for spec in suites.values()), (
        "no shipped suite is a mapping -- the control never reaches the exact-keys refusal")
    for occasion, spec in suites.items():
        expected: object = spec.get("consort") if isinstance(spec, dict) else None
        assert suite_plan.load_suite_plan(occasion, seed=1).consort == expected, occasion


def check_sonata_da_chiesa_declares_four_movements_and_relative_adagio() -> None:
    plan = load_suite_plan("sonata_da_chiesa", seed=1000)
    assert plan.consort == "violin_cello"
    assert [movement.genre for movement in plan.movements] == [
        "sonata_grave", "fugue_a_due", "sonata_adagio", "sonata_vivace",
    ]
    assert [m.home_key("D") for m in plan.movements] == ["D", "D", "Bm", "D"]
    assert [m.home_key("Dm") for m in plan.movements] == ["Dm", "Dm", "F", "Dm"]
