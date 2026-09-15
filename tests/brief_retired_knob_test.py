"""Fixtures for the retired genre/brief knobs (2026-09-15).

`figure_trading`, `harmonic_shape` and `da_capo` were deleted with the Forms that read them,
`bass_idiom` with the spun_thread renderer, and `name` was retired because nothing read it (#0380). A
genre file or brief that still sets one must be REFUSED with the reason, never silently ignored (L021)
-- the treatment the retired `composition_model:` field already gets. Rejects per E007: each knob from
a brief, one from a genre FILE, `name:` from a genre FILE, and the reason in the message; plus the
control that keeps the refusal off every shipped genre.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brief.brief_resolver_genre import _RETIRED_KNOBS, _load_and_overlay

_GENRES: Path = Path("data/genres")


class CheckRetiredKnobs:
    def check_each_retired_knob_is_refused_from_a_brief(self) -> None:
        """REJECT x4: each retired key, overlaid by a brief onto a live genre, throws naming the key."""
        for knob in ("figure_trading", "harmonic_shape", "da_capo", "bass_idiom"):
            with pytest.raises(AssertionError, match=knob):
                _load_and_overlay(genres_dir=_GENRES, brief={"genre": "invention", knob: True})

    def check_a_retired_knob_in_a_genre_FILE_is_refused(self, tmp_path: Path) -> None:
        """REJECT: the same key written into a genre YAML, not a brief, is refused the same way."""
        (tmp_path / "stale.yaml").write_text(
            "occasion: prelude\nform: device_schedule\nmetre: [4, 4]\nvoice_count: 2\n"
            "harmonic_shape: wtc_arc\n", encoding="utf-8")
        with pytest.raises(AssertionError, match="harmonic_shape"):
            _load_and_overlay(genres_dir=tmp_path, brief={"genre": "stale"})

    def check_the_retired_name_key_in_a_genre_FILE_is_refused(self, tmp_path: Path) -> None:
        """REJECT: `name:` was read by nothing -- the preset file's stem is the genre's identity
        (#0380, operator 2026-09-15). A genre file still carrying it is refused with that reason,
        not waved through and not reported as an unknown key."""
        (tmp_path / "named.yaml").write_text(
            "name: named\noccasion: prelude\nform: device_schedule\nmetre: [4, 4]\nvoice_count: 2\n",
            encoding="utf-8")
        with pytest.raises(AssertionError, match=r"`name` -- read by nothing: the preset file's stem"):
            _load_and_overlay(genres_dir=tmp_path, brief={"genre": "named"})

    def check_the_refusal_names_where_the_capability_went(self) -> None:
        """REJECT: the message must make the fix obvious -- the key AND its replacement, not only
        the key."""
        with pytest.raises(AssertionError, match="D.trade"):
            _load_and_overlay(genres_dir=_GENRES, brief={"genre": "prelude", "figure_trading": True})

    def check_no_shipped_genre_carries_a_retired_knob(self) -> None:
        """CONTROL: the refusal must not over-reach -- every shipped genre still loads."""
        paths: list[Path] = sorted(_GENRES.glob("*.yaml"))
        assert paths, f"no genre files under {_GENRES} -- the control compares nothing"
        for path in paths:
            merged: dict = _load_and_overlay(genres_dir=_GENRES, brief={"genre": path.stem})
            assert not set(merged) & set(_RETIRED_KNOBS), path.name
