"""A varied statement's candidate stream (`weave.weaver_station.statement_candidates`; toccata_implement.md S4c item 0
and its remedy (a)): the best-ranked variants that pass the complex's own screen (`variant_feasible`: clean, or clean
under the plain complex's repair, S4ff), at most
`_VARIANTS_OFFERED`, in their rank, each tagged with its rank and seated at the STATION's own level only, then the
plain complex. REJECT: a variant the screen refuses, a fifth screen-clean variant, a variant at a substitute level, a
variant after a plain candidate, a variant's tag out of rank."""
from dataclasses import replace
from fractions import Fraction
from itertools import islice

from common.domain import EntrySpec
from weave.weave_complex import example_a
from weave.weave_entry import block_warnings, level_feasible, variant_feasible
from weave.weave_line import relevelled
from weave.weaver_key import level_for_key
from weave.weaver_station import _VARIANTS_OFFERED, VARIED_TAG, _statement, statement_candidates

_CX = example_a()
_PLAIN = tuple(ln.pitch_levels for ln in _CX.lines)
_S, _CS1, _CS2 = _PLAIN
_VARIANTS = (((0, 5, 3, 7, 5, 4, 3, 1), _CS1, _CS2), (_S, (0, 1, 2, 3, 2, 1, 0), _CS2),
             ((0, 5, 3, 7, 5, 4, 2, 2), _CS1, _CS2), (_S, (0, 1, 2, 3, 2, 3, 2), _CS2),
             (_S, _CS1, (0, -3, -2, -3)), ((0, 4, 3, 7, 5, 4, 3, 2), _CS1, _CS2),
             (_S, (0, 2, 2, 3, 2, 1, 2), _CS2), (_S, _CS1, (0, -1, -2, -1)))
_ENTRY = EntrySpec(bar=4, local_key="Am", lead_voice=0, treatment="statement", register={}, delay=None, entry_bars=1,
                   octaves={}, varied=_VARIANTS)
_TAKE: int = 3000


def _coords(entry: EntrySpec) -> list[tuple]:
    return [c for _b, c in islice(statement_candidates(cx=_CX, entry=entry, onset=Fraction(3), used=frozenset(),
                                                       last={}), _TAKE)]


def check_only_the_best_ranked_screen_clean_variants_come_first_at_the_station_level_then_the_plain() -> None:
    want = level_for_key(_CX.key, _ENTRY.local_key)
    complexes = {k: replace(_CX, lines=tuple(relevelled(ln, lv) for ln, lv in zip(_CX.lines, v)))
                 for k, v in enumerate(_VARIANTS)}
    clean = [k for k, c in complexes.items() if variant_feasible(c, _CX, want)]
    # Offered: the clean variants whose FIRST DEPLOYED statement carries the fewest warnings, then by rank (S4s.1).
    firsts = {k: next(_statement(cx=complexes[k], entry=_ENTRY, onset=Fraction(3), used=frozenset(), last={},
                                 tag=(VARIED_TAG, k)), None) for k in clean}
    best = sorted((k for k in clean if firsts[k] is not None),
                  key=lambda k: (block_warnings(firsts[k][0], complexes[k]), k))[:_VARIANTS_OFFERED]
    coords = _coords(_ENTRY)
    tags = [c[-1] if VARIED_TAG in c else None for c in coords]
    ranks = list(dict.fromkeys(t for t in tags if t is not None))
    assert set(ranks) <= set(best), "a screen-refused, a warning-heavier or a fifth clean variant was offered"
    assert ranks == [k for k in best if k in ranks] and all(c[1] == want for c in coords if VARIED_TAG in c)
    first_plain = tags.index(None) if None in tags else len(tags)
    assert all(t is None for t in tags[first_plain:]), "no variant after a plain candidate"
    assert None in tags, "the plain complex follows the variants"


def check_a_plain_entry_yields_no_varied_coordinate() -> None:
    assert not any(VARIED_TAG in c for c in _coords(replace(_ENTRY, varied=None)))


def check_a_variant_passing_only_by_a_repair_of_its_own_is_refused() -> None:
    """toccata_implement.md S4ff (Dm/1000 b17, D/1010 b23): a variant the old screen admitted only through a one-note
    repair of its own -- which sounds as an unjustified chromatic note in its line -- is refused, unless the plain
    complex needs that same repair (REJECT)."""
    want = level_for_key(_CX.key, _ENTRY.local_key)
    complexes = [replace(_CX, lines=tuple(relevelled(ln, lv) for ln, lv in zip(_CX.lines, v))) for v in _VARIANTS]
    own_repair = [k for k, c in enumerate(complexes) if level_feasible(c, want) and not variant_feasible(c, _CX, want)]
    assert own_repair, "the fixture holds a variant clean only by a repair of its own"
    tags = {c[-1] for c in _coords(_ENTRY) if VARIED_TAG in c}
    assert not tags & set(own_repair), "a variant passing only by its own repair was offered"
