"""Bob's FORMATION line: which instrument plays each track and which tracks ONE PLAYER plays
(docs/Tier3_Design/nvoice_parts.md S8.3; workflow/bob.md, the one piece of score information he is told).

Derived mechanically from a piece's FORMATION BINDING -- its consort's, or the default binding of a genre that
names none -- never written by hand, and saying nothing about goal, plan or history. `formation_line` is pure: it
takes each instrument's `label:` and actuator count as given. `formation_line_of_binding` is the ONE place the line
is built from a resolved binding: it reads those two facts from each instrument's data file. The driver writes its
result beside the `.note` as the piece's `<stem>.formation` sidecar (`driver_outputs`, since the parts core's K9c);
`tools/print_formation_line.py` prints it for a `.brief`.

    formation: tracks 0-1 harpsichord (one player: right hand, left hand)
    formation: track 0 flute (player 1) <dot> tracks 1-2 harpsichord (player 2: right hand, left hand)
"""
from collections.abc import Mapping

from common.constants import INSTRUMENTS_DIR
from common.domain_formation import BodySpec
from common.domain_formation_binding import FormationBinding
from playability.playability_schema_loader import load_instrument_data

PREFIX: str = "formation: "
# Groups are joined by a middle dot between spaces, built from its code point (L026: code stays ASCII).
SEPARATOR: str = f" {chr(0x00B7)} "
EITHER_HAND: str = "either hand"      # a part binding an actuator LIST (hand-free, KB3 on)
PLACEHOLDER: str = "(placeholder)"   # a part the consort is not auditioned with: its track may be silent
_COUNT_WORDS: dict[int, str] = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def _actuator_label(actuators: tuple[str, ...]) -> str:
    """A part's actuator in words: `right_hand` -> `right hand`; a list of two or more -> `either hand`."""
    return EITHER_HAND if len(actuators) > 1 else actuators[0].replace("_", " ")


def _tracks(indices: list[int]) -> str:
    return f"track {indices[0]}" if len(indices) == 1 else f"tracks {indices[0]}-{indices[-1]}"


def _players(*, binding: FormationBinding, body: BodySpec) -> str:
    """The body's parts, in body order: their actuators in words, or their count when none is named."""
    rows = [binding.rows[binding.formation.index(part)] for part in body.order]
    if not all(r.actuators for r in rows):
        assert len(rows) in _COUNT_WORDS, f"body {body.name!r}: {len(rows)} parts has no count word"
        return f"{_COUNT_WORDS[len(rows)]} parts"
    return ", ".join(_actuator_label(r.actuators) for r in rows)


def _group(*, binding: FormationBinding, body: BodySpec, player: int | None,
           labels: Mapping[str, str], actuator_counts: Mapping[str, int], placeholders: frozenset[int]) -> str:
    """One body's group; `player` is its 1-based ordinal, or None in a one-body formation."""
    indices = sorted(binding.formation.index(part) for part in body.order)
    stem = binding.rows[indices[0]].instrument
    words = f"{_tracks(indices)} {labels[stem]}"
    if len(indices) > 1:
        who = "one player" if player is None else f"player {player}"
        words = f"{words} ({who}: {_players(binding=binding, body=body)})"
    else:
        actuators = binding.rows[indices[0]].actuators
        if actuator_counts[stem] > 1:
            words = f"{words} {_actuator_label(actuators)}"
        if player is not None:
            words = f"{words} (player {player})"
    if placeholders & set(indices):
        words = f"{words} {PLACEHOLDER}"
    return words


def formation_line(*, binding: FormationBinding, labels: Mapping[str, str], actuator_counts: Mapping[str, int],
                   placeholders: frozenset[int]) -> str:
    """The FORMATION line of *binding* (S8.3): one group per body, in track order. `labels` and
    `actuator_counts` map each instrument stem to its file's `label:` and number of actuators; `placeholders`
    are the part indices its consort marks `placeholder: true`."""
    formation = binding.formation
    bodies = sorted(formation.bodies, key=lambda b: min(formation.index(p) for p in b.order))   # track order
    return PREFIX + SEPARATOR.join(
        _group(binding=binding, body=body, player=None if len(bodies) == 1 else k, labels=labels,
               actuator_counts=actuator_counts, placeholders=placeholders)
        for k, body in enumerate(bodies, start=1))


def formation_line_of_binding(*, binding: FormationBinding, placeholders: frozenset[int]) -> str:
    """The FORMATION line of a resolved *binding* (S8.3): each instrument's `label:` and actuator count read from
    its `data/instruments/<stem>.yaml` (the schema-checked loader refuses a file without a `label:`), then
    `formation_line`. `placeholders` are the part indices the binding's consort marks `placeholder: true` (empty
    for the default binding). The driver's `.formation` sidecar and `tools/print_formation_line.py` both call it."""
    files = {stem: load_instrument_data(INSTRUMENTS_DIR / f"{stem}.yaml") for stem in set(binding.instruments)}
    return formation_line(
        binding=binding,
        labels={stem: str(data["label"]) for stem, data in files.items()},
        actuator_counts={stem: len(data["actuators"]) for stem, data in files.items()},
        placeholders=placeholders)
