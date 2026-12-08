"""Verify the installed Serenda dependency graph and native runtime imports.

Each stage is announced before it starts, so a slow stage on a fresh machine names itself.
The first import of the composition engine compiles about two thousand modules and loads large
native libraries; antivirus scans every new file, so that stage alone can take minutes.
"""

import logging
import time
from importlib import import_module
from importlib.metadata import distribution
from pathlib import Path

from packaging.requirements import Requirement


def _verify_graph(name: str, seen: set[str]) -> None:
    if name in seen:
        return
    seen.add(name)
    package = distribution(name)
    for raw in package.requires or ():
        requirement = Requirement(raw)
        if requirement.marker and not requirement.marker.evaluate({"extra": ""}):
            continue
        installed = distribution(requirement.name).version
        assert requirement.specifier.contains(installed, prereleases=True), (
            f"{package.name} requires {requirement}, but {installed} is installed."
        )
        _verify_graph(requirement.name, seen)


def _stage(label: str) -> float:
    logging.info("  %s", label)
    return time.monotonic()


def _done(started: float) -> None:
    logging.info("    done in %.1f s", time.monotonic() - started)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    started = _stage("Checking the installed package versions")
    _verify_graph("serenda", set())
    _done(started)
    started = _stage("Importing the composition engine (the first run compiles it and can take several minutes)")
    driver = import_module("driver")
    _done(started)
    assert Path(driver.__file__).resolve().is_relative_to(Path.cwd() / "src"), "Python imported another checkout."
    started = _stage("Checking psutil")
    import_module("psutil").Process().create_time()
    _done(started)
    started = _stage("Starting the bundled FFmpeg once (antivirus may scan it first)")
    assert Path(import_module("imageio_ffmpeg").get_ffmpeg_exe()).is_file(), "The bundled FFmpeg executable is missing."
    _done(started)
    started = _stage("Checking the FLAC sound library")
    assert "FLAC" in import_module("soundfile").available_formats(), "The installed sound library cannot write FLAC."
    _done(started)


if __name__ == "__main__":
    main()
