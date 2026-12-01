"""The prize is the grail rung read off each row's own profile, not the manifest's stored `prizes:` list."""
from pathlib import Path

from subject_source_dcp_prizes import prize_rows

_PATH = Path("manifest.yaml")


def _row(stem: str, *, invertible: list[int], stretto: list[int], mirror: list[int]) -> dict:
    return {"stem": stem, "home_mode": "major", "invertible_at": invertible,
            "stretto_offsets": stretto, "inversion_stretto_offsets": mirror}


def check_grail_rows_are_prizes_with_no_stored_list() -> None:
    manifest = {"subjects": [
        _row("grail", invertible=[10, 12], stretto=[1], mirror=[2]),
        _row("no_mirror", invertible=[10, 12], stretto=[1], mirror=[]),
        _row("no_twelfth", invertible=[10], stretto=[1], mirror=[2]),
        _row("plain", invertible=[], stretto=[], mirror=[])]}
    assert [row["stem"] for row in prize_rows(manifest=manifest, manifest_path=_PATH)] == ["grail"]


def check_frame_without_a_grail_row_has_no_prize() -> None:
    manifest = {"subjects": [_row("no_mirror", invertible=[10, 12], stretto=[1], mirror=[])]}
    assert prize_rows(manifest=manifest, manifest_path=_PATH) == []


def check_stored_prize_that_is_not_grail_is_not_a_prize() -> None:
    manifest = {"subjects": [], "prizes": [_row("stale", invertible=[10, 12], stretto=[], mirror=[])]}
    assert prize_rows(manifest=manifest, manifest_path=_PATH) == []
