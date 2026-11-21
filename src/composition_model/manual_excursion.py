"""Seat the certified subject complex on the organ without changing its alignment."""

from dataclasses import dataclass
from fractions import Fraction
from random import Random

from common.artefact_gates import exact_keys
from common.domain import GeneratedSubjectPair, HarmonicGrid, Note, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_development_rules import body_excursion_rules
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation, PartRole
from composition_model.manual_excursion_seat import CS1, CS2, SUBJECT, seat_excursion
from planner.key_planner import dominant, subdominant
from theory.grid_harmony import slot_at
from composition_model.manual_statement_warrants import Excursion, stamp_statement_warrants
from tracer import Tracer

_CERTIFIED = (EntryOperation.CERTIFIED_PAIR, EntryOperation.CERTIFIED_SEQUENCE, EntryOperation.CERTIFIED_TRIPLE)
_EXCURSION_SALT = 459705
_TONAL_SALT = 459706
_BAR = Fraction(1)


@dataclass(frozen=True)
class ExcursionRules:
    augmentation: int
    manuals: tuple[PartRole, ...]
    middle_keys: tuple[str, ...]


def _rules() -> ExcursionRules:
    raw = exact_keys(raw=body_excursion_rules(), keys=frozenset({"augmentation", "first_manuals", "middle_keys"}),
                     source="organ excursion grammar")
    augmentation, manuals, keys = raw["augmentation"], raw["first_manuals"], raw["middle_keys"]
    assert type(augmentation) is int and augmentation > 0, "organ excursion augmentation must be a positive integer"
    assert isinstance(manuals, list) and manuals and all(m in (PartRole.UPPER, PartRole.LOWER) for m in manuals), (
        "organ excursions need at least one eligible first manual")
    assert isinstance(keys, list) and keys and all(key in ("subdominant", "dominant") for key in keys), (
        "certified excursion repeats need same-mode related keys")
    return ExcursionRules(augmentation, tuple(PartRole(m) for m in manuals), tuple(keys))


def excursion_key_marks(
    *, entries: tuple[BodyEntry, ...], start_bar: int, key: str, seed: int,
) -> tuple[tuple[int, str], ...]:
    """Move the middle statement as a whole, then return to the episode's tonic."""
    rules = _rules()
    relations = {"subdominant": subdominant, "dominant": dominant}
    marks: list[tuple[int, str]] = []
    previous = None
    for i, entry in enumerate(entries):
        if entry.operation is EntryOperation.CERTIFIED_SEQUENCE and previous is not entry.operation:
            assert entries[i:i + rules.augmentation] == (entry,) * rules.augmentation, (
                "a sequenced statement must match the certificate's full augmented length")
            bar = start_bar + i
            rng = Random(seed + _TONAL_SALT + bar)
            marks.extend(((bar, relations[rng.choice(rules.middle_keys)](key)), (bar + rules.augmentation, key)))
        previous = entry.operation
    return tuple(marks)


def _distribute(
    *, notes: list[Note], order: tuple[int, ...], start: Fraction, augmentation: int,
    first: PartRole, parts: SectionParts, rng: Random,
) -> tuple[dict[int, Line], Fraction]:
    upper, lower = parts.lead, parts.inner[-1]
    manual = (upper, lower) if first is PartRole.UPPER else (lower, upper)
    subject_attacks = {n.onset for n in notes if order[n.voice] == SUBJECT and n.onset}
    if CS2 in order:
        subject_attacks &= {n.onset for n in notes if order[n.voice] == CS2}
    assert subject_attacks, "a certified excursion needs a shared manual handoff onset"
    # Pick the closest attack to the middle. The seed breaks an equal-distance tie.
    middle = _BAR / 2
    nearest = min(abs(onset - middle) for onset in subject_attacks)
    candidates = sorted(onset for onset in subject_attacks if abs(onset - middle) == nearest)
    handoff = rng.choice(candidates) if len(candidates) > 1 else candidates[0]
    routed: dict[int, list[tuple[Fraction, Fraction, int]]] = {upper: [], lower: [], parts.foundation: []}
    for n in notes:
        line = order[n.voice]
        if line == CS1:
            part = parts.foundation
        else:
            part = manual[int((n.onset >= handoff) == (line == SUBJECT))]
        routed[part].append((start + n.onset * augmentation, n.duration * augmentation, n.pitch))
    return {part: tuple(sorted(line)) for part, line in routed.items()}, start + handoff * augmentation


def plan_excursions(
    *, pair: GeneratedSubjectPair, grid: HarmonicGrid, entries: tuple[BodyEntry, ...], start_bar: int,
    scoring: Scoring, parts: SectionParts, seed: int, tracer: Tracer,
) -> tuple[dict[Fraction, Excursion], HarmonicGrid]:
    rules = _rules()
    augmentation = rules.augmentation
    excursions: dict[Fraction, Excursion] = {}
    cursor = 0
    for index, entry in enumerate(entries):
        if index < cursor or entry.operation not in _CERTIFIED:
            continue
        start = Fraction(start_bar - 1 + index)
        slots = tuple(slot_at(grid=grid, onset=start + j * _BAR) for j in range(augmentation))
        key = slots[0].local_key
        assert entries[index:index + augmentation] == (entry,) * augmentation, (
            "a certified excursion needs one tonic bar per unit of augmentation")
        assert all(s.local_key == key and s.numeral.lower() == "i" for s in slots), (
            f"bar {start + 1}: a one-bar tonic certificate needs its original tonic harmony")
        rng = Random(seed + _EXCURSION_SALT + int(start))
        notes, order = seat_excursion(pair=pair, key=key, triple=entry.operation is EntryOperation.CERTIFIED_TRIPLE,
                              rng=rng, parts=parts, scoring=scoring)
        first = rng.choice(rules.manuals)
        lines, handoff = _distribute(notes=notes, order=order, start=start, augmentation=augmentation,
                                     first=first, parts=parts, rng=rng)
        excursions[start] = Excursion(augmentation, lines)
        cursor = index + augmentation
        tracer.trace_decision(f"L2s Organ certified excursion bar {start + 1}: {key}, order {order}, "
                              f"augmentation {augmentation}, {first.value} first, trade at {handoff}")
    return excursions, stamp_statement_warrants(grid=grid, excursions=excursions)
