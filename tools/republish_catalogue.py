"""Rebuild the numbered exhibition bundles from the published briefs."""
import argparse
import logging
import re
from pathlib import Path
from subprocess import SubprocessError
from tempfile import mkdtemp

import yaml

from brief.vector_resolver import resolve_vectors
from common.constants import HUMANISATION_DEFAULT_STYLE
from driver_scoring import GENRES_DIR
from publish_assembly_folder import publish_assembly_folder
from publish_folder import _brief_dict
from publish_html import write_pages
from publisher._paths import PUBLISH_DIR
from publisher.publish import publish_piece

_DESTINATION: Path = Path(r"D:\downloads\publish")
_SLOT: re.Pattern[str] = re.compile(r"^([0-9]+)_.+$")
_logger: logging.Logger = logging.getLogger(__name__)


def catalogue(source: Path) -> list[tuple[int, Path]]:
    """Find the current numbered bundles by integer slot, without renumbering gaps."""
    found: dict[int, Path] = {}
    for folder in source.iterdir():
        match = _SLOT.fullmatch(folder.name)
        if not folder.is_dir() or match is None:
            continue
        slot = int(match[1])
        assert slot > 0 and slot not in found, f"{folder}: invalid or duplicate publication slot {slot}"
        briefs = sorted(folder.glob("*.brief"))
        assert len(briefs) == 1, f"{folder}: expected one published brief, found {len(briefs)}"
        found[slot] = briefs[0]
    assert found, f"{source}: no numbered publication bundles"
    return sorted(found.items())


def _rebuild(*, slot: int, brief_path: Path, staging: Path) -> None:
    brief, seed, bars = _brief_dict(brief_path, pin_drawn=True)
    vectors = resolve_vectors(brief={"genre": brief["genre"]}, genres_dir=GENRES_DIR)
    if vectors.form == "assembly":
        bundle = publish_assembly_folder(
            brief_path.parent, humanise=HUMANISATION_DEFAULT_STYLE,
            video=True, on_stage=None, publish_dir=staging, published_index=slot,
        )
    else:
        bundle = publish_piece(brief, seed=seed, bars=bars, index=slot, publish_dir=staging).folder
    name = brief_path.parent.name
    if bundle.name == name:
        return
    # Exhibition names can be curated independently of the original brief title.
    for artifact in bundle.iterdir():
        assert artifact.is_file() and artifact.name.startswith(bundle.name + "."), (
            f"{artifact}: unexpected publication artifact")
        artifact.rename(bundle / (name + artifact.name[len(bundle.name):]))
    bundle.rename(staging / name)


def _install(staging: Path, destination: Path) -> None:
    if not destination.exists():
        staging.rename(destination)
        return
    backup = Path(mkdtemp(prefix="publish-previous-", dir=destination.parent)) / destination.name
    destination.rename(backup)
    try:  # lawcheck: L001 restore the existing export if its replacement cannot be installed
        staging.rename(destination)
    except OSError:
        backup.rename(destination)
        raise
    print(f"Previous export saved in {backup}")


def republish(*, source: Path, destination: Path, list_only: bool) -> int:
    jobs = catalogue(source)
    for slot, brief in jobs:
        print(f"{slot:03d} {brief.parent.name.partition('_')[2]}")
    if list_only:
        return 0
    assert not source.is_relative_to(destination) and not destination.is_relative_to(source), (
        "The export must be outside the source catalogue.")
    assert not destination.exists() or destination.is_dir(), f"{destination}: export destination is not a directory"
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(mkdtemp(prefix="publish-rebuild-", dir=destination.parent))
    print(f"Building in {staging}")
    failed: list[str] = []
    for slot, brief in jobs:
        print(f"Republishing {brief.parent.name}", flush=True)
        try:  # lawcheck: L001 report a failed piece and continue checking the remaining catalogue
            _rebuild(slot=slot, brief_path=brief, staging=staging)
        except (AssertionError, OSError, SubprocessError, ValueError, yaml.YAMLError) as error:
            _logger.error("%s: %s", brief.parent.name, error)
            failed.append(brief.parent.name)
    if failed:
        _logger.error("Retained staging at %s. Failed bundles: %s", staging, ", ".join(failed))
        return 1
    write_pages(staging)
    _install(staging, destination)
    print(f"Republished {len(jobs)} bundles to {destination}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PUBLISH_DIR, help="Published catalogue to read.")
    parser.add_argument("--destination", type=Path, default=_DESTINATION, help="Catalogue export directory.")
    parser.add_argument("--list", action="store_true", help="List the discovered slots without rendering.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    return republish(source=args.source.resolve(), destination=args.destination.resolve(), list_only=args.list)


if __name__ == "__main__":
    raise SystemExit(main())
