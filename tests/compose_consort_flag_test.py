"""`--consort` overrides the genre's `consort:` for one run (compose.py).

The consort binding is who-plays-what: the retired `instrumentation:` key's successor, it feeds the
scoring compass (`brief_resolver_instrument._resolve_consort` reads `merged.get("consort")`), so it
changes the ENGRAVED piece, not just the render -- a per-run audition of a genre on a different
instrument body without a genre file per pairing.

Counter-fixture: absent the flag the brief carries NO `consort` key, so the genre's own
`consort:` stands. Inline-only, like --home-key: refused beside a brief FILE, which is the
complete statement of its piece.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose import _build_parser  # noqa: E402
from compose_brief_args import brief_dict_from_args  # noqa: E402


def _brief(argv: list[str]) -> dict:
    return brief_dict_from_args(_build_parser().parse_args(argv))


def check_consort_flag_lands_on_the_brief() -> None:
    brief = _brief(["--genre", "duetto", "--home-key", "C", "--consort", "organ"])
    assert brief["consort"] == "organ", brief


def check_no_consort_flag_leaves_the_genre_default_alone() -> None:
    """The counter-fixture: absent the flag the key must be ABSENT, not defaulted here --
    `brief_resolver_instrument` reads `merged.get("consort")`, so writing a value would
    silently outrank every genre file's own `consort:`."""
    brief = _brief(["--genre", "duetto", "--home-key", "C"])
    assert "consort" not in brief, brief


def check_consort_beside_a_brief_file_is_refused(tmp_path) -> None:
    """Inline-only (INLINE_ONLY_FLAGS): a brief FILE is the complete statement of its piece,
    so --consort beside one would be silently dropped -- the inert-input disease this project
    refuses. Set `consort:` in the YAML instead. The counter-fixture is the old silence: it
    would have returned the brief unchanged."""
    brief_path = tmp_path / "b.yaml"
    brief_path.write_text("genre: duetto\n", encoding="utf-8")
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(brief_path), "--consort", "organ"])
    assert "--consort" in str(excinfo.value), excinfo.value
