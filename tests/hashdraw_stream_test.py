"""The stable-hash streams (common.hashdraw.stream_rng; subject_quality_first.md addendum A8): a random.Random
seeded from ordered str/int coordinates, identical in every process and run, varied by every coordinate
(V001), and never seeded from anything else. Properties only, no stored draws (E008)."""
from __future__ import annotations

import hashlib
import itertools
import os
import subprocess
import sys

import pytest

from common.hashdraw import stream_rng, unit_interval

_KEYS: tuple[str, ...] = ("C", "Am")
_OPENINGS: tuple[int, ...] = (1, 5)
_SEEDS: range = range(100)
_ORDINALS: range = range(12)


def _first(*parts: str | int) -> float:
    return stream_rng(*parts).random()


def check_a_stream_is_deterministic_and_fresh_each_call() -> None:
    """Equal parts give an equal stream, and each call hands a NEW generator: drawing from one leaves the next
    call's stream at its start."""
    one = stream_rng("C", 1, 7, 3)
    drawn: list[float] = [one.random() for _ in range(20)]
    two = stream_rng("C", 1, 7, 3)
    assert two is not one
    assert [two.random() for _ in range(20)] == drawn


def check_the_stream_is_the_same_in_another_process_under_another_hash_salt() -> None:
    """Never hash(): a fresh interpreter under each of two PYTHONHASHSEED salts draws what this process draws."""
    code: str = "from common.hashdraw import stream_rng; print(repr(stream_rng('Am', 5, 42, 'cs').random()))"
    expected: str = repr(_first("Am", 5, 42, "cs"))
    for salt in ("1", "2"):
        env: dict[str, str] = {**os.environ, "PYTHONHASHSEED": salt}
        out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
        assert out.stdout.strip() == expected, (salt, out.stdout, out.stderr)


def check_key_and_opening_cells_draw_pairwise_different_first_draws() -> None:
    """(C,1,s,i), (Am,1,s,i), (C,5,s,i), (Am,5,s,i): the four cells of one (seed, ordinal) never share a first
    draw, for every seed 0..99 and subject ordinal 0..11 -- one seed composed in C and in Am is not one draw."""
    for seed, ordinal in itertools.product(_SEEDS, _ORDINALS):
        draws: list[float] = [_first(key, opening, seed, ordinal)
                              for key, opening in itertools.product(_KEYS, _OPENINGS)]
        assert len(set(draws)) == len(draws), (seed, ordinal, draws)


def check_every_coordinate_varies_the_stream() -> None:
    """V001: over the whole sweep grid no two units' subject streams, nor a unit's countersubject stream and any
    of its subjects', share a first draw."""
    grid = list(itertools.product(_KEYS, _OPENINGS, _SEEDS, _ORDINALS))
    firsts: set[float] = {_first(*unit) for unit in grid}
    assert len(firsts) == len(grid)
    for key, opening, seed in itertools.product(_KEYS, _OPENINGS, range(10)):
        assert _first(key, opening, seed, "cs") not in {_first(key, opening, seed, i) for i in _ORDINALS}


def check_parts_are_fields_never_a_concatenation() -> None:
    """MUST-REJECT a collision: ("C1", 5) and ("C", 15), "1" and 1, and a reordering are different streams."""
    assert _first("C1", 5) != _first("C", 15)
    assert _first("1") != _first(1)
    assert _first("C", 1, 5) != _first("C", 5, 1)
    assert _first("C", 1) != _first("C", 1, 0)


@pytest.mark.parametrize("bad", [True, False, 1.0, None, (1,), b"C"])
def check_a_part_that_is_not_a_str_or_an_int_is_refused(bad: object) -> None:
    """MUST-REJECT: a bool (an int subclass that would alias 1 or 0), a float, None, a container, bytes."""
    with pytest.raises(AssertionError, match="str or an int"):
        stream_rng("C", 1, bad)


def check_a_non_ascii_part_and_an_empty_stream_are_refused() -> None:
    """MUST-REJECT: an engraved sharp glyph in a key name (the stable hash reads ASCII bytes), and no part."""
    with pytest.raises(AssertionError, match="ASCII"):
        stream_rng("C\u266f", 1)
    with pytest.raises(AssertionError, match="at least one"):
        stream_rng()


def check_unit_interval_reads_the_same_md5_it_always_did() -> None:
    """The shared digest refactor left the render path's draw identical: unit_interval is the first eight bytes
    of the token's md5 as a fraction of 2**64 (a within-run identity, not a stored value)."""
    for token in ("0|1/4|3", "episode:12:7", "x"):
        digest: bytes = hashlib.md5(token.encode("ascii")).digest()
        assert unit_interval(token) == int.from_bytes(digest[:8], "big") / 2 ** 64
