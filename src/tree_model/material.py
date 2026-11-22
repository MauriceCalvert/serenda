"""Immutable motif construction, transforms and statement pitch domains."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import mapping, weighted
from .tree_budget import Budget
from .tree_values import exact, ranked, require
from .tree_tonality import OCTAVE, Slot, chordal, covering, scale_pitches


@dataclass(frozen=True)
class Cell:
    onset: F
    duration: F
    degree: int
    alteration: int = 0


@dataclass(frozen=True)
class Motif:
    cells: tuple[Cell, ...]
    anchor_shift: int = 0
    steps: tuple[int, ...] = ()
    accents: tuple[F, ...] = ()

    @property
    def span(self) -> F:
        return max(cell.onset + cell.duration for cell in self.cells)


def make_motifs(rules: Mapping, span: F, seed: int, address: str, budget: Budget) -> Iterator[tuple[int, Motif]]:
    require(rules["kind"] == "motif_rules", address, "make_figure needs motif_rules")
    limit = budget.limits["max_domain"]
    steps = weighted(rules["steps"], address, limit)
    accents = tuple(map(exact, rules["accents"]["required_phase"])) if rules["accents"]["require_chord_tone"] else ()

    def contour(rhythm: tuple[F, ...], at: F, degree: int, cells: tuple[Cell, ...]) -> Iterator[Motif]:
        duration = rhythm[len(cells)]
        path = (*cells, Cell(at, duration, degree))
        if len(path) == len(rhythm):
            budget.spend(address, state=True)
            band = rules.get("net_degrees")
            if band is None or band[0] <= degree <= band[1]:
                yield Motif(path, steps=tuple(value for value, _ in steps), accents=accents)
            return
        for step in ranked(seed, address, f"step/{len(path)}", steps):
            yield from contour(rhythm, at + duration, degree + step, path)

    for rhythm_id in ranked(seed, address, "rhythm", weighted(rules["rhythms"], address, limit)):
        rhythm = tuple(map(exact, rhythm_id))
        if sum(rhythm) == span:
            for anchor in ranked(seed, address, "first_degree", weighted(rules["first_degrees"], address, limit)):
                for motif in contour(rhythm, F(0), 0, ()):
                    yield anchor, motif


def anchor_pitches(anchor: Mapping, slot: Slot, band: tuple[int, int], shift: int) -> tuple[tuple[int, int], ...]:
    mapping(anchor, "kind degree register", "anchor")
    kind, degree = anchor["kind"], anchor["degree"]
    require(kind in ("chord", "diatonic") and type(degree) is int and degree > 0, "anchor", "invalid anchor")
    if kind == "diatonic":
        target = slot.key.pitch(degree + shift) % OCTAVE
    else:
        chord = slot.chord()
        require(degree <= len(chord), "anchor", "chord degree outside chord")
        pc = chord[degree - 1]
        positions = [i + 1 for i in range(7) if slot.key.pitch(i + 1) % OCTAVE == pc]
        target = slot.key.pitch(positions[0] + shift) % OCTAVE if positions and shift else pc
    return tuple((diatonic, pitch) for diatonic, pitch in scale_pitches(slot.key, band) if pitch % OCTAVE == target)


def statement(motif: Motif, start: F, harmony: tuple[Slot, ...], band: tuple[int, int],
              anchor: Mapping, projection: str) -> Iterator[tuple[tuple[F, F, tuple[int, ...]], ...]]:
    origin = covering(harmony, start, start + motif.span)
    if not origin:
        return
    for degree, anchor_pitch in anchor_pitches(anchor, origin[0], band, motif.anchor_shift):
        rows = []
        for index, cell in enumerate(motif.cells):
            at = start + cell.onset
            active = covering(harmony, at, at + cell.duration)
            if not active:
                break
            nominal = active[0].key.pitch(degree + cell.degree) + cell.alteration
            if index == 0 and cell.degree == 0:
                candidates = (anchor_pitch,)
            elif projection == "chord_tones":
                candidates = chordal(active[0], band, root=False)
            elif projection == "directed":
                candidates = tuple(pitch for _, pitch in scale_pitches(active[0].key, band))
            else:
                candidates = (nominal,) if band[0] <= nominal <= band[1] else ()
            if projection == "chord_tones" or cell.onset in motif.accents:
                candidates = tuple(p for p in candidates if all(p % OCTAVE in slot.chord() for slot in active))
            rows.append((at, cell.duration, tuple(sorted(candidates, key=lambda p: (abs(p - nominal), p)))))
        if len(rows) == len(motif.cells) and all(row[2] for row in rows):
            yield tuple(rows)
