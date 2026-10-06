# Degree convention: 1-based. Duration convention: whole-note units.

"""The cantus variation's BEAT-RATE harmonisation of its tune (docs/Tier3_Design/partite_genre.md S14).

A variation's skeleton is one chord per BAR (the import's: each bar's chord holds the tune note at its downbeat).
Scarborough moves through notes outside that chord on its later beats ('rose-ma-ry', 'Pars-ley'), so every line set
against the tune had to fight its own plan there: a bass forced onto the bar's chord ground against the tune's
passing note, a tie held over the beat clashed, and each patch surfaced the next class (Bob and the operator,
2026-10-05: "i smell whack-a-mole"). The cure is at the plan: every BEAT's chord holds the tune's own note.

- A beat whose tune note is in the bar's chord keeps it.
- A beat whose tune note is not takes a triad that holds it: the next bar's chord if it does (the harmony moving
  ahead with the melody), else the one sharing most tones with the bar's chord (a neighbour chord), else the lowest
  degree. Never a diminished triad.
- A RAISED tune note keeps the bar's chord: the import chose that chord to license the raise (the checker's warrant,
  `subject_dcp_import_level.keeps_tune_raises`), and a diatonic triad would spell it natural.
- A BASS-led variation whose tune ENDS on the dominant, held past a beat over the tonic, ends on a CADENTIAL
  SIX-FOUR: the held note's first beat keeps the bar's I, its later beats take V. The section half-closes into the
  next variation's tonic instead of standing a whole bar on a six-four (Bob 2026-10-06, "every section ends on the
  tune's own A": Scarborough's bars 16, 32 and 40; S12.2).

The appended close's harmony is the cadence's own (`canon.canon_grid_infer.close_protos`).
"""
from dataclasses import replace
from fractions import Fraction

from canon.canon_grid_infer import close_protos
from common.domain import CadenceSpec, GeneratedSubjectPair, HarmonicGrid
from counterpoint.gesture_close import triad_degrees
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import resolve_protos
from subject_generator.subject_dcp_bridge import numeral_root_degree

_DOMINANT: str = "V"
# The diminished triads a beat never takes: the supertonic in minor, the leading-tone triad in major.
_DIMINISHED: dict[str, int] = {"minor": 2, "major": 7}
_DOMINANT_ROOT: int = 5
_TONIC_ROOT: int = 1
_SEVENTH: int = 7


def _holds(*, root: int, tune: int, mode: str) -> bool:
    """Whether the triad on *root* holds the tune's NATURAL *tune* degree as it will sound: in minor the dominant
    is spelled major (`resolve_protos`), so its third is the RAISED seventh and never holds the tune's natural one
    (a tune C under an A-major chord in D minor -- the clash the beat grid exists to prevent)."""
    return tune in triad_degrees(root) and not (mode == "minor" and root == _DOMINANT_ROOT and tune == _SEVENTH)


def _beat_root(*, tune: int, raised: bool, bar: int, nxt: int | None, mode: str) -> int:
    """The root of the beat's triad: the bar's (*bar*) where it holds the *tune* degree or the note is raised, else
    the next bar's (*nxt*), else the triad sharing most tones with the bar's, else the lowest degree."""
    if raised or _holds(root=bar, tune=tune, mode=mode):
        return bar
    holding: list[int] = [r for r in range(1, 8) if _holds(root=r, tune=tune, mode=mode) and r != _DIMINISHED[mode]]
    if nxt in holding:
        return nxt
    return min(holding, key=lambda r: (-len(triad_degrees(r) & triad_degrees(bar)), r))


def _six_four_resolves(*, bass_led: bool, tune: int, bar_root: int, last: bool, after_onset: bool) -> bool:
    """Whether a beat is the V of a cadential six-four: a bass-led variation's last tune note, the dominant held over
    the tonic, on a beat after its onset."""
    return bass_led and last and after_onset and tune == _DOMINANT_ROOT and bar_root == _TONIC_ROOT


def beat_grid(*, pair: GeneratedSubjectPair, skeletons: tuple[tuple[str, ...], ...], bass_led: tuple[bool, ...],
              key: str, metre: tuple[int, int], cadences: list[CadenceSpec], total: Fraction,
              pickup: int = 0) -> HarmonicGrid:
    """The piece's grid: each variation's tune harmonised beat by beat over its skeleton, then the close's.
    *bass_led* says, per variation, whether the tune is in the bass. *pickup* is how many of the tune's last notes
    are the next statement's pick-up (partite_genre.md S13): the tune ARRIVES on the note before them, and the last
    variation, which sounds no pick-up, holds that note to its end."""
    assert len(bass_led) == len(skeletons), f"{len(skeletons)} skeletons but {len(bass_led)} tune sides"
    beat: Fraction = Fraction(1, metre[1])
    bar: Fraction = Fraction(*metre)
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    starts: list[Fraction] = [sum(pair.subject_durations[:i], Fraction(0)) for i in range(len(pair.subject_durations))]
    alteration: list[int] = list(pair.subject_alteration or [0] * len(pair.subject_degrees))
    mode: str = "minor" if key.endswith("m") else "major"
    arrival: int = len(starts) - 1 - pickup
    protos: list[Proto] = []
    for k, skeleton in enumerate(skeletons):
        for b in range(int(span / beat)):  # lawcheck: L028 time over time, a same-unit conversion
            t: Fraction = beat * b
            i: int = max(j for j, s in enumerate(starts) if s <= t)
            if k == len(skeletons) - 1:
                i = min(i, arrival)
            at: int = int(t // bar)  # lawcheck: L028 the bar index a time falls in, a same-unit coordinate conversion
            numeral: str = skeleton[at]
            root: int = _beat_root(tune=pair.subject_degrees[i], raised=alteration[i] > 0,
                                   bar=numeral_root_degree(numeral), mode=mode,
                                   nxt=numeral_root_degree(skeleton[at + 1]) if at + 1 < len(skeleton) else None)
            if _six_four_resolves(bass_led=bass_led[k], tune=pair.subject_degrees[i], last=i == arrival,
                                  bar_root=numeral_root_degree(numeral), after_onset=t > starts[i]):
                root, numeral = _DOMINANT_ROOT, _DOMINANT
            dominant: bool = root == numeral_root_degree(numeral) and numeral == _DOMINANT
            if protos and protos[-1].end == span * k + t and (protos[-1].root_degree, protos[-1].force_dominant) == (
                    root, dominant):
                protos[-1] = replace(protos[-1], end=span * k + t + beat)   # one chord held: one slot
                continue
            protos.append(Proto(start=span * k + t, end=span * k + t + beat, local_key=key, root_degree=root,
                                force_dominant=dominant, secondary_target=None, numeral_override=None,
                                is_dominant_prep=False))
    body_end: Fraction = span * len(skeletons)
    protos += close_protos(cadences=cadences, body_end=body_end, total=total, metre=metre)
    return HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))
