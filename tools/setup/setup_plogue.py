"""Install the vendor release needed by the committed REAPER projects."""

import hashlib
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

from setup_process import REPORTS, SetupError, run_setup_command

_VERSION = (1, 9, 8, 2)
_DOWNLOAD = "https://s3.amazonaws.com/sforzando/WIN_sforzando_v1.982.exe"
_SHA256 = "c8a948750333642eae0a23852d245171af1bb4c9f4b6990654e131ee258ce997"


def aria_ready() -> bool:
    root = Path(os.environ["ProgramW6432"]) if "ProgramW6432" in os.environ else Path(os.environ["ProgramFiles"])
    dll = root / "Plogue" / "Aria" / "aria_x64.dll"
    if not dll.is_file():
        return False
    command = (
        "$v=(Get-Item -LiteralPath $env:SERENDA_ARIA_PROBE).VersionInfo;"
        "'{0}.{1}.{2}.{3}' -f $v.FileMajorPart,$v.FileMinorPart,$v.FileBuildPart,$v.FilePrivatePart"
    )
    result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                            env=os.environ | {"SERENDA_ARIA_PROBE": str(dll)}, capture_output=True,
                            text=True, timeout=30, check=False)
    version = result.stdout.strip().split(".")
    return not result.returncode and len(version) == len(_VERSION) and all(
        part.isdecimal() for part in version) and tuple(map(int, version)) >= _VERSION


def install_plogue() -> None:
    logging.info("Downloading Plogue sforzando 1.982")
    with tempfile.TemporaryDirectory(prefix="serenda-plogue-") as folder:
        installer = Path(folder) / "sforzando-1.982.exe"
        with urlopen(_DOWNLOAD, timeout=30) as response, installer.open("wb") as stream:
            shutil.copyfileobj(response, stream)
        with installer.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != _SHA256:
            raise SetupError("The Plogue installer does not match the verified 1.982 release. Retry setup.")
        run_setup_command("Installing Plogue sforzando 1.982", [str(installer), "/VERYSILENT", "/NORESTART",
                          f"/LOG={REPORTS / 'sforzando-install.log'}"])
