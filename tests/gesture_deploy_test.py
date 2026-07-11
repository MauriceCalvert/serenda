"""Falsifiable checks for the deterministic grammar deployment (finding #118, D3).

The freeze-not-sample rule must be (a) DETERMINISTIC (no RNG -- same grammar, same
sequence every time), (b) GRAMMAR-FAITHFUL (opens on the marginal's top verb; every
step is a known verb), and (c) NOT COLLAPSED (a grammar with spread yields more than
one verb, or the deployment is the mechanical fixed point the design warns about).
"""

from analysis.gesture_deploy import deploy, deploy_plane
from analysis.gesture_grammar import GestureGrammar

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
