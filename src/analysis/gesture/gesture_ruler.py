"""The gesture ruler: composer-CHARACTER acceptance instrument (finding #118, D1).

Promotes the research script `validate_method2.py` to a maintained tool (the script was
deleted with src/corpus/research/ on 2026-09-15; read it with
`git show 0d63d788:src/corpus/research/validate_method2.py`). It measures
whether 2-voice gesture textures carry composer-distinct, ORDER-BORNE character --
a floor ("not generic limbo"), NEVER a taste score and NEVER a generation objective
(operator ruling 2026-07-11: a character/provenance ruler is exempt from "the ear
is the only oracle"; the ear stays final for taste). Regions load from the
sanctioned per-composer corpus DBs; all RNG is seeded and explicit.

The falsifiable battery (a validator that cannot fail proves nothing) lives in
tests/gesture_ruler_test.py: MUST-FLAG (two real composers separate), MUST-NOT-FLAG
(a composer vs itself is chance), ORDER (contour-scramble collapses the separation).
Re-validated on canonical.db 2026-09-16 (docs/Tier3_Design/gesture_floor.md S2): the
first two hold; ORDER holds for the TONAL histograms, whose separation falls to chance,
while the whole vector's survives, because its rhythm histograms are duration shares a
scramble cannot move. A composed SET is judged by `gesture_floor`, not by this report.

    .venv\\Scripts\\python.exe tools\\analysis\\gesture_ruler_cli.py <corpus_dir> <composerA> <composerB>
"""

import os
import random
from statistics import mean

from analysis.gesture.gesture_regions import load_region
from analysis.gesture.gesture_stats import Region, loo_accuracy, separate, zscore

_RULER_SEED: int = 1729
_NULL_SPLITS: int = 20


def region(db_path: str, scramble_seed: int | None = None) -> Region:
    """A composer's region from its corpus DB; ``scramble_seed`` set => the
    contour-scrambled region (the order control), scrambled deterministically."""
    rng = None if scramble_seed is None else random.Random(scramble_seed)
    return load_region(db_path, rng)


def null_split(region_rows: Region, rng: random.Random,
               splits: int = _NULL_SPLITS) -> tuple[float, float]:
    """The self-vs-self null: (mean, max) LOO accuracy over ``splits`` random
    halvings of one region -- must sit near 0.5 (a region does not separate from
    itself)."""
    scaled = zscore([region_rows])[0]
    accuracies: list[float] = []
    for _ in range(splits):
        rng.shuffle(scaled)
        half = len(scaled) // 2
        accuracies.append(loo_accuracy(scaled[:half], scaled[half:]))
    return mean(accuracies), max(accuracies)


def corpus_db(corpus_dir: str, composer: str) -> str:
    """The path to one composer's corpus DB, asserting it exists."""
    path = os.path.join(corpus_dir, f"{composer}.db")
    assert os.path.isfile(path), f"corpus DB not found: {path} (composer {composer!r})"
    return path


def report(corpus_dir: str, composer_a: str, composer_b: str) -> str:
    """A human report of the battery for one composer pair: real separation, the
    self-null for A, and the order-scramble collapse."""
    rng = random.Random(_RULER_SEED)
    a = region(corpus_db(corpus_dir, composer_a))
    b = region(corpus_db(corpus_dir, composer_b))
    d, p, acc = separate(a, b, rng)
    a_sh = region(corpus_db(corpus_dir, composer_a), scramble_seed=_RULER_SEED)
    b_sh = region(corpus_db(corpus_dir, composer_b), scramble_seed=_RULER_SEED)
    ds, ps, accs = separate(a_sh, b_sh, rng)
    null_mean, null_max = null_split(a, rng)
    return "\n".join([
        f"{composer_a} ({len(a)}) vs {composer_b} ({len(b)})",
        f"  REAL      dist={d:5.2f}  p={p:.3f}  LOO={acc * 100:4.1f}%",
        f"  SCRAMBLED dist={ds:5.2f}  p={ps:.3f}  LOO={accs * 100:4.1f}%",
        f"  NULL ({composer_a} vs self)  LOO mean={null_mean * 100:4.1f}%  max={null_max * 100:4.1f}%",
    ])
