"""Tests for the periodic gait surface (the minuet's tune + accompaniment,
M2 Probe 2b). See src/figuration/gait_renderer.py and
docs/Tier3_Design/periodic_probe.md."""

from fractions import Fraction

from driver import compose
from figuration.gait_renderer import (
    _attacks_all_strong_beats,
    _gait_motif,
    _strong_beat_offsets,
)


def _minuet(seed: int = 3331, home_key: str = "C"):
    return compose(
        brief_dict={"genre": "minuet", "seed": seed, "home_key": home_key},
        output_dir=None,
        trace=False,
        humanise_profile=None,  # the .note is mechanical; humanisation is render-only
    )


def _melody_signature(result) -> list[tuple]:
    """The upper (melody) voice as (onset, pitch, duration) — the perceptible
    tune, independent of the bass."""
    mel: int = min(n.voice for n in result.notes)
    return [
        (n.onset, n.pitch, n.duration)
        for n in sorted(result.notes, key=lambda n: (n.onset, n.voice))
        if n.voice == mel
    ]


def check_minuet_gait_renders_fault_clean() -> None:
    """The gait produces a hard-fault-free minuet. This also validates the
    consonance invariant: before the bass was made to pick a consonant tone
    below the melody, strong-beat fourths/tritones were logged as
    unprepared_dissonance faults (7 of them on this very seed)."""
    r = _minuet()
    errors = [f for f in r.faults if f.severity == "error"]
    assert errors == [], f"minuet gait must be hard-fault clean, got {errors}"
    dissonances = [f for f in r.faults if f.kind == "unprepared_dissonance"]
    assert dissonances == [], (
        f"the gait bass must stay consonant below the melody on strong beats; "
        f"got {dissonances}"
    )
    assert len(r.notes) > 0


def check_minuet_gait_is_deterministic() -> None:
    """A005: the engraved gait is byte-reproducible (no realisation RNG)."""
    a = _minuet()
    b = _minuet()
    assert [(n.onset, n.pitch, n.duration, n.voice) for n in a.notes] == [
        (n.onset, n.pitch, n.duration, n.voice) for n in b.notes
    ]


def check_minuet_is_triple_metre() -> None:
    """The gait is the dance's identity proper — triple time (Probe 2)."""
    from brief.brief_resolver import resolve
    from driver import AFFECTS_DIR, GENRES_DIR

    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "minuet", "seed": 3331, "home_key": "C"},
    )
    assert brief.metre == (3, 4)


def check_minuet_melody_varies_by_seed() -> None:
    """Seed-driven melodic variety (M2 follow-up): the same key under different
    seeds yields different tunes — the minuet is no longer one fixed melody per
    key. Falsifiable: when the gait was deterministic-from-context these
    signatures were identical."""
    sigs = {s: tuple(_melody_signature(_minuet(seed=s))) for s in (13, 42, 3331)}
    assert len(set(sigs.values())) == len(sigs), (
        "minuets on different seeds must differ; got duplicate melodies "
        f"across seeds {list(sigs)}"
    )


def check_minuet_melody_is_seed_stable() -> None:
    """A005: the variety is planner-drawn and replayed, so the SAME seed always
    yields the SAME tune (a different render of the same piece is not a
    different composition)."""
    assert _melody_signature(_minuet(seed=42)) == _melody_signature(_minuet(seed=42))


def check_minuet_gait_clean_across_seeds() -> None:
    """Every seed-drawn variant maps onto legal cells: across a seed sweep the
    gait stays hard-fault clean and consonant. This is the guarantee behind the
    'no illegal variant' claim — the rank indexes modulo the candidate count, so
    there is no draw that produces an unrenderable tune."""
    for seed in (1, 7, 13, 42, 99, 256, 3331):
        r = _minuet(seed=seed)
        errors = [f for f in r.faults if f.severity == "error"]
        assert errors == [], f"minuet seed {seed} must be hard-fault clean, got {errors}"


def check_gait_motif_rank_selects_distinct_cells() -> None:
    """The motif rank picks among the ranked candidate cells: rank 0 is the
    canonical (most-varied) statement cell, and at least one other rank selects a
    different cell — the rhythmic lever behind the per-seed variety. Falsifiable:
    if _gait_motif ignored the rank, every rank would return the same cell."""
    metre = (3, 4)
    bar_length = Fraction(3, 4)
    cells = {
        r: tuple(_gait_motif(bar_length=bar_length, metre=metre, motif_rank=r)[0])
        for r in range(6)
    }
    assert len(set(cells.values())) > 1, (
        "the motif rank must reach more than one statement cell; got a single "
        f"cell across ranks: {set(cells.values())}"
    )


def check_gait_motif_attacks_every_strong_beat() -> None:
    """Both motif cells strike every strong beat, so the dance pulse is felt
    and each strong beat carries a freshly-struck chord tone (no passing tone
    sustains across a strong beat to clash with the bass). Falsifiable: a cell
    that skipped a strong beat fails the check below."""
    metre = (3, 4)
    bar_length = Fraction(3, 4)
    statement, cadence = _gait_motif(bar_length=bar_length, metre=metre)
    strong = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    assert strong == [Fraction(0), Fraction(1, 2)]  # beats 1 and 3 of a 3/4 bar
    assert _attacks_all_strong_beats(statement, strong)
    assert _attacks_all_strong_beats(cadence, strong)
    # The falsifier: a cell that attacks only the downbeat must be rejected.
    assert not _attacks_all_strong_beats([bar_length], strong)
