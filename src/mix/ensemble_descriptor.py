"""Ensemble descriptor: the parsed descriptor dataclasses (``EnsembleVoice`` /
``Ensemble``), the two A005-boundary split surfaces (``EnsembleBinding`` /
``EnsembleMix``, spec section 2.1), and ``build_ensemble`` -- the parse of the
descriptor form into a validated ``Ensemble``.

Split out of ``mix.ensemble`` (M008); ``mix.ensemble`` re-exports these so the
public API is unchanged. The voice-count match and per-library file-existence
checks are external (``mix.ensemble_loader``); these are the structural
invariants every construction path shares (L017).
"""
from dataclasses import dataclass
from typing import Any

from common.constants import DUCK_DB_MIN, LEAD_DB_MAX
from mix.ensemble_balance import Balance, _build_balance
from mix.instrument_mix import InstrumentMix


@dataclass(frozen=True)
class EnsembleVoice:
    """One voice's binding: the COMPOSE instrument (compass), the RENDER profile /
    mix, and its static seat (``pan`` lateral, ``send`` reverb depth, ``level_db``
    loudness trim). ``index`` is the 0-based voice slot, top to bottom (= the old
    ``forces[index]``).

    ``level_db`` is the voice's STATIC loudness seat (default 0.0 = unity): where
    the voice sits in the mix regardless of role, applied at the render edge as the
    track's VOLPAN volume (render_mix section 5.3). It is a seat like ``pan``/``send``, NOT
    the dynamic ``balance`` ride (section 4.4's ``level_db`` owns balance): the two compose
    multiplicatively (a seated voice that is also ducked lands at seat + duck dB).
    It exists because some instruments have no touch dynamic -- the Sforzando
    harpsichord ignores note velocity -- so the only way to seat one hand gentler is
    a track gain, not a velocity trim."""

    index: int
    instrument: str
    profile: str
    mix: str
    pan: float = 0.0
    send: float = 0.0
    level_db: float = 0.0

    def __post_init__(self) -> None:
        assert isinstance(self.index, int) and not isinstance(self.index, bool), (
            f"ensemble voice index must be an int, got {self.index!r}"
        )
        assert self.index >= 0, f"ensemble voice index {self.index} must be >= 0"
        for label, name in (
            ("instrument", self.instrument),
            ("profile", self.profile),
            ("mix", self.mix),
        ):
            assert isinstance(name, str) and name, (
                f"ensemble voice {self.index}: {label} must be a non-empty stem, "
                f"got {name!r}"
            )
        assert isinstance(self.pan, (int, float)) and not isinstance(self.pan, bool), (
            f"ensemble voice {self.index}: pan must be a number, got {self.pan!r}"
        )
        assert -1.0 <= self.pan <= 1.0, (
            f"ensemble voice {self.index}: pan {self.pan} is outside [-1, 1]"
        )
        assert isinstance(self.send, (int, float)) and not isinstance(
            self.send, bool
        ), f"ensemble voice {self.index}: send must be a number, got {self.send!r}"
        assert 0.0 <= self.send <= 1.0, (
            f"ensemble voice {self.index}: send {self.send} is outside [0, 1]"
        )
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), (
            f"ensemble voice {self.index}: level_db must be a number, got "
            f"{self.level_db!r}"
        )
        assert DUCK_DB_MIN <= self.level_db <= LEAD_DB_MAX, (
            f"ensemble voice {self.index}: level_db {self.level_db} is outside "
            f"[{DUCK_DB_MIN}, {LEAD_DB_MAX}] (the mix dB envelope; negative seats "
            f"the voice quieter)"
        )


@dataclass(frozen=True)
class Ensemble:
    """The full parsed ensemble (spec section 2). ``voices`` is index-ordered and
    its indices are exactly ``0..len-1`` each once -- a gap or duplicate throws.
    The match to a *genre's* voice count and the per-library file-existence checks
    are external (``load_ensemble``); these are the structural invariants every
    construction path shares (L017)."""

    name: str
    voices: tuple[EnsembleVoice, ...]
    balance: Balance

    def __post_init__(self) -> None:
        assert self.voices, f"ensemble {self.name!r}: must name at least one voice"
        indices: list[int] = [v.index for v in self.voices]
        expected: list[int] = list(range(len(self.voices)))
        assert sorted(indices) == expected, (
            f"ensemble {self.name!r}: voice indices {sorted(indices)} are not "
            f"exactly 0..{len(self.voices) - 1} each once (a gap or duplicate)"
        )
        assert indices == expected, (
            f"ensemble {self.name!r}: voices must be listed in index order "
            f"0..{len(self.voices) - 1}, got {indices}"
        )


@dataclass(frozen=True)
class EnsembleBinding:
    """The ONLY thing the planner receives (spec section 2.1): instrument stems
    per voice index, and nothing else. A render field reaching the planner is the
    failure this split prevents -- it would perturb the engraved octave/compass
    decisions and break byte-reproducibility. ``instruments[i]`` is voice ``i``'s
    compass instrument, feeding ``scoring_from_ensemble`` -> ``Scoring`` exactly
    as ``forces:`` does today."""

    instruments: tuple[str, ...]


@dataclass(frozen=True)
class EnsembleMix:
    """The ONLY thing the render layer receives (spec section 2.1): the per-voice
    profiles / instrument mixes / pans / sends / static level seats and the
    balance. No instrument-compass data -- those are the planner's, on
    ``EnsembleBinding``. All tuples are voice-index-ordered."""

    profiles: tuple[str, ...]
    mixes: tuple[InstrumentMix, ...]
    pans: tuple[float, ...]
    sends: tuple[float, ...]
    levels: tuple[float, ...]
    balance: Balance


def build_ensemble(data: dict, name: str) -> Ensemble:
    """Parse the descriptor form into a validated ``Ensemble`` (structural
    invariants only; the voice-count match and file existence are
    ``load_ensemble``'s)."""
    assert isinstance(data, dict), (
        f"ensemble {name!r}: the top level must be a mapping, got "
        f"{type(data).__name__}"
    )
    raw_voices: Any = data.get("voices")
    assert isinstance(raw_voices, list) and raw_voices, (
        f"ensemble {name!r}: 'voices' must be a non-empty list, got "
        f"{type(raw_voices).__name__}"
    )
    voices: list[EnsembleVoice] = []
    for i, rv in enumerate(raw_voices):
        assert isinstance(rv, dict), (
            f"ensemble {name!r}: voice entry {i} must be a mapping, got "
            f"{type(rv).__name__}"
        )
        for key in ("index", "instrument", "profile", "mix"):
            assert key in rv, (
                f"ensemble {name!r}: voice entry {i} is missing required key "
                f"{key!r}"
            )
        voices.append(EnsembleVoice(
            index=rv["index"],
            instrument=str(rv["instrument"]),
            profile=str(rv["profile"]),
            mix=str(rv["mix"]),
            pan=float(rv.get("pan", 0.0)),
            send=float(rv.get("send", 0.0)),
            level_db=float(rv.get("level_db", 0.0)),
        ))
    voices.sort(key=lambda v: v.index)
    return Ensemble(
        name=name,
        voices=tuple(voices),
        balance=_build_balance(data.get("balance", {}), name),
    )
