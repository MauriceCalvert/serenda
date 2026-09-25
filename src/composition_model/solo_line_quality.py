"""The solo line's APPLIED DOMINANTS (S3b): which chords of the walk become the dominant of the chord after
them (`docs/Tier3_Design/cello_prelude.md` S8.12).

A bar whose root falls a PERFECT fifth to the next bar's root -- a move into a major or minor triad, never
onto a diminished one -- is where Bach puts an applied dominant, 15 times of his 19. Such a bar becomes one
with the share the census measured for its degree and mode (`walk_free.yaml` `applied`). V is left alone:
it is the key's own dominant, and the planner already makes it one wherever it resolves. A degree the table
never saw before a falling fifth never becomes one. The draw continues the walk's own seeded stream, so a
seed that repeats its walk repeats its colour.

The result is the planner's own representation, `plan_harmonic_grid(secondaries=...)`: bar -> (the key whose
dominant the bar is, its numeral). The seventh is not planned here -- on I (V7/IV) it is the whole of the
difference, and it is the line's to sound (S4).

Whether a bar CAN become one is `applied_chord`, the one definition the passage engine's surface census reads
too (every bar it licenses is a colour the census counts, `docs/Tier3_Design/violin_prelude.md` S11.10 step 5).

A line engine may pass bars to keep PLAIN (`plain`, 1-based): such a bar never becomes an applied dominant
and is passed over BEFORE its coin is drawn, so it spends nothing of the stream. An engine passes the bars
its own surface cannot carry an applied chord on (the passage engine's frame keeps every bar but its
departure's plain, `solo_line_frame_walk.plain_bars`, `docs/Tier3_Design/violin_prelude.md` S11.2, S11.4; the
engine composes every genre that names it with `line_engine:`, both preludes since
`docs/Tier3_Design/cello_prelude_passage.md` S5.1).
"""
from __future__ import annotations

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT
from common.domain import WalkPlan
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk_anchors import NUMERALS, bar_keys, natural_scale
from planner.key_journey_resolver import SHARP_KEYS
from rng import RngSource

_TABLE = "walk_free.yaml"
_PERFECT_FALLING_FIFTH = 5          # semitones UP to the next root: a perfect fifth below
_KEY_DOMINANT = "V"
_PITCH_CLASSES = 12
_THIRD_STEPS, _FIFTH_STEPS, _SCALE_STEPS = 2, 4, 7
_MAJOR = "major"
_TRIADS = {(4, 7): _MAJOR, (3, 7): "minor"}   # (third, fifth) above the root -> a triad a dominant can serve


def parse_applied(raw: dict) -> dict[str, dict[str, float]]:
    """Mode -> degree -> the share of its chords before a perfect falling fifth that Bach made applied."""
    shares: dict[str, dict[str, float]] = {}
    for mode in ("major", "minor"):
        shares[mode] = {}
        for degree, counts in raw[mode].items():
            applied, plain = counts["applied"], counts["plain"]
            assert degree in NUMERALS and degree != _KEY_DOMINANT and type(applied) is int and type(plain) is int and (
                applied >= 0 and plain >= 0 and applied + plain > 0), (
                f"applied-dominant row {mode} {degree} {counts} is not a count of spans of a degree other than V")
            shares[mode][degree] = applied / (applied + plain)
    return shares


def load_applied(*, slice_name: str) -> dict[str, dict[str, float]]:
    """The slice grammar's applied-dominant shares."""
    return parse_applied(read_grammar(slice_name=slice_name, name=_TABLE)["applied"]["counts"]["value"])


def applied_dominants(*, plan: WalkPlan, walk: tuple[int, ...], shares: dict[str, dict[str, float]],
                      rng: RngSource, plain: frozenset[int]) -> dict[int, tuple[str, str]]:
    """Bar -> (the key whose dominant it is, its numeral), for every bar the draw makes an applied dominant.
    A bar in `plain` (1-based) is never one and draws no coin."""
    assert all(type(bar) is int and 1 <= bar <= plan.bars for bar in plain), (
        f"{plan.model}: `plain` names bars {sorted(plain)}, but the piece's bars are 1-{plan.bars}; "
        f"key it by 1-based bar")
    keys, _regions = bar_keys(plan=plan)
    out: dict[int, tuple[str, str]] = {}
    for bar in range(1, plan.bars):
        chord = applied_chord(home_key=plan.home_key, leaving=(keys[bar - 1], walk[bar - 1]),
                              arriving=(keys[bar], walk[bar]))
        if chord is None or bar in plain:
            continue
        if rng.random() >= shares[keys[bar - 1][1]].get(NUMERALS[walk[bar - 1] - 1], 0.0):
            continue
        out[bar] = chord
    return out


def applied_chord(*, home_key: str, leaving: tuple[tuple[int, str], int],
                  arriving: tuple[tuple[int, str], int]) -> tuple[str, str] | None:
    """(the key whose dominant it would be, its numeral) for a bar that CAN become an applied dominant -- its
    root falls a perfect fifth onto a major or minor triad, and it is not its key's own V -- else None. Each
    bar is (its key, its degree 1-7); `leaving` is the bar, `arriving` the next. Whether it DOES is the share's
    coin (`applied_dominants`)."""
    (here_key, here_step), (there_key, there_step) = leaving, arriving
    here, there = natural_scale(here_key)[here_step - 1], natural_scale(there_key)[there_step - 1]
    if (there - here) % _PITCH_CLASSES != _PERFECT_FALLING_FIFTH:  # lawcheck: L028 pitch-class interval fold
        return None
    numeral = NUMERALS[there_step - 1]
    # A key's own V is major wherever it resolves (the planner forces it), even in minor.
    target = _MAJOR if numeral == _KEY_DOMINANT else _triad(there, there_key)
    if NUMERALS[here_step - 1] == _KEY_DOMINANT or target is None:
        return None
    name = (PITCH_CLASS_NAMES if home_key in SHARP_KEYS else PITCH_CLASS_NAMES_FLAT)[there]
    minor = target == "minor"
    return name + ("m" if minor else ""), "V/" + (numeral.lower() if minor else numeral)


def _triad(root: int, key: tuple[int, str]) -> str | None:
    """The quality of `root`'s diatonic triad in `key` when a dominant can serve it; None for a diminished one."""
    scale = natural_scale(key)
    at = scale.index(root)
    third = (scale[(at + _THIRD_STEPS) % _SCALE_STEPS] - root) % _PITCH_CLASSES  # lawcheck: L028 pc fold
    fifth = (scale[(at + _FIFTH_STEPS) % _SCALE_STEPS] - root) % _PITCH_CLASSES  # lawcheck: L028 pc fold
    return _TRIADS.get((third, fifth))
