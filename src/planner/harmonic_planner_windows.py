# Duration convention: whole-note units

"""The harmony of an ENTRY, read from what its lines sound (#0462, entry_harmony_reads_lines.md).

An entry bar is cut into HARMONIC WINDOWS -- its two half bars where the metre has a half
(`theory.metre.has_half_bar`), the whole bar otherwise, each further cut at the tonal answer's key
windows (#0436). Each window's chord is chosen over every note every voice sounds in it:

1. the WARRANT (hard): every chromatic note with its onset in the window, unless figural, is licensed
   by the chord -- `theory.grid_harmony_warrant.pitch_is_licit`, the checker's own test. A raised
   natural is the leading tone of the degree above it, so the dominant (`force_dominant`) or an
   applied dominant (`secondary_target`) is what holds it;
2. the ARRIVAL: the first window of a key-arrival bar is the tonic unless the warrant excludes it;
3. the FIT (soft): the admitted chord covering the most sounding duration; a tie goes to the chord
   whose ROOT is the note the bass is playing as the window opens (#0467, operator ruling
   2026-09-21), and only then to candidate order.

Bach, measured 2026-09-16 (canonical.db): 68% of 4/4 invention bars and 80% of sinfonia bars carry two
or more chords; 71-82% of chromatic notes are tones of the chord under them and 10-16% semitone
figures; a leaping raised 7th is a chord tone in 95 of 100.
"""

from fractions import Fraction

from common.domain import EntrySpec, HarmonicSlot
from planner.harmonic_planner_functions import _load_function_table
from planner.harmonic_planner_proto import Proto, _bar_window
from planner.harmonic_planner_resolve import _resolve_chord
from planner.harmonic_planner_seam_grade import applied_dominant_numeral
from planner.harmonic_planner_sounding import SoundingNote, bass_pc, cover, warrants
from planner.key_planner import degree_key
from theory.grid_harmony import alterations_from_chord, natural_scale_pcs
from theory.harmony import parse_key
from theory.metre import has_half_bar

# Tie-break order of the diatonic roots: tonic first, then the functional anchors (D, PD), then the
# substitutes -- the order the whole-bar best fit used.
_ROOT_PREFERENCE: tuple[int, ...] = (1, 5, 4, 6, 2, 3, 7)
_TONIC: int = 1
_DOMINANT: int = 5
# The degrees an applied dominant may tonicise: a diminished triad has no key to be the dominant of.
_APPLIED_TARGETS: tuple[int, ...] = (2, 3, 4, 5, 6)
_SEMITONE: int = 1
_PCS: int = 12


def entry_protos(
    *,
    bar: int,
    entry: EntrySpec,
    bl: Fraction,
    metre: tuple[int, int],
    sounding: tuple[SoundingNote, ...],
    is_key_arrival: bool,
) -> list[Proto]:
    """The harmony prototypes of one entry bar: one per harmonic window, each chosen from the notes
    sounding in it (module docstring)."""
    protos: list[Proto] = []
    for index, (start, end, key) in enumerate(_windows(bar=bar, entry=entry, bl=bl, metre=metre)):
        in_window: list[SoundingNote] = [n for n in sounding if n.onset < end and n.onset + n.duration > start]
        if not in_window:
            protos.append(_silent_proto(start=start, end=end, key=key, bar=bar, entry=entry))
            continue
        protos.append(_chosen(
            start=start, end=end, key=key, sounding=sounding, in_window=in_window,
            arrival=is_key_arrival and index == 0,
        ))
    return protos


def _windows(
    *, bar: int, entry: EntrySpec, bl: Fraction, metre: tuple[int, int],
) -> list[tuple[Fraction, Fraction, str]]:
    """The bar's harmonic windows as (start, end, local key): its half bars (or the whole bar), cut at
    the entry's key windows, which name the key each part sounds in."""
    bar_start, bar_end = _bar_window(bar=bar, bl=bl)
    cuts: set[Fraction] = {bar_start, bar_end}
    if has_half_bar(metre=metre):
        cuts.add(bar_start + bl / 2)
    entry_start: Fraction = (entry.bar - 1) * bl
    key_changes: list[tuple[Fraction, str]] = [(entry_start + offset, key) for offset, key in entry.key_windows]
    cuts.update(t for t, _ in key_changes if bar_start < t < bar_end)
    bounds: list[Fraction] = sorted(cuts)
    return [(lo, hi, _key_at(t=lo, key_changes=key_changes, default=entry.local_key))
            for lo, hi in zip(bounds, bounds[1:])]


def _key_at(*, t: Fraction, key_changes: list[tuple[Fraction, str]], default: str) -> str:
    """The key sounding at *t*: the last key window starting at or before it."""
    key: str = default
    for start, window_key in key_changes:
        if start <= t:
            key = window_key
    return key


def _silent_proto(*, start: Fraction, end: Fraction, key: str, bar: int, entry: EntrySpec) -> Proto:
    """A window no line sounds in (the statement ended before the bar did): the entry's tonic for
    its first half, its dominant after -- the convention the whole-bar planner kept for this case."""
    index: int = bar - entry.bar
    root: int = _TONIC if index < entry.entry_bars - entry.entry_bars // 2 else _DOMINANT
    return _proto(start=start, end=end, key=key, root=root)


def _chosen(
    *,
    start: Fraction,
    end: Fraction,
    key: str,
    sounding: tuple[SoundingNote, ...],
    in_window: list[SoundingNote],
    arrival: bool,
) -> Proto:
    """The window's chord: the arrival tonic when admitted, else the best-fitting admitted candidate.

    A window whose chromatics NO candidate licenses keeps every candidate in play and takes the best fit: an
    unlicensable chromatic is a musical fault the checker reports (`unwarranted_chromatic`, an E010 error),
    not an unstable program, so the surface is still planned and rendered for diagnosis (D015). Every
    chromatic a committed line carries is a leading tone some candidate holds, so this is reached only by a
    line from outside the library's spelling rule."""
    candidates: list[Proto] = _candidates(start=start, end=end, key=key, in_window=in_window)
    slots: list[HarmonicSlot] = [_slot_of(proto=candidate) for candidate in candidates]
    admitted: list[tuple[Proto, HarmonicSlot]] = [
        (candidate, slot) for candidate, slot in zip(candidates, slots)
        if warrants(slot=slot, key=key, sounding=sounding, in_window=in_window, start=start)
    ] or list(zip(candidates, slots))
    if arrival and _is_plain(proto=admitted[0][0], root=_TONIC):
        return admitted[0][0]
    bass: int = bass_pc(notes=in_window, start=start)
    best: tuple[Proto, HarmonicSlot] = admitted[0]
    best_fit: tuple[Fraction, int] = _fit(
        slot=best[1], in_window=in_window, start=start, end=end, bass=bass)
    for candidate, slot in admitted[1:]:
        fit: tuple[Fraction, int] = _fit(
            slot=slot, in_window=in_window, start=start, end=end, bass=bass)
        if fit > best_fit:
            best, best_fit = (candidate, slot), fit
    return best[0]


def _fit(
    *, slot: HarmonicSlot, in_window: list[SoundingNote], start: Fraction, end: Fraction, bass: int,
) -> tuple[Fraction, int]:
    """A candidate's rank in the window: the sounding duration its chord covers, then whether its ROOT
    is the note the bass is playing. Cover decides first and alone; the bass breaks a TIE and nothing
    else (operator ruling 2026-09-21 on #0467 -- weighting the root above thirds and fifths everywhere
    is refused, because it would move windows that are not tied today).

    Two triads a third apart cover the same duration whenever the window sounds only their two shared
    tones, and the fixed `_ROOT_PREFERENCE` order then decided blind to the bass -- labelling a chord
    whose root nobody plays (bar 9 of invention Dm/1000: `iv` over a B-flat bass, its G silent, which
    the checker reports as `chord_not_stated`).

    Bach, measured over the 15 two-part inventions (canonical.db `tHarmony`, the T2 beat-window
    identifier, which names a root from pitch-class MASS alone and WITHHOLDS on a root tie -- so an
    ambiguous window's root comes from its flanking context and never from its bass): of the 102
    windows where this chooser's cover ties, 44 carry a label that is one of the tied roots, and in
    43 of those 44 that root SOUNDS in the window. The candidate order agrees with him in 16 of 44.
    In the 25 ties where the bass moves the pick, Bach backs the bass in 10 and the order in 0."""
    return cover(slot=slot, notes=in_window, start=start, end=end), int(slot.root_pc == bass)


def _candidates(*, start: Fraction, end: Fraction, key: str, in_window: list[SoundingNote]) -> list[Proto]:
    """Every chord a window may take, in tie-break order: the diatonic roots, the dominant, then the applied
    dominant of each degree whose LEADING TONE sounds chromatically in the window. A raised natural is the
    leading tone of the degree a semitone above it, and the applied dominant holding it as its third is the
    chord it implies -- never one that merely contains the same pitch as a root or fifth."""
    out: list[Proto] = [_proto(start=start, end=end, key=key, root=root) for root in _ROOT_PREFERENCE]
    out.append(Proto(start=start, end=end, local_key=key, root_degree=_DOMINANT, force_dominant=True,
                     secondary_target=None, numeral_override=None, is_dominant_prep=False))
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    leading_tones: set[int] = {n.pitch % _PCS for n in in_window if n.pitch % _PCS not in scale}
    for degree in _APPLIED_TARGETS:
        target: str | None = degree_key(key=key, degree=degree)
        if target is None or (scale[degree - 1] - _SEMITONE) % _PCS not in leading_tones:  # lawcheck: L028 pitch-class wrap
            continue
        out.append(Proto(start=start, end=end, local_key=key, root_degree=_DOMINANT, force_dominant=False,
                         secondary_target=target,
                         numeral_override=applied_dominant_numeral(from_key=key, incoming=target),
                         is_dominant_prep=False))
    return out


def _proto(*, start: Fraction, end: Fraction, key: str, root: int) -> Proto:
    return Proto(start=start, end=end, local_key=key, root_degree=root, force_dominant=False,
                 secondary_target=None, numeral_override=None, is_dominant_prep=False)


def _is_plain(*, proto: Proto, root: int) -> bool:
    return proto.root_degree == root and not proto.force_dominant and proto.secondary_target is None


def _slot_of(*, proto: Proto) -> HarmonicSlot:
    """The slot the resolve pass would build from *proto* on its own (no drawn quality): its chord and the
    naturals that chord raises, which is all the warrant reads."""
    numeral, function = _load_function_table()[parse_key(key=proto.local_key)[1]][proto.root_degree]
    chord, numeral, function, root_pc = _resolve_chord(
        proto=proto, force=proto.force_dominant, numeral=numeral, function=function,
    )
    return HarmonicSlot(
        start=proto.start, end=proto.end, local_key=proto.local_key, function=function, numeral=numeral,
        root_pc=root_pc, chord_pcs=chord,
        raised_natural_pcs=alterations_from_chord(chord_pcs=chord, local_key=proto.local_key),
        is_dominant_prep=False,
    )
