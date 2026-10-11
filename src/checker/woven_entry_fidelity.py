# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The ENTRY family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks E1-E5): every
planned entry states the PLAYED subject, in its planned part, whole on its onset grid, in its planned key at its
planned level -- read from PITCH (``woven_line_read``), the record verified against the notes.

- E1: one record row per planned entry (bars as multisets), and the subject found at the entry's onset.
- E2: the part that sounds it is the record's lead and the plan's ``lead_voice`` (a stretto's other lead is
  STRETTO_PARTS_FIXED, pending R19).
- E3: every subject note at its owed onset at its written length; a missing or shorter one only where an edit names
  it, read as THEMATIC (``_THEMATIC``: a clip of the subject is CLIP_THEMATIC, unlawful; a breath's deletion is
  BREATH_DELETE, unlawful since R9).
- E4: the labelled key is the planned one (an exposition entry's own key, else the grid slot's at the onset) and the
  level sounded is the record's and the plan's (a substituted level is LEVEL_SUBSTITUTED, unlawful). An inversion's
  level is read through the record's axis (``_inverted_first``).
- E5: the exposition's answers (its entries after the first) are held to E4's key and level under E5's name, and a
  TONAL_HEAD_REAL is lawful only where the plan keys a tonal head on a tonal pair.
"""
from collections import Counter

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from checker.woven_line_read import LineRead, fold, read_line
from common.constants import NOTE_LETTERS
from common.domain import EntrySpec
from common.domain_deviation import Deviation
from common.domain_realisation import EditKind
from common.domain_realisation_entry import EntryRealisation
from theory.grid_harmony import slot_at

_INVERSION: str = "inversion"
_STRETTOS: frozenset[str] = frozenset({"stretto", "mirror_stretto"})
_TONAL: str = "tonal"
_THEMATIC: dict[EditKind, Deviation | None] = {
    EditKind.CLIP: Deviation.CLIP_THEMATIC, EditKind.FRAGEN_CUT: Deviation.FRAGEN_CUT_THEMATIC,
    EditKind.BREATH_SHORT: Deviation.BREATH_SHORT, EditKind.BREATH_DELETE: Deviation.BREATH_DELETE,
    EditKind.LIFT: Deviation.LIFT_THEMATIC, EditKind.SILENCE_CUT: None, EditKind.SILENCE_DROP: None}
Planned = tuple[int, EntrySpec, EntryRealisation]


def _breach(fact: str, bar: int, part: int | None, detail: str, member: Deviation | None = None
            ) -> list[FidelityBreach]:
    found: FidelityBreach | None = classify(fact=fact, bar=bar, part=part, detail=detail, member=member)
    return [] if found is None else [found]


def _inverted_first(axis: int, first: int) -> int:
    """The inverted line's first degree: ``weave_line.inverted``'s map ``d -> ((axis - (d - 1)) % 7) + 1``."""
    return ((axis - (first - 1)) % 7) + 1   # lawcheck: L028 a diatonic-degree wrap (an identity, not a clock)


def _rows(inp: FidelityInput) -> tuple[list[FidelityBreach], list[Planned]]:
    """E1's row half, and each planned entry with its plan index and its row."""
    planned, rows = Counter(e.bar for e in inp.plan.entries), Counter(r.bar for r in inp.record.entries)
    out: list[FidelityBreach] = [b for bar in sorted(planned | rows) if planned[bar] != rows[bar] for b in _breach(
        "E1", bar, None, f"{planned[bar]} planned entries, {rows[bar]} record rows")]
    by_bar: dict[int, EntryRealisation] = {r.bar: r for r in inp.record.entries}
    return out, [(k, e, by_bar[e.bar]) for k, e in enumerate(inp.plan.entries) if e.bar in by_bar]


def _carrier(inp: FidelityInput, row: EntryRealisation, entry: EntrySpec) -> tuple[int, LineRead] | None:
    """The part sounding the subject (prime, or inverted on an inversion row) from the onset: the row's lead first. A
    VARIED entry (``EntrySpec.varied``) is read as the subject of the variant its row says sounded
    (``EntryRealisation.variant``), the plain subject where the row names none (``weaver_station.statement_candidates``
    seats the plain complex where no variant gates clean)."""
    pair = inp.pair
    shapes = ([entry.varied[row.variant][0]] if entry.varied and row.variant is not None
              else [pair.subject_pitch_levels])
    for levels in shapes:
        for part in [row.lead] + [p for p in range(inp.plan.voice_count) if p != row.lead]:
            read: LineRead = read_line(inp, part=part, onset=(row.bar - 1) * inp.bar, durations=pair.subject_durations,
                                       levels=levels, inverted=row.kind == _INVERSION)
            if read.found:
                return part, read
    return None


def _parts(entry: EntrySpec, row: EntryRealisation, part: int) -> list[FidelityBreach]:
    """E2."""
    lied: list[FidelityBreach] = [] if part == row.lead else _breach(
        "E2", row.bar, part, f"the record names lead part {row.lead}, the subject sounds in part {part}")
    return lied + ([] if part == entry.lead_voice else _breach(
        "E2", row.bar, part, f"planned lead part {entry.lead_voice}, the {row.kind} subject sounds in part {part}",
        Deviation.STRETTO_PARTS_FIXED if row.kind in _STRETTOS else None))


def _whole(row: EntryRealisation, part: int, read: LineRead) -> list[FidelityBreach]:
    """E3: one breach per member over the subject's notes not sounding as written."""
    st = read.statement
    faults: dict[str, tuple[int, ...]] = {"missing": st.missing, "late": st.late, "short or long": st.short,
                                          "off its label": st.off, "off the contour": read.bent}
    groups: dict[Deviation | None, list[str]] = {}
    for i in sorted({i for v in faults.values() for i in v} | set(read.edits)):
        edit = None if i in read.bent else read.edits.get(i)
        what: str = edit.kind.value if edit else next(k for k, v in faults.items() if i in v)
        groups.setdefault(None if edit is None else _THEMATIC[edit.kind], []).append(f"note {i} {what}")
    paced: str = " (the record paces this part)" if any(ln.part == part and ln.paced for ln in row.lines) else ""
    return [b for member, items in groups.items() for b in _breach(
        "E3", row.bar, part, f"the {row.kind} subject: {', '.join(items)}{paced}", member)]


def _key_level(inp: FidelityInput, k: int, entry: EntrySpec, row: EntryRealisation, part: int, read: LineRead
               ) -> list[FidelityBreach]:
    """E4 (E5 on an exposition answer): the labelled key and the level sounded, against the record and the plan."""
    fact: str = "E5" if 0 < k < inp.plan.voice_count else "E4"
    key: str = entry.local_key if k < inp.plan.voice_count else slot_at(
        inp.plan.harmonic_grid, (row.bar - 1) * inp.bar).local_key
    labels: list[str] = sorted({n.local_key or "" for n in read.notes.values()})
    out = [] if labels == [key] else _breach(fact, row.bar, part, f"labelled {labels}, the planned key {key}")
    first: int | None = inp.pair.subject_degrees[0] if row.kind != _INVERSION else (
        None if row.axis is None else _inverted_first(row.axis, inp.pair.subject_degrees[0]))
    level: int | None = None if first is None or read.reference is None else fold(read.reference - (first - 1))
    out += [] if level == row.level else _breach(
        fact, row.bar, part, f"the record says level {row.level:+d} (axis {row.axis}), the notes sound {level}")
    want: int = fold(NOTE_LETTERS.index(entry.local_key[0]) - NOTE_LETTERS.index(key[0]))
    moved, said = level is not None and level != want, any(
        r.member == Deviation.LEVEL_SUBSTITUTED for r in row.deviations)
    return out + ([] if not (moved or said) else _breach(
        fact, row.bar, part, f"level {level} sounds, the plan's {want:+d}; LEVEL_SUBSTITUTED "
        f"{'recorded' if said else 'not recorded'}", Deviation.LEVEL_SUBSTITUTED if moved and said else None))


def _tonal_head(inp: FidelityInput, entry: EntrySpec, row: EntryRealisation, part: int, read: LineRead
                ) -> list[FidelityBreach]:
    """E5's member: TONAL_HEAD_REAL only where the plan keys a tonal head (key windows) on a tonal pair. Key windows
    under a REAL played pair are the plan's own residue of the tonal subject it was built on (another subject crossed the
    real/tonal line): the real answer is the played pair's, and the stale windows are PLAN_PAIR_RESIDUE, unlawful
    since his R17 (``driver_weave.plannable`` plans every subject on its own)."""
    said: bool = any(r.member == Deviation.TONAL_HEAD_REAL for r in row.deviations)
    if said and entry.key_windows and inp.pair.answer_type != _TONAL:
        return _breach("E5", row.bar, part, f"the plan keys a tonal head {entry.key_windows} the played "
                       f"{inp.pair.answer_type} pair does not have", Deviation.PLAN_PAIR_RESIDUE)
    if said and not entry.key_windows:
        return _breach("E5", row.bar, part, "TONAL_HEAD_REAL recorded where the plan keys no tonal head: the member "
                       "is misapplied")
    real: bool = {n.local_key for n in read.notes.values()} == {entry.local_key}
    return [] if said or not (entry.key_windows and real) else _breach(
        "E5", row.bar, part, f"the plan keys a tonal head {entry.key_windows}, the answer sounds real in "
        f"{entry.local_key}, nothing recorded")


def entry_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """Every E1-E5 breach of *inp* (module docstring)."""
    out, planned = _rows(inp)
    for k, entry, row in planned:
        found = _carrier(inp, row, entry)
        if found is None:
            out += _breach("E1", row.bar, row.lead, f"no {row.kind} subject at the onset in any part")
            continue
        part, read = found
        out += _parts(entry, row, part) + _whole(row, part, read) + _key_level(inp, k, entry, row, part, read)
        out += _tonal_head(inp, entry, row, part, read) if 0 < k < inp.plan.voice_count else []
    return out
