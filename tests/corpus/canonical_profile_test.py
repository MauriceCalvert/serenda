"""The corpus profile (dcml_programme.md S7): one chain, two corpora, the difference is data.

Falsifiers first (E007): an unknown profile is refused, and BACH must read EXACTLY the files the chain
read before profiles existed -- the catalogue, the manifest, the exclusions and the identities at
their old paths -- so the default build cannot have moved. SCARLATTI has no played roster, no
committed root and no identities, and its fingerprint must not name a manifest it does not have.
"""
from __future__ import annotations

import os

import pytest

from corpus.tools.canonical.canonical_inputs import (CATALOGUE_PATH, EXCLUSIONS_PATH, MANIFEST_PATH,
                                                     excluded_names, input_paths)
from corpus.tools.canonical.canonical_profile import BACH, PACKAGE_DIR, SCARLATTI, profile_named
from corpus.tools.canonical.source_roots import MANIFEST_NAME, SourceRoots, offered_sources


def check_bach_reads_the_files_it_always_read() -> None:
    assert (BACH.catalogue_path, BACH.manifest_path, BACH.exclusions_path) == (
        CATALOGUE_PATH, MANIFEST_PATH, EXCLUSIONS_PATH)
    assert BACH.catalogue_path.endswith("bach_catalogue.yaml")
    assert BACH.identities_path == os.path.join(PACKAGE_DIR, "source_identity.yaml")
    assert input_paths() == input_paths(BACH) and MANIFEST_NAME in input_paths()


def check_scarlatti_fingerprints_its_own_catalogue_and_no_manifest() -> None:
    paths = input_paths(SCARLATTI)
    assert "scarlatti_catalogue.yaml" in paths and "bach_catalogue.yaml" not in paths
    assert MANIFEST_NAME not in paths
    assert (SCARLATTI.exclusions_path, SCARLATTI.manifest_path, SCARLATTI.identities_path) == ("", "", "")
    assert excluded_names(SCARLATTI.exclusions_path) == frozenset()


def check_an_unknown_profile_is_refused() -> None:
    assert profile_named("scarlatti") is SCARLATTI
    with pytest.raises(AssertionError):
        profile_named("vivaldi")


def check_a_corpus_with_only_a_dcml_root_offers_only_its_files(tmp_path) -> None:
    dcml = tmp_path / "dcml"
    dcml.mkdir()
    (dcml / "dcml_k001_01.mid").write_bytes(b"")
    offered = offered_sources(SourceRoots(sources_dir="", committed_dir="", dcml_dir=str(dcml)),
                              excluded=frozenset())
    assert [os.path.basename(p) for p in offered] == ["dcml_k001_01.mid"]
