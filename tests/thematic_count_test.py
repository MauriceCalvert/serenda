"""The THEMATIC count beside the PART count (docs/Tier3_Design/trio_continuo.md S3; operator 2026-10-03).

A brief carries two counts: `voice_count`, every part its consort seats (what the scoring, the close, the checker and
the render carry), and `thematic_voices`, the parts that carry the subject -- its formation's `eligible` -- which is
what the imitative Form plans. They differed only on a formation that named accompanying parts: trio_continuo's,
deleted 2026-10-07 with its stage (its test, that a genre over a continuo draws its thematic frame, went with it), so
on every shipped genre the two are equal.

Parameterised over the genre roster (M010: no genre is named here), each case selected by its property.

Must-reject (E007): a genre whose voice_count is not its consort's part count.
"""
from pathlib import Path

import pytest
import yaml

from brief.brief_resolver import resolve
from common.constants import CONSORTS_DIR
from common.domain_brief import ResolvedBrief
from common.formation_load import load_formation
from driver_scoring import AFFECTS_DIR, GENRES_DIR

def _genre_files() -> list[Path]:
    return sorted(p for p in GENRES_DIR.glob("*.yaml") if not p.stem.startswith("_"))


def _genre(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _resolved(stem: str, genres_dir: Path = GENRES_DIR) -> ResolvedBrief:
    pinned: object = _genre(genres_dir / f"{stem}.yaml").get("fixed_home_key")      # a preset may pin its key
    return resolve(genres_dir=genres_dir, affects_dir=AFFECTS_DIR,
                   brief={"genre": stem, "home_key": pinned or "C", "seed": 1})


def _eligible(genre: dict) -> int:
    """The genre's consort's formation's eligible count, read off the files (never through the code under test): a
    layout consort (a keyboard, the organ) names its formation inside the layout the genre's count or layout selects."""
    data: dict = yaml.safe_load((CONSORTS_DIR / f"{genre['consort']}.yaml").read_text(encoding="utf-8"))
    if "layouts" in data:
        layout: str = genre.get("consort_layout") or data["default_layouts"][genre["voice_count"]]
        data = data["layouts"][layout]
    return len(load_formation(str(data["formation"])).eligible)


# An assembly container (`form: assembly`) composes its movements' genres, never itself: it resolves to no brief.
_CONSORTED: list[Path] = [p for p in _genre_files() if "consort" in _genre(p) and "voice_count" in _genre(p)
                          and _genre(p).get("form") != "assembly"]


@pytest.mark.parametrize("path", _CONSORTED, ids=lambda p: p.stem)
def check_the_thematic_count_is_the_consorts_eligible_count(path: Path) -> None:
    brief = _resolved(path.stem)
    assert brief.voice_count == _genre(path)["voice_count"]
    assert brief.thematic_voices == _eligible(_genre(path)) == brief.voice_count


def check_a_genre_voice_count_other_than_its_part_count_is_refused(tmp_path: Path) -> None:
    """REJECT: the genre's voice_count is its consort's PART count, never one fewer (nor its thematic count)."""
    path: Path = next(p for p in _CONSORTED if _genre(p)["voice_count"] >= 3)
    (tmp_path / path.name).write_text(
        yaml.safe_dump({**_genre(path), "voice_count": _genre(path)["voice_count"] - 1}, sort_keys=False),
        encoding="utf-8")
    # A layout consort (a keyboard) refuses on its layout's own count; a fixed binding on the formation's coverage.
    with pytest.raises(AssertionError, match="a binding must cover exactly the genre's voices|binds \\d voices"):
        _resolved(path.stem, genres_dir=tmp_path)
