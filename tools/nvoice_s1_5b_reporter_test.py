"""tools/nvoice_s1_5b_reporter: S1.5b's dark seam reporter -- the census (vii) set equality, the totals E011 reads,
each stop printed loudly, and one real plan composed and read seam by seam.

Hand-built per-plan rows throughout (the rows layer's own shape, `nvoice_s1_5b_seams.plan_rows`), except the smoke
test. It measures ONE plan of the census population, of the genre whose Form is `PreludeArchModel`'s (read off the
genre files and the staged population, never named: M010), through the reporter's own `measure_plan`, as production
composes it: every consecutive span pair is a seam, and its spun_pedal seams are exactly census (vii)'s S1.5b rule on
that plan (`plan_census_candidates.pedal_after_spun` / `holder_rows`) -- the rule, never a measured number (E008).

Falsifiers (E007), each REFUSED or printed as a stop: a census (vii) set that misses a seam, one that has an extra, a
census row lacking a column read here; a plan production refused to compose read as a mismatch too; and every stop --
`disagree`, `off_pedal`, `gap`, `refusal`, `possible_refusal` and a plan production refused to compose -- each named
in the loud block itself (the per-plan and cross-check lines name it too, so they prove nothing), a P4-approved
refusal named there; a refused plan is counted apart from E011's share, never inside it.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_5a_render as render_layer  # noqa: E402
import nvoice_s1_5b_reporter as reporter  # noqa: E402
import nvoice_s1_5b_seams as seams  # noqa: E402
import plan_census_candidates as candidates  # noqa: E402
from composition_model.base import CompositionModel  # noqa: E402
from composition_model.prelude_arch import PreludeArchModel  # noqa: E402
from nvoice_reporter_shell import spun_population  # noqa: E402
from nvoice_s1_5a_render import Piece  # noqa: E402

_REFUSED = {"type": "AssertionError", "message_first_line": "x", "raised_at": "src/x.py:1"}


def _seam(*, bar: int, cls: str = candidates.SPUN_PEDAL, stops: tuple[str, ...] = (), acts: bool = False,
          refusal: bool = False, holder: str = "walk") -> dict[str, object]:
    """A seam row as the rows layer stages it; a pedal-entered one carries its entry columns."""
    row: dict[str, object] = {"prev_start": bar - 2, "bar": bar, "class": cls, "adjacent": seams.STOP_GAP not in stops,
                              "stops": list(stops)}
    if cls in candidates.PEDAL_ENTRY:
        row.update({"holder_classes": [holder, holder], "acts": acts, "refusal": refusal})
    return row


def _plan(*, seed: int, seams_: list[dict[str, object]], notes: int = 1000, ceiling: int = 0, loose: int = 0,
          approved: bool = False, a_refusal: dict[str, str] | None = None) -> dict[str, object]:
    entries = [s for s in seams_ if s["class"] in candidates.PEDAL_ENTRY]
    return {"genre": "g", "seed": seed, "stem": f"g_C_{seed}", "p4_approved": approved, "a_refusal": a_refusal,
            "notes": notes, "seams": seams_, "reachable": bool(entries), "refused": any(s["refusal"] for s in entries),
            "ceiling": ceiling, "loose_ceiling": loose}


# ---- the census (vii) set equality ------------------------------------------------------------------------------

def check_the_spun_pedal_seams_must_equal_census_vii() -> None:
    per_plan = [_plan(seed=1, seams_=[_seam(bar=5), _seam(bar=9, cls=candidates.PEDAL_PEDAL),
                                      _seam(bar=12, cls=candidates.PEDAL_SPUN)])]
    rows = [{"kind": candidates.KIND_B, "genre": "g", "seed": 1, "pedal_start": 5, "holder_class": "walk"},
            {"kind": candidates.KIND_B, "genre": "g", "seed": 2, "pedal_start": 5, "holder_class": "walk"},  # unread
            {"kind": candidates.KIND_A, "genre": "g", "seed": 1, "bar": 7}]
    got = reporter.cross_check(per_plan=per_plan, census_rows=rows)
    assert (got["verdict"], got["seams"], got["census"]) == (reporter.MATCH, 1, 1), "a pedal_pedal seam is not in (vii)"
    missing = reporter.cross_check(per_plan=per_plan, census_rows=[*rows, {**rows[0], "pedal_start": 20}])
    assert (missing["verdict"], missing["missing"]) == (reporter.MISMATCH, [["g", 1, 20, "walk"]])
    other_class = reporter.cross_check(per_plan=per_plan, census_rows=[{**rows[0], "holder_class": "drone"}])
    assert (other_class["verdict"], other_class["extra"]) == (reporter.MISMATCH, [["g", 1, 5, "walk"]])
    with pytest.raises(AssertionError, match="census \\(vii\\) row lacks"):
        reporter.cross_check(per_plan=per_plan, census_rows=[{"kind": candidates.KIND_B, "genre": "g", "seed": 1}])


def check_a_plan_production_refused_is_no_mismatch_too() -> None:
    """Its census rows cannot be read off a piece that was never composed: the refusal is its own stop."""
    per_plan = [_plan(seed=1, seams_=[_seam(bar=5)]), _plan(seed=2, seams_=[], notes=0, a_refusal=_REFUSED)]
    rows = [{"kind": candidates.KIND_B, "genre": "g", "seed": seed, "pedal_start": 5, "holder_class": "walk"}
            for seed in (1, 2)]
    got = reporter.cross_check(per_plan=per_plan, census_rows=rows)
    assert (got["verdict"], got["census"], got["missing"]) == (reporter.MATCH, 1, [])


# ---- the totals ---------------------------------------------------------------------------------------------------

def check_a_refused_plan_is_counted_apart_from_the_e011_share() -> None:
    per_plan = [_plan(seed=1, seams_=[_seam(bar=5, acts=True)], notes=1000, ceiling=4, loose=20),
                _plan(seed=2, seams_=[_seam(bar=5, refusal=True, holder="drone", stops=(seams.STOP_REFUSAL,))],
                      notes=500),
                _plan(seed=3, seams_=[_seam(bar=5, cls=candidates.SPUN_SPUN)], notes=700)]
    got = reporter.totals(per_plan=per_plan)
    e011 = got["e011"]
    assert (e011["reachable"], e011["refused_apart"], e011["notes"], e011["ceiling"], e011["loose_ceiling"]) == (
        1, [["g", 2]], 1000, 4, 20), "the refused plan and the unreached one are outside the share"
    assert (e011["min_share_percent"], e011["bar"], e011["ceiling_under_bar"], e011["loose_under_bar"]) == (
        2.0, 20.0, True, False)
    assert e011["shares"] == [{"genre": "g", "seed": 1, "notes": 1000, "ceiling": 4, "loose_ceiling": 20,
                               "ceiling_percent": 0.4, "loose_percent": 2.0}], "each share named, in percent"
    assert (got["seams"], got["classes"], got["acting"]) == (
        3, {candidates.SPUN_PEDAL: 2, candidates.SPUN_SPUN: 1}, [["g", 1, 5]])


# ---- the stops, printed loudly ------------------------------------------------------------------------------------

def _loud(out: str) -> str:
    """The loud block alone: what follows its banner (the per-plan and cross-check lines name a stop too)."""
    banner = "!!! S1.5b M-DATA STOP"
    assert banner in out, out
    return out[out.index(banner):]


@pytest.mark.parametrize("stop", seams.SEAM_STOPS)
def check_every_seam_stop_is_printed_loudly(stop: str, capsys: pytest.CaptureFixture[str]) -> None:
    per_plan = [_plan(seed=1, seams_=[_seam(bar=5, stops=(stop,))], approved=True)]
    total = reporter.totals(per_plan=per_plan)
    assert total["stops"][stop] == [["g", 1, 3, 5]]
    reporter.report(per_plan=per_plan, total=total, check={"verdict": reporter.MATCH, "missing": [], "extra": []})
    loud = _loud(capsys.readouterr().out)
    assert f"stops ['{stop}']" in loud, loud
    refusal = stop in (seams.STOP_REFUSAL, seams.STOP_POSSIBLE_REFUSAL)
    assert total["p4_approved_refusals"] == ([["g", 1, 5, stop]] if refusal else []), "an approved refusal is named"
    assert (f"P4-approved refusals [['g', 1, 5, '{stop}']]" if refusal else "P4-approved refusals []") in loud, loud


def check_a_plan_production_refused_is_a_stop(capsys: pytest.CaptureFixture[str]) -> None:
    per_plan = [_plan(seed=1, seams_=[], notes=0, a_refusal=_REFUSED)]
    total = reporter.totals(per_plan=per_plan)
    assert total["stops"][reporter.COMPOSE_REFUSAL] == [["g", 1]]
    reporter.report(per_plan=per_plan, total=total, check={"verdict": reporter.MATCH, "missing": [], "extra": []})
    loud = _loud(capsys.readouterr().out)
    assert f"stops ['{reporter.COMPOSE_REFUSAL}']" in loud, loud


def check_a_mismatch_alone_is_printed_loudly_and_a_clean_run_is_not(capsys: pytest.CaptureFixture[str]) -> None:
    per_plan = [_plan(seed=1, seams_=[_seam(bar=5)])]
    total = reporter.totals(per_plan=per_plan)
    reporter.report(per_plan=per_plan, total=total, check={"verdict": reporter.MATCH, "missing": [], "extra": []})
    assert "M-DATA STOP" not in capsys.readouterr().out
    reporter.report(per_plan=per_plan, total=total,
                    check={"verdict": reporter.MISMATCH, "missing": [["g", 1, 9, "walk"]], "extra": []})
    loud = _loud(capsys.readouterr().out)
    assert "missing [['g', 1, 9, 'walk']] extra []; stops []" in loud, loud


# ---- one real plan -----------------------------------------------------------------------------------------------

def check_one_real_plan_is_read_seam_by_seam(monkeypatch: pytest.MonkeyPatch) -> None:
    """The smoke test (module docstring): the arch genre's first census plan, measured by the reporter's own
    `measure_plan` as `main` measures it; the render layer is spied on, never replaced, so the piece it composed is
    read back without composing twice."""
    models, keys = spun_population(census_topic=reporter.CENSUS_TOPIC, filters=[])
    genre, seed, home_key = next(key for key in keys if isinstance(models[key[0]], PreludeArchModel))
    composed: list[Piece] = []
    real = render_layer.render

    def spy(*, request: Mapping[str, object], model: CompositionModel) -> Piece:
        composed.append(real(request=request, model=model))
        return composed[-1]
    monkeypatch.setattr(reporter.render_layer, "render", spy)
    got = reporter.measure_plan(genre=genre, seed=seed, home_key=home_key, model=models[genre], approved=True)
    (piece,) = composed
    assert piece.refusal is None and piece.plan is not None, piece.refusal
    assert (got["genre"], got["seed"], got["stem"], got["p4_approved"], got["a_refusal"]) == (
        genre, seed, piece.stem, True, None)
    specs = sorted(piece.plan.figurations, key=lambda f: f.start_bar)
    assert [(s["prev_start"], s["bar"]) for s in got["seams"]] == [(a.start_bar, b.start_bar)
                                                                    for a, b in zip(specs, specs[1:])]
    rule = {(row["pedal_start"], row["holder_class"])
            for row in candidates.holder_rows(pairs=candidates.pedal_after_spun(piece.plan.figurations))}
    assert rule, "the arch's GATHER enters from a spun span, so the smoke test reads a pedal-entered seam"
    assert {(s["bar"], s["holder_classes"][0]) for s in got["seams"] if s["class"] == candidates.SPUN_PEDAL} == rule
    assert got["notes"] == len(piece.notes) and got["reachable"]
