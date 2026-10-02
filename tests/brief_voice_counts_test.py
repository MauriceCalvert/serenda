"""Tests for the voice count from the consort and the per-formation genre keys (stage KB3.4; nvoice_parts.md S2.5,
the voice-count ruling 2026-09-28; R10, prelude_voices.md S9).

The keyboard prelude DECLARES `voice_counts: [2, 3]`: N is its consort's part count, and its texture, register slice
and metre exclusions are written per formation, projected on the consort's. Every property ships with the case it
must REJECT.
"""
from pathlib import Path

import pytest
import yaml

from brief.brief_formation_keys import project_formation_keys
from brief.brief_resolver import resolve
from brief.brief_resolver_texture import resolve_texture
from driver_scoring import AFFECTS_DIR, GENRES_DIR

_PRELUDE: dict = yaml.safe_load((GENRES_DIR / "prelude.yaml").read_text(encoding="utf-8"))


def _prelude(**brief: object):
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                   brief={"genre": "prelude", "home_key": "C", "seed": 1, **brief})


def check_the_default_consort_composes_two_voices_as_before() -> None:
    resolved = _prelude()
    assert (resolved.voice_count, resolved.texture, resolved.register_slice) == (2, "runner_companions_2v", "preludes")


def check_a_duo_consort_reads_the_two_voice_rows() -> None:
    """Set SD composes the prelude on violin_cello (formation duo_2): the 2v rows, as before KB3.4."""
    resolved = _prelude(consort="violin_cello")
    assert (resolved.voice_count, resolved.texture, resolved.register_slice) == (2, "runner_companions_2v", "preludes")


def check_the_hand_free_consort_composes_three_voices_in_four_four() -> None:
    """harpsichord3_free seats three parts on keyboard_3: N=3, the 3v preset, the 3-row frame, and R10's 4/4 for every
    seed (the exclusion leaves 4/4 alone of the pool -- a newly mined pool metre would show here)."""
    for seed in range(1, 13):
        resolved = _prelude(consort="harpsichord3_free", seed=seed)
        assert (resolved.voice_count, resolved.texture, resolved.register_slice) == (
            3, "runner_companions_3v", "preludes_3v")
        assert tuple(resolved.metre) == (4, 4), (seed, resolved.metre)


def check_a_consort_of_a_count_the_genre_does_not_admit_is_refused() -> None:
    """REJECT: harpsichord4 seats four parts; the prelude admits [2, 3]."""
    with pytest.raises(AssertionError, match="consort 'harpsichord4' seats 4 parts; the genre admits \\[2, 3\\]"):
        _prelude(consort="harpsichord4")


def check_a_brief_voice_count_contradicting_the_consort_is_refused() -> None:
    """REJECT: N is the consort's; a brief stating another is checked, never obeyed."""
    with pytest.raises(AssertionError, match="seats 3 parts; the genre admits \\[2, 3\\] and the brief states "
                                             "voice_count 2"):
        _prelude(consort="harpsichord3_free", voice_count=2)


def check_a_brief_never_sets_the_admitted_counts() -> None:
    """REJECT: `voice_counts` is the genre's declaration, never a brief's."""
    with pytest.raises(AssertionError, match="a brief never sets `voice_counts`"):
        _prelude(voice_counts=[2, 3])


def check_a_fixed_count_is_never_overridden_by_a_brief() -> None:
    """REJECT: a fixed count is the genre's identity (S2.5: no second source)."""
    with pytest.raises(AssertionError, match="fixes voice_count 2; the brief states 3"):
        resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                brief={"genre": "invention", "home_key": "C", "seed": 1, "voice_count": 3})


def _genre_dir(tmp_path: Path, **changes: object) -> Path:
    data = {**_PRELUDE, **changes}
    for key in [k for k, v in changes.items() if v is None]:
        del data[key]
    (tmp_path / "prelude.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp_path


def check_a_genre_stating_both_counts_or_neither_is_refused(tmp_path: Path) -> None:
    """REJECT: exactly one of `voice_count` / `voice_counts`."""
    for changes in ({"voice_count": 2}, {"voice_counts": None}):
        genres = _genre_dir(tmp_path, **changes)
        with pytest.raises(AssertionError, match="states exactly one of `voice_count`"):
            resolve(genres_dir=genres, affects_dir=AFFECTS_DIR, brief={"genre": "prelude", "home_key": "C", "seed": 1})


def check_a_declared_genre_writing_a_plain_per_formation_key_is_refused(tmp_path: Path) -> None:
    """REJECT: on a voice_counts genre a plain `metre_exclude` would share keyboard_2's ruling with keyboard_3 (and
    silently drop R10)."""
    genres = _genre_dir(tmp_path, metre_exclude=[])
    with pytest.raises(AssertionError, match="each of \\['texture', 'register_slice', 'metre_exclude'\\] it writes "
                                             "is a map"):
        resolve(genres_dir=genres, affects_dir=AFFECTS_DIR, brief={"genre": "prelude", "home_key": "C", "seed": 1})


def check_the_projection_takes_the_formation_row_and_passes_plain_values() -> None:
    merged = {"texture": {"keyboard_2": "a", "keyboard_3": "b"}, "register_slice": "preludes", "metre": [4, 4]}
    assert project_formation_keys(merged=merged, formation="keyboard_3", source="probe") == {
        "texture": "b", "register_slice": "preludes", "metre": [4, 4]}


def check_a_map_with_no_row_for_the_formation_is_refused() -> None:
    """REJECT: a formation the map does not cover, and a map meeting a piece with no consort (no formation)."""
    merged = {"texture": {"keyboard_2": "a"}}
    for formation in ("keyboard_4_rh", None):
        with pytest.raises(AssertionError, match="`texture` is written per formation"):
            project_formation_keys(merged=merged, formation=formation, source="probe")


def check_a_preset_not_written_for_the_formation_is_refused() -> None:
    """REJECT: the 2v preset names keyboard_2, duo_2 and one_player_2 -- not keyboard_3 (S3.3: the preset names the
    formation it is written for)."""
    with pytest.raises(AssertionError, match="is written for formations"):
        resolve_texture(merged={"texture": "runner_companions_2v"}, composition_model="device_schedule",
                        voice_count=2, contract="swap_dialogue", formation="keyboard_3")
