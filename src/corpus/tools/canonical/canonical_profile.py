"""Which corpus a canonical build builds: the catalogue, the exclusion roster and the manifest it reads.

dcml_programme.md S7 (2026-10-08). The chain in this package built ONE corpus, Bach's, and read its
inputs from module constants. A second corpus -- `scarlatti.db`, Domenico Scarlatti's sonatas from the
DCML scores -- is built by the SAME chain into the SAME schema, so what differs between the two is
data, not code (A003): a PROFILE naming the files the build reads. `BACH` is every entry point's
default, so a call that names no profile builds exactly what it always built.

  catalogue_path   the works catalogue the load pass identifies against (E11)
  exclusions_path  the played-roster exclusions; '' when the corpus has no played roster
  manifest_path    the committed root's manifest; '' when the corpus has no committed root
  identities_path  the declared re-pointings of named played files; '' when there are none

A corpus with no played or no committed root says so with '' in its `SourceRoots` too, and the
invariants about a root it does not have (19, the committed manifest) have nothing to hold.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from corpus.tools.canonical.source_roots import COMMITTED_DIR, MANIFEST_NAME, REPO_ROOT

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
_REFERENCE = os.path.join(REPO_ROOT, "docs", "Tier6_Reference")


@dataclass(frozen=True)
class CorpusProfile:
    name: str
    catalogue_path: str
    exclusions_path: str
    manifest_path: str
    identities_path: str


BACH = CorpusProfile(name="bach", catalogue_path=os.path.join(_REFERENCE, "bach_catalogue.yaml"),
                     exclusions_path=os.path.join(PACKAGE_DIR, "source_exclusions.yaml"),
                     manifest_path=os.path.join(COMMITTED_DIR, MANIFEST_NAME),
                     identities_path=os.path.join(PACKAGE_DIR, "source_identity.yaml"))
SCARLATTI = CorpusProfile(name="scarlatti",
                          catalogue_path=os.path.join(_REFERENCE, "scarlatti_catalogue.yaml"),
                          exclusions_path="", manifest_path="", identities_path="")
PROFILES: dict[str, CorpusProfile] = {p.name: p for p in (BACH, SCARLATTI)}


def profile_named(name: str) -> CorpusProfile:
    assert name in PROFILES, f"no corpus profile {name!r}; the profiles are {sorted(PROFILES)}"
    return PROFILES[name]
