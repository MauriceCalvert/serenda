# Degree convention: 1-based. Duration convention: whole-note units.

"""The ORNAMENTED tune (docs/Tier3_Design/partite_genre.md S5, S12): the tune diminished into quavers, every tune
note kept on its own onset, its span filled -- and on a held note, Bach's coloratura RUN.

THE FILL. Bach's written-out ornamented repeats (BWV 989's aria, bars 5-8 and 17-24) keep each plain note's pitch
inside its span 96% of the time. Every tune note sounds on its onset; each later BEAT inside its span takes the tone
of the beat's chord nearest the note before, and each off-beat quaver passes or turns between the beat tones around
it.

THE RUN (operator 2026-10-05: "a 1/16th, 4 1/32nds in the middle finishing with 2 16ths, with bass supporting the 1st
and last/penultimate 1/16th"). canonical.db: 120 such runs in 37 works; 62 start on a beat's LAST semiquaver, so
the run is a semiquaver pick-up, four 32nds on the beat, two semiquavers, landing on the next beat; the commonest
support (40) strikes with the beat, the half beat and the landing -- the walking bass's own attacks. Its two
commonest contours are down-up-up-up-up-down-down (17) and down-up-down-down-down-up-down (16): written here
literally, they land a third above or below the beat's tone, and the run takes the one whose landing is a tone of
the next beat's chord. Once per held tune note, on its first interior beat. Deterministic: no draw.
"""
from collections.abc import Callable
from fractions import Fraction

from canon.canon_free_neighbours import nearest_pos
from composition_model.cantus_fill import off_beats
from common.constants import CHROMATIC_RAISE_SEMITONES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid
from register.skeleton import key_pos_midi
from theory.grid_harmony import slot_at
from theory.grid_harmony_spelling import spell_line
from weave.weave_note import Placed

QUAVER: Fraction = Fraction(1, 8)
_SEMI: Fraction = Fraction(1, 16)
_DEMI: Fraction = Fraction(1, 32)
_REACH: int = 3   # diatonic steps a beat tone may move from the note before
# Bach's two commonest run contours as positions from the beat's tone: [pick-up, four 32nds, two 16ths], landing.
_RUNS: tuple[tuple[tuple[int, ...], int], ...] = (((1, 0, 1, 2, 3, 4, 3), 2), ((1, 0, 1, 0, -1, -2, -1), -2))
_RUN_DURATIONS: tuple[Fraction, ...] = (_SEMI, _DEMI, _DEMI, _DEMI, _DEMI, _SEMI, _SEMI)


def _beat_tone(*, prev: int, pcs: frozenset[int], pm: Callable[[int], int],
               allowed: Callable[[int], bool]) -> int:
    """The chord tone nearest *prev*, moving where it can; upward on a tie."""
    near: list[int] = [q for q in range(prev - _REACH, prev + _REACH + 1) if pm(q) % 12 in pcs and allowed(q)]  # lawcheck: L028 pitch-class fold
    assert near, f"no tone of the chord {sorted(pcs)} lies within {_REACH} steps of position {prev}"
    return min(near, key=lambda q: (q == prev, abs(q - prev), -q))


def _fillable(note: Placed) -> bool:
    """Whether the fill diminishes *note*: a whole number of quavers. Anything else -- a semiquaver, a dotted quaver
    -- is figuration already and stands as written (partite_genre.md S13.5)."""
    return (note.duration / QUAVER).denominator == 1  # lawcheck: L028 time over time, a same-unit count


def _quavers(*, tune: list[Placed], grid: HarmonicGrid, beat: Fraction, bar: Fraction, pm: Callable[[int], int],
             playable: Callable[[Fraction, int], bool]
             ) -> tuple[list[Fraction], list[int], list[bool], list[Fraction]]:
    """The plain quaver fill: onsets, positions, which events are the tune's own notes, and each event's length (a
    quaver, or a figured tune note's own)."""
    onsets: list[Fraction] = []
    pos: list[int | None] = []
    lengths: list[Fraction] = []
    contexts: list[tuple] = []
    for n, note in enumerate(tune):
        count: int = int(note.duration / QUAVER) if _fillable(note) else 1  # lawcheck: L028 time over time, a count
        assert not _fillable(note) or (note.onset / QUAVER).denominator == 1, (  # lawcheck: L028 time over time
            f"a tune note of {note.duration} at {note.onset} starts off the quaver grid the ornament fills; a plain "
            f"note's span is filled in quavers from its onset -- the tune must seat it on a quaver")
        onsets += [note.onset + QUAVER * i for i in range(count)]
        pos += [nearest_pos(pm=pm, midi=note.pitch)] + [None] * (count - 1)
        lengths += [QUAVER] * count if _fillable(note) else [note.duration]
        after: int | None = tune[n + 1].pitch if n + 1 < len(tune) else None
        contexts += [(note.pitch, note.duration, after, i) for i in range(count)]
    own: list[bool] = [p is not None for p in pos]
    last: int = pos[0]
    for i, onset in enumerate(onsets):
        if pos[i] is None and onset % beat == 0:  # lawcheck: L028 time over time, a same-unit coordinate test
            pos[i] = _beat_tone(prev=last, pcs=slot_at(grid=grid, onset=onset).chord_pcs, pm=pm,
                                allowed=lambda position: playable(onset, position))
        last = pos[i] if pos[i] is not None else last
    off_beats(pos=pos, onsets=onsets, contexts=contexts, bar=bar, playable=playable)
    return onsets, pos, own, lengths


def _run_at(*, i: int, onsets: list[Fraction], pos: list[int], own: list[bool], grid: HarmonicGrid,
            pm: Callable[[int], int], playable: Callable[[Fraction, int], bool]) -> tuple[tuple[int, ...], int] | None:
    """The run on quaver *i* (a beat tone inside a held tune note), or None where it cannot sit: its pick-up and its
    two semiquavers need free quavers around it, and its landing a tone of the next beat's chord that is free to
    take (or is the tune's own next note)."""
    if i < 1 or i + 2 >= len(pos) or own[i] or own[i - 1] or own[i + 1]:
        return None
    pcs: frozenset[int] = slot_at(grid=grid, onset=onsets[i + 2]).chord_pcs
    for shape, landing in _RUNS:
        target: int = pos[i] + landing
        pitches = tuple(pos[i] + step for step in shape)
        attacks = (onsets[i] - _SEMI + sum(_RUN_DURATIONS[:k]) for k in range(len(pitches)))
        if (pm(target) % 12 in pcs and (not own[i + 2] or pos[i + 2] == target)  # lawcheck: L028 pitch-class fold
                and playable(onsets[i + 2], target)
                and all(playable(at, pitch) for at, pitch in zip(attacks, pitches, strict=True))):
            return pitches, target
    return None


def _compass_gate(*, grid: HarmonicGrid, pm: Callable[[int], int],
                  compass: tuple[int, int] | None) -> Callable[[Fraction, int], bool]:
    """Check the pitch after the current harmonic slot applies its declared raise."""
    def playable(onset: Fraction, pos: int) -> bool:
        if compass is None:
            return True
        pitch = pm(pos)
        slot = slot_at(grid=grid, onset=onset)
        raised = pitch % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs  # lawcheck: L028 pitch-class fold
        return compass[0] <= pitch + raised * CHROMATIC_RAISE_SEMITONES <= compass[1]
    return playable


def ornament(*, tune: list[Placed], key: str, grid: HarmonicGrid, beat: Fraction, bar: Fraction,
             compass: tuple[int, int] | None = None) -> list[Placed]:
    """The tune *tune* (one statement, one voice) ornamented: quavers, and one run on each held note."""
    pm = key_pos_midi(key)
    playable = _compass_gate(grid=grid, pm=pm, compass=compass)
    onsets, pos, own, lengths = _quavers(tune=tune, grid=grid, beat=beat, bar=bar, pm=pm, playable=playable)
    events: list[tuple[Fraction, Fraction, int]] = []
    ran: set[int] = set()            # the tune note (index of its onset quaver) each run decorates
    i: int = 0
    while i < len(pos):
        held: int = max(k for k in range(i + 1) if own[k])
        run = None if held in ran else _run_at(i=i, onsets=onsets, pos=pos, own=own, grid=grid, pm=pm, playable=playable)
        if run is None:
            events.append((onsets[i], lengths[i], pos[i]))
            i += 1
            continue
        shape, target = run
        before: tuple[Fraction, Fraction, int] = events.pop()   # the off-beat quaver gives half to the pick-up
        events.append((before[0], _SEMI, before[2]))
        at: Fraction = onsets[i] - _SEMI
        for p, d in zip(shape, _RUN_DURATIONS):
            events.append((at, d, p))
            at += d
        pos[i + 2] = target
        ran.add(held)
        i += 2
    spelled: list[int] = spell_line(midis=[pm(p) for _, _, p in events], onsets=[o for o, _, _ in events], grid=grid)
    kept: dict[Fraction, int] = {n.onset: n.pitch for n in tune}
    return [Placed(pitch=kept.get(o, m), onset=o, duration=d, voice=tune[0].voice, degree=p % 7 + 1, role="tune",  # lawcheck: L028 diatonic-degree wrap
                   prov="cantus.ornament", local_key=key) for (o, d, p), m in zip(events, spelled)]
