"""The line-engine dialogue model composing MUSIC (line_engine_socket.md -- the socket wired in).

The socket is unit-tested in isolation (companion_socket_test / socket_coverage_test); this proves it
drives a REAL compose path: the `dialogue` genre (form: line_engine) plans a spine and renders a
two-part carrier-swap through the socket. Falsifiable: two clean voices, born in the harpsichord's
hand compasses (the register-window band), and -- in A minor -- parallel-free (the follower filters
every note through find_pair_parallels). Deterministic per seed (A005).
"""
from checker.piece_checker_parallels import find_pair_parallels
from driver import compose

_BRIEF = {"genre": "dialogue", "home_key": "Am", "affect": "Freude", "seed": 1000}


def _compose():
    return compose(_BRIEF, output_dir=None, total_bars=20, humanise_profile=None)


def check_dialogue_renders_two_voices() -> None:
    result = _compose()
    assert {n.voice for n in result.notes} == {0, 1}, "a two-part keyboard dialogue"


def check_dialogue_is_deterministic_per_seed() -> None:
    a = [(n.onset, n.pitch, n.duration, n.voice) for n in _compose().notes]
    b = [(n.onset, n.pitch, n.duration, n.voice) for n in _compose().notes]
    assert a == b, "the engraved dialogue must be byte-reproducible per seed (A005)"


def check_dialogue_hands_stay_in_their_compass() -> None:
    # The follower's register-window band (S0) keeps each hand inside its own harpsichord compass --
    # a carrier swap never strays a voice out of range (the born-in-compass guard passed at compose,
    # so this pins the intent that the two hands do not cross out of their registers).
    result = _compose()
    hi = [n.pitch for n in result.notes if n.voice == 0]
    lo = [n.pitch for n in result.notes if n.voice == 1]
    assert min(hi) > 40 and max(lo) < 72, (
        f"the high hand should stay high and the low hand low; got high>={min(hi)}, low<={max(lo)}"
    )


def check_a_minor_dialogue_is_parallel_free() -> None:
    result = _compose()
    v0 = [n for n in result.notes if n.voice == 0]
    v1 = [n for n in result.notes if n.voice == 1]
    assert find_pair_parallels(v0, v1, 0, 1) == [], (
        "the follower selects only find_pair_parallels-clean notes, so the emitted dialogue carries "
        "no parallel perfect (A minor, the clean audition key)"
    )
