"""Build the calibrated cello patch from the publisher's own selected ZIP members."""

from collections.abc import Callable
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build_philharmonia_cello_patch import _RECORD, _measure, _patch_text
from prepare_philharmonia_cello import _NAME, _one
from sample_archive import ArchiveSource, RemoteWaveArchive, atomic_asset, blob_id
from publisher.patch_calibration_io import disagreements, read_calibration
from publisher.sfz_regions import sfz_regions
from sample_region import preview_region

_ARCHIVE = ArchiveSource(
    "https://philharmonia-assets.s3-eu-west-1.amazonaws.com/uploads/2020/02/12112005/Strings.zip",
    171_467_548, 171_012_132, "01bc206f227932bb921cf5850caf8c34d096ebf70f9c9008d13b0b31a4651289",
    "philharmonia-index.bin",
)
_CELLO_RANGE = (26_748_083, 47_324_000)


def cello_patch(cache: Path) -> Path:
    return cache / "philharmonia" / "cello-philharmonia.sfz"


def _publish_samples(folder: Path, local: Path, patch: str) -> dict[str, str]:
    saved = {}
    for name in sorted({row["sample"] for row in sfz_regions(patch)}):
        data = (folder / name).read_bytes()
        atomic_asset(local.parent / name, data)
        saved[name] = blob_id(data)
    atomic_asset(local, patch.encode("utf-8"))
    return saved


def _manifest(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    try:  # lawcheck: L001 corrupt cache metadata must be rebuilt from the pinned source
        value = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def _convert(cache: Path, report: Callable[[str, bool], None]) -> dict[str, str]:
    report("Downloading the Philharmonia cello recordings.", True)
    remote = RemoteWaveArchive(cache, _ARCHIVE)
    try:  # lawcheck: L001 translate corrupt public ZIP data into a retryable error
        with ZipFile(remote) as source, TemporaryDirectory(dir=cache) as stage:
            wanted = sorted(n for n in source.namelist() if n.startswith("Strings/cello/") and _NAME.search(n))
            assert wanted, "The Philharmonia archive has no playable cello recordings."
            remote.prefetch(*_CELLO_RANGE)
            folder = Path(stage)
            offsets = {}
            for index, name in enumerate(wanted, 1):
                report(f"Decoding Philharmonia cello sample {index} of {len(wanted)}.", True)
                note = _one(source, name, folder)
                if note is not None:
                    offsets[note[0]] = note[1]
            (folder / "pitch.yaml").write_text("\n".join(f"{name}: {cents}" for name, cents in offsets.items()),
                                                encoding="utf-8")
            report("Building the calibrated cello SFZ.", True)
            measured = _measure(folder)
            record = read_calibration(_RECORD)
            wrong = disagreements(record, measured)
            assert not wrong, f"Downloaded cello samples disagree with their calibration. Update Serenda. {wrong[:3]}"
            patch = _patch_text(record, _RECORD)
            return _publish_samples(folder, cello_patch(cache), patch)
    except BadZipFile as error:
        assert False, f"The Philharmonia cello download was damaged. Retry samples. ({error})"


def build_cello(cache: Path, report: Callable[[str, bool], None]) -> list[dict]:
    local = cello_patch(cache)
    manifest = local.with_suffix(".json")
    record = read_calibration(_RECORD)
    patch = _patch_text(record, _RECORD)
    regions = sfz_regions(patch)
    names = {row["sample"] for row in regions}
    cached = _manifest(manifest)
    if names != set(cached) or any(not (local.parent / name).is_file()
                                  or blob_id((local.parent / name).read_bytes()) != cached[name] for name in names):
        cached = _convert(cache, report)
        atomic_asset(manifest, json.dumps(cached).encode("utf-8"))
    if not local.is_file() or local.read_text(encoding="utf-8") != patch:
        atomic_asset(local, patch.encode("utf-8"))
    default = next(region["sw_default"] for region in regions if "sw_default" in region)
    rows = []
    for region in regions:
        if region.get("sw_last") != default:
            continue
        name = region["sample"]
        path = local.parent / name
        rows.append(preview_region(region, {"file": str(path), "size": path.stat().st_size, "blob": cached[name]}))
    assert rows, "The calibrated cello has no default articulation for playback."
    return rows
