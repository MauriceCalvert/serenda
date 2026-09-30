"""Fixtures for the retired genre/brief knobs (2026-09-15).

`figure_trading`, `harmonic_shape` and `da_capo` were deleted with the Forms that read them,
`bass_idiom` with the spun_thread renderer, `name` was retired because nothing read it (#0380), and
`codetta` because nothing read it after 128812bf (#0375); `instrumentation` joined them when the parts
core's K12 deleted its brief field (nvoice_parts.md S10.6 item 158). A genre file or brief that still sets
one must be REFUSED with the reason, never silently ignored (L021) -- the treatment the retired
`composition_model:` field already gets. Rejects per E007: each knob from a brief, one from a genre
FILE, `name:` and `codetta:` from a genre FILE, `instrumentation` from a brief even null, and the reason
in the message; plus the control that keeps the refusal off every shipped genre.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brief.brief_resolver_genre import _RETIRED_KNOBS, _load_and_overlay
from tests.genre_fixture import a_composable_genre

_GENRES: Path = Path("data/genres")


class CheckRetiredKnobs:
    def check_each_retired_knob_is_refused_from_a_brief(self) -> None:
        """REJECT x6: each retired key, overlaid by a brief onto a live genre, throws naming the key."""
        for knob in ("figure_trading", "harmonic_shape", "da_capo", "bass_idiom", "codetta", "figure_hold_windows"):
            with pytest.raises(AssertionError, match=knob):
                _load_and_overlay(genres_dir=_GENRES, brief={"genre": "invention", knob: True})

    def check_figure_hold_windows_is_refused_with_its_reason(self) -> None:
        """REJECT: the weave's hold dial (#0513), read by nothing since the cello moved onto the passage engine
        (cello_prelude_passage.md S5.5). A brief still carrying it is refused with that reason."""
        with pytest.raises(AssertionError, match="passage engine holds each passage's figure by its own records"):
            _load_and_overlay(genres_dir=_GENRES, brief={"genre": "cello_prelude", "figure_hold_windows": 6})

    def check_instrumentation_is_refused_even_null(self) -> None:
        """REJECT x2 (item 158): the retired `instrumentation:` key is refused by PRESENCE -- a `.brief` a
        consort-less compose wrote before K12 carries `instrumentation: null` -- and as a list, naming the key and
        its successor, `consort:`."""
        for value in (None, ["recorder_alto", "viol_bass"]):
            with pytest.raises(AssertionError, match="name the players with") as refused:
                _load_and_overlay(genres_dir=_GENRES,
                                  brief={"genre": a_composable_genre(), "instrumentation": value})
            assert "['instrumentation']" in str(refused.value), str(refused.value)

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

    def check_codetta_in_a_genre_FILE_is_refused_with_its_reason(self, tmp_path: Path) -> None:
        """REJECT (#0375): `codetta:` was validated by the imitative Form and read by nothing since
        128812bf. A genre file still carrying it -- as all eleven imitative and canon presets did -- is
        refused naming the knob and why it went, not waved through and not reported as unknown."""
        (tmp_path / "coda.yaml").write_text(
            "occasion: invention\nform: imitative\nmetre: [4, 4]\nvoice_count: 2\n"
            "codetta: optional\n", encoding="utf-8")
        with pytest.raises(AssertionError,
                           match=r"`codetta` -- the imitative Form validated it but nothing read it"):
            _load_and_overlay(genres_dir=tmp_path, brief={"genre": "coda"})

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
