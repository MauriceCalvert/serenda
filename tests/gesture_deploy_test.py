"""Falsifiable checks for the deterministic grammar deployment (finding #118, D3).

The freeze-not-sample rule must be (a) DETERMINISTIC (no RNG -- same grammar, same
sequence every time), (b) GRAMMAR-FAITHFUL (opens on the marginal's top verb; every
step is a known verb), and (c) NOT COLLAPSED (a grammar with spread yields more than
one verb, or the deployment is the mechanical fixed point the design warns about).
DIRECTION (P3): a per-bar ``need`` biases selection toward ascent/descent WITHOUT
inventing continuations, fixing the marginal-top stutter opening; ``need == 0`` (the
default) stays backward-identical.
"""

import pytest

from gesture_stream.deploy import deploy, deploy_plane
from gesture_stream.grammar import GestureGrammar

_SUCC: dict = {"scale_up": {"scale_down": 9, "skip_up": 3},
               "scale_down": {"scale_up": 9, "neighbour": 2}}
_MARG: dict = {"scale_up": 9, "scale_down": 3, "neighbour": 1}


def check_deploy_plane_is_deterministic() -> None:
    assert deploy_plane(_SUCC, _MARG, 12) == deploy_plane(_SUCC, _MARG, 12)


def check_deploy_plane_opens_on_marginal_top() -> None:
    assert deploy_plane({}, {"repeat": 1, "scale_up": 8}, 4)[0] == "scale_up"


def check_deploy_plane_stays_within_the_grammar() -> None:
    known = set(_MARG) | set(_SUCC) | {t for tos in _SUCC.values() for t in tos}
    assert all(v in known for v in deploy_plane(_SUCC, _MARG, 16))


def check_deploy_plane_does_not_collapse() -> None:
    """A grammar with real spread must not deploy a single repeated verb (the
    'reads mechanical' fixed point the design warns about)."""
    assert len(set(deploy_plane(_SUCC, _MARG, 16))) > 1


def check_deploy_plane_falls_back_to_marginal_when_unseen() -> None:
    """An empty succession makes every step follow the marginal's order -- all
    verbs stay inside the marginal."""
    seq = deploy_plane({}, {"a": 1, "b": 2}, 6)
    assert set(seq) <= {"a", "b"} and seq[0] == "b"


def check_deploy_covers_both_voices_and_planes() -> None:
    grammar = GestureGrammar(
        composer="t", pieces=1,
        marginals={"melody": {"tonal": {"scale_up": 3}, "rhythm": {"run": 3}},
                   "bass": {"tonal": {"repeat": 3}, "rhythm": {"sustain": 3}}},
        succession={"melody": {"tonal": {"scale_up": {"scale_down": 2}},
                               "rhythm": {"run": {"plain": 2}}},
                    "bass": {"tonal": {"repeat": {"repeat": 2}},
                             "rhythm": {"sustain": {"sustain": 2}}}},
        conversation={}, imitation={"degree": 0.5, "bass_sustain": 0.1})
    out = deploy(grammar, 5)
    assert set(out) == {"melody", "bass"}
    assert all(len(out[v][p]) == 5 for v in ("melody", "bass") for p in ("tonal", "rhythm"))


# --- DIRECTION (P3) -----------------------------------------------------------

_DOWN: frozenset[str] = frozenset({"scale_down", "skip_down"})
# A repeat-dominated marginal (the Bach stutter shape) with an ascending escape,
# and a from-verb whose top continuations mix ascent + descent.
_STUT_MARG: dict = {"repeat": 9, "scale_up": 2}
_DIR_SUCC: dict = {"scale_up": {"scale_down": 9, "skip_up": 3, "scale_up": 1}}
_DIR_MARG: dict = {"scale_up": 9}


def check_direction_rescues_the_stutter_opening() -> None:
    """need>0 opens on the ascending escape, not the dominant `repeat` -- the fix for
    the marginal-top `repeat x run` unison stutter. WITHOUT direction it opens `repeat`."""
    assert deploy_plane({}, _STUT_MARG, 4, needs=[1, 1, 1, 1])[0] == "scale_up"
    assert deploy_plane({}, _STUT_MARG, 4)[0] == "repeat"          # no direction: unchanged


def check_direction_biases_tonal_ascent_vs_descent() -> None:
    """A rising need yields fewer descending verbs than a falling need over the same
    grammar -- direction actually steers the contour (equal counts if it were ignored)."""
    up = deploy_plane(_DIR_SUCC, _DIR_MARG, 12, needs=[1] * 12)
    down = deploy_plane(_DIR_SUCC, _DIR_MARG, 12, needs=[-1] * 12)
    assert sum(v in _DOWN for v in down) > sum(v in _DOWN for v in up), (up, down)


def check_direction_stays_grammar_faithful() -> None:
    """Direction only REORDERS the grammar's real continuations; it never invents one."""
    known = set(_DIR_MARG) | {t for tos in _DIR_SUCC.values() for t in tos}
    assert all(v in known for v in deploy_plane(_DIR_SUCC, _DIR_MARG, 16, needs=[1] * 16))


def check_no_direction_is_backward_identical() -> None:
    """The default (needs=None) equals an explicit all-zero need -- the pre-direction path."""
    assert deploy_plane(_SUCC, _MARG, 12) == deploy_plane(_SUCC, _MARG, 12, needs=[0] * 12)


def check_direction_preserves_determinism() -> None:
    steps = [1, -1, 1, -1, 1, -1, 1, -1]
    assert deploy_plane(_DIR_SUCC, _DIR_MARG, 8, needs=steps) == deploy_plane(
        _DIR_SUCC, _DIR_MARG, 8, needs=steps)


def check_deploy_threads_per_voice_per_plane_needs() -> None:
    """deploy routes each voice's per-plane need: {voice: {plane: [need per bar]}}."""
    grammar = GestureGrammar(
        composer="t", pieces=1,
        marginals={"melody": {"tonal": {"repeat": 9, "scale_up": 2}, "rhythm": {"run": 3}},
                   "bass": {"tonal": {"repeat": 9, "scale_down": 2}, "rhythm": {"sustain": 3}}},
        succession={"melody": {"tonal": {}, "rhythm": {}},
                    "bass": {"tonal": {}, "rhythm": {}}},
        conversation={}, imitation={"degree": 0.5, "bass_sustain": 0.1})
    out = deploy(grammar, 4, needs={
        "melody": {"tonal": [1, 1, 1, 1]}, "bass": {"tonal": [-1, -1, -1, -1]}})
    assert out["melody"]["tonal"][0] == "scale_up"     # rising melody escapes the stutter
    assert out["bass"]["tonal"][0] == "scale_down"     # falling bass follows its need
    assert out["melody"]["rhythm"][0] == "run"         # no rhythm need -> marginal top


def check_rhythm_density_biases_busy_vs_sparse() -> None:
    """The rhythm DENSITY axis: +1 opens on the busiest verb (run) and drops sustain;
    -1 opens on sustain and drops run -- a density shape, not the old mechanical cycle.
    WITHOUT density both would open on the count-top marginal (sustain here)."""
    marg = {"run": 5, "sustain": 8, "plain": 2}        # sustain dominates by count
    busy = deploy_plane({}, marg, 4, needs=[1, 1, 1, 1], forward=("run",), backward=("sustain",))
    sparse = deploy_plane({}, marg, 4, needs=[-1, -1, -1, -1], forward=("run",), backward=("sustain",))
    assert busy[0] == "run" and "sustain" not in busy, busy
    assert sparse[0] == "sustain" and "run" not in sparse, sparse
    assert deploy_plane({}, marg, 4)[0] == "sustain"   # no density: count-top marginal


def check_needs_length_mismatch_raises() -> None:
    with pytest.raises(AssertionError):
        deploy_plane(_DIR_SUCC, _DIR_MARG, 4, needs=[1, 1])
