"""The build's two source roots and the committed root token (violin_prelude.md S5.4).

The token's contract, each half shown failing as well as passing:

  * a committed source is STORED as `<repo>/corpus/sources/bach/<name>` and resolved back into
    the committed folder the roots name; a played source is stored absolute and resolves to
    itself;
  * a real build's committed folder must be the RUNNING checkout's own -- `checkout_roots`
    refuses any other, so a token can only ever name the checkout that reads it;
  * a token that would resolve outside the flat root, a basename claimed by both roots, and an
    exclusion reason nobody declared are all refused.
"""
from __future__ import annotations

import os

import pytest
import yaml

from canonical_fixture import make_file, off, on
from corpus.tools.canonical.canonical_inputs import (EXCLUSION_REASONS, MANIFEST_PATH,
                                                     exclusion_reasons, input_paths)
from corpus.tools.canonical.source_roots import (COMMITTED_DIR, COMMITTED_TOKEN,
                                                 MANIFEST_NAME, REPO_ROOT, SourceRoots,
                                                 checkout_roots, offered_sources, on_disk,
                                                 source_path)

_NOTES = [[on(60), off(60, t=480)]]


def _roots(tmp_path, *, played: tuple[str, ...], committed: tuple[str, ...]) -> SourceRoots:
    sources, root = tmp_path / "sources", tmp_path / "committed"
    sources.mkdir()
    root.mkdir()
    for name in played:
        make_file(str(sources / name), tracks=_NOTES)
    for name in committed:
        make_file(str(root / name), tracks=_NOTES)
    return SourceRoots(sources_dir=str(sources), committed_dir=str(root))


def check_a_committed_source_is_stored_under_the_root_token(tmp_path) -> None:
    roots = _roots(tmp_path, played=("Suite - 1.Prelude.mid", "gone.mid"),
                   committed=("bwv1001_01.mid",))
    offered = offered_sources(roots, excluded=frozenset({"gone.mid"}))
    token = COMMITTED_TOKEN + "bwv1001_01.mid"
    played = source_path(roots.sources_dir, "Suite - 1.Prelude.mid")
    assert offered == {played: played,
                       token: os.path.join(roots.committed_dir, "bwv1001_01.mid")}
    assert token == "<repo>/corpus/sources/bach/bwv1001_01.mid"
    assert on_disk(token, committed_dir=roots.committed_dir) == os.path.join(
        roots.committed_dir, "bwv1001_01.mid")
    assert on_disk(played, committed_dir=roots.committed_dir) == played


def check_a_real_build_reads_only_the_running_checkouts_committed_root(tmp_path) -> None:
    """The token resolves against the running checkout, so the build refuses to read any
    other checkout's folder -- including one spelled differently that IS this one."""
    spelled = COMMITTED_DIR.replace("\\", "/") + "/."
    assert checkout_roots(sources_dir=str(tmp_path), committed_dir=spelled).committed_dir \
        == COMMITTED_DIR
    assert COMMITTED_DIR == os.path.join(REPO_ROOT, "corpus", "sources", "bach")
    with pytest.raises(AssertionError, match="not this checkout's committed root"):
        checkout_roots(sources_dir=str(tmp_path), committed_dir=str(tmp_path))


@pytest.mark.parametrize("name", ["../escape.mid", "sub/x.mid", "..\\x.mid", "", ".", ".."])
def check_a_token_that_would_leave_the_flat_root_is_refused(tmp_path, name: str) -> None:
    with pytest.raises(AssertionError, match="ONE flat file name"):
        on_disk(COMMITTED_TOKEN + name, committed_dir=str(tmp_path))


def check_a_basename_claimed_by_both_roots_is_refused(tmp_path) -> None:
    roots = _roots(tmp_path, played=("bwv1001_01.mid",), committed=("bwv1001_01.mid",))
    with pytest.raises(AssertionError, match="two sources claiming one identity"):
        offered_sources(roots, excluded=frozenset())


def check_an_exclusion_naming_a_committed_file_is_refused(tmp_path) -> None:
    """The committed root is the source of truth: the roster cannot exclude it."""
    roots = _roots(tmp_path, played=(), committed=("bwv1001_01.mid",))
    with pytest.raises(AssertionError, match="two sources claiming one identity"):
        offered_sources(roots, excluded=frozenset({"bwv1001_01.mid"}))


def _exclusions(tmp_path, entries: list[dict]) -> str:
    path = str(tmp_path / "ex.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump({"exclusions": entries}, handle)
    return path


def check_exclusion_reasons_are_a_closed_set(tmp_path) -> None:
    accepted = [{"file": f"{r}.mid", "reason": r, "detail": "d"} for r in EXCLUSION_REASONS]
    assert exclusion_reasons(_exclusions(tmp_path, accepted))["superseded_by_committed.mid"] \
        == "superseded_by_committed"
    bogus = [{"file": "x.mid", "reason": "probably_fine", "detail": "d"}]
    with pytest.raises(AssertionError, match="probably_fine"):
        exclusion_reasons(_exclusions(tmp_path, bogus))
    twice = [{"file": "x.mid", "reason": "superseded_by_committed", "detail": "d"}] * 2
    with pytest.raises(AssertionError, match="excluded twice"):
        exclusion_reasons(_exclusions(tmp_path, twice))


def check_the_committed_manifest_is_a_fingerprinted_input() -> None:
    """The manifest joins `tBuildInput`: an edit to it plans a rebuild, like a rule YAML."""
    assert input_paths()[MANIFEST_NAME] == MANIFEST_PATH
    assert MANIFEST_PATH == os.path.join(COMMITTED_DIR, MANIFEST_NAME)
