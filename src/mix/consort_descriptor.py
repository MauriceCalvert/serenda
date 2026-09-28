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
from mix.balance_house import assert_duck_depth
from mix.consort_balance import Balance, _build_balance
from mix.instrument_mix import InstrumentMix

# A voice key a global rule derives, refused when authored (operator rulings 2026-09-16), and the rule.
_DERIVED_VOICE_KEYS: dict[str, str] = {
    "pan": "the stereo rule, mix/consort_stereo.py, render_mix.md section 5.3",
    "duck": "the accompaniment balance rule, mix/consort_accompaniment.py, render_mix.md section 5.3",
}


@dataclass(frozen=True)
class ConsortVoice:
    """One voice's binding: the COMPOSE instrument (compass), the RENDER profile /
    mix, and its authored static seat (``send`` reverb depth, ``level_db`` loudness
    trim). ``index`` is the 0-based voice slot = the track = the formation's part index (the
    consort's ``formation:`` and the row's ``part:``, ``common.formation_binding``), never a register
    rank (= the old ``instrumentation[index]``). Its pan and duck are not authored: global rules derive
    them for every consort at load (``mix.consort_stereo``, ``mix.consort_accompaniment``),
    which also derive the render mix and level the voice finally takes.

    ``level_db`` is the voice's AUTHORED STATIC loudness seat (``None`` = none authored, unity): where
    the voice sits in the mix regardless of role, applied at the render edge as the
    track's VOLPAN volume (render_mix section 5.3). It is a seat like ``send``, NOT
    the dynamic ``balance`` ride (section 4.4's ``level_db`` owns balance): the two compose
    multiplicatively (a seated voice that is also ducked lands at seat + duck dB).
    It exists because some instruments have no touch dynamic -- the Sforzando
    harpsichord ignores note velocity -- so the only way to seat one hand gentler is
    a track gain, not a velocity trim. A keyboard's hands take theirs from the global left-hand seat
    rule instead (``mix.consort_keyboard_seat``), which refuses one authored on them.

    ``placeholder`` marks a compose-time partner the consort is not auditioned with (the cello
    ``violin_solo`` composes its violin against). It changes nothing composed or rendered: the stereo
    and balance rules count SOUNDING bodies only, so a placeholder places no body and sits centre.

    ``duck_depth_db`` is THIS VOICE's duck depth -- how far below the leading voice it sits
    when it follows, in dB, positive (render_mix section 4.3). ``None`` authors none and the
    consort's, the instrument's or the house depth applies, in that order
    (``mix.balance_house.duck_depth_for``). It is the most specific of the four levels, for the
    line that must recede less (or more) than the rest of its body: the operator's
    2026-09-18 ruling that ducking be "adjustable for each instrument and voice".

    ``actuator`` names ONE hand of a multi-actuator instrument (``right_hand`` of the
    harpsichord) when a consort mixes a keyboard with other instruments: that hand is
    the voice's compass (docs/Tier3_Design/consort_hand_binding.md). ``None`` is a
    single-line instrument, or a voice of the one-keyboard form (every voice the same
    keyboard, no hand named). Which names the instrument declares is checked against its
    file at load (``mix.consort_actuators``); here only the shape."""

    index: int
    instrument: str
    profile: str
    mix: str
    send: float = 0.0
    level_db: float | None = None
    actuator: str | None = None
    placeholder: bool = False
    duck_depth_db: float | None = None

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
        assert isinstance(self.send, (int, float)) and not isinstance(
            self.send, bool
        ), f"consort voice {self.index}: send must be a number, got {self.send!r}"
        assert 0.0 <= self.send <= 1.0, (
            f"consort voice {self.index}: send {self.send} is outside [0, 1]"
        )
        self._check_level_db()
        if self.duck_depth_db is not None:
            assert_duck_depth(self.duck_depth_db, f"consort voice {self.index}: duck_depth_db")
        assert isinstance(self.placeholder, bool), (
            f"consort voice {self.index}: placeholder must be true or false, got {self.placeholder!r}"
        )
        assert self.actuator is None or (
            isinstance(self.actuator, str) and self.actuator
        ), (
            f"consort voice {self.index}: actuator must be a non-empty actuator name of "
            f"its instrument (e.g. right_hand), got {self.actuator!r}"
        )

    def _check_level_db(self) -> None:
        """An authored seat is a number inside the mix dB envelope; ``None`` authors none."""
        if self.level_db is None:
            return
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
    profiles / instrument mixes / pans / sends / static level seats / ducks / duck DEPTHS,
    the balance, and the convolution ROOM selection. ``pans`` are derived by the stereo rule and
    ``mixes`` / ``levels`` / ``ducks`` / ``duck_depths`` by the accompaniment rule (``mix.consort_stereo``,
    ``mix.consort_accompaniment``); ``profiles`` and ``sends`` are as authored. No
    instrument-compass data -- those are the planner's, on ``ConsortBinding``. All tuples
    are voice-index-ordered.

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
    duck_depths: tuple[float, ...]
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
        for key, rule in _DERIVED_VOICE_KEYS.items():
            assert key not in rv, (
                f"consort {name!r}: voice entry {i} authors `{key}`, but every consort's {key} is "
                f"derived by a global rule ({rule}); delete the key"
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
            send=float(rv.get("send", 0.0)),
            level_db=None if "level_db" not in rv else float(rv["level_db"]),
            actuator=rv.get("actuator"),
            placeholder=rv.get("placeholder", False),
            duck_depth_db=None if "duck_depth_db" not in rv else float(rv["duck_depth_db"]),
        ))
    voices.sort(key=lambda v: v.index)
    raw_room: Any = data.get("reverb_room")
    return Consort(
        name=name,
        voices=tuple(voices),
        balance=_build_balance(data.get("balance", {}), name),
        reverb_room=None if raw_room is None else str(raw_room),
    )
