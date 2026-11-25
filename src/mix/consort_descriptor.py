"""Consort descriptor: the parsed descriptor dataclasses (``ConsortVoice`` /
``Consort``), the render-facing A005-boundary split surface (``ConsortMix``, spec
section 2.1; its planner-facing twin is ``common.domain_formation.FormationBinding``),
and ``build_consort`` -- the parse of the descriptor form into a validated ``Consort``.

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
    ``violin_isolation`` composes its violin against). It changes nothing composed or rendered: the stereo
    and balance rules count SOUNDING bodies only, so a placeholder places no body and sits centre.

    ``duck_depth_db`` is THIS VOICE's duck depth -- how far below the leading voice it sits
    when it follows, in dB, positive (render_mix section 4.3). ``None`` authors none and the
    consort's, the instrument's or the house depth applies, in that order
    (``mix.balance_house.duck_depth_for``). It is the most specific of the four levels, for the
    line that must recede less (or more) than the rest of its body: the operator's
    2026-09-18 ruling that ducking be "adjustable for each instrument and voice".

    ``actuators`` names the actuator(s) of a multi-actuator instrument the row seats its part on
    (``right_hand`` of the harpsichord), and every row on a keyboard names one: the keyboard
    consorts seat the foundation part on ``left_hand`` and every other part on ``right_hand``
    (docs/Tier3_Design/consort_hand_binding.md). A HAND-FREE part (KB3, nvoice_parts.md S2.4 (2))
    names two or more -- the keyboard's middle part, its hand chosen per chord window -- written
    ``actuators: [right_hand, left_hand]``; one is written ``actuator: right_hand``. Empty is a
    single-actuator instrument; the retired one-keyboard form (a keyboard consort naming no hand) is
    refused. Which names the instrument declares, and which part may name a list, are checked against
    its file and the formation at load (``mix.consort_actuators``); here only the shape."""

    index: int
    part: str
    instrument: str
    profile: str
    mix: str
    send: float = 0.0
    level_db: float | None = None
    actuators: tuple[str, ...] = ()
    placeholder: bool = False
    duck_depth_db: float | None = None
    held_duck_db: float = 0.0

    def __post_init__(self) -> None:
        assert isinstance(self.index, int) and not isinstance(self.index, bool), (
            f"consort voice index must be an int, got {self.index!r}"
        )
        assert self.index >= 0, f"consort voice index {self.index} must be >= 0"
        for label, name in (
            ("part", self.part),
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
        assert_duck_depth(self.held_duck_db, f"consort voice {self.index}: held_duck_db")
        if self.duck_depth_db is not None:
            assert_duck_depth(self.duck_depth_db, f"consort voice {self.index}: duck_depth_db")
        assert isinstance(self.placeholder, bool), (
            f"consort voice {self.index}: placeholder must be true or false, got {self.placeholder!r}"
        )
        assert isinstance(self.actuators, tuple) and all(
            isinstance(a, str) and a for a in self.actuators
        ), (
            f"consort voice {self.index}: actuator must be a non-empty actuator name of "
            f"its instrument (e.g. right_hand), got {self.actuators!r}"
        )
        assert len(set(self.actuators)) == len(self.actuators), (
            f"consort voice {self.index}: actuators {list(self.actuators)} name one hand twice"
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
    formation: str
    voices: tuple[ConsortVoice, ...]
    balance: Balance
    reverb_room: str | None = None
    accompanying_keyboard_db: float | None = None

    def __post_init__(self) -> None:
        assert self.voices, f"consort {self.name!r}: must name at least one voice"
        assert isinstance(self.formation, str) and self.formation, (
            f"consort {self.name!r}: `formation:` must name a data/formations/ file, got {self.formation!r}")
        assert self.reverb_room is None or (
            isinstance(self.reverb_room, str) and self.reverb_room
        ), (
            f"consort {self.name!r}: reverb_room must be a non-empty room name or "
            f"absent, got {self.reverb_room!r}"
        )
        indices: list[int] = [v.index for v in self.voices]
        assert sorted(indices) == list(range(len(self.voices))), (
            f"consort {self.name!r}: voice indices {sorted(indices)} are not "
            f"exactly 0..{len(self.voices) - 1} each once (a gap or duplicate)"
        )
        assert indices == sorted(indices), (
            f"consort {self.name!r}: voices must be listed in index order "
            f"0..{len(self.voices) - 1}, got {indices}"
        )


@dataclass(frozen=True)
class ConsortMix:
    """The ONLY thing the render layer receives (spec section 2.1): the per-voice
    profiles / instrument mixes / pans / sends / static level seats / ducks / duck DEPTHS,
    the balance, and the convolution ROOM selection. ``pans`` are derived by the stereo rule and
    ``mixes`` / ``levels`` / ``ducks`` / ``duck_depths`` by the accompaniment rule (``mix.consort_stereo``,
    ``mix.consort_accompaniment``); ``profiles`` and ``sends`` are as authored. No
    instrument-compass data -- those are the planner's, on ``FormationBinding``. All tuples
    are voice-index-ordered.

    ``reverb_room`` is the logical room NAME this consort renders through (finding
    0323), or ``None`` for the host's default room (``reverb_bus``, St Margaret's).
    A render field, so it sits here and never on ``FormationBinding`` -- the room can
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
    held_duck_depths: tuple[float, ...] = ()


def _row_actuators(*, rv: dict, name: str, i: int) -> tuple[str, ...]:
    """A row's actuators: `actuator: <name>` (one), `actuators: [<name>, <name>, ...]` (a hand-free part, two or
    more), or neither (a single-actuator instrument)."""
    assert not ("actuator" in rv and "actuators" in rv), (
        f"consort {name!r}: voice entry {i} sets both `actuator` and `actuators`; a part held on one hand names "
        f"`actuator`, a hand-free part `actuators` (two or more)")
    if "actuators" in rv:
        listed: Any = rv["actuators"]
        assert isinstance(listed, list) and len(listed) >= 2, (
            f"consort {name!r}: voice entry {i} sets `actuators: {listed!r}`; a hand-free part names two or more "
            f"hands as a list -- one hand is `actuator: <name>`")
        return tuple(listed)
    assert rv.get("actuator", "") is not None, (
        f"consort {name!r}: voice entry {i} sets `actuator: null`; omit the key for a "
        f"single-line instrument, or name the hand it binds (e.g. right_hand)"
    )
    return (rv["actuator"],) if "actuator" in rv else ()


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
        for key in ("index", "part", "instrument", "profile", "mix"):
            assert key in rv, (
                f"consort {name!r}: voice entry {i} is missing required key "
                f"{key!r}"
            )
        for key, rule in _DERIVED_VOICE_KEYS.items():
            assert key not in rv, (
                f"consort {name!r}: voice entry {i} authors `{key}`, but every consort's {key} is "
                f"derived by a global rule ({rule}); delete the key"
            )
        voices.append(ConsortVoice(
            index=rv["index"],
            part=str(rv["part"]),
            instrument=str(rv["instrument"]),
            profile=str(rv["profile"]),
            mix=str(rv["mix"]),
            send=float(rv.get("send", 0.0)),
            level_db=None if "level_db" not in rv else float(rv["level_db"]),
            actuators=_row_actuators(rv=rv, name=name, i=i),
            placeholder=rv.get("placeholder", False),
            held_duck_db=rv.get("held_duck_db", 0.0),
            duck_depth_db=None if "duck_depth_db" not in rv else float(rv["duck_depth_db"]),
        ))
    raw_room: Any = data.get("reverb_room")
    assert "formation" in data, (
        f"consort {name!r}: names no `formation:`; add the data/formations/ class its rows play "
        f"(docs/Tier3_Design/nvoice_parts.md S2.4 (8))")
    return Consort(
        name=name,
        formation=str(data["formation"]),
        voices=tuple(sorted(voices, key=lambda voice: voice.index)),
        balance=_build_balance(data.get("balance", {}), name),
        reverb_room=None if raw_room is None else str(raw_room),
        accompanying_keyboard_db=data.get("accompanying_keyboard_db"),
    )
