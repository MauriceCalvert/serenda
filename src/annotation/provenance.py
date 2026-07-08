"""Run provenance for the plan header (annotation.md S4).

Acceptance is audition + provenance (the operator judges by ear); this puts the
provenance *in the score*: the seed, the generator commit, a hash of the
resolved brief, and the date. `brief_hash` is a PURE, deterministic function of
the resolved brief (a stable digest, not the salted built-in `hash`), so the
same brief always stamps the same six hex. The generator commit is read at the
IO edge and injected here as a plain string -- this module never touches git, so
the annotation stays pure and deterministic (A005, A008).
"""

import dataclasses
import hashlib

from common.domain import ResolvedBrief


@dataclasses.dataclass(frozen=True)
class Provenance:
    """The four provenance fields stamped into the header."""
    seed:       int
    gen_commit: str   # generator short SHA, or "unknown" (injected at the edge)
    brief_hash: str   # stable digest of the resolved brief
    date:       str   # the run date, formatted by the IO edge


def brief_hash(brief: ResolvedBrief) -> str:
    """A stable six-hex digest of the resolved brief. Deterministic across
    processes (unlike the salted built-in `hash`): the same resolved brief
    always yields the same stamp, so two runs of one seed match."""
    canonical: str = repr(dataclasses.astuple(brief))
    return hashlib.sha1(canonical.encode("utf-8")).hexdigest()[:6]
