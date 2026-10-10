"""The genre file's nested blocks are closed key sets (#0397, extending #0380's ruling one level down).

#0380 refuses an unread TOP-level genre key; one level down, the `duetto:` block and the `surface:` block
each refuse a key their reader does not read, naming the file, the block, the key and the legal set (L021).
The surface loader's own rejects live beside its other loader fixtures (surface_contract_test).

Rejects per E007: the finding's repro (a misspelt `deploy_exchang` in `duetto:`) at the reader, and an
undeclared key in each block through the real resolver, whose message must name the genre file. Control:
every shipped genre file passes both block readers.

`duetto` below is the block's schema KEY, read literally by `brief_resolver._resolve_duetto_schedule` for
every genre -- not a genre pick (M010). The resolver fixtures overlay the block, through the brief, on
whatever genre the roster offers first.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brief.brief_resolver import _resolve_duetto_schedule, resolve
from brief.brief_resolver_genre import _load_and_overlay
from common.constants import _ROOT
from surface.surface_recipe import surface_recipe_from_block
from tests.genre_fixture import a_composable_genre

_GENRES: Path = _ROOT / "data" / "genres"
_AFFECTS: Path = _ROOT / "data" / "rhetoric" / "affects"
_SOURCE: str = "fixture.yaml or its brief"
_SURFACE_BLOCK: dict = {
    "register": "keyboard_4voice", "rhythm": "dotted_compound", "deployment": "voice_led_cantabile",
    "accompaniment": "pulsing_triad", "voicing": "voice_led_veto", "grip": "none",
}


def check_every_shipped_genre_file_passes_the_nested_block_readers() -> None:
    """CONTROL: the refusals must not over-reach -- every shipped genre file's blocks load."""
    paths: list[Path] = sorted(_GENRES.glob("*.yaml"))
    assert paths, f"no genre files under {_GENRES} -- the control compares nothing"
    for path in paths:
        merged: dict = _load_and_overlay(genres_dir=_GENRES, brief={"genre": path.stem})
        source: str = f"{path.name} or its brief"
        _resolve_duetto_schedule(merged=merged, source=source)
        surface_recipe_from_block(block=merged.get("surface"), source=source)


def check_a_misspelt_duetto_knob_is_refused() -> None:
    """REJECT (the #0397 repro): `deploy_exchang: [10]` used to read as "no exchange" and resolve to
    ((), False, True, False). The refusal names the file, the block, the key and the legal set."""
    merged: dict = {"duetto": {"deploy_exchang": [10], "pseudo_third_voice": True}}
    with pytest.raises(AssertionError) as excinfo:
        _resolve_duetto_schedule(merged=merged, source=_SOURCE)
    message: str = str(excinfo.value)
    assert _SOURCE in message and "`duetto:` block" in message, message
    assert "['deploy_exchang']" in message and "'deploy_exchange'" in message, message


def check_the_resolver_refuses_an_undeclared_duetto_key_naming_the_genre_file() -> None:
    """REJECT through `resolve`: the refusal names the genre file the merged block came from."""
    genre: str = a_composable_genre()
    with pytest.raises(AssertionError) as excinfo:
        resolve(genres_dir=_GENRES, affects_dir=_AFFECTS,
                brief={"genre": genre, "duetto": {"deploy_exchang": [10]}})
    message: str = str(excinfo.value)
    assert f"{genre}.yaml or its brief: the `duetto:` block" in message, message
    assert "['deploy_exchang']" in message, message


def check_the_resolver_refuses_an_undeclared_surface_key_naming_the_genre_file() -> None:
    """REJECT through `resolve`: the five families plus a misspelt `voicng`, refused naming the file."""
    genre: str = a_composable_genre()
    with pytest.raises(AssertionError) as excinfo:
        resolve(genres_dir=_GENRES, affects_dir=_AFFECTS,
                brief={"genre": genre, "surface": {**_SURFACE_BLOCK, "voicng": "voice_led_veto"}})
    message: str = str(excinfo.value)
    assert f"{genre}.yaml or its brief: the `surface:` block" in message, message
    assert "['voicng']" in message and "'voicing'" in message, message
