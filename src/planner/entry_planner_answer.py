"""The exposition's ANSWER entry keyed where it sounds (#0436, operator ruling 2026-09-16).

Bach's answer is an exact transposition (counterpoint.answer_transposition): a note answered at the
fifth sounds in the dominant, at the fourth in the home key. The entry whose voice the exordium recipe
gives `answer` material is therefore keyed to the dominant when the answer transposes (real or
tonal), and a tonal answer's runs answered at the fourth keep the home key as the entry's key
windows. Split from entry_planner_spans (M008).
"""
from fractions import Fraction

from common.constants import ANSWER_FOURTH_STEP
from planner.key_planner import dominant


def exposition_key(
    *, home: str, index: int, voice: int, answer_type: str, answer_voices: frozenset[int],
    answer_runs: tuple[tuple[Fraction, int], ...],
) -> tuple[str, tuple[tuple[Fraction, str], ...]]:
    """(local_key, key_windows) for exposition entry *index* stated by *voice* in *home*: the home key
    and no windows, unless this entry is a transposing answer (see the module docstring)."""
    if index == 0 or voice not in answer_voices or answer_type == "octave":
        return home, ()
    key: str = dominant(home)
    if not any(step == ANSWER_FOURTH_STEP for _, step in answer_runs):
        return key, ()
    return key, tuple((onset, home if step == ANSWER_FOURTH_STEP else key) for onset, step in answer_runs)
