"""Tests for the 3-voice layering policy (stage A of the sg build order).

The CS2 layerer reads the ONE curated manifest and UNIONS its `prizes:` and `subjects:`
spans (operator ruling 2026-09-01; the retired complete `subject_all.yaml` is gone), so a
prize truncated out of the capped `subjects:` span is still layered. Promotion refuses an
un-finalized manifest (a prize row with an empty stem, or a prize stem whose `.mid` is
absent). And the pool's manifest-rewrite cadence (every `_REWRITE_EVERY` units, not per
unit) leaves the SAME final ranking as a rewrite-every-unit run.
"""
from fractions import Fraction
from pathlib import Path

import pytest

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_layered import _select_layer_survivors
from subject_generator.subject_dcp_promote import _refuse_unfinalized
from subject_generator.subject_dcp_search import DcpSubjectResult


# --- stage A step 1: _select_layer_survivors unions the two spans -----------------------

def _row(
    *, mode: str, degrees: list[int], invertible_at: list[int], stem: str | None = "s",
) -> dict:
    """A committed-manifest survivor row, the fields _select_layer_survivors reads."""
    return {
        "home_mode": mode, "subject_degrees": degrees,
        "subject_durations": ["1/4"] * len(degrees), "invertible_at": invertible_at,
        "harmonic_skeleton": ["I"], "stem": stem,
    }


def check_select_layer_survivors_unions_prizes_absent_from_subjects() -> None:
    """A prize present in `prizes:` but truncated out of the capped `subjects:` span is
    still layered -- the falsifier for reading `subjects:` alone (which on the 1-bar frame
    is the top 500 of 2,216 prizes, dropping 1,716 grail subjects)."""
    prize_only: dict = _row(mode="major", degrees=[1, 2, 3], invertible_at=[8, 10, 12])
    shared: dict = _row(mode="minor", degrees=[3, 2, 1], invertible_at=[8, 10, 12])
    manifest: dict = {"prizes": [prize_only, shared], "subjects": [shared]}
    rows: list[dict] = _select_layer_survivors(manifest=manifest, mode="both", max_units=0)
    identities: set = {
        (r["home_mode"], tuple(r["subject_degrees"])) for r in rows
    }
    assert identities == {("major", (1, 2, 3)), ("minor", (3, 2, 1))}, identities
    assert len(rows) == 2, "the prize appearing in both spans is deduped to one row"


def check_select_layer_survivors_dedups_by_subject_not_stem() -> None:
    """Dedup is by SUBJECT identity, never by `stem`: two DISTINCT prizes in an un-finalized
    manifest both carry a null stem, and a stem-keyed dedup would collapse them to one."""
    a: dict = _row(mode="major", degrees=[1, 2, 3], invertible_at=[8, 10, 12], stem=None)
    b: dict = _row(mode="major", degrees=[3, 2, 1], invertible_at=[8, 10, 12], stem=None)
    rows: list[dict] = _select_layer_survivors(
        manifest={"prizes": [a, b], "subjects": []}, mode="both", max_units=0)
    assert len(rows) == 2, "two distinct null-stem prizes must both survive the dedup"


def check_select_layer_survivors_keeps_only_octave_invertible() -> None:
    """Only octave-invertible rows are layerable (the triple's admission needs S x CS1
    octave-invertible); a tenth/twelfth-only prize is excluded, and an all-excluded
    manifest throws rather than layering nothing."""
    octave: dict = _row(mode="major", degrees=[1, 2, 3], invertible_at=[8, 10])
    no_octave: dict = _row(mode="major", degrees=[5, 6, 7], invertible_at=[10, 12])
    rows: list[dict] = _select_layer_survivors(
        manifest={"prizes": [octave, no_octave], "subjects": []}, mode="both", max_units=0)
    assert [tuple(r["subject_degrees"]) for r in rows] == [(1, 2, 3)], rows
    with pytest.raises(AssertionError, match="octave-invertible"):
        _select_layer_survivors(
            manifest={"prizes": [no_octave], "subjects": []}, mode="both", max_units=0)


# --- stage A step 3: promotion refuses an un-finalized manifest -------------------------

def check_promote_refuses_prize_row_with_empty_stem(tmp_path: Path) -> None:
    """A prize row with an empty stem is an un- or partly-finalized sweep -- refused, with
    the finalizer named as the fix."""
    src: Path = tmp_path / "subject_prizes.yaml"
    manifest: dict = {"prizes": [{"stem": None, "subject_degrees": [1, 2, 3]}]}
    with pytest.raises(AssertionError, match="empty stem"):
        _refuse_unfinalized(src=src, manifest=manifest)


def check_promote_refuses_prize_whose_demo_is_absent(tmp_path: Path) -> None:
    """A prize whose `.mid` demo is not beside the manifest is a manifest divorced from its
    demos -- refused, since promotion mirrors demos verbatim and will not fabricate them."""
    src: Path = tmp_path / "subject_prizes.yaml"
    manifest: dict = {"prizes": [{"stem": "prize_C_0_00"}]}
    with pytest.raises(AssertionError, match=r"no `.mid`"):
        _refuse_unfinalized(src=src, manifest=manifest)


def check_promote_accepts_a_finalized_prize_span(tmp_path: Path) -> None:
    """A prize whose stem is stamped and whose `.mid` sits beside the manifest passes."""
    src: Path = tmp_path / "subject_prizes.yaml"
    (tmp_path / "prize_C_0_00.mid").write_text("x", encoding="ascii")
    _refuse_unfinalized(src=src, manifest={"prizes": [{"stem": "prize_C_0_00"}]})


# --- stage A step 4: the rewrite cadence leaves the same final ranking -------------------

def _mk_result(seed: int) -> DcpSubjectResult:
    """A minimal distinct survivor per seed (module-level so the process pool can pickle
    the task that builds it)."""
    degrees: list[int] = [1, (seed % 5) + 2, 3]
    n: int = len(degrees)
    q: list[Fraction] = [Fraction(1, 4)] * n
    pair = GeneratedSubjectPair(
        subject_degrees=degrees, subject_durations=q,
        answer_degrees=degrees, answer_durations=q, answer_type="tonal",
        cs1_degrees=[1] * n, cs1_durations=q, cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[d - degrees[0] for d in degrees],
        cs1_pitch_levels=[0] * n, cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=n, fortspinnung_end=n, kadenz_end=n,
                           codetta_end=None),
        home_key="C", metre=(4, 4),
    )
    cert = DcpCertification(
        faults_by_distance=tuple((d, 0) for d in (7, 9, 11)),
        shift_by_distance=tuple((d, d + 7) for d in (7, 9, 11)),
    )
    return DcpSubjectResult(
        pair=pair, brief=a_brief(seed=seed), seed=seed, certification=cert,
        stretto_offsets=(), richness=0.5, unit=("major", 1, seed), ordinal=0,
    )


def _cadence_task(seed: int, unit: object) -> tuple[int, list[DcpSubjectResult]]:
    """A pool task standing in for search_one/layer_one: one distinct survivor per unit."""
    return 1, [_mk_result(seed)]


def check_rewrite_cadence_leaves_the_same_final_ranking(monkeypatch) -> None:
    """The final manifest a killed-run cadence (rewrite every _REWRITE_EVERY units) writes is
    identical to a rewrite-every-unit run -- the final rewrite always covers the full
    accumulated set. Falsifier: a cadence that dropped late units from the final write."""
    from subject_generator import subject_dcp_pool as pool
    seeds: list[int] = [0, 1, 2]
    units: list[object] = [("major", 1, None)] * 3
    last_ranked: dict[str, list[int]] = {}

    def _capture(name: str):
        def _rw(ranked: list[DcpSubjectResult], pairs: int,
                completed: list, failed: list) -> None:
            last_ranked[name] = [r.seed for r in ranked]
        return _rw

    unit_id = lambda s, ua: (ua[0], ua[1], s)   # noqa: E731 (test-local)
    monkeypatch.setattr(pool, "_REWRITE_EVERY", 25)
    _, ret_batched, done_b, failed_b = pool.run_pool(
        seeds=seeds, unit_args=units, unit_id=unit_id, task=_cadence_task, workers=1,
        log_file=None, rewrite_manifest=_capture("batched"))
    monkeypatch.setattr(pool, "_REWRITE_EVERY", 1)
    _, ret_every, done_e, failed_e = pool.run_pool(
        seeds=seeds, unit_args=units, unit_id=unit_id, task=_cadence_task, workers=1,
        log_file=None, rewrite_manifest=_capture("every"))

    assert last_ranked["batched"] == last_ranked["every"], last_ranked
    assert [r.seed for r in ret_batched] == [r.seed for r in ret_every], "return matches too"
    assert len(last_ranked["batched"]) == 3, "the final write covers every unit"
    assert not failed_b and not failed_e, "no unit crashed"
    assert sorted(done_b) == sorted(done_e) == [("major", 1, 0), ("major", 1, 1),
                                                ("major", 1, 2)], "completed units recorded"
