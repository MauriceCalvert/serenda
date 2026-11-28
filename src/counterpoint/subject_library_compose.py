# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; a draft's values are GRID CELLS (its SpinContext.unit each)

"""The LIBRARY subject composer (subject_quality_first.md P6, amended by the addendum, 2026-09-29; operator
rulings R1-R4 and E1): the composer the DCP library sweep builds every row's subject with. The closed canons'
on-demand subject keeps counterpoint.gesture_compose, which this module never touches (canon isolation by
structure, pinned by tests/counterpoint/subject_library_isolation_test.py).

`compose_library_subject` draws the subject's rhythm envelope once (the window its head and operations lay on, the
breath its hold lengthens a note to), then up to `attempts` DRAFTS (counterpoint.subject_library_draft: Bach's
head, a drawn operation chain, a close onto Bach's endings), and returns the first draft `draft_faults` admits. None
when none does -- the batch skips the class draw, nothing is patched (D008/L021). `library_attempts` is that one
loop, draft by draft with each draft's refusals, so a census reads exactly what the composer judged.

THE WHOLE-LINE REFUSALS (`draft_faults`, in DRAFT_FAULTS order; addendum A7): each is judged on the FINISHED
line -- its whole realisation, spelled once with the close in place -- never on the pieces the draft was built
from, so a regression in any operation, seam or close refuses here instead of reaching the listed span.
- `legality`: gesture_legal.legality_faults (note count, rhythm, compass, ambitus, leap ceiling, augmented
  second, asymmetry). NOT `arrives`: operator ruling E1 draws a library subject's final degree from Bach's
  endings over all seven degrees, so it may end off the final chord.
- `zones`: gesture_legal.zones_developable (#0496: a second material to spin).
- `restruck`: more than LIBRARY_LINE_RESTRIKE_MAX re-strikes over the realised line (R1; the one counter,
  counterpoint.line_restrikes). `sequenced_thrice`: some cell stated more than SEQUENCE_STATEMENTS_MAX times in
  sequence (ruling Q3(a); theory.cell_sequence, the one reading). Library-only falsifiers, the rulings' own
  (the `arrives` precedent); neither is a legality fault, which the .mid import reports as advisories.
- `metre` (A1): any M1-M3 break from the head's end, laid from the state the head leaves -- the head is Bach's
  and may carry his own syncopation (theory.metric_grid).
- `seam` (A3): an unclean seam on the FINAL realisation -- into every operation (a restatement's octave refused,
  LEAP_FILL's seam-form rising seventh admitted), at every block of a SEQ_NEW, into the lead and into the
  final. Judged on the whole line it also catches what the operations' own predicate could not see while the line
  was still growing: a minor sixth or seventh raised retroactively by a later note, and a close that respells
  the chain's last note.
- `tritone_into_final`: the final reached by a tritone, either spelling.
- `leading_note` (A4): a leading-note duty broken over the CLOSED line (theory.leading_tone_duty; the head's
  interior Bach's own, the last note exempt).
- `broken_chords` (A6): more than one broken-chord figure in the chain (spin_chain_kinds.broken_chords).
Each bound is the listener-named or operator-ruled one its module records (D018/E007); none is a target.

The library's hold is a LENGTHENING, never a rest (A2), so the subject is legato (sounding None) and a rhythm
envelope that rests is refused by name. The close's values come from Bach's close table (A5), never from the
envelope's arrival value, which the library does not read.

`compose_batch`, the sweep unit's batch, composes subject i of a (home_key, opening_degree, seed) unit on the
class `library_schedule(n, archetype)` gives slot i (R3: Bach's class shares over his full head vocabulary)
and on its own STREAM, `hashdraw.stream_rng(home_key, opening_degree, seed, i)` (A8), so no two units share a
stream and no seed stride is needed (`unit_calls`).
"""
import random
from collections.abc import Iterator
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SEQUENCE_STATEMENTS_MAX, SPIN_RESTATEMENT_OPERATIONS
from common.domain import Subject, SubjectZones
from common.hashdraw import stream_rng
from counterpoint.gesture_legal import legality_faults, zones_developable
from counterpoint.gesture_rhythm import RhythmDraw, RhythmSource
from counterpoint.line_restrikes import restrikes
from counterpoint.spin_chain_kinds import LEAP_FILL, SEQ_NEW, broken_chords
from counterpoint.spin_chain_leftover import seated
from counterpoint.spin_seam import clean_seam, line_degrees, realised
from counterpoint.spin_line import block_seams, leap_fill_seam_form
from counterpoint.subject_heads_library import library_schedule
from counterpoint.subject_library_draft import LibraryDraft, library_draft
from theory.cell_sequence import longest_sequence_statements
from theory.leading_tone import leading_tone_alterations
from theory.leading_tone_duty import duty_broken
from theory.metric_grid import state_after

LEGALITY, ZONES, RESTRUCK, SEQUENCED = "legality", "zones", "restruck", "sequenced_thrice"
METRE, SEAM, TRITONE, LEADING_NOTE, BROKEN_CHORDS = (
    "metre", "seam", "tritone_into_final", "leading_note", "broken_chords")
DRAFT_FAULTS: tuple[str, ...] = (
    LEGALITY, ZONES, RESTRUCK, SEQUENCED, METRE, SEAM, TRITONE, LEADING_NOTE, BROKEN_CHORDS)
_TRITONE_ST, _OCTAVE_ST = 6, 12
# A6: at most ONE broken-chord figure per chain (Bob: "chains of broken chords", "a harmony exercise, not a tune").
_BROKEN_CHORD_FIGURES_MAX: int = 1
Attempt = tuple[LibraryDraft | str, tuple[str, ...]]
# Drafts per subject before the class draw is skipped: a retry mechanism parameter (the canons' composer
# retries 16 times too), not a musical decision.
LIBRARY_ATTEMPTS: int = 16


def _seams(draft: LibraryDraft) -> list[tuple[int, bool, bool]]:
    """Every seam of the finished line as (index of the note entered, a restatement entry, LEAP_FILL's seam
    form): into each operation, into each later block of a SEQ_NEW, into the lead and into the final."""
    seams: list[tuple[int, bool, bool]] = []
    for operation in draft.operations:
        own: tuple[int, ...] = draft.levels[operation.start:operation.start + operation.notes]
        seams.append((operation.start, operation.kind in SPIN_RESTATEMENT_OPERATIONS,
                      operation.kind == LEAP_FILL and leap_fill_seam_form(own)))
        if operation.kind == SEQ_NEW:
            seams.extend((operation.start + at, True, False) for at in block_seams(operation.notes))
    return [*seams, (draft.chain_end, False, False), (draft.chain_end + 1, False, False)]


def draft_faults(draft: LibraryDraft) -> tuple[str, ...]:
    """The refusals the finished *draft* earns, in DRAFT_FAULTS order; empty when it may be a subject."""
    ctx = draft.ctx
    levels: tuple[int, ...] = draft.levels
    degrees: tuple[int, ...] = tuple(line_degrees(levels=levels, opening_degree=ctx.opening_degree))
    midi, alteration = realised(levels=levels, ctx=ctx)
    durations: tuple[Fraction, ...] = tuple(cells * ctx.unit for cells in draft.cells)
    passes: dict[str, bool] = {
        LEGALITY: not legality_faults(degrees, levels, durations, key=ctx.home_key, metre=ctx.metre),
        ZONES: zones_developable(kopfmotiv_end=ctx.h, fortspinnung_end=draft.chain_end, note_count=len(levels)),
        RESTRUCK: restrikes(levels, alteration) <= LIBRARY_LINE_RESTRIKE_MAX,
        SEQUENCED: longest_sequence_statements(levels) <= SEQUENCE_STATEMENTS_MAX,
        METRE: seated(cells=draft.cells[ctx.h:], state=state_after(values=ctx.head_values, metre=ctx.metre),
                      unit=ctx.unit) is not None,
        SEAM: all(clean_seam(levels=levels, at=at, ctx=ctx, restatement=restatement, leap_fill_seam=leap_fill)
                  for at, restatement, leap_fill in _seams(draft)),
        TRITONE: abs(midi[-1] - midi[-2]) % _OCTAVE_ST != _TRITONE_ST,
        LEADING_NOTE: not duty_broken(levels=levels, degrees=degrees, key=ctx.home_key, bound_from=ctx.h,
                                      closed=True, natural_minor=ctx.natural_minor),
        BROKEN_CHORDS: sum(operation.kind in broken_chords(ctx.head_class) for operation in draft.operations)
        <= _BROKEN_CHORD_FIGURES_MAX,
    }
    assert tuple(passes) == DRAFT_FAULTS, f"the checks {tuple(passes)} are not the named refusals {DRAFT_FAULTS}"
    return tuple(name for name, ok in passes.items() if not ok)


def library_attempts(*, cls: str, metre: tuple[int, int], n_bars: int, home_key: str, opening_degree: int,
                     rng: random.Random, rhythm: RhythmSource, head_rhythm_policy: str,
                     attempts: int, natural_minor: bool = False) -> Iterator[Attempt]:
    """The composer's drafts of one subject, in order, each with the refusals it earns: a draft and its
    DRAFT_FAULTS (empty: admitted), or a draft's named refusal (subject_library_draft.DRAFT_REFUSALS) and ()."""
    assert isinstance(metre, tuple) and attempts >= 1, (
        f"metre {metre!r} and {attempts} attempts: pass the metre as a (num, den) tuple and at least one attempt")
    drawn: RhythmDraw = rhythm.draw(rng=rng)
    assert drawn.rest_cells == 0, (
        f"the rhythm envelope rests {drawn.rest_cells} cells of its breath, but a library subject's hold is a "
        f"lengthening, never a rest (subject_quality_first.md A2): compose the library on a legato rhythm source "
        f"(the sweep's `inventions`)")
    for _ in range(attempts):
        draft: LibraryDraft | str = library_draft(
            cls=cls, metre=metre, n_bars=n_bars, home_key=home_key, opening_degree=opening_degree, drawn=drawn,
            head_rhythm_policy=head_rhythm_policy, rng=rng, natural_minor=natural_minor)
        yield draft, (() if isinstance(draft, str) else draft_faults(draft))


def subject_of(draft: LibraryDraft) -> Subject:
    """The admitted *draft* as a Subject: spelled with the leading-tone raise, legato, its zones truthful."""
    ctx = draft.ctx
    degrees: tuple[int, ...] = tuple(line_degrees(levels=draft.levels, opening_degree=ctx.opening_degree))
    alteration: list[int] = leading_tone_alterations(list(degrees), list(draft.levels), ctx.home_key,
                                                     natural_minor=ctx.natural_minor)
    return Subject(
        degrees=degrees, pitch_levels=draft.levels, durations=tuple(cells * ctx.unit for cells in draft.cells),
        alteration=tuple(alteration) if any(alteration) else None,
        zones=SubjectZones(kopfmotiv_end=ctx.h, fortspinnung_end=draft.chain_end, kadenz_end=len(draft.levels),
                           codetta_end=None),
        gesture=draft.gesture, home_key=ctx.home_key, metre=ctx.metre, sounding=None)


def compose_library_subject(*, cls: str, metre: tuple[int, int], n_bars: int, home_key: str, opening_degree: int,
                            rng: random.Random, rhythm: RhythmSource, head_rhythm_policy: str,
                            attempts: int = LIBRARY_ATTEMPTS, natural_minor: bool = False) -> Subject | None:
    """One library subject of head class *cls*, or None when none of *attempts* drafts passes every refusal."""
    for draft, faults in library_attempts(cls=cls, metre=metre, n_bars=n_bars, home_key=home_key,
                                          opening_degree=opening_degree, rng=rng, rhythm=rhythm,
                                          head_rhythm_policy=head_rhythm_policy, attempts=attempts,
                                          natural_minor=natural_minor):
        if not isinstance(draft, str) and not faults:
            return subject_of(draft)
    return None


def unit_calls(*, n: int, archetype: str, home_key: str, opening_degree: int,
               seed: int) -> list[tuple[str, random.Random]]:
    """The batch's *n* composer calls for one sweep unit: subject i's head class (library_schedule under
    *archetype*) and its own stream (A8)."""
    return [(cls, stream_rng(home_key, opening_degree, seed, i))
            for i, cls in enumerate(library_schedule(n, archetype))]


def compose_batch(*, n: int, metre: tuple[int, int], n_bars: int, home_key: str, opening_degree: int,
                  archetype: str, seed: int, rhythm: RhythmSource, head_rhythm_policy: str,
                  natural_minor: bool = False) -> list[Subject]:
    """Up to *n* library subjects across the class schedule for *archetype*, deterministic in the unit's
    (home_key, opening_degree, seed); a class draw that composes nothing is skipped."""
    out: list[Subject] = []
    for cls, rng in unit_calls(n=n, archetype=archetype, home_key=home_key, opening_degree=opening_degree,
                               seed=seed):
        subject: Subject | None = compose_library_subject(
            cls=cls, metre=metre, n_bars=n_bars, home_key=home_key, opening_degree=opening_degree, rng=rng,
            rhythm=rhythm, head_rhythm_policy=head_rhythm_policy, natural_minor=natural_minor)
        if subject is not None:
            out.append(subject)
    return out
