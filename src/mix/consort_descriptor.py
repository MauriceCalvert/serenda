"""Consort descriptor: the parsed descriptor dataclasses (``ConsortVoice`` /
``Consort``), the two A005-boundary split surfaces (``ConsortBinding`` /
``ConsortMix``, spec section 2.1), and ``build_consort`` -- the parse of the
descriptor form into a validated ``Consort``.

Split out of ``mix.consort`` (M008); ``mix.consort`` re-exports these so the
public API is unchanged. The voice-count match and per-library file-existence
checks are external (``mix.consort_loader``); these are the structural
invariants every construction path shares (L017).
"""
from dataclasses import dataclass
from typing import Any

from common.constants import DUCK_DB_MIN, LEAD_DB_MAX
from mix.consort_balance import Balance, _build_balance
from mix.instrument_mix import InstrumentMix


@dataclass(frozen=True)
class ConsortVoice:
    """One voice's binding: the COMPOSE instrument (compass), the RENDER profile /
    mix, and its static seat (``pan`` lateral, ``send`` reverb depth, ``level_db``
    loudness trim). ``index`` is the 0-based voice slot, top to bottom (= the old
    ``instrumentation[index]``).

    ``level_db`` is the voice's STATIC loudness seat (default 0.0 = unity): where
    the voice sits in the mix regardless of role, applied at the render edge as the
    track's VOLPAN volume (render_mix section 5.3). It is a seat like ``pan``/``send``, NOT
    the dynamic ``balance`` ride (section 4.4's ``level_db`` owns balance): the two compose
    multiplicatively (a seated voice that is also ducked lands at seat + duck dB).
    It exists because some instruments have no touch dynamic -- the Sforzando
    harpsichord ignores note velocity -- so the only way to seat one hand gentler is
    a track gain, not a velocity trim.

    ``actuator`` names ONE hand of a multi-actuator instrument (``right_hand`` of the
    harpsichord) when a consort mixes a keyboard with other instruments: that hand is
    the voice's compass (docs/Tier3_Design/consort_hand_binding.md). ``None`` is a
    single-line instrument, or a voice of the one-keyboard form (every voice the same
    keyboard, no hand named). Which names the instrument declares is checked against its
    file at load (``mix.consort_actuators``); here only the shape.

    ``duck`` (default True) says whether this voice takes the lead/duck ride. ``False``
    exempts it entirely: it plays as the lead throughout -- its instrument's own fills and
    velocity, its level ride flat at the lead level -- however the lead moves among the
    other voices (render_mix section 4.2). A render field, like ``level_db``."""

    index: int
    instrument: str
    profile: str
    mix: str
    pan: float = 0.0
    send: float = 0.0
    level_db: float = 0.0
    actuator: str | None = None
    duck: bool = True

    def __post_init__(self) -> None:
        assert isinstance(self.index, int) and not isinstance(self.index, bool), (
            f"consort voice index must be an int, got {self.index!r}"
        )
        assert self.index >= 0, f"consort voice index {self.index} must be >= 0"
        for label, name in (
            ("instrument", self.instrument),
            ("profile", self.profile),
            ("mix", self.mix),
        ):
            assert isinstance(name, str) and name, (
                f"consort voice {self.index}: {label} must be a non-empty stem, "
                f"got {name!r}"
            )
        assert isinstance(self.pan, (int, float)) and not isinstance(self.pan, bool), (
            f"consort voice {self.index}: pan must be a number, got {self.pan!r}"
        )
        assert -1.0 <= self.pan <= 1.0, (
            f"consort voice {self.index}: pan {self.pan} is outside [-1, 1]"
        )
        assert isinstance(self.send, (int, float)) and not isinstance(
            self.send, bool
        ), f"consort voice {self.index}: send must be a number, got {self.send!r}"
        assert 0.0 <= self.send <= 1.0, (
            f"consort voice {self.index}: send {self.send} is outside [0, 1]"
        )
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), (
            f"consort voice {self.index}: level_db must be a number, got "
            f"{self.level_db!r}"
        )
        assert DUCK_DB_MIN <= self.level_db <= LEAD_DB_MAX, (
            f"consort voice {self.index}: level_db {self.level_db} is outside "
            f"[{DUCK_DB_MIN}, {LEAD_DB_MAX}] (the mix dB envelope; negative seats "
            f"the voice quieter)"
        )
        assert self.actuator is None or (
            isinstance(self.actuator, str) and self.actuator
        ), (
            f"consort voice {self.index}: actuator must be a non-empty actuator name of "
            f"its instrument (e.g. right_hand), got {self.actuator!r}"
        )
        assert isinstance(self.duck, bool), (
            f"consort voice {self.index}: duck must be true or false (YAML booleans), got "
            f"{self.duck!r}; omit it to take the lead/duck ride"
        )


@dataclass(frozen=True)
class Consort:
    """The full parsed consort (spec section 2). ``voices`` is index-ordered and
    its indices are exactly ``0..len-1`` each once -- a gap or duplicate throws.
    The match to a *genre's* voice count and the per-library file-existence checks
    are external (``load_consort``); these are the structural invariants every
    construction path shares (L017)."""

    name: str
    voices: tuple[ConsortVoice, ...]
    balance: Balance
    reverb_room: str | None = None

    def __post_init__(self) -> None:
        assert self.voices, f"consort {self.name!r}: must name at least one voice"
        assert self.reverb_room is None or (
            isinstance(self.reverb_room, str) and self.reverb_room
        ), (
            f"consort {self.name!r}: reverb_room must be a non-empty room name or "
            f"absent, got {self.reverb_room!r}"
        )
        indices: list[int] = [v.index for v in self.voices]
        expected: list[int] = list(range(len(self.voices)))
        assert sorted(indices) == expected, (
            f"consort {self.name!r}: voice indices {sorted(indices)} are not "
            f"exactly 0..{len(self.voices) - 1} each once (a gap or duplicate)"
        )
        assert indices == expected, (
            f"consort {self.name!r}: voices must be listed in index order "
            f"0..{len(self.voices) - 1}, got {indices}"
        )


@dataclass(frozen=True)
class ConsortBinding:
    """The ONLY thing the planner receives (spec section 2.1): the compose-side
    instrument map per voice index, and nothing else. A render field reaching the
    planner is the failure this split prevents -- it would perturb the engraved
    octave/compass decisions and break byte-reproducibility. ``instruments[i]`` is
    voice ``i``'s compass instrument and ``actuators[i]`` the hand of it that voice
    binds (``None`` = no hand named), feeding ``scoring_from_consort`` -> ``Scoring``;
    a binding that names no hand scores exactly as ``instrumentation:`` does."""

    instruments: tuple[str, ...]
    actuators: tuple[str | None, ...]

    def __post_init__(self) -> None:
        assert len(self.actuators) == len(self.instruments), (
            f"ConsortBinding: {len(self.instruments)} instruments but "
            f"{len(self.actuators)} actuators; name one actuator slot per voice "
            f"(None where the voice binds no hand)"
        )


@dataclass(frozen=True)
class ConsortMix:
    """The ONLY thing the render layer receives (spec section 2.1): the per-voice
    profiles / instrument mixes / pans / sends / static level seats, the balance,
    and the convolution ROOM selection. No instrument-compass data -- those are the
    planner's, on ``ConsortBinding``. All tuples are voice-index-ordered.

    ``reverb_room`` is the logical room NAME this consort renders through (finding
    0323), or ``None`` for the host's default room (``reverb_bus``, St Margaret's).
    A render field, so it sits here and never on ``ConsortBinding`` -- the room can
    never perturb the engraved octave/compass (the A005 boundary)."""

    profiles: tuple[str, ...]
    mixes: tuple[InstrumentMix, ...]
    pans: tuple[float, ...]
    sends: tuple[float, ...]
    levels: tuple[float, ...]
    ducks: tuple[bool, ...]
    balance: Balance
    reverb_room: str | None = None


def build_consort(data: dict, name: str) -> Consort:
    """Parse the descriptor form into a validated ``Consort`` (structural
    invariants only; the voice-count match and file existence are
    ``load_consort``'s)."""
    assert isinstance(data, dict), (
        f"consort {name!r}: the top level must be a mapping, got "
        f"{type(data).__name__}"
    )
    raw_voices: Any = data.get("voices")
    assert isinstance(raw_voices, list) and raw_voices, (
        f"consort {name!r}: 'voices' must be a non-empty list, got "
        f"{type(raw_voices).__name__}"
    )
    voices: list[ConsortVoice] = []
    for i, rv in enumerate(raw_voices):
        assert isinstance(rv, dict), (
            f"consort {name!r}: voice entry {i} must be a mapping, got "
            f"{type(rv).__name__}"
        )
        for key in ("index", "instrument", "profile", "mix"):
            assert key in rv, (
                f"consort {name!r}: voice entry {i} is missing required key "
                f"{key!r}"
            )
        assert rv.get("actuator", "") is not None, (
            f"consort {name!r}: voice entry {i} sets `actuator: null`; omit the key for a "
            f"single-line instrument, or name the hand it binds (e.g. right_hand)"
        )
        voices.append(ConsortVoice(
            index=rv["index"],
            instrument=str(rv["instrument"]),
            profile=str(rv["profile"]),
            mix=str(rv["mix"]),
            pan=float(rv.get("pan", 0.0)),
            send=float(rv.get("send", 0.0)),
            level_db=float(rv.get("level_db", 0.0)),
            actuator=rv.get("actuator"),
            duck=rv.get("duck", True),
        ))
    voices.sort(key=lambda v: v.index)
    raw_room: Any = data.get("reverb_room")
    return Consort(
        name=name,
        voices=tuple(voices),
        balance=_build_balance(data.get("balance", {}), name),
        reverb_room=None if raw_room is None else str(raw_room),
    )
