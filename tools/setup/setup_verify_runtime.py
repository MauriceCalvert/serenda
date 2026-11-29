"""Verify the installed Serenda dependency graph and native runtime imports."""

from importlib.metadata import distribution
from pathlib import Path

import driver
import imageio_ffmpeg
import psutil
import soundfile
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


def main() -> None:
    _verify_graph("serenda", set())
    psutil.Process().create_time()
    assert Path(driver.__file__).resolve().is_relative_to(Path.cwd() / "src"), "Python imported another checkout."
    assert Path(imageio_ffmpeg.get_ffmpeg_exe()).is_file(), "The bundled FFmpeg executable is missing."
    assert "FLAC" in soundfile.available_formats(), "The installed sound library cannot write FLAC."


if __name__ == "__main__":
    main()
