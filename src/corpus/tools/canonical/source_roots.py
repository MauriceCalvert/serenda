"""The build's two source roots: the played roster and the committed source of truth.

violin_prelude.md S5.4 (operator ruling 2026-09-23). The canonical build reads MIDI from two
FLAT folders, and a file's identity is its basename in both:

  * the PLAYED roster (`--sources`, the E: drive's Bach folder) lies outside the repository and
    is stored in `tFile.path` absolute and normalised (`source_path`), as it always was;
  * the COMMITTED root (`--committed`, `corpus/sources/bach` of the running checkout) is the
    source of truth for the works its `_manifest.yaml` claims -- BWV 1001-1012 -- whose played
    copies leave the roster through `source_exclusions.yaml` (`superseded_by_committed`).

A committed file is stored under a ROOT TOKEN, `<repo>/corpus/sources/bach/<name>`, and never
under its absolute path, because an absolute path names a CHECKOUT: a corpus built in a worktree
would store the worktree's paths, and the main checkout's currency check would then read every
committed source as removed-and-added and plan a REBUILD of a corpus built from the same bytes.
The token is resolved against the RUNNING checkout: `checkout_roots` accepts only this checkout's
own committed folder (the one the installed package sits in), and `on_disk` maps a token back into
it -- so one DB is current in every checkout holding the same committed bytes, and certify's
re-reads (invariants 3, 17 and 19) open the running checkout's files.

`<` cannot begin an absolute path on any system and is illegal in a Windows file name, so a token
is never mistaken for a played path, nor a played path for a token.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

# The RUNNING checkout's root: this package sits four levels under it, and the editable install
# makes the package the checkout's own -- the same anchor the catalogue and rule YAMLs use.
REPO_ROOT = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
COMMITTED_PARTS: tuple[str, ...] = ("corpus", "sources", "bach")
COMMITTED_DIR = os.path.join(REPO_ROOT, *COMMITTED_PARTS)
COMMITTED_TOKEN = "<repo>/" + "/".join(COMMITTED_PARTS) + "/"
MANIFEST_NAME = "_manifest.yaml"
_MIDI_SUFFIX = ".mid"
_NOT_A_NAME = ("", ".", "..")


@dataclass(frozen=True)
class SourceRoots:
    """Where the build's sources are. Built by `checkout_roots` at the CLI edge; a test may
    build one over temporary folders, which is the seam the token exists to give."""
    sources_dir: str        # the played roster, stored absolute (`source_path`)
    committed_dir: str      # the committed root, stored under COMMITTED_TOKEN (`on_disk`)


def checkout_roots(*, sources_dir: str, committed_dir: str) -> SourceRoots:
    """The roots of a real build: the committed root must be the RUNNING checkout's own."""
    given = os.path.normcase(os.path.abspath(committed_dir))
    assert given == os.path.normcase(COMMITTED_DIR), (
        f"--committed {committed_dir!r} is not this checkout's committed root "
        f"{COMMITTED_DIR!r}. A committed file is stored as {COMMITTED_TOKEN}<name> and "
        f"resolved against the checkout RUNNING the build, so reading another checkout's "
        f"folder would stamp its bytes under this checkout's name -- run the build with that "
        f"checkout's own interpreter and folder instead.")
    return SourceRoots(sources_dir=sources_dir, committed_dir=COMMITTED_DIR)


def source_path(sources_dir: str, name: str) -> str:
    """The one spelling of a PLAYED source's path: absolute, normalised, separator-canonical."""
    return os.path.abspath(os.path.join(sources_dir, name))


def midi_names(directory: str) -> list[str]:
    """The `.mid` files of one flat root, sorted -- the listing every roster reader shares."""
    assert os.path.isdir(directory), f"source directory not found: {directory!r}"
    return sorted(n for n in os.listdir(directory) if n.lower().endswith(_MIDI_SUFFIX))


def offered_sources(roots: SourceRoots, *, excluded: frozenset[str]) -> dict[str, str]:
    """Stored path -> file on disk, for every source either root offers the build.

    The exclusions govern the played roster only: a committed file is the source of truth, so
    an exclusion naming one is a contradiction, not a choice. A basename in both roots is
    refused too -- invariant 1, the identity roster and the filename parser all key on it."""
    played = {source_path(roots.sources_dir, n): source_path(roots.sources_dir, n)
              for n in midi_names(roots.sources_dir) if n not in excluded}
    committed = {COMMITTED_TOKEN + n: os.path.join(roots.committed_dir, n)
                 for n in midi_names(roots.committed_dir)}
    names = {os.path.basename(p) for p in committed}
    both = sorted(names & ({os.path.basename(p) for p in played} | excluded))
    assert not both, (
        f"{both} are named by the committed root AND by the played roster or its exclusions. "
        f"A file's identity is its basename, so one name in two roles is two sources claiming "
        f"one identity -- rename or remove the played copy.")
    return {**played, **committed}


def on_disk(stored: str, *, committed_dir: str) -> str:
    """The file a stored `tFile.path` names: a played path is itself, a root token is resolved
    into `committed_dir` -- the running checkout's `COMMITTED_DIR`, or a test's stand-in."""
    if not stored.startswith(COMMITTED_TOKEN):
        return stored
    name = stored[len(COMMITTED_TOKEN):]
    assert name not in _NOT_A_NAME and "/" not in name and "\\" not in name, (
        f"{stored!r}: a committed path is the root token plus ONE flat file name -- the root "
        f"is flat, and a separator or a dot component would resolve outside it.")
    return os.path.join(committed_dir, name)
