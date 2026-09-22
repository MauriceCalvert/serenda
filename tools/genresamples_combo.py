"""The taxonomy side of tools/genresamples.py: what is valid, and what is
statically unrealisable.

Split from genresamples.py (finding #0216, M008) along the seam between deciding
WHICH combinations exist and actually composing them: this module holds the
combination record, the queued task, the outcome, the legality enumeration and
the partition into "cannot be attempted" / "queue it". Nothing here composes, so
it is pure over the legality matrix plus the presence of a genre preset.

Imported by genresamples.py and genresamples_pool.py as a flat sibling: a
script's own directory is sys.path[0], so no path setup is needed.
"""

import argparse
from pathlib import Path
from typing import NamedTuple

from brief.legality_matrix import Legality
from common.constants_taxonomy import SHELVED_PRESETS
from driver_scoring import GENRES_DIR

# The one Form that is a container of movements rather than a surface: it has no
# idiom of its own and composes through the suite composer, not a genre preset.
ASSEMBLY_FORM: str = "assembly"


class Combo(NamedTuple):
    """One valid point in the taxonomy. ``idiom`` is None only for the assembly
    Form, which is a container and carries no surface idiom of its own."""

    occasion: str
    form: str
    idiom: str | None


class ComboTask(NamedTuple):
    """A combo queued for compose in a worker process (picklable primitives)."""

    occasion: str
    form: str
    idiom: str | None
    seed: int
    home_key: str | None
    out: Path
    tempo: int | None
    humanise: str | None


class Outcome(NamedTuple):
    """The survey result for one combo. ``status`` is the falsifiable verdict;
    ``detail`` explains it (a compose summary on success, the reason otherwise)."""

    occasion: str
    form: str
    idiom: str | None
    status: str          # "ok" | "shelved" | "charter_blocked" | "no_preset" | "failed"
    detail: str
    out_path: str | None


def slug(occasion: str, form: str, idiom: str | None) -> str:
    """The per-combo output subfolder name (filesystem-safe: the vocabulary is all
    lowercase identifiers). Assembly's absent idiom reads as ``none``."""
    return f"{occasion}__{form}__{idiom or 'none'}"


def valid_combos(legality: Legality) -> list[Combo]:
    """Every valid (occasion, form, idiom) triple straight from the legality
    matrix -- the ONLY source of truth for validity (never the genre presets).
    Sorted occasions for a deterministic, reproducible survey order."""
    combos: list[Combo] = []
    for occasion in sorted(legality.occasions):
        for form in legality.legal_forms(occasion):
            idioms: list[str] = legality.legal_idioms(form)
            if not idioms:
                combos.append(Combo(occasion=occasion, form=form, idiom=None))
                continue
            for idiom in idioms:
                combos.append(Combo(occasion=occasion, form=form, idiom=idiom))
    return combos


def partition(
    *, legality: Legality, combos: list[Combo], args: argparse.Namespace,
    humanise: str | None,
) -> tuple[list[Outcome], list[ComboTask]]:
    """Split the valid combos into the statically-unrealisable (warned without a
    compose attempt) and the attemptable (queued for the pool). A SHELVED occasion, a charter-blocked
    occasion and a preset-less occasion are known unrealisable from the matrix +
    filesystem alone, so they need no worker; everything else is attempted and its
    realisability decided by whether the compose succeeds."""
    skipped: list[Outcome] = []
    tasks: list[ComboTask] = []
    for c in combos:
        occasion_entry: dict = legality.occasions[c.occasion]
        # SHELVED first, because it is the strongest statement and the one that made this survey a
        # nuisance: the matrix still holds every dance combo, so before shelving existed this loop
        # queued them and composed a bourree on every run (operator, 2026-09-21). It is a STATIC
        # skip, decided here, so no worker is spawned and `resolve_vectors`'s refusal is never
        # reached -- a sweep that reports a shelved genre as `failed` would read as a capability
        # gap, which is exactly the wrong report.
        if legality.preset(c.occasion) in SHELVED_PRESETS:
            skipped.append(Outcome(
                occasion=c.occasion, form=c.form, idiom=c.idiom,
                status="shelved",
                detail=(
                    f"valid per legality matrix; SHELVED -- "
                    f"{SHELVED_PRESETS[legality.preset(c.occasion)]}"
                ),
                out_path=None,
            ))
            continue
        if bool(occasion_entry.get("charter_blocked", False)):
            skipped.append(Outcome(
                occasion=c.occasion, form=c.form, idiom=c.idiom,
                status="charter_blocked",
                detail="valid per legality matrix; charter-blocked (out of scope)",
                out_path=None,
            ))
            continue
        preset: str = legality.preset(c.occasion)
        preset_missing: bool = not (GENRES_DIR / f"{preset}.yaml").exists()
        # Assembly does not compose over a <occasion>.yaml preset (the suite
        # composer reads its movement list from the assembly data), so a missing
        # preset never disqualifies it -- only the non-assembly Forms need one.
        if c.form != ASSEMBLY_FORM and preset_missing:
            skipped.append(Outcome(
                occasion=c.occasion, form=c.form, idiom=c.idiom,
                status="no_preset",
                detail=(
                    f"valid per legality matrix; no genre preset "
                    f"(data/genres/{preset}.yaml absent) -- not composable"
                ),
                out_path=None,
            ))
            continue
        tasks.append(ComboTask(
            occasion=c.occasion, form=c.form, idiom=c.idiom, seed=args.seed,
            home_key=args.home_key, out=args.out, tempo=args.tempo, humanise=humanise,
        ))
    return skipped, tasks
