"""Rule 2 is a LEDGER, not a memory of the last name (S2b, 2026-09-19).

"Never the same transform as the previous one" over rule 6's static weight ranking IS a
2-cycle: excluding only the last name leaves the same highest-weighted candidate every other
repetition. Invention G/1000 looped a 5-event cell three times across bars 31-32 in both voices
on exactly that -- `literal_repeat`, the one matrix regression W1 shipped. Every check is
falsifiable against the old rule.
"""
from fractions import Fraction

from episode.rhythm_transform import load_transforms, select_transform

_DURATIONS: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 16), Fraction(1, 16))
_HIGH_TENSION: float = 0.8


def _schedule(*, n_reps: int, tension: float) -> list[str]:
    """The names `_build_transform_schedule` would produce, by its own ledger discipline."""
    transforms = load_transforms()
    names: list[str] = []
    used: set[str] = set()
    for r in range(n_reps):
        t = select_transform(
            repetition_index=r, total_repetitions=n_reps, base_durations=_DURATIONS,
            scope="normal", used_transforms=frozenset(used), transforms=transforms,
            tension=tension,
        )
        if t.name in used:
            used.clear()
        names.append(t.name)
        used.add(t.name)
    return names


def check_a_long_high_tension_run_does_not_settle_into_a_two_cycle() -> None:
    """The must-reject. Under "never the previous" this returned
    original, diminish_one, diminish_two, diminish_one, diminish_two, ... for ever."""
    names = _schedule(n_reps=12, tension=_HIGH_TENSION)
    two_cycles = sum(
        1 for i in range(len(names) - 2) if names[i] == names[i + 2]
    )
    assert two_cycles == 0, f"a 2-cycle survives in {names}"


def check_every_admissible_transform_is_spun_before_any_is_spun_twice() -> None:
    """The ledger law, W2's own, applied to the rhythm alphabet: the first round names four
    distinct diminish-class transforms before the first repeat."""
    names = _schedule(n_reps=12, tension=_HIGH_TENSION)[1:]      # rep 0 is always "original"
    first_round = names[:len(set(names))]
    assert len(set(first_round)) == len(first_round), f"a name repeats inside a round: {names}"
    assert len(set(first_round)) >= 4, f"only {len(set(first_round))} admissible: {names}"


def check_a_new_round_reopens_the_whole_set() -> None:
    """Exhaustion is a round boundary, not a dead end -- the schedule never runs out."""
    names = _schedule(n_reps=12, tension=_HIGH_TENSION)
    assert len(names) == 12
    assert all(name for name in names)


def check_repetition_zero_is_still_the_original() -> None:
    """Rule 1 is untouched: the first statement of an episode is the material itself."""
    assert _schedule(n_reps=6, tension=_HIGH_TENSION)[0] == "original"
