# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The HARMONY family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks H1, H3, H4,
H5): the woven blocks sound in the keys and chords the plan's grid holds.

- **H1 station_key_per_block.** The notes of each recorded entry's block (the body notes its ``EntryOwner`` /
  ``FreeOwner`` names, read on the final notes by (voice, onset)) carry the label key the plan holds at the window's
  onset -- an exposition entry's own ``local_key`` (inside its planned tonal key windows while the head was NOT
  recorded TONAL_HEAD_REAL), else the grid slot's -- AND every one's pitch matches its label (E0,
  ``pitch_matches_label``): so the PITCHES are in the planned key, never the labels alone. One breach per block.
  Episode windows wait for FRAGEN's records (S8.5): on this tree their notes are the march's.
- **H4 entry_chords_stated.** The piece checker's chord-stated rule (``check_chord_stated``, reused, L017) over the
  grid slots that START inside an entry window ([bar line, + subject span + recorded delay)) or an interior stamp's
  bars; the exposition's tonal-answer HEAD windows (each key window of an entry whose key is not the entry's own) are
  exempt by name: its head answers in the home key over the dominant's slots.
- **H3 grid_conformance_on_woven** (``grid_report``). The checker's four grid kinds (``unwarranted_chromatic``,
  ``cross_relation``, ``chord_not_stated``, ``unrooted_arrival``) run by ``check_piece`` itself -- the narrowest
  public function that runs the two chromatic kinds -- with the plan's grid, the cadence onsets and retrieved spans
  the final gate would pass; every other kind is dropped. A REPORT: never gated until R15 (``report (R15)``).
- **H5 key_area_leading_tone.** A REPORT (2026-09-19: a mined ratio is not the spec): each key-area run of the grid
  (consecutive slots in one ``local_key``) of two bars or more holding a D-function slot whose notes never attack the
  key's leading tone. Its enforceable half is H2 on the D slots.
"""
from collections.abc import Iterator
from fractions import Fraction

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from checker.piece_checker_harmony import check_chord_stated
from checker.subject_statement_scan import pitch_matches_label
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, bar_of, report, unrecorded
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid, HarmonicSlot, Note
from common.domain_deviation import Deviation
from common.domain_plan import EntrySpec
from common.domain_realisation import EntryOwner, FreeOwner
from common.domain_realisation_entry import EntryRealisation
from theory.grid_harmony import slot_at
from theory.harmony_scale import MAJOR_SCALE_ST, parse_key

_EXPOSITION: str = "exposition"   # common.domain_development.ENTRY_CAUSES' exposition chain
_GRID_KINDS: frozenset[str] = frozenset({"unwarranted_chromatic", "cross_relation", "chord_not_stated",
                                         "unrooted_arrival"})
_DOMINANT: str = "D"
_AREA_BARS: int = 2
_LEADING_TONE: int = MAJOR_SCALE_ST[6]   # the raised 7th above the tonic, in either mode


def _planned_key(inp: FidelityInput, row: EntryRealisation, spec: EntrySpec, onset: Fraction) -> str:
    """The key the plan holds for the block's note at *onset* (module docstring, H1)."""
    start: Fraction = (row.bar - 1) * inp.bar
    if spec.cause != _EXPOSITION:
        return slot_at(inp.plan.harmonic_grid, start).local_key
    real: bool = any(r.member == Deviation.TONAL_HEAD_REAL for r in row.deviations)
    windows = [key for at, key in spec.key_windows if at <= onset - start]
    return spec.local_key if real or not windows else windows[-1]


def _block_keys(inp: FidelityInput, row: EntryRealisation, spec: EntrySpec) -> list[FidelityBreach]:
    owners = (EntryOwner(bar=row.bar), FreeOwner(bar=row.bar))
    final: dict[tuple[int, Fraction], Note] = {(n.voice, n.onset): n for n in inp.notes}
    block: list[Note] = [final[(b.voice, b.onset)] for b in inp.record.body
                         if b.owner in owners and (b.voice, b.onset) in final]
    wrong: list[str] = [f"v{n.voice}@{n.onset} pitch {n.pitch} labelled {n.degree} in {n.local_key}" for n in block
                        if n.local_key != _planned_key(inp, row, spec, n.onset)
                        or not pitch_matches_label(n, inp.plan.harmonic_grid, inp.reading.ficta.get((n.voice, n.onset), 0))]
    if not wrong:
        return []
    return [unrecorded("H1", (row.bar - 1) * inp.bar, row.lead, f"{len(wrong)}/{len(block)} notes of the bar-{row.bar} "
                       f"block are not in the planned key {_planned_key(inp, row, spec, (row.bar - 1) * inp.bar)} "
                       f"(label or pitch): {wrong[:3]}", inp.bar)]


def _windows(inp: FidelityInput) -> Iterator[tuple[Fraction, Fraction, bool]]:
    """(start, end, exempt) of every entry window, every tonal head window of it exempt (each key window off the
    entry's own key), and of every interior stamp."""
    span: Fraction = sum(inp.pair.subject_durations, Fraction(0))
    specs: dict[int, EntrySpec] = {e.bar: e for e in inp.plan.entries}
    for row in inp.record.entries:
        start: Fraction = (row.bar - 1) * inp.bar
        spec: EntrySpec | None = specs.get(row.bar)
        windows = spec.key_windows if spec is not None else ()
        ends = [w[0] for w in windows[1:]] + [span]
        for (lo, key), hi in zip(windows, ends):   # every head window of a tonal answer (its key not the entry's)
            if spec is not None and key != spec.local_key:
                yield start + lo, start + hi, True
        yield start, start + span + (row.delay or Fraction(0)), False
    bars: dict[int, int] = {c.bar: c.bars for c in inp.plan.cadences}
    for stamp in inp.record.stamps:
        yield (stamp.bar - bars[stamp.bar]) * inp.bar, stamp.bar * inp.bar, False


def _chords(inp: FidelityInput) -> list[FidelityBreach]:
    windows = list(_windows(inp))
    slots: tuple[HarmonicSlot, ...] = tuple(
        s for s in inp.plan.harmonic_grid.slots if any(lo <= s.start < hi for lo, hi, ex in windows if not ex)
        and not any(lo <= s.start < hi for lo, hi, ex in windows if ex))
    if not slots:
        return []
    faults = check_chord_stated(notes=list(inp.notes), grid=HarmonicGrid(slots=slots), metre=inp.pair.metre)
    return [unrecorded("H4", f.onset, None, f.detail, inp.bar) for f in faults]


def _areas(grid: HarmonicGrid) -> list[list[HarmonicSlot]]:
    runs: list[list[HarmonicSlot]] = []
    for slot in grid.slots:
        if runs and runs[-1][-1].local_key == slot.local_key:
            runs[-1].append(slot)
            continue
        runs.append([slot])
    return runs


def _leading_tones(inp: FidelityInput) -> list[FidelityBreach]:
    out: list[FidelityBreach] = []
    for run in _areas(inp.plan.harmonic_grid):
        start, end, key = run[0].start, run[-1].end, run[0].local_key
        tone: int = (parse_key(key)[0] + _LEADING_TONE) % PIECE_OCTAVE_SEMITONES
        heard: set[int] = {n.pitch % PIECE_OCTAVE_SEMITONES for n in inp.notes if start <= n.onset < end}
        if end - start < _AREA_BARS * inp.bar or not any(s.function == _DOMINANT for s in run) or tone in heard:
            continue
        out.append(report(fact="H5", bar=bar_of(start, inp.bar), part=None, detail=f"the {key} area [{start}, {end}) "
                          f"holds a D slot but never attacks its leading tone (pc {tone})"))
    return out


def harmony_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """H1, H4 and the H5 report on *inp* (module docstring)."""
    specs: dict[int, EntrySpec] = {e.bar: e for e in inp.plan.entries}
    keys = [b for row in inp.record.entries if row.bar in specs for b in _block_keys(inp, row, specs[row.bar])]
    return keys + _chords(inp) + _leading_tones(inp)


def grid_report(inp: FidelityInput, metre: tuple[int, int], voice_ranges: dict[int, tuple[int, int]]
                ) -> list[FidelityBreach]:
    """H3, the grid kinds on the woven surface, REPORT only until R15 (module docstring); *voice_ranges* bound every
    part, as ``check_piece`` requires (the scoring's compass)."""
    bl: Fraction = inp.bar
    faults = check_piece(notes=list(inp.notes), metre=metre, voice_ranges=voice_ranges,
                         harmonic_grid=inp.plan.harmonic_grid, check_span_boundary=False, pairs=PAIR_DEFAULT,
                         cadence_onsets=tuple((c.bar - 1) * bl for c in inp.plan.cadences),
                         retrieved_spans=tuple(((c.bar - c.bars) * bl, c.bar * bl)
                                               for c in inp.plan.cadences if c.retrieved is not None))
    return [report(fact="H3", bar=bar_of(f.onset, bl), part=f.voices[0] if f.voices else None,
                   detail=f"(R15) {f.kind} [{f.severity}]: {f.detail}") for f in faults if f.kind in _GRID_KINDS]
