# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""A two-voice MINOR episode's free walk withholds the natural VII (operator ruling 2026-09-28;
planner.progression_planner.plan_episode_progression).

VII was the tonic's only step neighbour once ii-dim is withheld, and it sounded as a dominant that
resolves nowhere -- the natural 7th cancelling the leading tone (duetto Am/2468 bar 12). Bach's minor
two-part inventions resolve VII to i 0 times in 13; all 13 sit in sequences or modulations into III,
which are other engines' shapes. Each check ships beside the fixture it must reject (CLAUDE.md
Testing): the same walk with only the diminished degree withheld DOES draw VII, so the check has
teeth, and a major episode keeps its own degree set.
"""
from random import Random

from planner.harmonic_grammar import plan_grammar_progression
from planner.progression_planner import plan_episode_progression

_SEEDS: range = range(300)
_SUBTONIC: int = 7


def check_a_two_voice_minor_episode_never_takes_vii() -> None:
    """Over many seeds, keys, lengths and both episode closes, no VII in a two-voice minor walk."""
    for key in ("Am", "Em", "Dm", "C#m"):
        for bars in (2, 3, 5):
            for close in ((), (5,)):
                for seed in _SEEDS:
                    prog = plan_episode_progression(
                        bars=bars, key=key, rng=Random(seed), voice_count=2, close=close)
                    assert _SUBTONIC not in prog, (key, bars, close, seed, prog)


def check_the_walk_with_only_ii_withheld_takes_vii() -> None:
    """REJECT (the check's teeth): the former minor episode walk -- ii-dim withheld, VII free --
    draws VII, the i-VII-i shuttle the operator heard."""
    taken = sum(
        _SUBTONIC in plan_grammar_progression(
            bars=10, key="Em", rng=Random(seed), close=(), max_root_run=1, avoid=frozenset({2}))
        for seed in _SEEDS)
    assert taken > 0, "the ruleless walk never draws VII, so the withholding check proves nothing"


def check_a_minor_episode_keeps_its_dominant() -> None:
    """HOLD: withholding VII leaves the minor key's own dominant, degree 5, in the walk -- the chord
    the resolve pass gives its leading tone (L010)."""
    assert any(5 in plan_episode_progression(bars=5, key="Em", rng=Random(seed), voice_count=2)
               for seed in _SEEDS), "no minor episode walk reached its dominant"


def check_a_major_episode_withholds_only_its_diminished_vii() -> None:
    """HOLD: a major key's degree 7 is the diminished vii, withheld for its own reason; degree 2
    (ii, a minor triad) stays available. The minor subtonic rule does not reach a major key."""
    progs = [plan_episode_progression(bars=5, key="G", rng=Random(seed), voice_count=2)
             for seed in _SEEDS]
    assert all(_SUBTONIC not in p for p in progs)
    assert any(2 in p for p in progs), "ii vanished from major episodes -- the rule over-reached"


def check_three_voices_keep_vii() -> None:
    """HOLD: the ruling names two-voice episodes; a three-voice minor walk is unchanged and may
    still draw VII."""
    assert any(_SUBTONIC in plan_episode_progression(bars=5, key="Em", rng=Random(seed), voice_count=3)
               for seed in _SEEDS)
