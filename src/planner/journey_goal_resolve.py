"""Resolve a home-relative roman token to a `HarmonicGoal`.

Pure music theory, no taste: the mine records the itinerary as home-relative roman tokens
(`V`, `iv`, `III`, `bVII` -- cased by the area's own mode). The itinerary planner picks a
sequence of tokens (that is the taste part, elsewhere); this turns one token + the home key
into the concrete goal the grid needs: its degree, its local key, and whether it tonicises.

- A **tonicising** goal enters a real key AREA: its local key is the home key transposed to the
  token's scale degree (with any accidental), spelled in the token's mode. Its onset is where the
  elided pivot fires (harmonic_journey_spine.md S1.1/S1.3).
- A **functional station** stays in the home key: local key = home, degree = the token's degree
  (a dwelt-on V, a pre-dominant iv). The token's mode is a quality-to-goal concern (layer 3), not
  a key change, so it does not move the key here.

Internal key spelling is sharp-default (CLAUDE.md S*Accidentals*); the engraver re-spells.
"""
from __future__ import annotations

from planner.journey_plan import HarmonicGoal
from theory.harmony_scale import degree_pc, parse_key

_ROMAN: dict[str, int] = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}
# Sharp-default pitch-class -> note name (internal spelling; L026 / definitions.md S9).
_PC_NAME: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)
_ACCIDENTAL: dict[str, int] = {"#": 1, "b": -1}


def _parse_token(token: str) -> tuple[int, str, int]:
    """(degree 1-7, area mode, accidental in semitones) from a home-relative roman token."""
    assert token, "empty roman token"
    accidental: int = 0
    body: str = token
    if body[0] in _ACCIDENTAL:
        accidental = _ACCIDENTAL[body[0]]
        body = body[1:]
    assert body, f"roman token {token!r} is only an accidental"
    mode: str = "major" if body[0].isupper() else "minor"
    numeral: str = body.upper()
    assert numeral in _ROMAN, (
        f"unknown roman numeral in token {token!r}; known: {sorted(_ROMAN)}"
    )
    return _ROMAN[numeral], mode, accidental


def resolve_goal(*, home_key: str, token: str, tonicises: bool) -> HarmonicGoal:
    """The concrete `HarmonicGoal` a home-relative roman token names in `home_key`.

    `tonicises` is the planner's decision (prolongational skeleton, S1.1): the same token
    is a key area when it tonicises and a functional station in the home key when it does not."""
    home_pc, home_mode = parse_key(home_key)
    degree, area_mode, accidental = _parse_token(token)
    if not tonicises:
        return HarmonicGoal(degree=degree, key=home_key, tonicises=False)
    tonic_pc: int = (degree_pc(home_pc, home_mode, degree) + accidental) % 12
    key: str = _PC_NAME[tonic_pc] + ("m" if area_mode == "minor" else "")
    return HarmonicGoal(degree=degree, key=key, tonicises=True)
