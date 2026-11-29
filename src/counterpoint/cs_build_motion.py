# Positions are ABSOLUTE diatonic in the statement gate's seat; time is in 16th CELLS.

"""The constructed companion line's KEEP-MOVING obligation (#0498, operator ruling 2026-09-21).

Blind Bob, twice, on two different subjects: *"the companion line stalls in the same half-bar, so
the entry's second half has two pitches in each voice and no motion in either"*, and *"what is
absent is any obligation on the countersubject's tail to go somewhere while the subject is
resting"*. This is that obligation, applied where the composer already refuses a draft and draws
again (`cs_build_compose`) -- a construction rule, never a patch (D008).

**THE RULE: across a half bar in which the SUBJECT sounds ONE pitch, the companion must sound at
least THREE** -- except a half bar starting inside the subject's LAST note, which is the close: there the
companion holds its own last note with the subject's by construction (countersubject_close.md, 2026-09-30). It counts PITCHES because Bob's refusal counts pitches -- two in each voice, and the
figure he names is "the same two-note alternation, played twice", which changes pitch three times
and still says nothing. A held note and a restruck one are the same stillness, and so is an
oscillation between two pitches.

**MEASURED ON BACH BEFORE IT WAS DESIGNED** (`tools/research/probe_joint_stall.py`, over the
countersubject-figure mine's own 54 windows -- voice A's line against the first answer):

  * The grain is the HALF BAR. Over the 35 x/4 movements the construction builds for (126 half
    bars), the subject sounds one pitch through 11, and the companion sounds three or more in
    **10 of those 11**; the single partner sounds two. The companion is never still with it: 0 of
    11, and 0 of the 5 whole bars in the corpus.
  * **The NEGATIVE result, which kills the obvious fix:** at the CROTCHET BEAT there is no spine at
    all. In x/4 Bach's subject sounds one pitch through 71 of 249 beats, and his companion sounds
    one pitch with it in **20 of those 71** -- better than one beat in four, and 33 of 135 over
    every metre. So "the companion must attack whenever the subject rests", the rule the per-beat
    rhythm draw would naturally carry, is refuted by the corpus. The grain had to be the half bar,
    which is the grain Bob named.
  * Nor is the condition "the subject slows": conditioned on the subject sounding at most TWO
    pitches over an x/4 half bar, Bach's companion sounds three or more in only 26 of 37. The
    measurement picks the condition, and it is the subject sounding exactly ONE.
  * Outside x/4 it does not hold (10 of 22, and all three complete joint stalls in the corpus are
    alla breve 2/2 -- BWV 849 twice, BWV 876 -- where a half bar is one minim and both voices
    sustain it). The construction refuses any beat but the crotchet (`cs_build_rhythm`), so x/4 is
    the whole population this rule governs.

A span the subject RESTS through is not a span it stands still through: there is no vertical there
to be inaudible. The subject handed to the construction is contiguous (`sounding` refuses a frame
it does not cover), so the question cannot arise here -- but it does in the probe, where admitting
a rest moves the crotchet census by two spans, and the probe states the same rule.

PITCHES, not attacks: that is the distinction `cs_build_rhythm`'s mined `beat_attacks` table cannot
make -- it counts attacks -- which is why the draw already never rests against a resting beat and
the pair still went limp.

**TWO REACHES, and the second is the audible one.** `compose_countersubject` is called from two
places, and only one of them is the sweep:

  * `cs_build_pairs.constructed_pairs`, the line frame's complex product. A compose DRAWS a
    committed row whose exposition countersubject is already built, so that half of the obligation
    reaches a piece only at the next SWEEP of a line frame. The committed rows are left alone:
    screening them was refused by the same ruling, because Bob's own reading is that the same pause
    works when the other voice moves, so a screen throws away good material.
  * `inversion_counter._construct`, AT COMPOSE TIME -- the free counter-line an inversion entry
    sets against the inverted subject (#0368). That is a companion line against a frozen subject
    exactly as the exposition's countersubject is, so the obligation governs it, and it changes
    pieces today.

MEASURED over the first 200 rows of each frame the live genres draw: the inversion counter-line
changes for 4 of the 200 line-frame rows (the invention's) and 6 of the 200 invertible-frame rows
(the duetto's), and one of those 200 stops admitting an inversion entry at all, its twenty draws
having all stalled. Narrow, because a refused DRAFT costs only a redraw -- the obligation refuses
52 of 240 drafts against a still-tailed subject and still builds all 240 lines.
"""
from fractions import Fraction

from counterpoint.cs_build_line import CELL
from counterpoint.cs_build_tone import Tone, sounding
from theory.metre import bar_length

# The span the rule lives on: half a bar.
_HALVES_PER_BAR: int = 2
# The subject is STILL over a span when it sounds this many pitches through it.
_SUBJECT_STILL: int = 1
# Pitches the companion owes across a half bar the subject spends on one. Three, not two: Bob's
# refusal is "two pitches in each voice", and his two-note alternation sounds two.
_COMPANION_PITCHES: int = 3


def _half_bar_cells(metre: tuple[int, int]) -> int:
    """Half a bar as whole 16th cells.

    Derived in TIME throughout -- the bar's own length (`theory.metre.bar_length`), halved, read on
    the grid both lines are built on (`cs_build_line.CELL`) -- never from the metre's numerator and
    denominator, which is the cross-unit arithmetic L028 forbids and which makes `denominator x 2`
    an intermediate that means nothing.
    """
    cells: Fraction = bar_length(metre=metre) / _HALVES_PER_BAR / CELL
    assert cells.denominator == 1, (
        f"metre {metre} has no whole-cell half bar on the 16th grid the constructed line is built "
        f"on; the keep-moving obligation is stated per half bar (#0498)")
    return int(cells)


def pitches_sounded(line: list[Tone], lo: int, hi: int) -> int:
    """How many DISTINCT pitches *line* sounds across cells [lo, hi): the one held into the span
    plus every pitch attacked inside it. A hold and a restruck unison both sound one; a two-note
    alternation sounds two however often it repeats."""
    heard: set[int] = {line[sounding(line, lo)].midi}
    for tone in line:
        if lo <= tone.onset < hi:
            heard.add(tone.midi)
    return len(heard)


def keeps_moving(*, subject: list[Tone], line: list[Tone], metre: tuple[int, int]) -> bool:
    """Whether *line* honours the keep-moving obligation against the frozen *subject*: in every half
    bar where the subject sounds one pitch, the companion sounds at least three. A half bar starting
    inside the subject's last note is the CLOSE (2026-09-30), where the companion holds its own last
    note with it by construction, and is not judged."""
    half: int = _half_bar_cells(metre)
    span: int = subject[-1].end
    assert span % half == 0, (
        f"the subject spans {span} cells, not whole half bars of {half}; a countersubject is "
        f"constructed over whole bars (cs_build_compose)")
    for lo in range(0, span, half):
        if lo >= subject[-1].onset:
            break  # the close: the pair stands still together only on its shared last note (cs_build_rhythm)
        if (pitches_sounded(subject, lo, lo + half) == _SUBJECT_STILL
                and pitches_sounded(line, lo, lo + half) < _COMPANION_PITCHES):
            return False
    return True
