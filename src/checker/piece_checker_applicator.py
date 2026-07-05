"""The simultaneous-pair applicator (Strasheela ForSimultaneousPairs,
docs/Tier3_Design/strasheela.md S2.3): one place that selects which
voice pairs and which common offsets a vertical rule sees. Split out of
piece_checker (M008); re-exported from checker.piece_checker.
"""

from collections.abc import Callable
from fractions import Fraction

from common.domain import Note

from checker.piece_checker_faults import PieceFault, VerticalPair
from checker.piece_checker_timeline import _sounding_walk


def _all_voice_pairs(voices: list[int]) -> list[tuple[int, int]]:
    """Every unordered voice pair once, higher voice canonical-first
    (Strasheela PosX>PosY de-dup, ScoreMapping.oz:997)."""
    return [
        (voices[i], vb)
        for i in range(len(voices))
        for vb in voices[i + 1:]
    ]


def _adjacent_voice_pairs(voices: list[int]) -> list[tuple[int, int]]:
    """Index-adjacent voice pairs only -- the spacing ceiling is a
    neighbouring-voice contract, not an all-pairs one."""
    return list(zip(voices, voices[1:]))


def _verticals_for_pair(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[VerticalPair]:
    """The common-offset walk for one voice pair (D013): every offset
    where both voices sound, in time order. The single locus of the
    sustain-aware sampling -- `find_pair_parallels` (the at-source
    generator authority) and `for_simultaneous_pairs` (the checker
    applicator) both consume it, so neither can drift back to attack-only
    sampling independently."""
    # One merged walk yields the common offsets AND the sounding notes
    # together (the old form recomputed `_note_sounding_at` here for offsets
    # `_pair_common_offsets` had already probed): O(n), not O(n2), and
    # byte-identical -- same offsets, same notes, same order.
    attacks: list[Fraction] = sorted(
        {n.onset for n in a_notes} | {n.onset for n in b_notes}
    )
    a_sound: list[Note | None] = _sounding_walk(vnotes=a_notes, positions=attacks)
    b_sound: list[Note | None] = _sounding_walk(vnotes=b_notes, positions=attacks)
    verticals: list[VerticalPair] = []
    for t, na, nb in zip(attacks, a_sound, b_sound):
        if na is None or nb is None:
            continue
        verticals.append(VerticalPair(va=va, vb=vb, t=t, na=na, nb=nb))
    return verticals


def for_simultaneous_pairs(
    by_voice: dict[int, list[Note]],
    rule: Callable[[list[VerticalPair]], list[PieceFault]],
    pair_selector: Callable[[list[int]], list[tuple[int, int]]] = _all_voice_pairs,
) -> list[PieceFault]:
    """Apply `rule` once per voice pair, handing it that pair's sequence
    of common-offset verticals (docs/Tier3_Design/strasheela.md S2.3).

    The Strasheela `ForSimultaneousPairs` interface (context-selector,
    rule): the context selection -- which voice pairs (`pair_selector`),
    which common offsets, what is sounding there, higher-voice-canonical-
    first -- lives HERE, in exactly one place (A007, D013). Each vertical
    rule shrinks to its body: a per-offset test (spacing), a consecutive-
    vertical test (parallels), or a fold with run state (crossing).
    `_pair_common_offsets` / `_note_sounding_at` are the internals of this
    primitive and are not called from rule bodies."""
    voices: list[int] = sorted(by_voice.keys())
    faults: list[PieceFault] = []
    for va, vb in pair_selector(voices):
        verticals: list[VerticalPair] = _verticals_for_pair(
            va=va, vb=vb, a_notes=by_voice[va], b_notes=by_voice[vb],
        )
        faults.extend(rule(verticals))
    return faults
