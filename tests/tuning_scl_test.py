"""Guard for the Scala-temperament key table (tools/tuning_scl.py).

Positive-technical: werck3.scl parses to the canonical Werckmeister III
offsets; anchoring puts A4 exactly at the master pitch, octaves stay pure,
and an equal-tempered .scl at A440 reproduces the MTS default (key * 100).
Negative-technical / FALSIFIABLE: a wrong degree count, a garbage pitch
line, a non-closing octave, an implausible master pitch, and a bad pcs
vector each throw at source.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from tuning_scl import key_cents, parse_scl, tuning_commands  # noqa: E402

_SCL_PATH: Path = (Path(__file__).resolve().parent.parent
                   / "data" / "tuning" / "werck3.scl")
# Werckmeister III, cents above C (Barbour's canonical table).
_WERCK3: tuple[float, ...] = (0.0, 90.225, 192.18, 294.135, 390.225, 498.045,
                              588.27, 696.09, 792.18, 888.26999, 996.09,
                              1092.18)
_ET_SCL: str = "12\n" + "\n".join(f"{100.0 * d:.1f}" for d in range(1, 13))


def _freq(cents: float) -> float:
    return 440.0 * 2.0 ** ((cents - 6900.0) / 1200.0)


def check_werck3_parses_to_the_canonical_offsets() -> None:
    pcs = parse_scl(_SCL_PATH.read_text(encoding="ascii"))
    assert len(pcs) == 12 and pcs[0] == 0.0
    for got, want in zip(pcs, _WERCK3):
        assert abs(got - want) < 0.001, (got, want)


def check_anchoring_puts_a4_exactly_at_the_master_pitch() -> None:
    pcs = parse_scl(_SCL_PATH.read_text(encoding="ascii"))
    cents = key_cents(pcs, 415.0)
    assert abs(_freq(cents[69]) - 415.0) < 1e-9      # A4 = the master pitch
    assert abs(_freq(cents[81]) - 830.0) < 1e-9      # pure octave above
    assert abs(_freq(cents[60]) - 248.431) < 0.01    # Werckmeister C4 at 415
    assert all(abs((cents[k + 12] - cents[k]) - 1200.0) < 1e-9
               for k in range(1, 115))               # octave-invariant table


def check_equal_temperament_at_440_is_the_mts_default() -> None:
    cents = key_cents(parse_scl(_ET_SCL), 440.0)
    assert all(abs(cents[k] - 100.0 * k) < 1e-9 for k in range(1, 128))
    assert cents[0] == 0.0


def check_commands_cover_all_keys_and_channels() -> None:
    cents = key_cents(parse_scl(_ET_SCL), 440.0)
    text = tuning_commands(cents)
    lines = text.splitlines()
    assert lines[0] == "tuning scl 0 0"
    assert sum(1 for ln in lines if ln.startswith("tune 0 0 ")) == 128
    assert sum(1 for ln in lines if ln.startswith("settuning ")) == 16


def check_rejecting_fixtures_throw_at_source() -> None:
    with pytest.raises(AssertionError, match="12 degrees"):
        parse_scl("7\n100.\n200.\n300.\n400.\n500.\n600.\n1200.")
    with pytest.raises(AssertionError, match="ratio or a cents value"):
        parse_scl(_ET_SCL.replace("400.0", "four hundred"))
    with pytest.raises(AssertionError, match="close the octave"):
        parse_scl(_ET_SCL.replace("1200.0", "1190.0"))
    with pytest.raises(AssertionError, match="plausible pitch"):
        key_cents(parse_scl(_ET_SCL), 4400.0)
    with pytest.raises(AssertionError, match="pcs"):
        key_cents((5.0,) * 12, 440.0)
    with pytest.raises(AssertionError, match="128"):
        tuning_commands((0.0,) * 12)
