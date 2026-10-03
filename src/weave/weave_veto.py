"""The woven path's FUSION and COLLISION veto (stage M4, `output/nvoice_parts/m4/design.md` revision 2;
nvoice_parts.md S5.3's woven row): the weave search's gate refuses a block, and the final gate a surface, on which a
vetoed pair of players fuses (a run of fused bars past the formation's `fusion_max_bars`) or collides (two attacks
running in unison, or a unison held past `collision_max_beats`). The predicate is the checker's own ruler core
(`checker.part_fusion_ruler.fusion_hits`, `checker.part_collision_ruler.collision_report` over
`checker.part_slices.slice_table` with `_pair_relations.yaml`), so the weave and the final gate read one definition
(L017). Hard, never weighted: a vetoed candidate is removed.

The PAIR SELECTOR is the formation's shared-home pairs (`Formation.shared_home_pairs`): two players a formation places
in one home are the planned crossers. Every shipped formation has no home group, so the veto is inert on every shipped
piece; T1d widens the selector (the planned co-run pair) without touching the host or the predicate. Kept beside the
pair gate (`weave.weave_gate`), never inside it: that gate is the canons' too, and they must stay byte-identical.

A third hit on the same pairs (T1d.2b, output/nvoice_parts/t2/T2.md): a STRONG-BEAT STRIKE -- one part attacks, on
the bar or (in an even metre) the half bar, the exact pitch the other part is sounding. Bob refused the trio sonata
for it twice ("the flutes collide on the downbeat, over and over"); the collision ruler admits it as a unison of a
beat or less. Bach's trio trebles (BWV 1039, 1079; `tools/t2_treble_strikes.py`) strike onto each other's pitch on a
strong beat 0-2.1 times per 10 bars (median about 0.5), ours 1.8-8.8: rare enough to forbid outright, so it is
a hard veto with no bound to tune.

A fourth (T1d.2c, output/nvoice_parts/t2/T2.md), on EVERY pair of sounding parts, not only the vetoed ones: an
OCTAVE SHADOW -- `_SHADOW_LINKS` consecutive links of the checker's W4 beat-octave class
(`checker.piece_checker_beat_octaves.find_pair_beat_octaves`, one predicate, L017): one part doubling another at the
octave through three beats while moving. Bob named it ("both pauses lose a whole part to doubling": a flute shadowing
the cello two octaves up through bars 19-20 of trio seed 5); Bach's trio sonatas (BWV 1039, 1079: 789 bars) never
chain two links in any pair. It reads every pair because the doubling a treble pair's seating leaves lands on the
bass; it runs only where the veto runs (a formation with a shared home), so every shipped formation stays
byte-identical. The flutes' HUDDLE Bob also names (a unison or a second at three consecutive subdivisions) is NOT a
hit here: as a veto it refused whole subjects, because the rub is in the trio's material -- two lines of an
octave-invertible complex seated around one shared home -- and its cure is the material's selection (T2.md,
T1d.2d).

The FUSION hit, like the shadow, reads EVERY pair where the veto runs (T1d.2h, 2026-10-02): a sustained fusion between
a shared-home part and the foundation (the organ trio's manual II shadowing the pedal in sixths for three bars,
seed 3 bars 17-19 -- the checker's own `part_fusion`, and Bob: "a solo over a thickened bass") passed the search
because only the shared-home pair was vetoed. Bach's trio sonatas sustain a fusion 0.41 times per 100 bars.

And ACCENTED OCTAVES, on every pair (T1d.2j, output/nvoice_parts/t2/design_t1d2j.md): `_ACCENT_CHAIN` successive
points a half bar apart (a bar in an odd metre), on ANY beat of the half bar, at which the pair sounds one pitch class
at different pitches and has moved since the last point -- Bob's "doubles the first an octave below on strong beats",
and the pedal striking a manual's note an octave down on beats 2 and 4. The beat-level shadow cannot see it (the
points are a half bar apart). Bach's trio sonatas never chain three at any beat phase, between any pair; his organ
trios at most 0.26 per 10 bars on the accents and 0.83 off them (4 of 27 movements). Read on the accents alone
(revision a), the search moved the octaves onto beats 2 and 4 (organ seed 5, bars 31-34), so every beat phase is
read. Eighth phases are not: Bach's trio sonatas chain three there (up to 0.44 per 10 bars).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from checker.part_collision_ruler import collision_report
from checker.part_fusion_ruler import fusion_hits
from checker.part_slices import slice_table
from checker.piece_checker_beat_octaves import find_pair_beat_octaves
from common.domain import Note, Scoring
from common.pair_relations_load import PairRelations, load_pair_relations
from playability.playability_hand_reach import ReachBody, reach_bodies, reach_faults
from theory.metre import bar_length, beat_length


@dataclass(frozen=True)
class WeaveVeto:
    """The vetoed pairs (part indices), the formation's two bounds, and the pair relations the fusion and collision
    rulers read -- loaded once with the veto, never once per gated window (the weave search gates ~20000)."""
    pairs: tuple[tuple[int, int], ...]
    fusion_max_bars: int
    collision_max_beats: int
    relations: PairRelations
    # The hand-spanned bodies (playability_hand_reach): a moment one player's two hands cannot hold is refused. Empty
    # for every formation whose bodies state no hand_span.
    reach: tuple[ReachBody, ...] = ()

    def __post_init__(self) -> None:
        assert all(a != b for a, b in self.pairs) and self.fusion_max_bars >= 1 and self.collision_max_beats >= 1, (
            f"weave veto {self}: a pair is two parts, and each bound is at least one (the formation's)")


def weave_veto(scoring: Scoring) -> WeaveVeto | None:
    """The scoring's woven veto (module docstring); None for a scoring with no formation (a test complex)."""
    formation = scoring.formation
    if formation is None:
        return None
    return WeaveVeto(pairs=formation.shared_home_pairs(), fusion_max_bars=formation.fusion_max_bars,
                     collision_max_beats=formation.collision_max_beats, relations=load_pair_relations(),
                     reach=reach_bodies(scoring))


def veto_faults(*, notes: list[Note], metre: tuple[int, int], veto: WeaveVeto | None) -> tuple:
    """The veto's hits over *notes* (empty == admissible): fusion and the octave shadow on EVERY pair of the parts
    present, collision and the strong-beat strike on *veto*'s own pairs (module docstring). None where the formation
    vetoes no pair (every shipped formation). A HAND-SPANNED body's unholdable moments are hits whatever the pairs
    (playability_hand_reach.reach_faults; empty for every formation stating no hand_span, so those stay as they were)."""
    if veto is None or not notes:
        return ()
    reach: tuple = reach_faults(notes=notes, bodies=veto.reach) if veto.reach else ()
    if not veto.pairs:
        return reach
    present = {n.voice for n in notes}
    pairs = [p for p in veto.pairs if set(p) <= present]
    bar = bar_length(metre=metre)
    lines = tuple(bar * i for i in range(int(max(n.onset for n in notes) // bar) + 2))
    table = slice_table(notes=notes, bar_lines=lines)
    relations = veto.relations
    collided = collision_report(table, pairs, relations, (beat_length(metre=metre),) * (len(lines) - 1),
                                veto.collision_max_beats, ()).hits if pairs else ()
    every = list(combinations(sorted(present), 2))
    return (*reach, *fusion_hits(table, every, relations, veto.fusion_max_bars), *collided,
            *strong_strikes(notes=notes, metre=metre, pairs=pairs), *octave_shadows(notes=notes, metre=metre),
            *accent_octaves(notes=notes, metre=metre))


def strong_strikes(*, notes: list[Note], metre: tuple[int, int], pairs: list[tuple[int, int]]) -> tuple:
    """(onset, striking part, sounding part, pitch) for every attack on a strong beat -- the bar, or the half bar in
    an even metre -- of the exact pitch the pair's other part is sounding at that moment (module docstring)."""
    bar = bar_length(metre=metre)
    strong = (Fraction(0), bar / 2) if metre[0] % 2 == 0 else (Fraction(0),)  # lawcheck: L028 the half bar is the bar halved
    hits: list[tuple] = []
    for a, b in pairs:
        for striker, other in ((a, b), (b, a)):
            hits += [(n.onset, striker, other, n.pitch) for n in notes
                     if n.voice == striker and n.onset % bar in strong
                     and any(m.voice == other and m.pitch == n.pitch and m.onset <= n.onset < m.onset + m.duration
                             for m in notes)]
    return tuple(hits)


# An octave shadow (module docstring): this many consecutive W4 links (three beats in moving octaves; Bach never).
# Accented octaves (module docstring): this many successive half-bar accents in moving octaves (Bach's trio never).
_ACCENT_CHAIN: int = 3
_SHADOW_LINKS: int = 2


def _by_voice(notes: list[Note], voice: int) -> list[Note]:
    return sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)


def octave_shadows(*, notes: list[Note], metre: tuple[int, int]) -> tuple:
    """(chain start, part, part) for every chain of `_SHADOW_LINKS` consecutive W4 beat-octave links on any pair of
    the parts present (module docstring)."""
    beat = beat_length(metre=metre)
    hits: list[tuple] = []
    for a, b in combinations(sorted({n.voice for n in notes}), 2):
        onsets = sorted(f.onset for f in find_pair_beat_octaves(_by_voice(notes, a), _by_voice(notes, b),
                                                                metre=metre, va=a, vb=b))
        chain: list[Fraction] = []
        for t in onsets:
            chain = chain + [t] if chain and t - chain[-1] == beat else [t]
            if len(chain) == _SHADOW_LINKS:
                hits.append((chain[0] - beat, a, b))
    return tuple(hits)


def _sounding_pitch(line: list[Note], t: Fraction) -> int | None:
    return next((n.pitch for n in line if n.onset <= t < n.onset + n.duration), None)


def _octave_chains(line_a: list[Note], line_b: list[Note], points: list[Fraction]) -> list[Fraction]:
    """The first point of every chain of `_ACCENT_CHAIN` successive ``points`` at which the two lines sound one pitch
    class at different pitches, the pair having moved since the previous point."""
    starts: list[Fraction] = []
    chain: list[Fraction] = []
    prev: tuple[int | None, int | None] = (None, None)
    for t in points:
        pair = (_sounding_pitch(line_a, t), _sounding_pitch(line_b, t))
        octave = (None not in pair and pair[0] != pair[1] and pair != prev
                  and (pair[0] - pair[1]) % 12 == 0)  # lawcheck: L028 pitch-class identity
        chain = chain + [t] if octave else []
        if len(chain) == _ACCENT_CHAIN:
            starts.append(chain[0])
        prev = pair
    return starts


def accent_octaves(*, notes: list[Note], metre: tuple[int, int]) -> tuple:
    """(chain start, part, part) for every chain of `_ACCENT_CHAIN` points a half bar apart (a bar in an odd metre), on
    ANY beat of the half bar, at which a pair of the parts present sounds one pitch class at different pitches, having
    moved since the previous point (module docstring)."""
    bar, beat = bar_length(metre=metre), beat_length(metre=metre)
    step = bar / 2 if metre[0] % 2 == 0 else bar  # lawcheck: L028 the half bar is the bar halved
    first, last = min(n.onset for n in notes), max(n.onset + n.duration for n in notes)
    ks = range(int(first // step), int(last // step) + 1)
    phases = [beat * j for j in range(int(step / beat))]  # lawcheck: L028 the beats of one half bar
    hits: list[tuple] = []
    for a, b in combinations(sorted({n.voice for n in notes}), 2):
        line_a, line_b = _by_voice(notes, a), _by_voice(notes, b)
        for phase in phases:
            points = [phase + step * k for k in ks]  # lawcheck: L028 successive half-bar points
            hits += [(t, a, b) for t in _octave_chains(line_a, line_b, points)]
    return tuple(sorted(hits))
