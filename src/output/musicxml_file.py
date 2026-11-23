"""Persist a MusicXML document to disk: compressed .mxl or plain .musicxml/.xml.

The .mxl container is the standard zipped MusicXML -- META-INF/container.xml
naming the score rootfile, the score stored under its own .musicxml name so an
unzipped .mxl is a plain MusicXML file. ZIP metadata is fixed so the archive is
byte-reproducible (A005). Split from musicxml_writer for M008.
"""

import zipfile
from pathlib import Path

_MXL_MEDIA_TYPE: str = "application/vnd.recordare.musicxml+xml"
# Fixed ZIP metadata so two renders of one score produce byte-identical archives
# (writestr with a bare name would stamp wall-clock time and defeat A005).
_MXL_EPOCH: tuple[int, int, int, int, int, int] = (1980, 1, 1, 0, 0, 0)
_MXL_FILE_PERM: int = 0o644 << 16  # external_attr: regular file, rw-r--r--
_PLAIN_SUFFIXES: frozenset[str] = frozenset({".musicxml", ".xml"})


def _container_xml(rootfile_name: str) -> str:
    """META-INF/container.xml pointing at the single score rootfile."""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<container><rootfiles>"
        f'<rootfile full-path="{rootfile_name}" media-type="{_MXL_MEDIA_TYPE}"/>'
        "</rootfiles></container>\n"
    )


def _write_mxl(path: Path, document: str) -> None:
    """Write *document* as a compressed ``.mxl``: a ZIP holding
    META-INF/container.xml and the score under its own ``.musicxml`` name."""
    rootfile_name: str = path.with_suffix(".musicxml").name
    members: tuple[tuple[str, str], ...] = (
        ("META-INF/container.xml", _container_xml(rootfile_name)),
        (rootfile_name, document),
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in members:
            info: zipfile.ZipInfo = zipfile.ZipInfo(name, date_time=_MXL_EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = _MXL_FILE_PERM
            archive.writestr(info, text.encode("utf-8"))


def write_document(path: Path, document: str) -> None:
    """Write the MusicXML *document* to *path*: a compressed ``.mxl`` container
    when *path* ends ``.mxl``, else a plain ``.musicxml`` / ``.xml`` file. An
    unknown suffix is a hard error (obvious defaults, else throw)."""
    suffix: str = path.suffix.lower()
    if suffix == ".mxl":
        _write_mxl(path, document)
        return
    assert suffix in _PLAIN_SUFFIXES, (
        f"write_document: unsupported output suffix {path.suffix!r} for {path.name}; "
        "expected '.mxl' (compressed), '.musicxml', or '.xml'"
    )
    path.write_text(document, encoding="utf-8")


def read_mxl_document(path: Path) -> bytes:
    """Read the XML member written by this module without extracting the archive."""
    with zipfile.ZipFile(path) as archive:
        return archive.read(path.with_suffix(".musicxml").name)
