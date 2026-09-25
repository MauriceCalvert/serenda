"""THE REPEAT-RUN LAW of an UNACCOMPANIED BOWED line (finding #0491).

A RUN is a maximal stretch of consecutive onsets sounding one pitch; a run of length L contributes
L - 1 repeat LINKS. Measured through the cello mine's own reader over BWV 1007/1008/1009 -- the R1
spec family, the population `cello_prelude_rules_layer.md` S1 promotes rules from -- the family
sounds 25 links in 2280 (0.0110) across 2283 onsets. The law is a SPINE and two partners, each
stated n/n:

- **SPINE: a pitch sounds three or more times running only on an OPEN STRING.** All six of the
  family's three-runs are BWV 1007's, all on MIDI 57 -- the open A -- and all in bars 33-36, its
  dominant-pedal bariolage. A STOPPED pitch sounds three times running **0 of 2283**. A bariolage on
  an open string is a figure; three stopped re-bows are a dead repeat, and nothing but the string
  tells them apart -- which is why a rule keyed on the run's LENGTH alone is refused by the finding.
- **A run never exceeds three**: 0 of 2283 onsets. (The wider family is the envelope, not the rule --
  BWV 1012's bariolage reaches five, every one of its eleven runs beginning on the first onset of a
  beat. The contract promotes the SPEC band.)
- **A run of two is ordinary, rare and a SEAM event**: 13 runs in 2283 onsets, 11 of 13 on a stopped
  pitch and 11 of 13 straddling a beat or a bar line, only 2 sitting inside one beat.

TIERS FOLLOW THE EVIDENCE. The first two clauses are categorical over the spec family, so they are
one ERROR kind (`dead_repeat`) and they gate. The seam clause is 11 of 13 -- a strong habit, not a
law -- so it is a WARNING (`unseated_repeat`), the tier `bar_shape_repeat` and `monotone_pitch_field`
already hold: it informs the audition and steers the generator, and never refuses a piece for
something Bach does twice in three preludes. The links INSIDE a licit open-string run are not read
for the seam: the family's own are its bariolage, which is a figure and not a seam event.

**SCOPE: one voice, bowed.** The population measured is Bach's unaccompanied cello preludes; re-measured
for the violin prelude (V1 step 3, `docs/Tier3_Design/violin_prelude.md` S11.8) over the violin family
F3 -- BWV 1006/1, 1005/4, 1001/4, 1002/2, 1002/4, 1003/4, each read as one line on the violin's own
open strings -- it finds 0 dead repeats, so the law reads any UNACCOMPANIED BOWED line, violin as much
as cello. It is not extended to an ACCOMPANIED line: a repeated note in an accompanied bass is a
different event -- a pulse the other voices move against, and continuo writes it freely -- and nothing
here has measured it. So this reads a piece of exactly ONE voice whose instrument declares open strings
(`bowed_solo`, which the literal-repeat gate's open-string pedal P1 reads too); every other texture and
every keyboard is silent here, not exempted. The open strings arrive from the instrument's own bow
geometry (`Instrument.open_strings`, off the YAML actuator's `reach.strings`), never named again as a
constant: the physical fact lives with the instrument.

**It reads the NOTES, chords intact** (`check_repeat_runs` groups each voice itself). A co-onset chord is
a sonority, not a restatement, so it breaks the run it would join (`repeat_runs`); the voice LINES
`check_piece` builds keep only a chord's lowest member, and read that way BWV 1008/1 bars 59-62 -- four
chords over the stopped A2 -- was a four-run on a stopped pitch, a false error. With the chords intact
it passes, three single stopped A2s still fail, and the cello control's `dead_repeat` goes 12 -> 10
(1008/1 bar 59, 1012/1 bar 30).

The generator half of the same law was the cello weave's figure-window deal, deleted with the weave
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5). The passage engine, which composes both bowed
preludes, is held to it by its census (`tests/solo_line_passage_census_test.py`): no realisation of any gate
placement sounds one pitch three times running (S7.8).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.repetition import notes_by_voice
from common.domain import Note
from theory.metre import beat_length

# The longest run the spec family writes (0 of 2283 onsets above it), and the length from which a run
# needs the open string (0 of 2283 stopped). Module-private: this law is their only reader.
_LICIT_RUN: int = 3


@dataclass(frozen=True)
class RepeatRun:
    """One maximal run of onsets on a single pitch, in the voice that sounds it."""
    voice:  int
    pitch:  int
    onsets: tuple[Fraction, ...]

    @property
    def length(self) -> int:
        return len(self.onsets)


def repeat_runs(*, notes: list[Note], voice: int) -> list[RepeatRun]:
    """Every run of two or more onsets on one pitch in `notes`, in time order.

    An onset sounding MORE than one pitch is a sonority, not a restatement, so it breaks the run it
    would otherwise join -- the solo line's final chord is not a repeat of the note before it."""
    found: list[RepeatRun] = []
    run: list[tuple[Fraction, tuple[int, ...]]] = []
    for onset, pitches in _onsets(notes=notes) + [(Fraction(-1), ())]:
        if not (run and len(pitches) == 1 and len(run[-1][1]) == 1 and pitches == run[-1][1]):
            if len(run) > 1:
                found.append(RepeatRun(voice=voice, pitch=run[0][1][0],
                                       onsets=tuple(one for one, _p in run)))
            run = []
        run.append((onset, pitches))
    return found


def _onsets(*, notes: list[Note]) -> list[tuple[Fraction, tuple[int, ...]]]:
    """The voice's onsets in time order, each with every pitch it sounds."""
    found: dict[Fraction, list[int]] = {}
    for note in notes:
        found.setdefault(note.onset, []).append(note.pitch)
    return [(onset, tuple(found[onset])) for onset in sorted(found)]


def check_repeat_runs(*, notes: list[Note], metre: tuple[int, int],
                      open_strings: dict[int, frozenset[int]] | None) -> list[PieceFault]:
    """The repeat-run law over an unaccompanied bowed line; empty for every other texture.

    `notes` is the piece's every note, chord members included; the voices are grouped here, by the
    repetition gate's own grouping (`checker.repetition.notes_by_voice`), so a chord reaches
    `repeat_runs` whole and breaks a run (module docstring)."""
    by_voice: dict[int, list[Note]] = notes_by_voice(notes=notes)
    voice = bowed_solo(by_voice=by_voice, open_strings=open_strings)
    if voice is None:
        return []
    assert open_strings is not None, "a bowed solo voice was found, so its open strings were given"
    opens = open_strings[voice]
    return [one for run in repeat_runs(notes=by_voice[voice], voice=voice)
            for one in (_dead(run=run, opens=opens), _unseated(run=run, metre=metre))
            if one is not None]


def bowed_solo(*, by_voice: dict[int, list[Note]],
               open_strings: dict[int, frozenset[int]] | None) -> int | None:
    """The one voice this law -- and the literal-repeat gate's P1 -- reads: a piece of a single voice,
    on a body that has open strings. None for every other texture."""
    if open_strings is None or len(by_voice) != 1:
        return None
    voice = next(iter(by_voice))
    return voice if open_strings.get(voice) else None


def _dead(*, run: RepeatRun, opens: frozenset[int]) -> PieceFault | None:
    """The ERROR clauses: a run of three or more off an open string, and any run above three."""
    if run.length < _LICIT_RUN:
        return None
    stopped = run.pitch not in opens
    if not stopped and run.length <= _LICIT_RUN:
        return None
    return PieceFault(
        kind="dead_repeat", onset=run.onsets[0], voices=(run.voice,),
        detail=(f"MIDI {run.pitch} sounds {run.length} times running on "
                f"{'a STOPPED pitch' if stopped else 'an open string'}; the family writes a run of "
                f"{_LICIT_RUN} only on an open string (6 of 6) and never a longer one (0 of 2283 "
                f"onsets), and its open strings here are {sorted(opens)} (#0491)"))


def _unseated(*, run: RepeatRun, metre: tuple[int, int]) -> PieceFault | None:
    """The WARNING clause: a run of two whose two onsets sit inside ONE beat.

    Read only over the runs of two, which is the population the 11 of 13 was measured over; a licit
    open-string run of three is a bariolage and its links are not seam events."""
    if run.length != 2:
        return None
    length = beat_length(metre=metre)
    if run.onsets[0] // length != run.onsets[1] // length:
        return None
    return PieceFault(
        kind="unseated_repeat", onset=run.onsets[0], voices=(run.voice,),
        detail=(f"MIDI {run.pitch} is restated inside one beat; the family's repeated pitch is a SEAM "
                f"event -- 11 of its 13 runs of two straddle a beat or a bar line (#0491)"))
