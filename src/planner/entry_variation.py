# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The woven MIDDLE STATEMENTS VARIED (docs/Tier3_Design/toccata/toccata_implement.md S4a, V; his 2026-10-08 "we
repeat simply by transposition -- predictable. bach changes either the pitches or the rhythm slightly every bar or
2", "the next bar is a variation, not a simple transposition, of the 1st bar", "paired_ideas was exactly that").

Measured over the nine toccata fugues (toccata_fragments.md S6.4; the counts in a `toccata_fugue_ideas` file's
`variation` block): a restatement keeps its rhythm and moves its pitches at the leaps -- steps kept 258 of 318, leaps
changed 151 of 233 -- and is stated whole in 141 of 275 windows. Each statement against the PREVIOUS one differs two
times in three (S4a's table), which independent variants of the idea at those odds give.

So each MIDDLE statement (a `statement` outside the exposition: the exposition states the complex whole, as Bach's
does, and a device entry is the certified device) decides, for each line of the complex (subject, CS1, CS2) on its
own, whether the line is stated WHOLE (the measured `kept_whole` odds) or varied. Its varied lines are then drawn
MANY times over (`_DRAWS`, S4c item 0 and its remedy (a): with one variant a clash left nothing but the plain line,
and with four a variant whose own lines clash -- the weave's complex screen, `weave_entry.level_feasible` -- left
none): `paired_vary.vary` of each, its rhythm and first level kept (`keep_rhythm`), legal from its first degree in the
entry's key. The distinct variants are RANKED, the fewest notes moved ON A BEAT first (the plan's harmony is built
from the plain subject, whose beat notes carry it), then the fewest moved; the weave offers the best-ranked that pass
its complex screen, in that order, before the plain complex (`weaver_station`). A line no draw makes legal stays
whole.

The COUNTERSUBJECTS are a per-piece policy (S4c item 3; fragments S6.3 rule 3, measured by
`tools/research/toccata_countersubject.py`): LOCKED, at the mined odds (`countersubject_locked`, 4 of the nine fugues), varies
them as above; NOT KEPT never states them whole at a middle statement and redraws EVERY interval (`fresh`: fresh
intervals on their rhythm, the closest the weave's held onsets allow to Bach's free running companions).

The draw is seeded on the piece (A005, `SEED_RESTATEMENT_SALT`), entries in plan order. An entry whose lines all stay
whole carries no variation (`EntrySpec.varied` None).
"""
import random
from dataclasses import replace
from fractions import Fraction
from itertools import accumulate

from common.constants_form import SEED_RESTATEMENT_SALT
from common.domain import EntrySpec, GeneratedSubjectPair
from paired_ideas.paired_idea import Idea, chance
from paired_ideas.paired_rules import PairedRules, load_rules
from paired_ideas.paired_slices import slice_path
from paired_ideas.paired_vary import vary
from tracer import Tracer

_STATEMENT: str = "statement"
_EXPOSITION: str = "exposition"
_INVERSION: str = "inversion"
_INVERSION_SALT: int = 7919   # an inversion entry's own draw (by its bar), so the statements' stream is unmoved
_DRAWS: int = 24                # draws per varied statement (a search breadth, not a musical value): ranked, distinct
_BEAT: Fraction = Fraction(1, 4)
_ALWAYS: tuple[int, int] = (1, 1)
_NEVER: tuple[int, int] = (0, 1)
LOCKED: str = "LOCKED"
NOT_KEPT: str = "NOT KEPT"
Line = tuple[tuple[int, ...], tuple[Fraction, ...], int]     # pitch levels, durations, first degree
Variant = tuple[tuple[int, ...], ...]                         # one level tuple per line of the complex


def complex_lines(pair: GeneratedSubjectPair) -> list[Line]:
    """The complex's lines, subject first, as the weave builds them (`weave_complex.triple_lines`' order)."""
    out: list[Line] = [(tuple(pair.subject_pitch_levels), tuple(pair.subject_durations), pair.subject_degrees[0]),
                       (tuple(pair.cs1_pitch_levels), tuple(pair.cs1_durations), pair.cs1_degrees[0])]
    if pair.cs2_pitch_levels is not None and pair.cs2_durations is not None and pair.cs2_degrees is not None:
        out.append((tuple(pair.cs2_pitch_levels), tuple(pair.cs2_durations), pair.cs2_degrees[0]))
    return out


def fresh(rules: PairedRules) -> PairedRules:
    """*rules* for a NOT KEPT countersubject: never stated whole, EVERY interval redrawn (fresh intervals on its
    rhythm)."""
    return replace(rules, variation=replace(rules.variation, steps_kept=_NEVER, leaps_changed=_ALWAYS,
                                            kept_whole=_NEVER))


def drawn_levels(line: Line, key: str, metre: tuple[int, int], rules: PairedRules, rng: random.Random) -> tuple[int, ...]:
    """One varied draw of *line*'s levels, legal in *key*; the line whole where no draw is."""
    levels, durations, first = line
    varied: Idea | None = vary(Idea(levels=levels, values=durations), rules, first, key, metre, rng, keep_rhythm=True)
    return levels if varied is None else varied.levels


def departure(variant: Variant, lines: list[Line]) -> tuple[int, int]:
    """(notes moved on a beat, notes moved) by *variant* against the plain *lines*: the variants' rank, fewest first."""
    on_beat: int = 0
    moved: int = 0
    for levels, (plain, durations, _first) in zip(variant, lines):
        for level, was, onset in zip(levels, plain, accumulate(durations, initial=Fraction(0))):
            moved += int(level != was)
            on_beat += int(level != was and (onset / _BEAT).denominator == 1)
    return on_beat, moved


def variants(lines: list[Line], key: str, metre: tuple[int, int], rules: tuple[PairedRules, ...],
             rng: random.Random, *, varies: list[bool] | None = None) -> tuple[Variant, ...]:
    """One middle statement's ranked distinct variants (module docstring), line *i* drawn by ``rules[i]``; () when
    every line is stated whole. *varies* names the lines that vary outright (default: each by its kept-whole odds)."""
    if varies is None:
        varies = [len(line[0]) >= 2 and not chance(r.variation.kept_whole, rng) for line, r in zip(lines, rules)]
    if not any(varies):
        return ()
    out: list[Variant] = []
    for _ in range(_DRAWS):
        drawn: Variant = tuple(drawn_levels(line, key, metre, r, rng) if v else line[0]
                               for line, r, v in zip(lines, rules, varies))
        if drawn not in out and any(d != line[0] for d, line in zip(drawn, lines)):
            out.append(drawn)
    return tuple(sorted(out, key=lambda v: departure(v, lines)))


def inversion_variants(lines: list[Line], key: str, metre: tuple[int, int], rules: tuple[PairedRules, ...],
                       rng: random.Random) -> tuple[Variant, ...]:
    """An INVERSION entry's ranked variants (toccata_implement.md S4aa): every countersubject varied, drawn as a
    statement's are, the subject kept plain -- the device is the subject mirrored, so only what sounds against it moves.
    Always drawn: the station ranks the plain complex among them (``weaver_station.inversion_candidates``)."""
    kept: list[Variant] = []
    for variant in variants(lines, key, metre, rules, rng, varies=[False] + [len(ln[0]) >= 2 for ln in lines[1:]]):
        plain_subject: Variant = (lines[0][0],) + tuple(variant[1:])
        if plain_subject not in kept and any(d != line[0] for d, line in zip(plain_subject[1:], lines[1:])):
            kept.append(plain_subject)
    return tuple(kept)


def vary_statements(*, entries: list[EntrySpec], pair: GeneratedSubjectPair, slice_name: str, seed: int,
                    tracer: Tracer) -> list[EntrySpec]:
    """*entries* with each middle statement's ranked variants (module docstring), traced; *entries* unchanged when
    *slice_name* is "" (the genre names none)."""
    if not slice_name:
        return entries
    rules: PairedRules = load_rules(slice_path(slice_name))
    rng: random.Random = random.Random(seed + SEED_RESTATEMENT_SALT)
    policy: str = LOCKED if chance(rules.countersubject_locked, rng) else NOT_KEPT
    lines: list[Line] = complex_lines(pair)
    by_line: tuple[PairedRules, ...] = (rules,) + ((rules if policy == LOCKED else fresh(rules)),) * (len(lines) - 1)
    tracer.trace_decision(f"L2 Countersubject: {policy} (locked in {rules.countersubject_locked[0]} of "
                          f"{rules.countersubject_locked[1]} capriccio fugues)")
    out: list[EntrySpec] = []
    for entry in entries:
        drawn = (inversion_variants(lines, entry.local_key, pair.metre, by_line,
                                    random.Random(seed + _INVERSION_SALT + entry.bar))
                 if entry.treatment == _INVERSION
                 else () if entry.treatment != _STATEMENT or entry.cause == _EXPOSITION
                 else variants(lines, entry.local_key, pair.metre, by_line, rng))
        out.append(replace(entry, varied=drawn) if drawn else entry)
        if drawn:
            tracer.trace_decision(variation_line(out[-1], pair))
    return out


def variation_line(entry: EntrySpec, pair: GeneratedSubjectPair) -> str:
    """The trace line of a varied entry: how many variants, and per line how many notes the first moves."""
    assert entry.varied, "variation_line traces a varied entry"
    moved: list[str] = [f"{name} {sum(1 for a, b in zip(line[0], d) if a != b)}"
                        for name, line, d in zip(("S", "CS1", "CS2"), complex_lines(pair), entry.varied[0])]
    return (f"L2 Variation bar {entry.bar} {entry.local_key}: {len(entry.varied)} variant(s), the first moves "
            f"{', '.join(moved)}")
