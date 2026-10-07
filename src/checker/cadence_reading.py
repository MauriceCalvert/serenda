# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""How the cadence checks READ a cadence's sound (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6: C1-C3, C5), shared by
``woven_cadence_fidelity`` and ``cadence_spec_fidelity`` so the two never disagree about what "the arrival" is.

**The moments.** A cadence occupies [(bar - bars) * bar_length, bar * bar_length) -- its ``bars`` bars ending with its
1-based resolution ``bar``. The BASS at a time point is the lowest note sounding there; a BASS ATTACK is a time point of
the window (an onset of any note in it) where the lowest sounding note starts. The ARRIVAL is the FIRST bass attack
of the window's final run of bass attacks on one pitch class (a stamp's arrival lies inside its bar -- comma_puntata's
tonic on beat 3 -- so the bar line alone cannot name it; a tonic re-struck an octave lower is still the arrival, not a
second harmony); the PENULTIMATE HARMONY is the bass attack before that run, and its run starts at the earliest of the
consecutive bass attacks before it on the penultimate bass's pitch class (composta's re-struck 5-5 is one harmony).
The RESOLUTION is every note sounding from the arrival to the window's end (Bach's final third often enters after the
bass's arrival).

**The chords**, read through theory primitives from the CadenceSpec alone (``cadence_chords``): before the arrival /
at it -- PAC and IAC V / I, DC V / vi (VI in minor), HC nothing / V, PHRYGIAN iv / V; I's third is ``third_quality``'s,
else the key's mode's. V is the TRUE dominant (``dominant_triad_pcs``: its leading tone whatever the mode).

**The edit chain** (``edit_members``): a planned note may reach its sounding state only through recorded edits, each
taking the note from its ``before`` to its ``after``; the chain's members name why (a cadence's own notes are
thematic: a lift is LIFT_THEMATIC, a clip CLIP_THEMATIC, a FRAGEN cut FRAGEN_CUT_THEMATIC, and a silence edit -- which
the producer never makes on a stamp, ``weave_stamp.as_heard`` -- explains nothing).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.constants import CADENCE_TYPES
from common.domain import CadenceSpec, Note
from common.domain_deviation import DEVIATION_STATUS, Deviation, Lawful
from common.domain_realisation import EditKind, NoteEdit
from theory.grid_harmony import dominant_triad_pcs, natural_scale_pcs, triad_pcs
from theory.harmony_scale import parse_key, scale_pcs

State = tuple[int, Fraction] | None   # a note's (pitch, duration), None where it does not sound
_THEMATIC: dict[EditKind, Deviation | None] = {
    EditKind.LIFT: Deviation.LIFT_THEMATIC, EditKind.CLIP: Deviation.CLIP_THEMATIC,
    EditKind.FRAGEN_CUT: Deviation.FRAGEN_CUT_THEMATIC, EditKind.BREATH_SHORT: Deviation.BREATH_SHORT,
    EditKind.BREATH_DELETE: Deviation.BREATH_DELETE, EditKind.SILENCE_CUT: None, EditKind.SILENCE_DROP: None}


@dataclass(frozen=True)
class Moments:
    """A cadence's ``arrival`` (onset and bass note) and its penultimate harmony (bass note and run start), or None."""
    arrival: Fraction
    arrival_bass: Note
    penult: Note | None
    penult_start: Fraction | None


def sounding(notes: Sequence[Note], t: Fraction) -> list[Note]:
    return [n for n in notes if n.onset <= t < n.onset + n.duration]


def moments(notes: Sequence[Note], lo: Fraction, hi: Fraction) -> Moments | None:
    """The cadence's moments over [*lo*, *hi*) (module docstring), None when no bass is attacked in it."""
    attacks: list[Note] = []
    for t in sorted({n.onset for n in notes if lo <= n.onset < hi}):
        bass: Note = min(sounding(notes, t), key=lambda n: n.pitch)
        attacks += [bass] if bass.onset == t else []
    if not attacks:
        return None
    first: int = len(attacks) - 1
    while first and attacks[first - 1].pitch % 12 == attacks[-1].pitch % 12:  # lawcheck: L028 pitch class, one unit
        first -= 1
    if not first:
        return Moments(attacks[0].onset, attacks[0], None, None)
    penult: Note = attacks[first - 1]
    run: list[Note] = list(attacks[:first])
    while len(run) > 1 and run[-2].pitch % 12 == penult.pitch % 12:  # lawcheck: L028 pitch class, one unit
        run.pop()
    return Moments(attacks[first].onset, attacks[first], penult, run[-1].onset)


def resolution(notes: Sequence[Note], m: Moments, hi: Fraction) -> list[Note]:
    """Every note sounding from the arrival to the window's end *hi* (module docstring)."""
    return [n for n in notes if n.onset < hi and m.arrival < n.onset + n.duration]


def with_mode(key: str, quality: str) -> str:
    """*key*'s root in the mode *quality* ("major" | "minor")."""
    assert quality in ("major", "minor"), f"a third quality is major or minor, got {quality!r}"
    root: str = key[:-1] if parse_key(key=key)[1] == "minor" else key
    return root + ("m" if quality == "minor" else "")


def tonic_triad(spec: CadenceSpec) -> frozenset[int]:
    return triad_pcs(with_mode(spec.local_key, spec.third_quality or parse_key(key=spec.local_key)[1]), 1)


def leading_pc(key: str) -> int:
    root, mode = parse_key(key=key)
    return scale_pcs(root, mode)[6]


def cadence_chords(spec: CadenceSpec) -> tuple[frozenset[int] | None, frozenset[int]]:
    """The type's chord before the arrival (None: unconstrained) and at it (module docstring)."""
    assert spec.cadence_type in CADENCE_TYPES, f"cadence type {spec.cadence_type!r} is none of {sorted(CADENCE_TYPES)}"
    v: frozenset[int] = dominant_triad_pcs(spec.local_key)
    table: dict[str, tuple[frozenset[int] | None, frozenset[int]]] = {
        "PAC": (v, tonic_triad(spec)), "IAC": (v, tonic_triad(spec)), "DC": (v, triad_pcs(spec.local_key, 6)),
        "HC": (None, v), "PHRYGIAN": (triad_pcs(with_mode(spec.local_key, "minor"), 4), v)}
    return table[spec.cadence_type]


def bass_degree_pcs(key: str) -> dict[str, int]:
    """The bass pitch classes the types name: 1, 5, 6 of *key*'s natural scale and the parallel minor's b6."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    return {"1": pcs[0], "5": pcs[4], "6": pcs[5], "b6": natural_scale_pcs(key=with_mode(key, "minor"))[5]}


def where(onset: Fraction, bar: Fraction) -> str:
    """*onset* as its 1-based bar and the offset into it."""
    return f"bar {onset // bar + 1} +{onset % bar}"


def note_breach(inp: FidelityInput, *, fact: str, bar: int, key: tuple[int, Fraction], want: State,
                sounding: Sequence[Note], thematic: bool) -> FidelityBreach | None:
    """The breach of a planned note *want* at *key* against what sounds there (the note matching *want*, else the
    first), explained only by a recorded edit chain: none when every member of it is lawful."""
    now: State = next(((n.pitch, n.duration) for n in sounding if (n.pitch, n.duration) == want),
                      None if not sounding else (sounding[0].pitch, sounding[0].duration))
    if now == want:
        return None
    chain: list[Deviation | None] | None = edit_members(inp.edits, key, want, now, thematic)
    member: Deviation | None = None if chain is None or None in chain else next(
        (m for m in chain if not isinstance(DEVIATION_STATUS[m], Lawful)), chain[0])
    return classify(fact=fact, bar=bar, part=key[0], detail=f"{where(key[1], inp.bar)}: planned (pitch, duration) "
                    f"{want}, sounds {now}", member=member)


def edit_members(edits: Sequence[NoteEdit], key: tuple[int, Fraction], start: State, end: State,
                 thematic: bool) -> list[Deviation | None] | None:
    """The members of the recorded edit chain taking the note at *key* from *start* to *end* (module docstring), or
    None when no recorded chain does."""
    chain: list[Deviation | None] = []
    state: State = start
    left: list[NoteEdit] = [e for e in edits if (e.voice, e.onset) == key]
    while state != end:
        step: NoteEdit | None = next((e for e in left if e.before == state), None)
        if step is None:
            return None
        left.remove(step)
        chain.append(_THEMATIC[step.kind] if thematic else Deviation(step.kind.value))
        state = step.after
    return chain
