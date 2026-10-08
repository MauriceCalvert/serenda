# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The woven MIDDLE STATEMENTS VARIED (docs/Tier3_Design/toccata/toccata_implement.md S4a, V; his 2026-10-08 "we
repeat simply by transposition -- predictable. bach changes either the pitches or the rhythm slightly every bar or
2", "the next bar is a variation, not a simple transposition, of the 1st bar", "paired_ideas was exactly that").

Measured over the nine toccata fugues (toccata_fragments.md S6.4; the counts in a `toccata_fugue_ideas` file's
`variation` block): a restatement keeps its rhythm and moves its pitches at the leaps -- steps kept 258 of 318, leaps
changed 151 of 233 -- and is stated whole in 141 of 275 windows. Each statement against the PREVIOUS one differs two
times in three (S4a's table), which independent variants of the idea at those odds give.

So each MIDDLE statement (a `statement` outside the exposition: the exposition states the complex whole, as Bach's
does, and a device entry is the certified device) draws, for each line of the complex (subject, CS1, CS2) on its
own: the line WHOLE at the measured `kept_whole` odds, else `paired_vary.vary` of the line -- its rhythm and first
level kept (`keep_rhythm`), legal from its first degree in the entry's key. A line no draw makes legal stays whole.
The draw is seeded on the piece (A005, `SEED_RESTATEMENT_SALT`), entries in plan order. An entry whose three lines
all stay whole carries no variation (`EntrySpec.varied` None).
"""
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants_form import SEED_RESTATEMENT_SALT
from common.domain import EntrySpec, GeneratedSubjectPair
from paired_ideas.paired_idea import Idea, chance
from paired_ideas.paired_rules import RULES_PATH, PairedRules, load_rules
from paired_ideas.paired_vary import vary

# The slices a brief may name, each the mined file it reads (the file's own `slice`).
SLICES: dict[str, Path] = {"toccata_fugues": RULES_PATH}
_STATEMENT: str = "statement"
_EXPOSITION: str = "exposition"
Line = tuple[tuple[int, ...], tuple[Fraction, ...], int]     # pitch levels, durations, first degree


def _lines(pair: GeneratedSubjectPair) -> list[Line]:
    """The complex's lines, subject first, as the weave builds them (`weave_complex.triple_lines`' order)."""
    out: list[Line] = [(tuple(pair.subject_pitch_levels), tuple(pair.subject_durations), pair.subject_degrees[0]),
                       (tuple(pair.cs1_pitch_levels), tuple(pair.cs1_durations), pair.cs1_degrees[0])]
    if pair.cs2_pitch_levels is not None and pair.cs2_durations is not None and pair.cs2_degrees is not None:
        out.append((tuple(pair.cs2_pitch_levels), tuple(pair.cs2_durations), pair.cs2_degrees[0]))
    return out


def _drawn(line: Line, key: str, metre: tuple[int, int], rules: PairedRules, rng: random.Random) -> tuple[int, ...]:
    """One line's levels at one statement: whole at the measured odds, else a legal variation, else whole."""
    levels, durations, first = line
    if len(levels) < 2 or chance(rules.variation.kept_whole, rng):
        return levels
    varied: Idea | None = vary(Idea(levels=levels, values=durations), rules, first, key, metre, rng, keep_rhythm=True)
    return levels if varied is None else varied.levels


def vary_statements(*, entries: list[EntrySpec], pair: GeneratedSubjectPair, slice_name: str, seed: int
                    ) -> list[EntrySpec]:
    """*entries* with each middle statement's drawn variation (module docstring); *entries* unchanged when
    *slice_name* is "" (the genre names none)."""
    if not slice_name:
        return entries
    assert slice_name in SLICES, f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(SLICES)}"
    rules: PairedRules = load_rules(SLICES[slice_name])
    rng: random.Random = random.Random(seed + SEED_RESTATEMENT_SALT)
    lines: list[Line] = _lines(pair)
    out: list[EntrySpec] = []
    for entry in entries:
        if entry.treatment != _STATEMENT or entry.cause == _EXPOSITION:
            out.append(entry)
            continue
        drawn = tuple(_drawn(line, entry.local_key, pair.metre, rules, rng) for line in lines)
        whole: bool = all(d == line[0] for d, line in zip(drawn, lines))
        out.append(entry if whole else replace(entry, varied=drawn))
    return out


def variation_line(entry: EntrySpec, pair: GeneratedSubjectPair) -> str:
    """The trace line of a varied entry: per line, how many notes moved."""
    assert entry.varied is not None, "variation_line traces a varied entry"
    moved: list[str] = [f"{name} {sum(1 for a, b in zip(line[0], d) if a != b)}"
                        for name, line, d in zip(("S", "CS1", "CS2"), _lines(pair), entry.varied)]
    return f"L2 Variation bar {entry.bar} {entry.local_key}: notes moved {', '.join(moved)}"
