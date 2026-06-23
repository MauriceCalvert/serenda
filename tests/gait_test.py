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


def _minuet():
    return compose(
        brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"},
        output_dir=None,
        trace=False,
        humanise_profile=None,  # the .note is mechanical; humanisation is render-only
    )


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
