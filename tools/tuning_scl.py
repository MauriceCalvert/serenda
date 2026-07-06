"""Scala (.scl) temperament -> per-key MIDI-Tuning-Standard cents (pure core).

The audition renderer (tuned_render.py) plays serenda .mids under a historical
temperament at a historical pitch standard (operator 2026-07-05: Werckmeister
III at A4 = 415 Hz). A .scl file gives 12 pitch offsets relative to its tonic
-- werck3.scl is centred on C -- and the MIDI Tuning Standard wants an
absolute cents value per key (6900.0 = A440 equal temperament). Anchoring is
done on A: key 69 sounds exactly the requested master A4, so the temperament
and the pitch standard land in one table. Everything here is pure and
deterministic; FluidSynth glue lives in tuned_render.py (A008).
"""

import math
import re

OCTAVE_CENTS: float = 1200.0
_ET_A4_CENTS: float = 6900.0     # MIDI Tuning Standard: key 69 = A440
_C4_KEY: int = 60                # the tonic anchor key (werck3 is centred on C)
_A_PC: int = 9                   # A's pitch class relative to the C tonic
_OCTAVE_TOLERANCE: float = 0.01  # cents: the 12th degree must close the octave
_MTS_MAX_CENTS: float = 16383.99
_A4_PLAUSIBLE_HZ: tuple[float, float] = (300.0, 500.0)
_CENTS_RE: re.Pattern[str] = re.compile(r"-?\d+\.\d*")


def _is_int(token: str) -> bool:
    return token.lstrip("-").isdigit()


def _pitch_cents(line: str) -> float:
    """One Scala pitch line -> cents. Scala's rule: a value containing a
    period is cents; otherwise it is a ratio ('a/b', or a bare integer 'a'
    meaning a/1). Anything else throws (external data)."""
    token: str = line.split()[0]
    if "." in token:
        assert _CENTS_RE.fullmatch(token), (
            f".scl pitch line {line!r}: a value with a '.' must be plain cents "
            f"like 192.18000"
        )
        return float(token)
    num, _, den = token.partition("/")
    d: str = den if den else "1"
    assert num.isdigit() and d.isdigit() and int(num) > 0 and int(d) > 0, (
        f".scl pitch line {line!r}: expected an 'a/b' ratio or a cents value "
        f"with a '.'"
    )
    return OCTAVE_CENTS * math.log2(int(num) / int(d))


def parse_scl(text: str) -> tuple[float, ...]:
    """The 12 pitch-class offsets (cents above the tonic; pc 0 = 0.0) of a
    12-degree octave-repeating .scl. Lines starting with '!' are comments;
    the description line may be omitted (werck3.scl in the wild leads with
    the note count). The final degree must close the octave -- a stretched
    or non-12 scale cannot map onto the 12-key keyboard, so it throws."""
    lines: list[str] = [ln.strip() for ln in text.splitlines()
                        if ln.strip() and not ln.strip().startswith("!")]
    assert lines, "empty .scl: no non-comment lines"
    idx: int = 0 if _is_int(lines[0]) else 1   # optional description line
    assert len(lines) > idx and _is_int(lines[idx]), (
        f".scl: expected the note count after the description, got "
        f"{lines[min(idx, len(lines) - 1)]!r}"
    )
    count: int = int(lines[idx])
    assert count == 12, (
        f".scl: a keyboard temperament needs exactly 12 degrees, got {count}"
    )
    pitches: list[str] = lines[idx + 1:]
    assert len(pitches) == 12, (
        f".scl: declared 12 degrees but carries {len(pitches)} pitch lines"
    )
    degrees: tuple[float, ...] = tuple(_pitch_cents(ln) for ln in pitches)
    assert abs(degrees[-1] - OCTAVE_CENTS) <= _OCTAVE_TOLERANCE, (
        f".scl: the final degree must close the octave (1200 cents), got "
        f"{degrees[-1]:.5f}"
    )
    return (0.0, *degrees[:-1])


def key_cents(pcs: tuple[float, ...], a4_hz: float) -> tuple[float, ...]:
    """Absolute MTS cents for keys 0..127: ``pcs`` (tonic = C) laid across
    the keyboard, anchored so key 69 (A4) sounds exactly ``a4_hz``. Values
    are bounded to the representable MTS range [0, 16383.99] -- only the
    sub-audio bottom key can fall below 0 under a low pitch standard."""
    assert len(pcs) == 12 and pcs[0] == 0.0, (
        f"pcs must be 12 tonic-relative offsets with pcs[0] == 0, got {pcs!r}"
    )
    lo, hi = _A4_PLAUSIBLE_HZ
    assert lo <= a4_hz <= hi, (
        f"master A4 must be a plausible pitch in [{lo}, {hi}] Hz, got {a4_hz}"
    )
    base: float = (_ET_A4_CENTS + OCTAVE_CENTS * math.log2(a4_hz / 440.0)
                   - pcs[_A_PC])
    return tuple(
        min(_MTS_MAX_CENTS, max(0.0, base + OCTAVE_CENTS * ((k - _C4_KEY) // 12)
                                + pcs[(k - _C4_KEY) % 12]))
        for k in range(128))


def tuning_commands(cents: tuple[float, ...]) -> str:
    """The FluidSynth command-file text installing the tuning: create tuning
    (0,0), tune all 128 keys, activate it on all 16 MIDI channels (program
    changes do not reset a channel's tuning selection)."""
    assert len(cents) == 128, f"need 128 key cents, got {len(cents)}"
    lines: list[str] = ["tuning scl 0 0"]
    lines += [f"tune 0 0 {k} {c:.4f}" for k, c in enumerate(cents)]
    lines += [f"settuning {ch} 0 0" for ch in range(16)]
    return "\n".join(lines) + "\n"
