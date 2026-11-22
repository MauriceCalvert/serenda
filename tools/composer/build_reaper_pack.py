"""Prepare an on-demand pack as a local Sforzando/REAPER instrument."""

import argparse
from collections.abc import Callable
from dataclasses import replace
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from composer_inputs import ROOT, read_yaml
import yaml
from preview_packs import CACHE, PACKS, install_pack, pack_key, patch_for
from mix.reaper_host import ReaperHost
from sample_archive import atomic_asset
from publisher.rpp_sforzando import repoint_text


def prepare_reaper_pack(stem: str, *, on_progress: Callable[[str], None] | None = None) -> Path:
    key = pack_key(stem)
    install_pack(key, on_progress=on_progress)
    patch = patch_for(key)
    template = ROOT / "src" / "publisher" / "fx_sources" / (key + ".rpp")
    text = template.read_text(encoding="utf-8")
    _, slots = repoint_text(text, ())
    assert slots, f"{template} has no sampler patch slot."
    projected, results = repoint_text(text, tuple((slot.old, patch.as_posix()) for slot in slots), check_exists=True)
    assert projected is not None and results and all(slot.exists for slot in results), (
        f"Could not assign the local patch {patch} to {template.name}.")
    path = CACHE / f"serenda-{key}.rpp"
    if not path.is_file() or path.read_text(encoding="utf-8") != projected:
        atomic_asset(path, projected.encode("utf-8"))
    return path


def portable_host(host: ReaperHost, instruments: tuple[str, ...]) -> ReaperHost:
    paths = dict(host.fx_sources)
    for name in dict.fromkeys(instruments):
        print(f"Preparing local {name} samples for REAPER.", flush=True)
        paths[name] = prepare_reaper_pack(name, on_progress=_print_progress).as_posix()
    return replace(host, fx_sources=paths)


def _print_progress(message: str) -> None:
    print(message, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instruments", nargs="+", choices=sorted((*PACKS, "organ_two_manual")))
    parser.add_argument("--config", type=Path, help="Write a REAPER config referencing the generated patches.")
    args = parser.parse_args()
    default = ROOT / "reaper.yaml"
    config = read_yaml(default)
    for stem in dict.fromkeys(map(pack_key, args.instruments)):
        path = prepare_reaper_pack(stem, on_progress=_print_progress)
        print(path)
        config["fx_sources"][stem] = path.as_posix()
    if args.config is not None:
        with args.config.open("x", encoding="utf-8") as output:
            yaml.safe_dump(config, output, sort_keys=False)


if __name__ == "__main__":
    main()
