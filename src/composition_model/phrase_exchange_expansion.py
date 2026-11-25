"""Budget and draw complete extra phrases before the strains' cadences."""
from random import Random

from composition_model.phrase_exchange_plan import PlannedPhrase, mode_of, phrase
from composition_model.phrase_exchange_records import ExchangeRules
from planner.key_planner import key_above


def expand_phrases(*, rules: ExchangeRules, phrases: list[PlannedPhrase], target_bars: int,
                   windows_per_bar: int, rng: Random) -> list[PlannedPhrase]:
    """Distribute fresh phrases across strains while preserving the planned solo opening and closes."""
    remaining = target_bars - sum(p.windows for p in phrases) // windows_per_bar
    if remaining <= 0:
        return phrases
    kinds = {name: rules.kinds[name] for name in rules.expansion}
    sizes = {name: len(kind.rows) // windows_per_bar for name, kind in kinds.items()}
    assert all(len(kind.rows) == sizes[name] * windows_per_bar for name, kind in kinds.items()), (
        f"{rules.slice}: expansion phrases must occupy whole bars")
    assert 1 in sizes.values(), f"{rules.slice}: a one-bar expansion phrase is required to fill the target"
    closes = [p for i, p in enumerate(phrases)
              if i + 1 == len(phrases) or phrases[i + 1].strain != p.strain]
    added: dict[int, list[PlannedPhrase]] = {p.strain: [] for p in closes}
    while remaining:
        close = min(closes, key=lambda p: (sum(f.windows for f in added[p.strain]), p.strain))
        strain = added[close.strain]
        eligible = [name for name, size in sizes.items() if size <= remaining]
        previous = strain[-1].kind.name if strain else None
        alternatives = [name for name in eligible if name != previous]
        chosen = rng.choice(alternatives or eligible)
        keys = [close.key, *[key_above(key=close.key, interval=offset, minor=(mode == "minor"))
                            for offset, mode in rules.key_shift[mode_of(close.key)].items()]]
        key = rng.choice([key for key in keys if not strain or key != strain[-1].key])
        strain.append(phrase(rules=rules, kind=kinds[chosen], strain=close.strain, key=key, rng=rng))
        remaining -= sizes[chosen]
    return [item for p in phrases for item in ((*added[p.strain], p) if p in closes else (p,))]
