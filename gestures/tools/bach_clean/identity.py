"""Filename -> identity: rightmost BWV, provenance, movement occasions, ``name`` (spec S3).

Pure string parsing over ``tPiece.sourceFile``. The BWV is the *rightmost* ``BWV\\d+``
token: a range-named collection embeds the range then the per-piece number
(``... BWV772-786 - No.9 ..., BWV780`` -> 780, not 772), so taking the first token
mislabels every piece in a range (spec S3). Provenance markers (``Wq``/``H.`` = C.P.E.,
``F.`` = W.F., ``Anh``, ``spurious``) identify non-J.S.-Bach files for the scope pass.
``build_name`` assembles the ``name`` field once the catalogue key is known.
"""
from __future__ import annotations

import os
import re

_BWV_RE: re.Pattern[str] = re.compile(r"BWV\s*(\d+)", re.IGNORECASE)
# non-J.S.-Bach provenance markers in the filename (spec S1 composer filter):
# C.P.E. (Wq / H.<n>), W.F. (F.<n>), J.C./J.C.F. and other sons (``bach-jc`` style
# stems, ``J.C. Bach``), BWV Anh., and self-labelled spurious/doubtful works.
# ``(?<![A-Za-z])`` (not ``\b``) so an underscore separator -- ``Polonaises_F.12`` --
# still counts as a boundary (``_`` is a word char, so ``\b`` would miss it).
_FOREIGN_RE: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z])Wq(?![A-Za-z])|(?<![A-Za-z])H\.\s*\d|(?<![A-Za-z])F\.\s*\d"
    r"|BWV\s*Anh|spurious|bach-(?:jc|cpe|wf|jcf|hn)|J\.\s*C\.\s*Bach|Johann Christian",
    re.IGNORECASE)


def rightmost_bwv(sourcefile: str) -> int | None:
    """The per-piece BWV = the last ``BWV\\d+`` token, or ``None`` if the file has none."""
    assert isinstance(sourcefile, str), f"sourcefile must be str, got {type(sourcefile)!r}"
    hits = _BWV_RE.findall(sourcefile)
    return int(hits[-1]) if hits else None


def is_foreign(sourcefile: str) -> bool:
    """True if the filename marks the work as *not* J.S. Bach (C.P.E./W.F./Anh/spurious)."""
    return _FOREIGN_RE.search(sourcefile) is not None


def basename(sourcefile: str) -> str:
    """The bare filename, backslash- or slash-separated (the corpus stores Windows paths)."""
    return os.path.basename(sourcefile.replace("\\", "/"))


def build_name(bwv: int, occasion: str, key: str) -> str:
    """``BWV<nnnn> <Occasion> in <Key>`` -- the S3 ``name`` field. Deterministic."""
    assert bwv > 0, f"bwv must be positive, got {bwv}"
    assert occasion and " " not in occasion, f"occasion must be a bare stem, got {occasion!r}"
    assert key, "key must be a non-empty canonical spelling"
    return f"BWV{bwv:04d} {occasion.capitalize()} in {key}"
