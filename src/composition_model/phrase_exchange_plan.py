"""PLAN a phrase-exchange piece (`docs/Tier3_Design/intrada/_readme.md` S6): one seeded draw of the strain plan, the
call and every phrase's key, progression and cells, then the departures (`phrase_exchange_departures`), then the
plausibility check -- before a note is written. A failed check is a bug in the slice or here, never a retry."""
from __future__ import annotations

from dataclasses import dataclass, replace
from random import Random

from composition_model.phrase_exchange_records import (CALL_TOKEN, ECHO_TOKEN, SAME_TOKEN, ExchangeRules, PhraseKind,
                                                       Strain)
from planner.key_planner import is_major, key_above
from theory.grid_harmony import triad_pcs

_SALT = 517293
# The body the Form writes, in bars, its close included: the sources run 24-30 bars (one 48) and a slice's
# departures add a few (docs/Tier3_Design/intrada/_readme.md S3 rule 2).
BODY_BARS_RANGE: tuple[int, int] = (16, 36)


@dataclass(frozen=True)
class PlannedPhrase:
    kind: PhraseKind
    strain: int                     # 1-based
    key: str
    degrees: tuple[int, ...]        # one root degree per row
    cells: tuple[str, ...]          # the carrier's cell per row, "" where no part carries
    rest_after: int = 0             # units every part breaks off before the phrase ends (the `pause` departure)
    marked: str = ""                # the departure that placed or changed this phrase

    @property
    def windows(self) -> int:
        return len(self.kind.rows)


@dataclass(frozen=True)
class PlannedDeparture:
    name: str
    strength: str
    phrase: int                     # index into the final phrase list
    what: str


@dataclass(frozen=True)
class ExchangePlan:
    home: str
    plan_index: int
    call: str
    phrases: tuple[PlannedPhrase, ...]
    departures: tuple[PlannedDeparture, ...]


def mode_of(key: str) -> str:
    return "major" if is_major(key=key) else "minor"


def phrase(*, rules: ExchangeRules, kind: PhraseKind, strain: int, key: str, rng: Random,
           source: PlannedPhrase | None = None) -> PlannedPhrase:
    """A phrase of *kind*: its progression and one cell per row; `call`/`echo` read *source* row by row."""
    if kind.inherits:
        assert source is not None and source.windows >= len(kind.rows), f"{kind.name} restates a phrase it was not given"
        degrees = source.degrees[-len(kind.rows):]
    else:
        degrees = rng.choice(kind.progressions)
    cells: list[str] = []
    for index, row in enumerate(kind.rows):
        pool = row.cells
        if not row.carrier:
            cells.append("")
        elif pool in ((CALL_TOKEN,), (ECHO_TOKEN,)):
            assert source is not None and source.cells[index - len(kind.rows)], (
                f"{kind.name} row {index + 1}: the restated phrase carries nothing at this row")
            cells.append(source.cells[index - len(kind.rows)])
        elif pool == (SAME_TOKEN,):
            cells.append(cells[-1])
        else:
            cells.append(rng.choice(pool))
    return PlannedPhrase(kind=kind, strain=strain, key=key, degrees=tuple(degrees), cells=tuple(cells))


def _strain_phrases(*, rules: ExchangeRules, strain: Strain, number: int, home: str, call: PlannedPhrase | None,
                    rng: Random) -> list[PlannedPhrase]:
    mode = mode_of(home)
    goals = (rules.goals[mode][name] for name in (strain.start, strain.goal))
    start_key, goal_key = (home if g.offset == 0 and g.mode == mode else
                           key_above(key=home, interval=g.offset, minor=g.mode == "minor") for g in goals)
    out: list[PlannedPhrase] = []
    for index, token in enumerate(strain.phrases):
        key = goal_key if index == len(strain.phrases) - 1 else start_key
        if token == CALL_TOKEN and call is not None:
            out.append(replace(call, strain=number, key=key))
            continue
        name = rules.calls[rng.randrange(len(rules.calls))] if token == CALL_TOKEN else token
        out.append(phrase(rules=rules, kind=rules.kinds[name], strain=number, key=key, rng=rng))
        call = call or out[-1]
    return out


def draw_phrases(*, rules: ExchangeRules, seed: int, home: str) -> tuple[int, list[PlannedPhrase], Random]:
    rng = Random(seed + _SALT)
    plans = rules.plans[mode_of(home)]
    index = rng.randrange(len(plans))
    phrases: list[PlannedPhrase] = []
    call: PlannedPhrase | None = None
    for number, strain in enumerate(plans[index], start=1):
        phrases += _strain_phrases(rules=rules, strain=strain, number=number, home=home, call=call, rng=rng)
        call = phrases[0]
    return index, phrases, rng


def check_plausible(*, rules: ExchangeRules, phrases: tuple[PlannedPhrase, ...], home: str, window_bars: int,
                    target_bars: int | None = None) -> None:
    """The plan can be written: a tie holds a tone both chords share, carried by one part; the piece ends on V."""
    for p in phrases:
        for i, (row, name) in enumerate(zip(p.kind.rows, p.cells, strict=True)):
            if not name or rules.cells[name].steps[0] is not None:
                continue
            assert i and p.kind.rows[i - 1].carrier == row.carrier, (
                f"{p.kind.name} row {i + 1}: a tie continues the previous row's carrier")
            shared = triad_pcs(key=p.key, root_degree=p.degrees[i - 1]) & triad_pcs(key=p.key, root_degree=p.degrees[i])
            assert shared, f"{p.kind.name} row {i + 1}: degrees {p.degrees[i - 1]}->{p.degrees[i]} share no tone to tie"
    assert phrases[-1].key == home and phrases[-1].degrees[-2:] == (1, 1), "the piece ends holding the home tonic"
    windows = sum(p.windows for p in phrases)
    ceiling = max(BODY_BARS_RANGE[1], target_bars or 0)
    assert BODY_BARS_RANGE[0] * window_bars <= windows <= ceiling * window_bars, (
        f"{rules.slice}: a body of {windows} windows lies outside {BODY_BARS_RANGE[0]}..{ceiling} bars")
