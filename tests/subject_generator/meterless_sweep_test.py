"""Falsifiers for subject legality, metre mapping and resumable checkpoints."""
import json
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import mido
import pytest
import yaml

from common.domain import Subject
from counterpoint.subject_accent_preference import accent_cost
from counterpoint.subject_search_melody import spell_melody, spelled_intervals_legal
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, QUARTER_COUNTS, frozen_window
from midi.subject_sweep_register import subject_solo_events
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_compose_pool import compose_pool, composing_frames
from subject_generator.subject_dcp_mapping import eligible_frames, fits_frame, mapped_subjects
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stage_one import StageOneCache, map_units, prepare_stage_one
from subject_generator.subject_dcp_subject_progress import candidate_stem, run_subject_draws
from subject_generator.subject_dcp_sweep_records import SweepPlan, open_sweep, record_progress, resume_sweep

_CROTCHET = Fraction(1, 4)
_QUAVER = Fraction(1, 8)
_SEMIQUAVER = Fraction(1, 16)
_FRAME = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"}


@pytest.mark.parametrize(("key", "opening"), [("C", 1), ("Am", 5)])
def check_composed_pool_is_distinct_unmetered_and_zoned(key: str, opening: int) -> None:
    pool = compose_pool(key=key, opening_degree=opening, seed=0)
    assert pool and len(set(pool)) == len(pool)
    lengths = {sum(item.durations) / QUARTER for item in pool}
    assert lengths <= set(QUARTER_COUNTS) and len(lengths) >= 3, lengths
    for item in pool:
        assert min(item.durations) >= _SEMIQUAVER and not any(d % _SEMIQUAVER for d in item.durations)
        assert item.melody.degrees[0] == opening
        assert item.head_notes is not None and item.spin_notes is not None
        assert 0 < item.head_notes <= item.spin_notes <= len(item.durations)
    assert compose_pool(key=key, opening_degree=opening, seed=0) == pool
    assert compose_pool(key=key, opening_degree=opening, seed=1) != pool


@pytest.mark.parametrize(("key", "degree", "levels", "legal"), [
    ("C", 1, (0, 3, 2), True),
    ("C", 1, (0, 3, 4), False),
    ("C", 1, (0, 3), False),
    ("C", 4, (0, 3, 2), False),
    ("C", 1, (0, 6, 5), False),
    ("Am", 7, (0, 3, 2), True),
    ("Am", 7, (0, 6, 5), True),
    ("Am", 7, (0, 3, 4), False),
])
def check_spelled_intervals_require_immediate_recovery(
    key: str, degree: int, levels: tuple[int, ...], legal: bool,
) -> None:
    melody = spell_melody(levels=levels, opening_degree=degree, key=key)
    assert spelled_intervals_legal(levels=melody.levels, pitches=melody.pitches, recover_leaps=True) == legal


def check_mapping_accent_and_barline() -> None:
    strong = (_QUAVER,) * 4 + (Fraction(1, 2),)
    late_beat = (_CROTCHET,) * 4
    offbeat = (_CROTCHET, _CROTCHET, _QUAVER, Fraction(3, 8))
    tied = (Fraction(3, 4), Fraction(1, 2), _CROTCHET, Fraction(1, 2))
    assert fits_frame(strong, metre=(4, 4), bars=1)
    assert fits_frame(late_beat, metre=(4, 4), bars=1)
    assert not fits_frame(late_beat, metre=(4, 4), bars=1, develop_phrasing=False)
    assert not fits_frame(offbeat, metre=(4, 4), bars=1)
    assert not fits_frame(tied, metre=(4, 4), bars=2)
    assert not fits_frame((_QUAVER,) * 8 + (Fraction(1, 2),), metre=(4, 4), bars=3)
    frames = eligible_frames(metre=None, bars=None, harmonic_rhythm="bar", invertible=True)
    assert {bars * Fraction(*metre) / QUARTER for metre, bars in frames} == set(QUARTER_COUNTS) - {2}
    # The 2-denominator metres left the sweep (de6ff9947): the campaign metres are 3/4, 4/4, 6/8 and 12/8.
    assert {metre for metre, bars in frames if bars == 1} == {(3, 4), (4, 4), (6, 8), (12, 8)}
    legacy = eligible_frames(metre=None, bars=None, harmonic_rhythm="bar", invertible=True,
                             develop_phrasing=False)
    assert ((3, 4), 1) not in legacy


def check_composing_pool_keeps_its_checkpoint_source_frames() -> None:
    assert list(composing_frames()) == [
        (metre, bars) for metre in ((3, 4), (4, 4), (6, 8)) for bars in (1, 2)]


# The 2-denominator metres left the sweep (de6ff9947); 12/8 is the added metre that remains.
@pytest.mark.parametrize(("metre", "closing"), [((12, 8), Fraction(3, 8))])
def check_added_metres_map_a_subject_with_an_aligned_close(
    metre: tuple[int, int], closing: Fraction,
) -> None:
    first = Fraction(*metre) - closing
    rhythm = (first - 2 * _QUAVER, _QUAVER, _QUAVER, closing)
    assert fits_frame(rhythm, metre=metre, bars=1)
    early_close = (*rhythm[:-2], rhythm[-2] - _SEMIQUAVER, closing + _SEMIQUAVER)
    assert not fits_frame(early_close, metre=metre, bars=1)


def check_mapping_rejects_a_final_note_that_occupies_the_entire_last_bar() -> None:
    first_bar = (_QUAVER,) * 8
    assert not fits_frame((*first_bar, Fraction(1)), metre=(4, 4), bars=2)
    assert fits_frame((*first_bar, Fraction(1, 2), Fraction(1, 2)), metre=(4, 4), bars=2)


def check_a_well_aligned_subject_can_close_on_a_quarter_or_a_minim() -> None:
    pool = compose_pool(key="Am", opening_degree=1, seed=0, min_notes=7)
    subjects = mapped_subjects(pool, metre=(4, 4), bars=1, limit=12)
    assert subjects and {s.durations[-1] for s in subjects} <= {_CROTCHET, Fraction(1, 2)}
    assert all(len(s.durations) >= 7 for s in subjects)


def check_mapping_refuses_fast_notes_and_non_campaign_metres() -> None:
    demisemiquaver = Fraction(1, 32)
    rhythm = (demisemiquaver,) * 8 + (_CROTCHET, Fraction(1, 2))
    assert len(rhythm) == 10 and sum(rhythm) == 4 * QUARTER
    assert not fits_frame(rhythm, metre=(4, 4), bars=1)
    eligible = (_QUAVER,) * 4 + (Fraction(1, 2),)
    assert fits_frame(eligible, metre=(4, 4), bars=1)
    for metre in ((2, 4), (2, 8), (4, 16), (5, 4)):
        assert not fits_frame(eligible, metre=metre, bars=2)
        assert not eligible_frames(metre=metre, bars=None, harmonic_rhythm="bar", invertible=True)


def check_metric_subdivisions_refine_the_solver_even_when_notes_are_coarser() -> None:
    rhythm = (_SEMIQUAVER,) * 8
    assert frozen_window(rhythm, metre=(4, 16)).unit == Fraction(1, 32)
    assert frozen_window(rhythm, metre=(2, 8)).unit == _SEMIQUAVER


def check_short_frame_can_pair_on_the_sixteenth_grid() -> None:
    from common.constants import LIBRARY_LINE_RESTRIKE_MAX
    from counterpoint.frame import MODE_PLAIN
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_bridge import collect_pairs_via_solver

    pool = compose_pool(key="Am", opening_degree=1, seed=0)
    subjects = mapped_subjects(pool, metre=(4, 4), bars=1, limit=1)
    subject, = subjects
    assert min(subject.durations) >= _SEMIQUAVER
    brief = build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    pairs, skeleton = collect_pairs_via_solver(brief=brief, seed=0, modes=(MODE_PLAIN,),
                                               restrike_max=LIBRARY_LINE_RESTRIKE_MAX, subjects=subjects)
    assert len(skeleton) == 1
    assert all(tuple(pair.subject_durations) == subject.durations for pair in pairs)


def check_mapping_skips_duplicates_before_solve() -> None:
    pool = compose_pool(key="C", opening_degree=1, seed=0)
    seeds, units, failed = map_units(seeds=[0, 1], units=[("major", 1, None)] * 2,
                                     cache={("C", 1, 0): pool, ("C", 1, 1): pool},
                                     metre=(4, 4), bars=2, limit=len(pool))
    assert seeds == [0, 1] and not failed
    assert units[0][3] and not units[1][3]


def check_stage_one_workers_produce_the_same_candidate_plan() -> None:
    first: StageOneCache = {}
    second: StageOneCache = {}
    units = [("major", 1, None), ("minor", 5, None)]
    prepare_stage_one(seeds=[0, 0], units=units, cache=first, workers=1, log_file=None)
    prepare_stage_one(seeds=[0, 0], units=units, cache=second, workers=2, log_file=None)
    assert first == second
    assert all(isinstance(pool, tuple) and pool for pool in first.values())


def check_stage_one_resume_reads_the_saved_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import subject_generator.subject_dcp_stage_one as stage

    kwargs = {"key": "C", "opening": 1, "seed": 0, "checkpoints": tmp_path}
    original = stage.search_stage_one(**kwargs)

    def must_skip(**ignored: object) -> None:
        raise AssertionError("completed unmetered batch composed twice")

    monkeypatch.setattr(stage, "compose_pool", must_skip)
    assert stage.search_stage_one(**kwargs) == original


def check_supported_fifth_and_preferred_intervals() -> None:
    def sonority(*pitches: int) -> list[tuple[Fraction, Fraction, int]]:
        return [(Fraction(0), _CROTCHET, p) for p in pitches]

    bare = accent_cost(sonority(48, 55, 60, 67), metre=(4, 4))
    supported = accent_cost(sonority(48, 55, 60, 64), metre=(4, 4))
    thirds = accent_cost(sonority(48, 52), metre=(4, 4))
    assert bare[0] == 1 and supported[0] == 0 and thirds < bare


def _subject_and_result() -> tuple[Subject, DcpSubjectResult]:
    pool = compose_pool(key="C", opening_degree=1, seed=0)
    subject, = mapped_subjects(pool, metre=(4, 4), bars=1, limit=1)
    row = {
        "home_mode": "major", "seed": 0, "kopfmotiv_notes": 2,
        "subject_degrees": subject.degrees, "subject_durations": subject.durations,
        "subject_pitch_levels": subject.pitch_levels,
        "cs_degrees": [3, 2], "cs_pitch_levels": [0, -1], "cs_durations": [Fraction(1, 2), Fraction(1, 2)],
    }
    pair, brief = pair_from_survivor(row, _FRAME)
    return subject, DcpSubjectResult(pair=pair, brief=brief, seed=0, certification=DcpCertification.from_pair(pair),
                                     stretto_offsets=(), richness=0.0, skeleton=("I", "V"))


def check_success_is_durable_before_next_draw_and_resume_skips_it(
    tmp_path: Path, caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("INFO", logger="dcp_subject_search")
    subject, result = _subject_and_result()
    next_subject = replace(subject, home_key="Am")
    stem = candidate_stem(subject)

    def next_draw() -> list:
        assert (tmp_path / f"{stem}.yaml").is_file()
        assert (tmp_path / f"{stem}.mid").is_file()
        return []

    def accept(pairs: list, *, start: int) -> list[DcpSubjectResult]:
        return [replace(result, ordinal=start)] if pairs else []

    kwargs = {"path": tmp_path, "brief": result.brief, "seed": 0, "tempo": 80, "accept": accept}
    assert run_subject_draws(draws=iter(((subject, lambda: [result.pair]), (next_subject, next_draw))),
                             **kwargs) == (1, 1)
    payload = yaml.safe_load((tmp_path / f"{stem}.yaml").read_text(encoding="utf-8"))
    assert len(payload["combinations"]) == 1
    midi = mido.MidiFile(tmp_path / f"{stem}.mid")
    first = next(msg.note for msg in midi.tracks[1] if msg.type == "note_on")
    assert first == subject_solo_events(subject)[0].pitch
    assert first in (60, 72)

    def must_skip() -> list:
        raise AssertionError("completed subject solved twice")

    assert run_subject_draws(draws=iter(((subject, must_skip), (next_subject, must_skip))), **kwargs) == (1, 1)
    assert [line for line in caplog.messages if line.startswith("Accepted ")] == [
        f"Accepted {stem} (1 of 1 combinations kept)"]


def check_failed_draw_does_not_stop_other_subjects(tmp_path: Path) -> None:
    subject, result = _subject_and_result()
    later = replace(subject, home_key="Am")

    def fail() -> list:
        raise RuntimeError("interrupted solver")

    with pytest.raises(AssertionError, match="1 incomplete subject"):
        run_subject_draws(draws=iter(((subject, fail), (later, list))), path=tmp_path, brief=result.brief,
                          seed=0, tempo=80, accept=lambda pairs, start: [])
    assert not (tmp_path / f"{candidate_stem(subject)}.done").exists()
    assert (tmp_path / f"{candidate_stem(later)}.done").exists()


def check_packer_exports_flat_combinations_from_existing_receipts(tmp_path: Path) -> None:
    from tools.dcp.dcp_pack_subjects import pack_frame
    from subject_generator.subject_dcp_promote import discover_manifests, promote_manifest

    subject, result = _subject_and_result()
    out = tmp_path / "run" / "4-4_1bar_bar_2v"
    progress = out / "sweep.yaml"
    record_progress(path=progress, frame=_FRAME, source={"product": "complex"}, count=1,
                    complete=[("major", 1, 0)], failed=[])
    run_subject_draws(draws=iter(((subject, lambda: [result.pair]),)), path=out / "candidates",
                      brief=result.brief, seed=0, tempo=80, accept=lambda pairs, start: [result])
    library = tmp_path / "library"
    assert pack_frame(progress, library)
    manifest, = discover_manifests(library)
    payload = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    row, = payload["subjects"]
    assert "prizes" not in payload and "grail_quality" not in row
    assert row["stem"].startswith(candidate_stem(subject))
    assert "strong_beat_bare_fifths" in row and "invertible_at" in row
    assert promote_manifest(src=manifest, dest_root=tmp_path / "committed", git_rev="test") == out.name


def check_minimum_notes_filters_the_search_before_mapping(tmp_path: Path) -> None:
    from subject_generator.subject_dcp_stage_one import search_stage_one

    trimmed = search_stage_one(key="C", opening=1, seed=0, checkpoints=tmp_path, min_notes=9)
    full = search_stage_one(key="C", opening=1, seed=0, checkpoints=tmp_path)
    assert trimmed == tuple(subject for subject in full if len(subject.durations) >= 9)
    assert trimmed and min(len(subject.durations) for subject in trimmed) >= 9
    assert search_stage_one(key="C", opening=1, seed=0, checkpoints=tmp_path, min_notes=9) == trimmed


def check_run_directories_are_unique_and_reopen_the_saved_plan(tmp_path: Path) -> None:
    plan = SweepPlan(configs=[_FRAME], seeds=1, seed_base=0, skeletons=False, max_units=1, tempo=80, min_notes=7)
    first = open_sweep(root=tmp_path, plan=plan)
    second = open_sweep(root=tmp_path, plan=plan)
    assert first != second and resume_sweep(first) == resume_sweep(second) == plan
    legacy = second / "run.json"
    payload = json.loads(legacy.read_text(encoding="utf-8"))
    del payload["develop_phrasing"]
    legacy.write_text(json.dumps(payload), encoding="utf-8")
    assert resume_sweep(second) == replace(plan, develop_phrasing=False)
