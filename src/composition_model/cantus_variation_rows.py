# Degree convention: 1-based. Duration convention: whole-note units.

"""The cantus variation Form's LADDER and the harmonisation each variation takes (docs/Tier3_Design/partite_genre.md
S2, S11): a given tune stated whole once per variation, each time on its own side, with its own walking line, over
a harmonisation of its own where the tune allows several.

The harmonisations are the tune's own: every skeleton the import's enumerator admits for it
(`subject_dcp_import.admitting_skeletons`) -- each slot's chord holds the tune note at its downbeat, every note is
spellable, and each raised note is licensed where it sounds (`tune_raises`). Scarborough's dorian B natural pins
its bars 7-8 to V i, so it has two. Pure: derived from the brief and the pair wherever a seam needs it (the Form is
a shared singleton); the enumeration is cached by the tune.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from composition_model.cantus_tune import tune_pickup
from subject_generator.subject_dcp_bridge import numeral_root_degree
from subject_generator.subject_dcp_import import admitting_skeletons, import_brief

# The ladder (tune side, the walking line's rhythm, ornamented tune), operator 2026-10-05:
# 1. the tune presented over a quaver walk (its first half alone, "Parsley" bringing the bass in);
# 2. the tune in the bass under a quaver walk;
# 3. the tune over a walk in the ANSWERING, syncopated rhythm (steady semiquavers were "too dense, needs rhythmic
#    variety"; "try syncopation?");
# 4. the tune in the bass under a walk in the answering rhythm STRUCK, every beat striking -- the syncopated walk
#    here repeated variation 3's cell for sixteen bars (Bob 2026-10-06; S12.1);
# 5. the tune ornamented in the bass, its runs in the left hand;
# 6. the tune ornamented on top, the finale he approved ("much better").
LADDER: tuple[tuple[str, str, bool], ...] = (
    ("top", "quaver", False), ("bass", "quaver", False), ("top", "syncopated", False),
    ("bass", "answering", False), ("bass", "quaver", True), ("top", "quaver", True))
# The answering rhythms are drawn per beat of the statement, so a second variation of one would copy the first.
ANSWERING_LEVELS: frozenset[str] = frozenset({"syncopated", "answering"})
assert all(sum(lv == level for _t, lv, _o in LADDER) <= 1 for level in ANSWERING_LEVELS), (
    "the ladder repeats an answering rhythm: its per-beat draw would copy one variation into the next")
_FRAME_KEYS: dict[str, str] = {"minor": "Am", "major": "C"}   # the import's keyless frame


@dataclass(frozen=True)
class Variation:
    """One variation: the tune's side, the walking line's rhythm, whether the tune is ornamented, its skeleton."""
    tune: str
    level: str
    ornament: bool
    skeleton: tuple[str, ...]


@lru_cache(maxsize=None)
def _harmonisations(*, degrees: tuple[int, ...], levels: tuple[int, ...], durations: tuple[Fraction, ...],
                    alteration: tuple[int, ...] | None, mode: str, metre: tuple[int, int], bars: int,
                    harmonic_rhythm: str, pickup: int, prolong: bool) -> tuple[tuple[str, ...], ...]:
    """Every skeleton the tune admits, in a fixed order. The tune ARRIVES on the note before its *pickup*;
    *prolong* lets its harmony stand across a bar line (a tune read from its source, partite_genre.md S13.2)."""
    subject = Subject(degrees=degrees, pitch_levels=levels, durations=durations, alteration=alteration, zones=None,
                      gesture="given tune", home_key=_FRAME_KEYS[mode], metre=metre)
    # The enumeration reads the frame (mode, bars, metre), never a seat, so a tune opening on any degree is
    # enumerated from the search brief's tonic opening (partite_genre.md S13.1).
    brief = import_brief(subject=subject, bars=bars, harmonic_rhythm=harmonic_rhythm, invertible=False,
                         opening_degree=1)  # lawcheck: L029 inert -- the skeleton enumeration reads no seat
    assert brief.home_key == subject.home_key, f"the import frame is {brief.home_key}, the tune spelled in {subject.home_key}"
    found = sorted(admitting_skeletons(subject=subject, brief=brief, harmonic_rhythm=harmonic_rhythm, tune_raises=True,
                                       pickup=pickup, prolong=prolong))
    assert found, f"no harmonisation admits this tune at {bars} bars of {metre}; it cannot be set as given"
    return tuple(found)


def _misfit(*, skeleton: tuple[str, ...], tune: str, last: bool, arrival: int, used: list) -> int:
    """How far a skeleton is from what the variation would like -- a PREFERENCE, never a refusal: unused before
    reused; a bass-led variation closing root-position on the tune's *arrival* degree (its last note before any
    pick-up); the last variation on the tonic."""
    root: int = numeral_root_degree(skeleton[-1])
    return (used.count(skeleton) * 4 + (tune == "bass" and root != arrival) * 2
            + (last and root != 1))


def variations(*, brief: ResolvedBrief, pair: GeneratedSubjectPair) -> tuple[Variation, ...]:
    """Every variation of the ladder with its harmonisation chosen. The variation the piece ENDS on chooses first,
    then the bass-led ones, then the rest, each from a fixed order: a change elsewhere never moves the finale."""
    skeletons: tuple[tuple[str, ...], ...] = _harmonisations(
        degrees=tuple(pair.subject_degrees), levels=tuple(pair.subject_pitch_levels),
        durations=tuple(pair.subject_durations),
        alteration=None if pair.subject_alteration is None else tuple(pair.subject_alteration),
        mode="minor" if brief.home_key.endswith("m") else "major", metre=brief.metre,
        bars=brief.subject_length_bars, harmonic_rhythm=brief.harmonic_rhythm, pickup=tune_pickup(brief),
        # A tune read from its source may hold a chord across a bar line; a pinned row keeps the subject graph, so
        # the published Scarborough and Korobeiniki recompose unchanged (partite_genre.md S13.2).
        prolong=brief.tune is not None)
    arrival: int = pair.subject_degrees[len(pair.subject_degrees) - 1 - tune_pickup(brief)]
    taken: dict[int, tuple[str, ...]] = {}
    for i in sorted(range(len(LADDER)), key=lambda i: (i != len(LADDER) - 1, LADDER[i][0] != "bass", i)):
        used: list[tuple[str, ...]] = list(taken.values())
        taken[i] = min(skeletons, key=lambda s: _misfit(skeleton=s, tune=LADDER[i][0], last=i == len(LADDER) - 1,
                                                        arrival=arrival, used=used))
    return tuple(Variation(tune=t, level=lv, ornament=o, skeleton=taken[i]) for i, (t, lv, o) in enumerate(LADDER))
