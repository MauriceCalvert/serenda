"""The THEMATIC count beside the PART count (docs/Tier3_Design/trio_continuo.md S3; operator 2026-10-03).

A brief carries two counts: `voice_count`, every part its consort seats (what the scoring, the close, the checker and
the render carry), and `thematic_voices`, the parts that carry the subject -- its formation's `eligible` -- which is
what the imitative Form plans. They differ only on a formation that names accompanying parts. The decisive read is the
subject draw: a frame of `min(thematic, 3)` lines, so a genre whose two leads ride over a continuo draws the
duetto's two-line frame and stays on the block path, never the woven three-line complex.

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
from composition_model import get_model
from composition_model.woven import is_woven
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from tracer import NULL_TRACER

def _genre_files() -> list[Path]:
    return sorted(p for p in GENRES_DIR.glob("*.yaml") if not p.stem.startswith("_"))


def _genre(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _resolved(stem: str, genres_dir: Path = GENRES_DIR) -> ResolvedBrief:
    return resolve(genres_dir=genres_dir, affects_dir=AFFECTS_DIR, brief={"genre": stem, "home_key": "C", "seed": 1})


def _eligible(consort: str) -> int:
    """The consort's formation's eligible count, read off the files (never through the code under test)."""
    data: dict = yaml.safe_load((CONSORTS_DIR / f"{consort}.yaml").read_text(encoding="utf-8"))
    return len(load_formation(str(data["formation"])).eligible)


_CONSORTED: list[Path] = [p for p in _genre_files() if "consort" in _genre(p) and "voice_count" in _genre(p)]
_ACCOMPANIED: list[Path] = [p for p in _CONSORTED if _eligible(_genre(p)["consort"]) < _genre(p)["voice_count"]]


@pytest.mark.parametrize("path", _CONSORTED, ids=lambda p: p.stem)
def check_the_thematic_count_is_the_consorts_eligible_count(path: Path) -> None:
    brief = _resolved(path.stem)
    assert brief.voice_count == _genre(path)["voice_count"]
    assert brief.thematic_voices == _eligible(_genre(path)["consort"]) <= brief.voice_count


@pytest.mark.parametrize("path", _ACCOMPANIED, ids=lambda p: p.stem)
def check_a_genre_over_a_continuo_draws_its_thematic_frame_and_is_not_woven(path: Path) -> None:
    brief = _resolved(path.stem)
    pair = get_model(brief.composition_model).generate_pair(brief=brief, tracer=NULL_TRACER)
    assert pair is not None and pair.line_count == min(brief.thematic_voices, 3)
    assert not is_woven(brief=brief, pair=pair)


def check_a_genre_voice_count_other_than_its_part_count_is_refused(tmp_path: Path) -> None:
    """REJECT: the genre's voice_count is its consort's PART count, never one fewer (nor its thematic count)."""
    path: Path = next(p for p in _CONSORTED if _genre(p)["voice_count"] >= 3)
    (tmp_path / path.name).write_text(
        yaml.safe_dump({**_genre(path), "voice_count": _genre(path)["voice_count"] - 1}, sort_keys=False),
        encoding="utf-8")
    with pytest.raises(AssertionError, match="a binding must cover exactly the genre's voices"):
        _resolved(path.stem, genres_dir=tmp_path)
