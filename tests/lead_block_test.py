"""The genre's `lead:` block, the imitative lead policy's home (docs/Tier3_Design/nvoice_parts.md S10.6 item 119;
the parts core's K10).

`lead: {strategy: round_robin | woven}`, exact-keyed, OPTIONAL and validated on every genre (the `duetto:` block's
precedent); a brief's `lead_strategy` overrides it, and a genre FILE stating `lead_strategy` is refused by name,
naming the block as the fix. No genre is named here (M010): the genres come from the roster, swept by Form (a Form
is a technique), and the must-rejects run on temporary copies of the first imitative roster genre.

Must-pass: every imitative roster genre states the block and resolves the strategy it states; a brief's `woven` on the first
resolves `woven`; every other roster genre resolves the default; the block is optional (a copy without it resolves
the default) and legal on another Form (a copy of a non-imitative genre stating `woven` resolves `woven`).
Must-reject: `lead: {}`, an extra key, an unknown strategy, a block that is not a mapping -- each also under a
brief's valid `lead_strategy: woven` (the block is validated whenever stated, then the brief may override it), in
the genre file and in the brief -- a brief's unknown `lead_strategy`, and a top-level `lead_strategy:` in the genre
FILE.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from brief.brief_resolver import resolve_genre_point
from brief.brief_resolver_genre import resolve_genre
from common.constants import LEAD_STRATEGY_DEFAULT, VALID_LEAD_STRATEGIES, _ROOT
from tests.genre_fixture import roster_genres, roster_genres_of

_GENRES: Path = _ROOT / "data" / "genres"
_FORM: str = "imitative"


def _genre_data(stem: str) -> dict:
    data: object = yaml.safe_load((_GENRES / f"{stem}.yaml").read_text(encoding="utf-8"))
    assert isinstance(data, dict), stem
    return data


def _copy(tmp_path: Path, stem: str, *, drop: tuple[str, ...] = (), **changes: object) -> None:
    """The shipped genre *stem* copied into *tmp_path*, the keys *drop* removed and *changes* set."""
    data: dict = {k: v for k, v in _genre_data(stem).items() if k not in drop}
    data.update(changes)
    (tmp_path / f"{stem}.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _resolved(stem: str, **brief: object) -> str:
    """The lead strategy the shipped genre *stem* resolves to under *brief*."""
    return resolve_genre_point(genres_dir=_GENRES, brief={"genre": stem, **brief})[1].lead_strategy


def _first_imitative() -> str:
    return roster_genres_of(form=_FORM)[0]


def check_every_imitative_genre_states_the_block_and_resolves_its_strategy() -> None:
    """The block is `{strategy: <one valid strategy>}` and the genre resolves to exactly what it states (the trio
    states `lines_lead`, ruling O7), never to the default behind it."""
    for stem in roster_genres_of(form=_FORM):
        block: object = _genre_data(stem).get("lead")
        assert isinstance(block, dict) and set(block) == {"strategy"}, stem
        assert block["strategy"] in VALID_LEAD_STRATEGIES, stem
        assert _resolved(stem) == block["strategy"], stem


def check_a_brief_commands_the_strategy() -> None:
    assert _resolved(_first_imitative(), lead_strategy="woven") == "woven"


def check_every_other_genre_resolves_the_default() -> None:
    others: list[str] = [g for g in roster_genres() if g not in roster_genres_of(form=_FORM)]
    assert others, "the roster offers no genre off the imitative Form: this sweep compares nothing"
    for stem in others:
        assert _resolved(stem) == LEAD_STRATEGY_DEFAULT, stem


def check_the_block_is_optional(tmp_path: Path) -> None:
    stem: str = _first_imitative()
    _copy(tmp_path, stem, drop=("lead",))
    assert resolve_genre(genres_dir=tmp_path, brief={"genre": stem}).lead_strategy == LEAD_STRATEGY_DEFAULT


def check_the_block_is_legal_on_another_form(tmp_path: Path) -> None:
    """The legality matrix composes a preset on another Form, so the block is validated on every genre, never
    refused off the imitative Form."""
    stem: str = next(g for g in roster_genres() if g not in roster_genres_of(form=_FORM))
    _copy(tmp_path, stem, lead={"strategy": "woven"})
    assert resolve_genre(genres_dir=tmp_path, brief={"genre": stem}).lead_strategy == "woven"


# Each malformed `lead:` block and the refusal that names it.
_MALFORMED: list[tuple[object, str]] = [
    ({}, r"lacks \['strategy'\]"),
    ({"strategy": "round_robin", "law": "entry_rotation"}, r"sets \['law'\]"),
    ({"strategy": "shuffled"}, r"must name one of"),
    ("round_robin", r"must be a mapping"),
]


@pytest.mark.parametrize(("lead", "match"), _MALFORMED)
def check_a_malformed_block_is_refused(tmp_path: Path, lead: object, match: str) -> None:
    stem: str = _first_imitative()
    _copy(tmp_path, stem, lead=lead)
    with pytest.raises(AssertionError, match=match):
        resolve_genre(genres_dir=tmp_path, brief={"genre": stem})


@pytest.mark.parametrize(("lead", "match"), _MALFORMED)
def check_a_malformed_block_is_refused_under_a_briefs_override(tmp_path: Path, lead: object, match: str) -> None:
    """A brief's valid `lead_strategy` overrides the block's strategy, never its validation: the genre file's
    malformed block is refused all the same."""
    stem: str = _first_imitative()
    _copy(tmp_path, stem, lead=lead)
    with pytest.raises(AssertionError, match=match):
        resolve_genre(genres_dir=tmp_path, brief={"genre": stem, "lead_strategy": "woven"})


@pytest.mark.parametrize(("lead", "match"), _MALFORMED)
def check_a_briefs_malformed_block_is_refused_under_its_own_override(lead: object, match: str) -> None:
    """A brief may state the `lead:` block too (it overlays the genre file's); stated malformed beside a valid
    `lead_strategy`, it is refused, never hidden by the override."""
    with pytest.raises(AssertionError, match=match):
        resolve_genre(genres_dir=_GENRES, brief={"genre": _first_imitative(), "lead": lead, "lead_strategy": "woven"})


def check_a_briefs_unknown_strategy_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"the brief's lead_strategy must be one of"):
        _resolved(_first_imitative(), lead_strategy="shuffled")


def check_lead_strategy_in_a_genre_file_is_refused_naming_the_block(tmp_path: Path) -> None:
    stem: str = _first_imitative()
    _copy(tmp_path, stem, lead_strategy="round_robin")
    with pytest.raises(AssertionError, match=r"lead: \{strategy"):
        resolve_genre(genres_dir=tmp_path, brief={"genre": stem})
