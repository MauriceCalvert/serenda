"""Tests for the gated drone-bass idiom of the periodic gait (the Rameau
musette). See src/figuration/gait_renderer_gait_span.py (_lay_bass_bar's drone
branch), src/figuration/_skeleton.py (tonic_pedal_midi) and
data/genres/rameau_musette.yaml.

When a periodic genre sets bass_drone: true the gait bass stops picking a fresh
consonant chord tone per strong beat and instead re-strikes ONE FIXED pitch -- the
home key's tonic, planner-computed once -- on every strong beat of every gait bar
across the whole span: a bagpipe drone under the moving harmony, not a bass that
follows the per-bar chord root. One pitch then sounds continuously for the whole
span, so the checker's _is_pedal_at recognises it as a pedal point (and the
melody's dissonances over it are R015-exempt). bass_drone=False leaves every
existing periodic genre byte-identical (the drone branch is never reached)."""

from fractions import Fraction

from checker.piece_checker_timeline import _is_pedal_at
from common.domain import Note
from driver import compose
from theory.harmony import parse_key
from theory.metre import bar_length


def _compose(genre: str, seed: int, home_key: str, **overrides: object):
    brief: dict = {"genre": genre, "seed": seed, "home_key": home_key}
    brief.update(overrides)
    return compose(
        brief_dict=brief, output_dir=None, trace=False, humanise_profile=None,
    )


def _bass_notes(result) -> list[Note]:
    """The lower (bass) voice, sorted by onset. In the two-voice gait the bass is
    the higher voice INDEX (voice 0 is the melody); the drone lives here."""
    bass: int = max(n.voice for n in result.notes)
    return sorted(
        (n for n in result.notes if n.voice == bass), key=lambda n: n.onset,
    )


def _gait_bars(result) -> list[int]:
    """Every 1-based bar covered by a gait (figuration) span -- the drone-eligible
    bars. The cadence stamps own the other bars and are not gait-rendered, so they
    are excluded (their bass is not a drone)."""
    bars: list[int] = []
    for fg in result.plan.figurations:
        bars.extend(range(fg.start_bar, fg.start_bar + fg.bars))
    return sorted(bars)


def _pedal_flags(result, metre: tuple[int, int]) -> list[bool]:
    """Whether the bass is a pedal at each gait bar's downbeat."""
    bl: Fraction = bar_length(metre=metre)
    bass: list[Note] = _bass_notes(result)
    return [
        _is_pedal_at(vnotes=bass, position=(bar - 1) * bl, bl=bl)
        for bar in _gait_bars(result)
    ]


def _bass_pitches_over_gait_bars(result, metre: tuple[int, int]) -> set[int]:
    """The distinct bass pitches sounding on the gait (drone-eligible) bars."""
    bl: Fraction = bar_length(metre=metre)
    gait: set[int] = set(_gait_bars(result))
    return {
        n.pitch for n in _bass_notes(result)
        if int(n.onset / bl) + 1 in gait
    }


def check_drone_bass_is_a_pedal() -> None:
    """bass_drone: true makes the gait bass ONE FIXED pitch -- the home key's tonic
    -- re-struck across EVERY gait bar of the whole span (a bagpipe drone), NOT a
    bass that follows the per-bar chord root. So exactly one distinct bass pitch
    sounds over the gait bars, its pitch-class is the home tonic, and _is_pedal_at
    is True on every gait bar. The discriminating control -- the SAME genre/seed/key
    with the drone off -- has a MOVING bass (more than one distinct pitch) and is
    not a pedal everywhere. Falsifiable: the pre-correction per-bar root drone
    sounded E, A, D#, G#, B on --home-key E, not a single fixed E."""
    metre: tuple[int, int] = (3, 4)
    on = _compose("rameau_musette", seed=1001, home_key="E")
    off = _compose("rameau_musette", seed=1001, home_key="E", bass_drone=False)

    on_pitches: set[int] = _bass_pitches_over_gait_bars(on, metre)
    off_pitches: set[int] = _bass_pitches_over_gait_bars(off, metre)

    assert len(on_pitches) == 1, (
        f"a bass_drone piece must sound ONE fixed pedal pitch across all gait "
        f"bars; got {sorted(on_pitches)}"
    )
    tonic_pc: int = parse_key(key="E")[0]
    (pedal,) = tuple(on_pitches)
    assert pedal % 12 == tonic_pc, (
        f"the drone pedal must BE the home tonic (pitch-class {tonic_pc}); got "
        f"pitch {pedal} (pitch-class {pedal % 12})"
    )
    on_flags: list[bool] = _pedal_flags(on, metre)
    assert on_flags and all(on_flags), (
        f"every gait bar of a bass_drone piece must read as a pedal; got "
        f"{sum(on_flags)}/{len(on_flags)}"
    )
    # The control discriminates: the non-drone gait bass MOVES and is not a pedal.
    assert len(off_pitches) > 1, (
        f"the non-drone control must MOVE (>1 distinct bass pitch over the gait "
        f"bars); got {sorted(off_pitches)} -- the drone branch is inert"
    )
    assert not all(_pedal_flags(off, metre)), (
        "the non-drone control must not read as a pedal on every gait bar"
    )


def check_drone_bass_restrikes_within_each_span() -> None:
    """The drone RE-STRIKES (it is not one long held note): each gait bar carries a
    fresh onset on every strong beat, all at the single pedal pitch. Falsifiable: a
    single held note per bar, or differing pitches on the beats, would fail."""
    metre: tuple[int, int] = (3, 4)
    bl: Fraction = bar_length(metre=metre)
    on = _compose("rameau_musette", seed=1001, home_key="E")
    bass: list[Note] = _bass_notes(on)
    for bar in _gait_bars(on):
        start: Fraction = (bar - 1) * bl
        in_bar: list[Note] = [n for n in bass if start <= n.onset < start + bl]
        assert len(in_bar) >= 2, (
            f"a drone bar re-strikes the pedal on each strong beat; bar {bar} has "
            f"{len(in_bar)} bass onset(s)"
        )
        assert len({n.pitch for n in in_bar}) == 1, (
            f"a drone bar must hold ONE pitch across its re-strikes; bar {bar} "
            f"has pitches {sorted({n.pitch for n in in_bar})}"
        )


def check_drone_over_pedal_is_fault_clean() -> None:
    """The musette composes hard-fault clean: the melody's dissonances over the
    fixed pedal (including under the tonicised-dominant cadence prep) are auto-
    exempt by _is_pedal_at (R015 as amended), so a strong-beat clash over the drone
    is not a hard fault. Falsifiable: without the pedal exemption the ornamented
    tune over a static bass logs unprepared dissonances as errors."""
    r = _compose("rameau_musette", seed=1001, home_key="E")
    errors = [f for f in r.faults if f.severity == "error"]
    assert errors == [], f"the musette must be hard-fault clean, got {errors}"


def check_drone_off_byte_identical() -> None:
    """The bass_drone guard is byte-identical when OFF. A periodic genre that
    never declares bass_drone (the minuet) is unchanged whether the key is absent
    or explicitly False -- the drone branch is guarded strictly on a non-None
    drone_pitch, so False computes no pedal and reproduces the ordinary gait bass
    exactly. Falsifiable: were the branch reached on False, the bass would collapse
    to a fixed pedal and the two note streams would differ."""
    def sig(result) -> list[tuple[Fraction, int, Fraction, int]]:
        return [
            (n.onset, n.pitch, n.duration, n.voice)
            for n in sorted(result.notes, key=lambda n: (n.onset, n.voice))
        ]

    baseline = sig(_compose("minuet", seed=42, home_key="C"))
    explicit_off = sig(_compose("minuet", seed=42, home_key="C", bass_drone=False))
    assert baseline == explicit_off, (
        "bass_drone=False must be byte-identical to the baseline gait; the guard "
        "leaked"
    )
