"""The line-plan kernel's plain types: its closed set of protections, a protection key (`Mark`) and how two
compare, where an onset sits (`Place`), and what the speller can re-spell there (`Spelling`, `spelling_neutral`).
docs/Tier3_Design/figure_memory.md S4.3 and S3.5, A.0 R33; split out of `line_kernel` (the contract, G and the
ordinal) to hold it to its module budget.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_texture import LINE_PROTECTIONS

# FM S4.3's protections in its order: the closed set a residual's `blocked_by` names (FM S3.5). Its one home
# (L017) is the plan type that asserts it, `common.domain_line_plan`; the kernel reads it from there.
PROTECTIONS: tuple[str, ...] = LINE_PROTECTIONS
# What an adapter states as keys. The safety prefix is split by what each key reads: its state-free
# keys ride `free_marks` beside c1, c2, the lane and the owed root; its edge keys ride `edge_marks`.
FREE_KEYS: frozenset[str] = frozenset({"attack", "held", "prefix", "lane", "root"})
EDGE_KEYS: frozenset[str] = frozenset({"prefix"})


@dataclass(frozen=True)
class Mark:
    """One protection key of one candidate at one onset. A lower `level` is cleaner; at an EQUAL level
    `form` must match G's, so an equal level never substitutes one form for another (the dissonance's
    semitone class, `abs(interval) % 12`; the owed root's octave)."""
    name: str
    level: int
    form: int

    def __post_init__(self) -> None:
        assert self.name in PROTECTIONS, f"Mark {self.name!r}: not one of the kernel's protections {PROTECTIONS}"


def no_worse(*, mine: tuple[Mark, ...], ref: tuple[Mark, ...]) -> bool:
    """FM S4.3 item 3, "compared key by key": every key of *mine* is no worse than the same key of *ref*
    (G's). Never lexicographic -- a better `tier` may not buy a worse `cons` (C2's mechanism 1)."""
    assert [m.name for m in mine] == [r.name for r in ref], (
        f"no_worse: the keys {[m.name for m in mine]} and G's {[r.name for r in ref]} are not one row -- an "
        f"adapter must state the same keys, in the same order, for every candidate at one onset")
    return all(m.level < r.level or (m.level == r.level and m.form == r.form) for m, r in zip(mine, ref))


@dataclass(frozen=True)
class Place:
    """Where one second-voice onset sits, pitch-independent: its part, its 1-based bar, its onset and end
    (whole notes from the piece's start), its chord window (bar, w), the window's quality tones (FM S4.3
    item 6), and the window chord's seventh as a pitch class, None on a triad (item 12). On a SOLVED line (stage
    M1w): *fill* is a weak (fill) onset's window chord tones and the figure note at its attack -- what L's `licence`
    reads -- and *apex* marks G's window apex, the note L's `apex_leap` reads (`planner.spun_line_chain.mark_solved`);
    None and False on every other line."""
    part: int
    bar: int
    onset: Fraction
    end: Fraction
    window: tuple[int, int]
    quality: frozenset[int]
    seventh: int | None
    fill: tuple[frozenset[int], int] | None = None
    apex: bool = False

    def __post_init__(self) -> None:
        assert self.bar >= 1 and self.onset < self.end, f"Place: bar {self.bar}, [{self.onset}, {self.end}) is no onset"
        pcs: frozenset[int] = (self.quality | frozenset(() if self.seventh is None else (self.seventh,))
                               | (frozenset() if self.fill is None else self.fill[0]))
        assert all(0 <= pc < PIECE_OCTAVE_SEMITONES for pc in pcs), f"Place: {sorted(pcs)} are not pitch classes"


# A natural whole tone: the step below a note the speller raises, which the raise widens into an augmented second --
# what pass 2 raises the lower note against, and what `_revert_augmented_seconds` reverts (theory.grid_harmony_spelling).
_RAISED_STEP_ST: int = 2


@dataclass(frozen=True)
class Spelling:
    """What the render's speller can re-spell around one onset of G's line, read off G's surface by the caller (A.0
    R33b): `raised` is X(s), the slot's `raised_natural_pcs` (pass 1) with every pitch class G's FIRST-PASS spelling
    (`spell_line`'s passes 1-2, over every line of the span) raises in that slot -- every raise a natural there can
    suppress or lift; `follows_raisable` whether G's previous note IN THE SAME SPAN lies on a pitch class its own slot
    raises (pass 1's stepwise-descent exception reads the next note); `raised_next` G's next note in the same span, its
    natural MIDI, where G's first pass raises it, else None (the augmented second pass 2 and the reverts read)."""
    raised: frozenset[int]
    follows_raisable: bool
    raised_next: int | None

    def __post_init__(self) -> None:
        assert all(0 <= pc < PIECE_OCTAVE_SEMITONES for pc in self.raised), (
            f"Spelling: {sorted(self.raised)} are not pitch classes")


def spelling_neutral(*, spelling: Spelling, g: int, midi: int) -> bool:
    """A.0 R33b: whether L may depart from G's note *g* to the candidate *midi* (natural pitches) at an onset whose
    speller facts are *spelling* -- a SPELLING-NEUTRAL departure, which sounds natural and re-spells no other note:
    (1) the candidate's and (2) G's pitch class not in X(s); (3) not after a note its own slot raises; (4) neither a
    whole tone below a next note G's first pass raises. The filter's one home is `line_kernel_segment`'s pruning (the
    probe names a move it refuses `spelling`); the caller's post-solve assert (`planner.spun_line_solve`) still
    refuses, never repairs, a surface that disagrees (L030)."""
    return not spelling.follows_raisable and all(
        m % PIECE_OCTAVE_SEMITONES not in spelling.raised  # lawcheck: L028 midi -> pitch class
        and (spelling.raised_next is None or spelling.raised_next - m != _RAISED_STEP_ST) for m in (g, midi))
