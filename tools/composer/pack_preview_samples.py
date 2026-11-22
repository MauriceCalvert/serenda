"""Build the standalone local harpsichord preview pack from an installed VCSL bank."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from preview_samples import PATCH, bank, bank_root, read_attack

ATTRIBUTION = (
    "VCSL English Harpsichord attack samples by Versilian Studios LLC.\n"
    "Sample license: CC0 1.0. https://versilian-studios.com/vcsl/\n"
    "S\u00e9renda uses the regulated attack mapping for browser MIDI preview.\n"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    path = parser.parse_args().archive
    root = bank_root()
    files, _ = bank()
    assert files, f"No source bank at {root}."
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "x", compression=ZIP_DEFLATED) as archive:
        for sample in files:
            archive.write(sample, sample.relative_to(root))
        archive.writestr(PATCH, read_attack(root / PATCH))
        archive.writestr("README.txt", ATTRIBUTION)
    print(f"{path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
