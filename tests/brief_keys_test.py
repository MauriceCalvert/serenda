"""The genre-file and brief allowlist (#0380, operator ruling 2026-09-15).

A key no reader reads is refused at load, naming the file, the key and the legal set (L021). Rejects
per E007: a misspelt knob in a genre FILE, a misspelt knob in a BRIEF, a per-run key in a genre file,
and a genre file that is not a mapping; the retired `composition_model:` keeps its rename message
(the retired knobs keep theirs, in brief_retired_knob_test). Controls: every shipped genre file and
every shipped brief still loads. The allowlist is proven against its readers' own source in both
directions, and that source scan ships the fixture it must reject.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest
import yaml

from brief.brief_keys import BRIEF_KEYS, BRIEF_ONLY_KEYS, GENRE_FILE_KEYS, RECORDED_KEYS
from brief.brief_resolver_genre import _load_and_overlay
from common.constants import _ROOT
from tests.brief_key_scan import (
    READ_BY_CONCATENATION,
    READ_TO_REFUSE,
    keys_read_by_the_readers,
    literal_keys_read,
)
from tests.genre_fixture import a_composable_genre

_GENRES: Path = _ROOT / "data" / "genres"
_BRIEFS: Path = _ROOT / "briefs"
# The modules handed a genre/brief dict, and the names they hold it under.
def _genre_copy_with(tmp_path: Path, **extra: object) -> str:
    """A shipped genre file copied into `tmp_path` with `extra` keys added; returns its stem."""
    stem: str = a_composable_genre()
    data: dict = yaml.safe_load((_GENRES / f"{stem}.yaml").read_text(encoding="utf-8"))
    data.update(extra)
    (tmp_path / f"{stem}.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return stem


def check_every_shipped_genre_file_loads() -> None:
    """CONTROL: the refusal must not over-reach -- every shipped genre file passes its allowlist."""
    paths: list[Path] = sorted(_GENRES.glob("*.yaml"))
    assert paths, f"no genre files under {_GENRES} -- the control compares nothing"
    for path in paths:
        _load_and_overlay(genres_dir=_GENRES, brief={"genre": path.stem})


def check_every_shipped_brief_loads() -> None:
    """CONTROL: every shipped brief file passes, overlaid on the genre it names."""
    paths: list[Path] = sorted(_BRIEFS.glob("*.yaml"))
    assert paths, f"no brief files under {_BRIEFS} -- the control compares nothing"
    for path in paths:
        brief: object = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(brief, dict), path.name
        _load_and_overlay(genres_dir=_GENRES, brief=brief)


def check_a_misspelt_knob_in_a_genre_FILE_is_refused(tmp_path: Path) -> None:
    """REJECT: the refusal names the file, the key and the legal set."""
    stem: str = _genre_copy_with(tmp_path, figure_tradng=True)
    with pytest.raises(AssertionError) as excinfo:
        _load_and_overlay(genres_dir=tmp_path, brief={"genre": stem})
    message: str = str(excinfo.value)
    assert f"{stem}.yaml" in message, message
    assert "'figure_tradng'" in message and "'voice_count'" in message, message


def check_a_misspelt_knob_in_a_BRIEF_is_refused() -> None:
    """REJECT: a brief's own typo (tension_curve spelt tempo_curve), with the legal brief keys named."""
    with pytest.raises(AssertionError) as excinfo:
        _load_and_overlay(genres_dir=_GENRES,
                          brief={"genre": a_composable_genre(), "tempo_curve": "arch"})
    message: str = str(excinfo.value)
    assert "the brief" in message and "'tempo_curve'" in message, message
    assert "'tension_curve'" in message, message


def check_a_per_run_key_in_a_genre_FILE_is_refused(tmp_path: Path) -> None:
    """REJECT: `seed` is read off the brief alone, so a genre file setting it is read by nothing."""
    stem: str = _genre_copy_with(tmp_path, seed=7)
    with pytest.raises(AssertionError, match=r"sets key\(s\) \['seed'\] that no reader reads"):
        _load_and_overlay(genres_dir=tmp_path, brief={"genre": stem})


def check_a_genre_file_that_is_not_a_mapping_is_refused(tmp_path: Path) -> None:
    """REJECT: a YAML list is not a genre file."""
    (tmp_path / "listed.yaml").write_text("- metre\n- voice_count\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="must be a YAML mapping"):
        _load_and_overlay(genres_dir=tmp_path, brief={"genre": "listed"})


def check_the_retired_form_field_keeps_its_rename_message(tmp_path: Path) -> None:
    """REJECT: `composition_model:` is refused by NAME before the allowlist, so the operator reads the
    fix (rename it to `form:`), not a generic unknown-key message."""
    stem: str = _genre_copy_with(tmp_path, composition_model="imitative")
    with pytest.raises(AssertionError, match="rename it to `form:`"):
        _load_and_overlay(genres_dir=tmp_path, brief={"genre": stem})


def check_every_key_a_reader_reads_is_legal() -> None:
    """The allowlist covers its readers: no reader reads a key the allowlist would refuse."""
    illegal: set[str] = keys_read_by_the_readers() - BRIEF_KEYS - READ_TO_REFUSE
    assert not illegal, (
        f"readers read {sorted(illegal)}, which brief_keys does not declare -- add each to its "
        f"reader's set in src/brief/brief_keys.py"
    )


def check_every_legal_key_has_a_reader() -> None:
    """The allowlist keeps nothing its readers dropped: every legal key is read, save the keys the
    source scan cannot SEE as a literal -- those read by concatenation, and the RECORDED keys
    (#0506), which `brief_recorded.assert_recorded_agree` reads by iterating `RECORDED_KEYS`. No
    other unread key is kept legal -- the one there was, `name`, is retired (#0380)."""
    unread: set[str] = set(BRIEF_KEYS) - keys_read_by_the_readers()
    # The overlay reads canon_spec directly to recognise older null-lock snapshots.
    expected: frozenset[str] = READ_BY_CONCATENATION | (RECORDED_KEYS - {"canon_spec"})
    assert unread == expected, (
        f"legal but read by no reader: {sorted(unread)}; expected exactly {sorted(expected)} -- "
        f"retire the key from src/brief/brief_keys.py, or wire it"
    )


def check_no_recorded_key_is_also_an_input_key() -> None:
    """#0506: a key is either a brief's INPUT or the seed's own derivation, never both. An overlap
    would make `assert_recorded_agree` verify a value the resolver was supposed to obey."""
    overlap: frozenset[str] = RECORDED_KEYS & (GENRE_FILE_KEYS | BRIEF_ONLY_KEYS)
    assert not overlap, (
        f"{sorted(overlap)} are declared both RECORDED and legal input -- a recorded key is "
        f"verified against the resolution, so one the resolver READS cannot be in that set")


def check_no_per_run_key_is_also_a_genre_file_key() -> None:
    overlap: frozenset[str] = BRIEF_ONLY_KEYS & GENRE_FILE_KEYS
    assert not overlap, f"{sorted(overlap)} cannot be both brief-only and legal in a genre file"


def check_the_reader_scan_catches_an_undeclared_read() -> None:
    """REJECT (the scan's own fixture, E007): an undeclared key read by `.get`, by subscript and by
    membership is reported -- a scan that never reports proves nothing."""
    source: str = (
        "def reader(merged, brief):\n"
        "    first = merged.get('typo_knob')\n"
        "    second = brief['other_typo']\n"
        "    return 'third_typo' in merged\n"
    )
    reported: set[str] = literal_keys_read(source) - BRIEF_KEYS - READ_TO_REFUSE
    assert reported == {"typo_knob", "other_typo", "third_typo"}, reported
