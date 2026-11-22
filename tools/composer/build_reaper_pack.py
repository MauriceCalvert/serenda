"""Prepare an on-demand pack as a local Sforzando/REAPER instrument."""

import argparse
from pathlib import Path

from composer_inputs import ROOT, read_yaml
import yaml
from preview_packs import CACHE, PACKS, install_pack, pack_key
from publisher.rpp_sforzando import repoint_text


def prepare_reaper_pack(stem: str) -> Path:
    key = pack_key(stem)
    install_pack(key)
    patch = CACHE / f"serenda-{key}.sfz"
    template = ROOT / "src" / "publisher" / "fx_sources" / (key + ".rpp")
    text = template.read_text(encoding="utf-8")
    _, slots = repoint_text(text, ())
    assert slots, f"{template} has no sampler patch slot."
    projected, results = repoint_text(text, tuple((slot.old, patch.as_posix()) for slot in slots), check_exists=True)
    assert projected is not None and results and all(slot.exists for slot in results), (
        f"Could not assign the local patch {patch} to {template.name}.")
    path = CACHE / f"serenda-{key}.rpp"
    path.write_text(projected, encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instruments", nargs="+", choices=sorted((*PACKS, "organ_two_manual")))
    parser.add_argument("--config", type=Path, help="Write a REAPER config referencing the generated patches.")
    args = parser.parse_args()
    default = ROOT / "reaper.yaml"
    config = read_yaml(default)
    for stem in dict.fromkeys(map(pack_key, args.instruments)):
        path = prepare_reaper_pack(stem)
        print(path)
        config["fx_sources"][stem] = path.as_posix()
    if args.config is not None:
        with args.config.open("x", encoding="utf-8") as output:
            yaml.safe_dump(config, output, sort_keys=False)


if __name__ == "__main__":
    main()
