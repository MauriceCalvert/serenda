# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the CHORD CENSUS on the HAND-READ ROOTS of Bach's solo-cello preludes (M-A).

    .venv\Scripts\python.exe tools\mine_cello_prelude_census.py --db D:\projects\serenda\corpus\canonical.db

WHAT IS MEASURED. For every HAND-READ chord span of BWV 1007, 1008 and 1009 -- the span running from one
hand root change to the next -- which chord MEMBERS actually sound against that root, which note is
LOWEST, what QUALITY the sounding pitches decide, where the chord changes INSIDE a bar, and whether a
sounding SEVENTH is prepared and resolved. Writes `data/mined/cello_preludes/census.yaml`. A measurement,
never a gate: exit code 0.

WHY THE HAND ROOTS. The M2 chord reader is 0.63 strict / 0.67 on roots on hard core bars and its main
error class is a spurious seventh (cello_prelude.md S0, S7), so its QUALITY is not design-grade. The
harmonic authority here is the hand root grid `_HAND_ROOTS` in `tools/mine_cello_prelude_chains.py`, which
`chains.yaml` publishes and scores. This tool imports that table (never a copy) and asserts the published
`chains.yaml` position counts equal it. The reader is read for ONE purpose only: to score its quality
labels against this census and publish the disagreement rate.

POPULATION. The family ruled 2026-09-17 (cello_prelude.md S6 R1): the preferred movement 1 of BWV 1007,
1008 and 1009, selected by catalogue query (strands' `_select`), never by a hard-coded id. Each is one
metre segment (asserted). n = 3 PRELUDES: several devices below occur once, and the rows say so.

INPUTS -- REUSED, never re-derived (A007); each asserted to carry this DB's corpus stamp and movement ids:
  * NOTES: strands' `_tones` -- the merged single line, same-pitch duplicates dropped, sequencer-realised
    trills reduced to their first onset, each tone carrying its onset, its MIDI gate and its IOI to the
    next onset group.
  * WEIGHT: the harmony tool's own metric weights, `_levels` / `_weight` (bar 1.0, half bar 0.75, beat
    0.5, sub-beat 0.35, sub-sub-beat 0.25, finer 0.2, off-grid 0.15), and its `_mass`: a note's weight
    contribution is its sounding length inside the span times its onset's metric weight. The length is
    the INTER-ONSET INTERVAL (CLAUDE.md: `Duration` is the IOI; `release_tick` is a gate, never
    notation), clipped to the span.
  * SPANS: chains' `_HAND_ROOTS` and `_time`; the span runs from its hand root change to the next, the
    last to the end of the part. A hand root is FUNCTIONAL (a diminished chord standing for a rootless
    dominant takes the dominant's root); where the table offers an ALTERNATIVE root the census is taken
    on the PRIMARY one and the row says an alternative exists.
  * LOCAL KEY: chains' `_part` and `_keys_by_bar` over `arc.yaml`'s key regions -- the same regions
    `chains.yaml` uses, bar by bar.
  * SLOTS and FIGURE WINDOWS: strands' Part -- the currency is the part's modal IOI (a sixteenth in all
    three), a SLOT is (onset - span start) / currency, and the FIGURE WINDOW is the half bar in duple
    metres and the beat in simple triple metres. The FIRST FIGURE WINDOW of a span is the figure window
    starting at the span's own start.
  * READER: `implied_harmony.yaml` through strands' `_harmony_doc` and `_chord_windows` -- used for
    nothing but the quality comparison in 3 below.

1. MEMBERS. Every tone STRUCK inside the span is classed by its interval above the hand root: 0 root,
   3 or 4 third, 6 or 7 fifth, 10 or 11 seventh, 1 or 2 ninth, 5 fourth, 8 or 9 sixth. This map is
   strands' `_FUNCTION_OF_INTERVAL` with 8 and 9 moved to `sixth` and 1, 2 and 5 added: strands reads an
   interval against a chord LABEL, where 8 is an augmented fifth and 9 a diminished seventh, but above a
   FUNCTIONAL hand root a rootless dominant spells its flat ninth at 1, and 8 and 9 are the minor and
   major sixth -- BWV 1009 bar 51 sounds B, F and G, where G is the minor sixth and the chord's fifth is
   the diminished F. A tone held in from an earlier span is NOT a member (its count is reported apart).
   Per member and span: the first slot it is struck in, how many times it is struck, its summed weight,
   that weight's share of the span's total, and the share of each interval inside the member -- a member
   can pool two intervals (a minor and a major seventh) over the floor that neither reaches alone.
   TWO READINGS, because a neighbour note sounds as loudly as a chord tone in a broken-chord line:
   ALL-SOUNDING (a member that is struck at all) and WEIGHTED (a member whose weight share reaches
   `_MEMBER_MIN_WEIGHT_SHARE`). The weighted reading is the census; the sensitivity block re-counts the
   qualities at every share in `_SENSITIVITY_SHARES`, so the threshold's reach is on the page.
2. THE LOWEST NOTE. The lowest pitch STRUCK in the span and its slot, with TWO degrees. `degree` is the
   task's five-way vocabulary read straight off the interval above the hand root (0 root, 3 or 4 third,
   6 or 7 fifth, 10 or 11 seventh, everything else non_chord). `degree_decided` is the stricter reading:
   the name holds only when the interval is the very one that member was decided at, so a lowest note
   under the weight floor reads non_chord. The exact interval is printed beside both.
3. QUALITY, from the sounding pitch classes against the hand root, with the bar's local key printed.
   The third is 4 when a major third sounds, else 3; when BOTH sound the greater weight decides and the
   row is flagged. The fifth is 7, else 6; the seventh is 10, else 11. Then: major, minor, diminished,
   major_flat5, dom7, minor7, halfdim7, dom7_flat5, major7, minor_major7, dim_major7; sus4 when no third
   sounds, a fourth does AND that fourth resolves down to a third of the SAME root in the next span
   (BWV 1007 bar 40's G4 -> F#4; a fourth that is only the bass pedal, BWV 1009 bar 47's G2 under D7,
   is not a suspension). cadential_64 is a FLAG, not a quality (a triad whose lowest note is its own
   decided fifth and whose next hand root is that note's pitch class -- BWV 1007 bar 39 over the D3
   pedal). A member that does not sound is listed in `missing` and the chord is INCOMPLETE. A span whose
   THIRD never sounds is UNDECIDABLE: nothing in it separates major from minor, and the row says which
   members did sound. A (minor third, no fifth, minor seventh) span names minor7 and carries halfdim7 as
   its ambiguous alternative.
   READER COMPARISON: the reader window covering the most of the hand span (ties to the earlier) is that
   span's reader label. Three rates: the root disagreement, the quality disagreement among the spans whose
   roots agree, and the joint one. Only spans whose census quality is decidable and whose reader window
   carries a chord are scored; the rest are counted apart. Each quality disagreement is classed by
   DIRECTION -- the reader adds a seventh the census does not hear, drops one it does, or names another
   quality of the same family -- because the doc's named error class is a spurious seventh. The root rate
   is NOT the reader's error rate on its own terms: a hand root is functional, so a diminished chord the
   reader roots literally can never agree; `chains.yaml` scores that variant.
   Also pooled, per member: the slot histogram of its FIRST strike over the spans it sounds in, and how
   often a span sounding a complete triad completes it inside the first figure window.
4. IN-BAR CHANGES. Every bar the hand grid changes root inside (a hand position at a beat above 1, or two
   positions in one bar): the beat of each change and the roots. BWV 1009 bars 81 and 85 are settled by
   hand in `_IN_BAR_SETTLED` with their notes printed, because the published hand grid reads one root in
   each and the two round-2 hand readers disagreed over bar 81.
5. SEVENTHS. For every span whose WEIGHTED census sounds a seventh (interval 10 or 11), its PRINCIPAL
   seventh pitch is the seventh pitch of greatest weight. PREPARED = that exact MIDI pitch is struck in
   the previous span. RESOLVED = the next span strikes a pitch 1 or 2 semitones below it, at that exact
   pitch, so the resolution is in the same register (strands' resolution frame). Both are also counted
   over ANY seventh pitch of the span, and split by whether the next hand root differs.
6. DOWNBEATS. The hand grid read at every bar's DOWNBEAT: the root of the hand span sounding there, its
   degree in THAT bar's local key (chains' `roman`, as its hand grammar reads a root), and each bar line
   HELD (the next downbeat sounds the same root, whatever the key calls it) or CHANGED. The links between
   successive distinct downbeat roots are classed by chains' own `_motion_pcs`. Two contexts are marked
   because a composition fixes them itself: a bar line inside a STATIC bass pedal (`plan.yaml`
   `g5_bass.pedal_edges`, harmony `static`: the chord cannot change there) and one inside a hand DEVICE
   (a chain or a period-2 run of `chains.yaml`'s primary hand reading: its holds are part of the device).
   Every other bar line is FREE, and the free ones are counted by the mode of the leaving chord's key and
   the degree they leave: how often a chord of that degree is held across the bar line, and where it goes
   when it moves (the arriving root read in ITS bar's key, as the hand grammar reads a move across a region
   seam). These are the solo line walk's own grammar (cello_prelude.md S8.11): the devices carry their own
   links at the model's bars, so the free walk must be measured where the devices are not -- the span
   transition table counts both, and the chains' falling fifths would be drawn twice.
7. APPLIED DOMINANTS. Every hand span whose NEXT root lies a perfect fifth below (+5 semitones, never the
   key's diminished fifth) is counted by the mode of its key and its degree there: APPLIED when its quality
   makes it the dominant of the next chord -- a dom7, or a major triad on a degree whose own triad is not
   major -- else PLAIN. The degree V is left out (the planner makes the key's own dominant a dominant
   wherever it resolves), and so is a span whose third never sounds (nothing says whether it was raised).
   The solo line draws its applied dominants from these shares (cello_prelude.md S8.12).

VALIDATION. `_HAND_SPANS` holds spans read from a note dump of the DB: which of root / third / fifth /
seventh sound at all, the lowest note with its degree, and the weighted quality, each scored against the
tool with the span's notes printed. A field left None is not scored. The hand grid itself is re-checked
against `chains.yaml`'s published position counts, and every input's corpus stamp against the DB.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

import mine_cello_prelude_chains as CH
import mine_cello_prelude_harmony as HARM
import mine_cello_prelude_strands as STR
from analysis.harmony.journey_mine import roman
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from common.constants import PITCH_CLASS_NAMES
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_music import name_to_pc

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "census.yaml"
_INPUTS: dict[str, Path] = {"implied_harmony": _DATA / "implied_harmony.yaml", "arc": _DATA / "arc.yaml",
                            "chains": _DATA / "chains.yaml", "plan": _DATA / "plan.yaml"}
_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_OCTAVE: int = 12
_ROUND: int = 3
_MEMBER_MIN_WEIGHT_SHARE: float = 0.10       # a member counts as sounding when its weight reaches this share
_SENSITIVITY_SHARES: tuple[float, ...] = (0.05, 0.10, 0.15)
_RESOLUTION_STEPS: tuple[int, ...] = (1, 2)  # semitones below: a seventh resolves down by step
_MEMBERS: tuple[str, ...] = ("root", "third", "fifth", "seventh", "ninth", "fourth", "sixth")
_CORE: tuple[str, ...] = ("root", "third", "fifth", "seventh")
_PERFECT_FALLING_FIFTH: int = 5      # semitones UP to the next root: a perfect fifth below
_KEY_DOMINANT: str = "V"
_DOMINANT_SEVENTH: str = "dom7"
_MAJOR: str = "major"
# The degrees whose own triad is major, by mode (natural minor): a major triad there is no alteration.
_MAJOR_TRIAD_DEGREES: dict[str, frozenset[str]] = {"major": frozenset({"I", "IV", "V"}),
                                                    "minor": frozenset({"III", "VI", "VII"})}
_LOWEST_DEGREES: tuple[str, ...] = ("root", "third", "fifth", "seventh", "non_chord")
# strands' interval map with 9 moved to the sixth and 1, 2, 5 added (see the docstring).
_MEMBER_OF_INTERVAL: dict[int, str] = dict(STR._FUNCTION_OF_INTERVAL) | {1: "ninth", 2: "ninth",
                                                                        5: "fourth", 8: "sixth", 9: "sixth"}
# The LOWEST note's degree against the hand root, the task's five-way vocabulary. 8 (augmented fifth /
# minor sixth) and 9 are NOT members: above a functional root they are sixths, never a chord's fifth.
_LOWEST_INTERVALS: dict[int, str] = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth",
                                     10: "seventh", 11: "seventh"}
_THIRDS: tuple[int, ...] = (4, 3)            # a major third decides the third, else a minor one
_FIFTHS: tuple[int, ...] = (7, 6)            # 8 is the MINOR SIXTH above a functional root, never a fifth
_SEVENTHS: tuple[int, ...] = (10, 11)
_FOURTH: int = 5
_PERFECT_FIFTH: int = 7
_INTERVAL_NAME: dict[int, str] = {3: "m3", 4: "M3", 6: "d5", 7: "P5", 10: "m7", 11: "M7"}
_TRIAD_NAMES: dict[tuple[int, int], str] = {(4, 7): "major", (3, 7): "minor", (3, 6): "diminished",
                                            (4, 6): "major_flat5"}
_SEVENTH_NAMES: dict[tuple[int, int, int], str] = {
    (4, 7, 10): "dom7", (3, 7, 10): "minor7", (3, 6, 10): "halfdim7", (3, 6, 11): "dim_major7",
    (4, 7, 11): "major7", (3, 7, 11): "minor_major7", (4, 6, 10): "dom7_flat5"}
_UNDECIDABLE: str = "undecidable_third_missing"
_SUS4: str = "sus4"
_QUALITIES: tuple[str, ...] = ("major", "minor", "diminished", "major_flat5", "dom7", "minor7", "halfdim7",
                               "dom7_flat5", "major7", "minor_major7", "dim_major7", _SUS4, _UNDECIDABLE)
# The reader's quality vocabulary, mapped onto this census's names (theory.chord_spelling qualities).
_READER_QUALITY: dict[str, str] = {"major": "major", "minor": "minor", "diminished": "diminished",
                                   "dom7": "dom7", "minor7": "minor7",
                                   "halfdim7": "halfdim7", "major7": "major7",
                                   "minor_major7": "minor_major7"}


# ----------------------------------------------------------------------------------------------
# HAND READINGS (read from a note dump of the DB; the tool prints each span's notes beside them).
# ----------------------------------------------------------------------------------------------

# (work, 'bar.beat', which of root/third/fifth/seventh sound AT ALL, lowest note and its degree,
#  WEIGHTED quality or None when not scored, remark).
_HAND_SPANS: tuple[tuple[str, str, str, str, str | None, str], ...] = (
    ("1007", "1.1", "root third fifth", "G2:root", "major", "G2 D3 B3 A3 ... twice; A3 is a neighbour"),
    ("1007", "2.1", "root third fifth seventh", "G2:fifth", "major",
     "the seventh is the B3 neighbour of C4, struck on weak sixteenths: the reader's spurious-M7 class"),
    ("1007", "3.1", "third seventh", "G2:non_chord", "dom7",
     "F#3-C4 over the G2 pedal: a ROOTLESS V7, and the bass is the eleventh"),
    ("1007", "4.1", "root third seventh", "G2:root", "major", "no D sounds; the F#3 at the bar's last slot leads to bar 5"),
    ("1007", "5.1", "root third fifth seventh", "G2:third", "minor",
     "vi with its minor third in the bass; the D3 late in the bar is not weighted in"),
    ("1007", "6.1", "root third seventh", "C#3:third", "dom7", "C#3-G3-A3: A7 with no E"),
    ("1007", "13.1", "third fifth seventh", "D#3:third", "dom7",
     "D#3 F#3 A3 alone: a ROOTLESS B7 the doc's rootless list does not carry"),
    ("1007", "21.1", "root third fifth seventh", "C2:seventh", "dom7",
     "bars 21-25.2 are one hand span; C2 is a seventh IN THE BASS, and bar 24 opens on a D#4 flat ninth"),
    ("1007", "25.3", "root third fifth", "D2:fifth", "major",
     "half-bar I after the half-bar V7 the reader merges away; the span runs to 26.3, so bar 26's D2 is its lowest note"),
    ("1007", "35.1", "root third seventh", "G3:seventh", "minor",
     "A minor with no E; the single G3 at slot 14 is the lowest note AND is under the weight floor"),
    ("1007", "36.1", "root fifth seventh", "E3:fifth", _UNDECIDABLE, "bariolage on A3: no C# anywhere"),
    ("1007", "37.1", "root third fifth seventh", "D3:root", "major",
     "bars 37-38, the chromatic climb: BOTH thirds sound and the fifth falls under the floor"),
    ("1007", "39.1", "root third fifth", "D3:fifth", "major", "G4 B3 D3 over the D3 pedal: the cadential 6-4"),
    ("1007", "40.1", "root fifth", "D3:root", _SUS4, "G4 over D3 A3, resolving to F#4 in bar 41"),
    ("1007", "41.1", "root third seventh", "D3:root", "dom7", "F#4 C4 D3: V7 with no A"),
    ("1007", "42.1", "root third", "G2:root", "major", "the final chord G2 B3 G4: no fifth"),
    ("1008", "1.1", "root third fifth", "D3:root", "minor", "D3 F3 A3 F3 E3 D3"),
    ("1008", "2.1", "root third fifth seventh", "C#3:third", "dom7",
     "bars 2-3: A DOES sound (bar 2 slot 3, bar 3 slot 8), so the chord is not literally rootless"),
    ("1008", "4.1", "root third fifth seventh", "A2:fifth", "minor7", "F3 G3 A3 F3 D3 C3 A#2 A2, the pivot bar"),
    ("1008", "11.1", "root third fifth seventh", "A2:non_chord", "minor7",
     "Gm7 inside a falling-fifth chain; the lowest note A2 is the ninth. The seventh F3 is the span's LAST "
     "sixteenth (weight share 0.055), so the weighted census calls the span plain minor: a real threshold case"),
    ("1008", "22.1", "root third fifth", "C3:fifth", "major", "one BEAT: C3 A3 G3 F3 completes the triad"),
    ("1008", "22.2", "third fifth seventh", "C#3:third", "dom7", "one beat: C#3 G3 F3 E3, a rootless A7"),
    ("1008", "22.3", "root third", "D3:root", "minor", "one beat: D3 F3 E3 D3, no A"),
    ("1008", "29.3", "root third seventh", "G3:third", "minor7",
     "G3 F4 E4 D4: with no B it could be half-diminished; the hand link called the quality unclear"),
    ("1008", "49.1", "root third fifth seventh", "D3:fifth", "minor",
     "the late iv region: G minor with an E-flat and an F#, both under the floor"),
    ("1008", "51.1", "root third fifth seventh", "F#2:third", "minor",
     "bars 51-52 are one hand span, so the minor third of bar 51 and the major third of bar 52's D7b9 both sound"),
    ("1008", "54.1", "root third fifth seventh", "C#2:third", "dom7", "the rolled C#2 A#2 G3 then a scale down: A7b9"),
    ("1008", "60.1", "root third fifth", "A2:fifth", "minor", "the block chord A2 F3 D4: D minor in second inversion"),
    ("1008", "61.1", "root third fifth", "A2:root", "major",
     "bars 61-62: A2 E3 D4 then A2 E3 C#4, a 4-3 suspension inside one hand span"),
    ("1009", "47.1", "root fifth seventh", "G2:non_chord", _UNDECIDABLE,
     "the chain's first seventh chord: no F# anywhere, and the bass G2 is the eleventh"),
    ("1009", "48.1", "root third fifth", "G2:root", "major", "the chain's complete triad bar"),
    ("1009", "49.1", "root fifth seventh", "G2:fifth", _UNDECIDABLE, "C with B3: no E sounds"),
    ("1009", "51.1", "root fifth seventh", "G2:non_chord", _UNDECIDABLE,
     "B with F3 and A3 but no D; the lowest G2 is the minor sixth, not a fifth"),
    ("1009", "53.1", "root fifth seventh", "G2:seventh", _UNDECIDABLE, "A with G and E but no C"),
    ("1009", "55.1", "root third fifth seventh", "G2:root", "dom7", "G2 F3 B3 D4: the chain's complete G7"),
    ("1009", "71.1", "root third fifth seventh", "C2:root", None,
     "bars 71-72; the A#3 of bar 72 sits just under the weight floor, so the quality is not scored here"),
    ("1009", "81.1", "root third fifth seventh", "C2:root", None,
     "bars 81-83 are ONE hand span but two chords -- C over the new C2 pedal, then bar 83's C7 -- so no single "
     "quality is right and the field is not scored; A#3 alone reaches 0.093 of the span's weight"),
    ("1009", "85.1", "root third fifth seventh", "C2:non_chord", "dom7",
     "C2 G#2 D3 B3 then B3/D3 alternating with C4/E3: E7 over the C2 tonic pedal"),
)

# The two bars the task settles by hand; the published grid reads one root in each.
# (work, bar, hand settlement, whether the grid should carry a second root).
_IN_BAR_SETTLED: tuple[tuple[str, int, str, bool], ...] = (
    ("1009", 81, "beat 1 C2+G2+E3+C4 = C major; beat 2 G2+D3+C4 = G with a suspended fourth; beat 3 B3 "
                 "alone resolves it to the third. So I then V4-3, and the grid's single 81.1 C misses it.", True),
    ("1009", 85, "one chord: C2+G#2+D3+B3 on beat 1, then B3/D3 alternating with C4/E3 for the rest of the "
                 "bar. G#-B-D-E7 over the held C2 tonic pedal; the C is the pedal, not a chord change.", False),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tone:
    """One struck pitch of the merged line, with its metric weight."""
    midi: int
    onset: Fraction
    ioi: Fraction
    weight: float


@dataclass(frozen=True)
class Span:
    """One hand-read chord span: from its hand root change to the next."""
    index: int
    where: str
    bar: int
    beat: int
    start: Fraction
    end: Fraction
    root: int
    root_name: str
    alternative: str | None
    key: str
    tones: tuple[Tone, ...]
    held_in: int


@dataclass(frozen=True)
class Prelude:
    """One prelude: its parts, its hand spans and the reader's windows."""
    number: str
    label: str
    movement: int
    part: STR.Part
    chain_part: CH.Part
    spans: tuple[Span, ...]
    windows: tuple[STR.Window, ...]
    keys: dict[int, CH.Key]


def _load_yaml(name: str) -> dict:
    path = _INPUTS[name]
    assert path.is_file(), f"{path} is missing: run tools/mine_cello_prelude_{name.split('_')[-1]}.py first"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input measured on THIS corpus generation, and naming THESE movements."""
    for name, doc in docs.items():
        assert doc["meta"]["corpus"] == stamp, (
            f"{_INPUTS[name]} was measured on another corpus generation ({doc['meta']['corpus']}) than this "
            f"DB ({stamp}); re-run its tool on this DB first")
    for number, movement in ids.items():
        label = f"BWV {number}"
        assert docs["arc"]["meta"]["movement_ids"].get(label) == movement, (
            f"{_INPUTS['arc']}: {label} is movement {docs['arc']['meta']['movement_ids'].get(label)}, "
            f"this DB says {movement}")
        assert docs["chains"]["meta"]["movement_ids"].get(label) == movement, (
            f"{_INPUTS['chains']}: {label} is movement {docs['chains']['meta']['movement_ids'].get(label)}, "
            f"this DB says {movement}")
        assert docs["plan"]["meta"]["movement_ids"].get(label) == movement, (
            f"{_INPUTS['plan']}: {label} is movement {docs['plan']['meta']['movement_ids'].get(label)}, "
            f"this DB says {movement}")


def validate_hand_grid(chains: dict) -> dict:
    """The hand grid this tool imports is the one chains.yaml published (position counts, bar for bar)."""
    out: dict[str, dict] = {}
    for number in _FAMILY:
        label = f"BWV {number}"
        published = int(chains["validation"]["hand_roots"][label]["positions"])
        imported = len(CH._HAND_ROOTS[number])
        assert published == imported, (
            f"{label}: chains.yaml publishes {published} hand root positions but the imported table has "
            f"{imported}; regenerate chains.yaml from this source before censusing it")
        alternatives = sum(1 for row in CH._HAND_ROOTS[number] if row[2] is not None)
        out[label] = {"hand_root_positions": imported, "positions_with_an_alternative": alternatives,
                      "chains_yaml_positions": published, "agree": True}
    return out


def _weights(number: str, movement: int, conn: sqlite3.Connection) -> tuple[HARM.Part, list[tuple[Fraction, float]]]:
    """The harmony tool's own metric-weight ladder for this prelude's single metre segment."""
    parts, _raw = HARM._parts(conn, number, movement)
    assert len(parts) == 1, f"BWV {number}: {len(parts)} metre segments, expected one"
    return parts[0], HARM._levels(parts[0])


def _tones(harm: HARM.Part, levels: list[tuple[Fraction, float]], raw: list[STR.Tone]) -> list[Tone]:
    """Strands' tones with the harmony tool's metric weight on each onset."""
    return [Tone(midi=t.midi, onset=t.onset, ioi=t.ioi,
                 weight=HARM._weight(t.onset - harm.bar_start(t.bar), levels)) for t in raw]


def _spans(number: str, chain_part: CH.Part, keys: dict[int, CH.Key], tones: list[Tone]) -> list[Span]:
    """The hand grid as spans: each runs from its root change to the next, the last to the part's end."""
    table = CH._HAND_ROOTS[number]
    starts = [CH._time(chain_part, where) for where, _r, _a in table]
    finish = chain_part.bar_start(chain_part.bar_hi) + chain_part.bar_len
    out: list[Span] = []
    for i, (where, root, alternative) in enumerate(table):
        lo = starts[i]
        hi = starts[i + 1] if i + 1 < len(starts) else finish
        assert hi > lo, f"BWV {number} {where}: the hand grid does not advance in time"
        bar, beat = (int(x) for x in where.split("."))
        inside = tuple(t for t in tones if lo <= t.onset < hi)
        assert inside or bar >= chain_part.bar_hi, f"BWV {number} {where}: no note sounds in the span"
        held = sum(1 for t in tones if t.onset < lo and t.onset + t.ioi > lo)
        out.append(Span(index=i, where=where, bar=bar, beat=beat, start=lo, end=hi, root=name_to_pc(root),
                        root_name=root, alternative=alternative, key=keys[bar].name, tones=inside, held_in=held))
    return out


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Prelude:
    """One prelude: notes, weights, hand spans, local keys and the reader's windows."""
    raw, grid, _counts = STR._tones(conn, movement)
    parts = STR._parts(conn, number, movement, docs["implied_harmony"]["parts"], raw, grid)
    assert len(parts) == 1, f"BWV {number}: {len(parts)} metre segments, expected one"
    part, block = parts[0]
    harm, levels = _weights(number, movement, conn)
    chain_part = CH._part(number, movement, docs["implied_harmony"])
    keys = CH._keys_by_bar(chain_part, docs["arc"]["parts"][f"BWV {number}"])
    tones = _tones(harm, levels, raw)
    return Prelude(number=number, label=f"BWV {number}", movement=movement, part=part, chain_part=chain_part,
                   spans=tuple(_spans(number, chain_part, keys, tones)), windows=tuple(STR._chord_windows(part, block)),
                   keys=keys)


# ----------------------------------------------------------------------------------------------
# 1. Members
# ----------------------------------------------------------------------------------------------

def _interval(midi: int, root: int) -> int:
    return (midi - root) % _OCTAVE  # lawcheck: L028 pitch-class interval fold


def _mass(tone: Tone, end: Fraction) -> float:
    """The harmony tool's own mass: sounding length inside the span times the onset's metric weight."""
    return HARM._mass(HARM.Note(onset=tone.onset, end=tone.onset + tone.ioi, midi=tone.midi, bar=0,
                                group=0, weight=tone.weight), tone.onset, end)


def stat_intervals(span: Span) -> dict[int, dict]:
    """Per interval class above the hand root: first slot order, strikes and summed weight."""
    out: dict[int, dict] = {}
    for tone in span.tones:
        step = _interval(tone.midi, span.root)
        row = out.setdefault(step, {"first_onset": tone.onset, "count": 0, "weight": 0.0, "pitches": []})
        row["count"] += 1
        row["weight"] += _mass(tone, span.end)
        if tone.midi not in row["pitches"]:
            row["pitches"].append(tone.midi)
    return out


def _slot(part: STR.Part, span: Span, onset: Fraction) -> int | str:
    return STR._slot_out((onset - span.start) / part.currency)  # lawcheck: L028 time over time, a conversion to currency units


def stat_members(part: STR.Part, span: Span, intervals: dict[int, dict], total: float) -> dict[str, dict]:
    """Per member class: the first slot struck, the strikes, the weight and its share of the span."""
    out: dict[str, dict] = {}
    for step, row in sorted(intervals.items()):
        member = _MEMBER_OF_INTERVAL[step]
        seen = out.setdefault(member, {"intervals": [], "first_onset": row["first_onset"], "count": 0,
                                       "weight": 0.0, "pitches": []})
        seen["intervals"].append(step)
        seen["first_onset"] = min(seen["first_onset"], row["first_onset"])
        seen["count"] += row["count"]
        seen["weight"] += row["weight"]
        seen["pitches"] += row["pitches"]
    return {member: {"intervals": seen["intervals"], "first_slot": _slot(part, span, seen["first_onset"]),
                     "strikes": seen["count"], "weight": round(seen["weight"], _ROUND),
                     "weight_share": round(seen["weight"] / total, _ROUND) if total else None,
                     "interval_shares": {str(step): round(intervals[step]["weight"] / total, _ROUND)
                                         for step in seen["intervals"]} if total else None,
                     "pitches": [pitch_name(m) for m in sorted(seen["pitches"])]}
            for member, seen in sorted(out.items(), key=lambda kv: _MEMBERS.index(kv[0]))}


def stat_sounding(intervals: dict[int, dict], total: float, floor: float) -> frozenset[int]:
    """The interval classes that sound: all of them at floor 0, else those reaching the weight share."""
    return frozenset(step for step, row in intervals.items() if total and row["weight"] / total >= floor)


def stat_first_window(part: STR.Part, span: Span, chosen: dict[str, int | None]) -> bool | None:
    """Whether root, third and fifth are all struck inside the span's FIRST figure window."""
    if part.figure_len is None:
        return None
    hi = min(span.start + part.figure_len, span.end)
    early = {_interval(t.midi, span.root) for t in span.tones if t.onset < hi}
    return all(chosen[member] in early for member in ("root", "third", "fifth"))


# ----------------------------------------------------------------------------------------------
# 2. The lowest note
# ----------------------------------------------------------------------------------------------

def stat_lowest(part: STR.Part, span: Span, chosen: dict[str, int | None]) -> dict:
    """The lowest struck pitch, its slot, its degree against the hand root and against the DECIDED members."""
    lowest = min(t.midi for t in span.tones)
    first = min(t.onset for t in span.tones if t.midi == lowest)
    step = _interval(lowest, span.root)
    return {"pitch": pitch_name(lowest), "slot": _slot(part, span, first), "interval": step,
            "degree": _LOWEST_INTERVALS.get(step, "non_chord"),
            "degree_decided": next((m for m in _CORE if chosen[m] == step), "non_chord")}


# ----------------------------------------------------------------------------------------------
# 3. Quality
# ----------------------------------------------------------------------------------------------

def stat_chosen(intervals: dict[int, dict], sounding: frozenset[int]) -> dict[str, int | None]:
    """Which interval decides each member: a major third beats a minor one only on weight."""
    thirds = [step for step in _THIRDS if step in sounding]
    third = max(thirds, key=lambda step: intervals[step]["weight"]) if len(thirds) == 2 else (
        thirds[0] if thirds else None)
    return {"root": 0 if 0 in sounding else None, "third": third,
            "fifth": next((step for step in _FIFTHS if step in sounding), None),
            "seventh": next((step for step in _SEVENTHS if step in sounding), None)}


def stat_quality(chosen: dict[str, int | None], sounding: frozenset[int], resolves: bool | None = None) -> dict:
    """The quality the sounding pitch classes decide, with the members that never sound named.

    A span with no third but a sounding fourth is a SUS4 only when that fourth resolves down to a third
    of the same root in the next span (BWV 1007 bar 40's G4 -> F#4). A fourth that is simply the bass
    pedal under a rootless chord (BWV 1009 bar 47's G2 under D7) leaves the quality undecidable."""
    third, fifth, seventh = chosen["third"], chosen["fifth"], chosen["seventh"]
    missing = [member for member in _CORE if chosen[member] is None and member != "seventh"]
    if third is None and _FOURTH in sounding and resolves:
        return {"name": _SUS4, "missing": missing, "decidable": False, "alternative": None}
    if third is None:
        return {"name": _UNDECIDABLE, "missing": missing, "decidable": False, "alternative": None}
    heard = fifth if fifth is not None else _PERFECT_FIFTH
    name = _TRIAD_NAMES.get((third, heard)) if seventh is None else _SEVENTH_NAMES.get((third, heard, seventh))
    spelled = f"other({_INTERVAL_NAME[third]}+{_INTERVAL_NAME[heard]}" + (
        f"+{_INTERVAL_NAME[seventh]})" if seventh is not None else ")")
    ambiguous = "halfdim7" if (fifth is None and third == 3 and seventh == 10) else None
    return {"name": name if name is not None else spelled, "missing": missing, "decidable": True,
            "alternative": ambiguous}


def stat_flags(span: Span, nxt: Span | None, chosen: dict[str, int | None], sounding: frozenset[int],
               lowest: dict) -> list[str]:
    """Named voicing facts a quality label cannot carry (rootless, both thirds, 6-4, 4-3)."""
    out: list[str] = []
    if chosen["root"] is None:
        out.append("rootless")
    if chosen["third"] is None:
        out.append("third_never_sounds")
    if 3 in sounding and 4 in sounding:
        out.append("both_thirds_sound")
    if chosen["fifth"] is not None and lowest["interval"] == chosen["fifth"] and nxt is not None and (
            nxt.root == (span.root + chosen["fifth"]) % _OCTAVE):  # lawcheck: L028 pitch-class fold of root plus interval
        out.append("cadential_64")
    if _FOURTH in sounding and chosen["third"] is not None:
        out.append("fourth_and_third_both_sound")
    if span.held_in:
        out.append("opens_under_a_held_note")
    return out


def stat_sus_resolution(span: Span, nxt: Span | None) -> bool | None:
    """A sounding fourth resolving down by step to a third of the SAME root in the next span."""
    fourths = [t.midi for t in span.tones if _interval(t.midi, span.root) == _FOURTH]
    if not fourths or nxt is None or nxt.root != span.root:
        return None
    thirds = {t.midi for t in nxt.tones if _interval(t.midi, span.root) in _THIRDS}
    return any(midi - step in thirds for midi in fourths for step in _RESOLUTION_STEPS)


# ----------------------------------------------------------------------------------------------
# 5. Sevenths
# ----------------------------------------------------------------------------------------------

def _seventh_pitches(span: Span) -> list[int]:
    return sorted({t.midi for t in span.tones if _interval(t.midi, span.root) in _SEVENTHS})


def stat_seventh(span: Span, previous: Span | None, nxt: Span | None, intervals: dict[int, dict],
                 chosen: dict[str, int | None]) -> dict | None:
    """A sounding seventh: its principal pitch, whether it is prepared, and whether it resolves down."""
    if chosen["seventh"] is None:
        return None
    pitches = _seventh_pitches(span)
    weight = {midi: sum(_mass(t, span.end) for t in span.tones if t.midi == midi) for midi in pitches}
    principal = max(pitches, key=lambda midi: (weight[midi], -midi))
    before = {t.midi for t in previous.tones} if previous is not None else set()
    after = {t.midi for t in nxt.tones} if nxt is not None else set()
    down = [midi for midi in pitches if any(midi - step in after for step in _RESOLUTION_STEPS)]
    return {"interval": chosen["seventh"], "pitches": [pitch_name(m) for m in pitches],
            "principal": pitch_name(principal), "prepared": principal in before,
            "resolves_down_in_register": principal in down, "prepared_any": bool(set(pitches) & before),
            "resolves_any": bool(down), "root_changes": nxt is not None and nxt.root != span.root,
            "weight_share": round(intervals[chosen["seventh"]]["weight"], _ROUND)}


# ----------------------------------------------------------------------------------------------
# The span row, and the pooled counts
# ----------------------------------------------------------------------------------------------

def span_row(p: Prelude, i: int) -> dict:
    """Every measurement of one hand span, on the weighted reading with the all-sounding one beside it."""
    span = p.spans[i]
    previous = p.spans[i - 1] if i else None
    nxt = p.spans[i + 1] if i + 1 < len(p.spans) else None
    intervals = stat_intervals(span)
    total = sum(row["weight"] for row in intervals.values())
    weighted = stat_sounding(intervals, total, _MEMBER_MIN_WEIGHT_SHARE)
    everything = stat_sounding(intervals, total, 0.0)
    chosen = stat_chosen(intervals, weighted)
    lowest = stat_lowest(p.part, span, chosen)
    resolves = stat_sus_resolution(span, nxt)
    return {"where": span.where, "bars": _bar_text(p, span), "at": p.chain_part.at(span.bar),
            "root": span.root_name, "alternative_root": span.alternative, "local_key": span.key,
            "beats": _beats(p, span), "notes": len(span.tones), "weight": round(total, _ROUND),
            "members": stat_members(p.part, span, intervals, total),
            "sounding_weighted": sorted(weighted), "sounding_all": sorted(everything),
            "quality": stat_quality(chosen, weighted, resolves),
            "quality_all_sounding": stat_quality(stat_chosen(intervals, everything), everything, resolves)["name"],
            "lowest": lowest, "flags": stat_flags(span, nxt, chosen, weighted, lowest),
            "fourth_resolves_to_third": resolves,
            "triad_in_first_figure_window": stat_first_window(p.part, span, chosen),
            "seventh": stat_seventh(span, previous, nxt, intervals, chosen),
            "reader": stat_reader_label(p, span)}


def _bar_text(p: Prelude, span: Span) -> str:
    last = max(t.onset for t in span.tones) if span.tones else span.start
    hi = int((last - p.chain_part.bar_start(p.chain_part.bar_lo)) / p.chain_part.bar_len) + p.chain_part.bar_lo  # lawcheck: L028 time over bar length, a coordinate conversion to a bar index
    return f"{span.bar}" if hi == span.bar else f"{span.bar}-{hi}"


def _beats(p: Prelude, span: Span) -> str:
    return str((span.end - span.start) / p.chain_part.beat)  # lawcheck: L028 time over beat length, a conversion to beats


def stat_reader_label(p: Prelude, span: Span) -> dict:
    """The reader window covering the most of this hand span (ties to the earlier one)."""
    overlap = [(min(w.hi, span.end) - max(w.lo, span.start), i, w) for i, w in enumerate(p.windows)
               if w.lo < span.end and w.hi > span.start]
    assert overlap, f"{p.label} {span.where}: no reader window covers the hand span"
    _size, _i, window = max(overlap, key=lambda row: (row[0], -row[1]))
    chord = window.chord
    return {"chord": None if chord is None else chord.name, "windows_overlapped": len(overlap),
            "root_agrees": None if chord is None else chord.root == span.root}


def stat_census(rows: list[dict]) -> dict:
    """The pooled member census: how often each member sounds, and the incomplete chords."""
    n = len(rows)
    counts = Counter()
    for row in rows:
        for member in _MEMBERS:
            counts[member] += int(member in row["members"])
            counts[f"{member}_weighted"] += int(_MEMBER_OF_INTERVAL.get(0) is not None and any(
                step in row["sounding_weighted"] for step, name in _MEMBER_OF_INTERVAL.items() if name == member))
        counts["triad_complete_first_window"] += int(row["triad_in_first_figure_window"] is True)
        counts["seventh_sounds"] += int(row["seventh"] is not None)
        counts["triad_complete"] += int(all(m in row["members"] for m in ("root", "third", "fifth")))
    complete = counts["triad_complete"]
    return {"spans": n, "first_slot_struck": stat_first_slots(rows),
            "spans_sounding_a_complete_triad": complete,
            "of_those_complete_in_the_first_figure_window": counts["triad_complete_first_window"],
            "complete_in_first_window_share_of_complete": round(
                counts["triad_complete_first_window"] / complete, _ROUND) if complete else None,
            "member_sounds_at_all": {m: counts[m] for m in _MEMBERS},
            "member_sounds_weighted": {m: counts[f"{m}_weighted"] for m in _MEMBERS},
            "member_share_weighted": {m: round(counts[f"{m}_weighted"] / n, _ROUND) for m in _MEMBERS},
            "third_never_sounds": n - counts["third"], "root_never_sounds": n - counts["root"],
            "third_under_the_weight_floor": n - counts["third_weighted"],
            "root_under_the_weight_floor": n - counts["root_weighted"],
            "seventh_sounds_weighted": counts["seventh_sounds"],
            "triad_complete_in_first_figure_window": counts["triad_complete_first_window"],
            "triad_complete_share": round(counts["triad_complete_first_window"] / n, _ROUND)}


def stat_first_slots(rows: list[dict]) -> dict:
    """Per member, the slot histogram of its FIRST strike in the span, over the spans it sounds in."""
    out: dict[str, dict] = {}
    for member in _MEMBERS:
        slots = Counter(str(r["members"][member]["first_slot"]) for r in rows if member in r["members"])
        total = sum(slots.values())
        out[member] = {"spans": total, "slot_0": slots["0"],
                       "slot_0_share": round(slots["0"] / total, _ROUND) if total else None,
                       "slots": dict(sorted(slots.items(), key=lambda kv: (len(kv[0]), kv[0])))}
    return out


def stat_rootless(rows: list[dict]) -> dict:
    """Which spans sound no root and which sound no third -- the doc names 1007 b3 and 1008 b2-3."""
    return {"rootless_all_sounding": [r["where"] for r in rows if "root" not in r["members"]],
            "rootless_weighted": [r["where"] for r in rows if "rootless" in r["flags"]],
            "third_never_sounds": [r["where"] for r in rows if "third" not in r["members"]],
            "third_never_sounds_weighted": [r["where"] for r in rows if "third_never_sounds" in r["flags"]]}


def stat_lowest_degrees(rows: list[dict]) -> dict:
    """The lowest note's degree against the hand root, and the slot it is struck in."""
    degrees = Counter(r["lowest"]["degree"] for r in rows)
    slots = Counter(str(r["lowest"]["slot"]) for r in rows)
    n = len(rows)
    return {"spans": n, "degree_counts": {d: degrees[d] for d in _LOWEST_DEGREES},
            "degree_shares": {d: round(degrees[d] / n, _ROUND) for d in _LOWEST_DEGREES},
            "slot_counts": dict(sorted(slots.items(), key=lambda kv: (len(kv[0]), kv[0]))),
            "slot_0_share": round(slots["0"] / n, _ROUND),
            "non_chord_rows": [f"{r['where']} {r['lowest']['pitch']} interval {r['lowest']['interval']}"
                               for r in rows if r["lowest"]["degree"] == "non_chord"]}


def stat_qualities(rows: list[dict]) -> dict:
    """The quality census, the undecidable count and the incomplete chords by missing member."""
    names = Counter(r["quality"]["name"] for r in rows)
    missing = Counter(m for r in rows for m in r["quality"]["missing"])
    flags = Counter(f for r in rows for f in r["flags"])
    n = len(rows)
    return {"spans": n, "quality_counts": {q: names[q] for q in _QUALITIES if names[q]},
            "other_counts": {q: c for q, c in sorted(names.items()) if q not in _QUALITIES},
            "undecidable": names[_UNDECIDABLE], "undecidable_share": round(names[_UNDECIDABLE] / n, _ROUND),
            "incomplete_spans": sum(1 for r in rows if r["quality"]["missing"]),
            "missing_member_counts": dict(missing), "flag_counts": dict(flags),
            "ambiguous_without_the_fifth": sum(1 for r in rows if r["quality"]["alternative"] is not None),
            "quality_changes_without_the_weight_floor": sum(
                1 for r in rows if r["quality"]["name"] != r["quality_all_sounding"])}


def stat_sensitivity(p: Prelude) -> dict:
    """The quality census re-counted at every weight floor in _SENSITIVITY_SHARES."""
    out: dict[str, dict] = {}
    for floor in _SENSITIVITY_SHARES:
        names: Counter = Counter()
        for i, span in enumerate(p.spans):
            intervals = stat_intervals(span)
            total = sum(row["weight"] for row in intervals.values())
            sounding = stat_sounding(intervals, total, floor)
            resolves = stat_sus_resolution(span, p.spans[i + 1] if i + 1 < len(p.spans) else None)
            names[stat_quality(stat_chosen(intervals, sounding), sounding, resolves)["name"]] += 1
        out[str(floor)] = {"undecidable": names[_UNDECIDABLE], "counts": dict(sorted(names.items()))}
    return out


_SEVENTH_QUALITIES: frozenset[str] = frozenset({"dom7", "minor7", "halfdim7", "major7", "minor_major7",
                                                "dim7", "dom7_flat5", "dim_major7"})


def _quality_error(reader: str, census: str) -> str:
    """Which way a reader quality is wrong: the doc's named error class is a SPURIOUS SEVENTH."""
    theirs, mine = reader in _SEVENTH_QUALITIES, census in _SEVENTH_QUALITIES
    if theirs and not mine:
        return "reader_adds_a_seventh"
    if mine and not theirs:
        return "reader_drops_a_seventh"
    return "same_family_other_quality" if theirs == mine else "other"


def stat_reader_disagreement(rows: list[dict]) -> dict:
    """How wrong the reader's labels are against this census: roots, quality, and both."""
    scored = [r for r in rows if r["reader"]["chord"] is not None and r["quality"]["decidable"]]
    roots = [r for r in rows if r["reader"]["chord"] is not None]
    agree_root = sum(1 for r in roots if r["reader"]["root_agrees"])
    same_root = [r for r in scored if r["reader"]["root_agrees"]]
    agree_quality = sum(1 for r in same_root
                        if _READER_QUALITY.get(r["reader"]["chord"].split(":")[1]) == r["quality"]["name"])
    joint = sum(1 for r in scored if r["reader"]["root_agrees"]
                and _READER_QUALITY.get(r["reader"]["chord"].split(":")[1]) == r["quality"]["name"])
    return {"spans": len(rows), "reader_has_a_chord": len(roots), "unexplained_by_reader": len(rows) - len(roots),
            "census_undecidable_not_scored": len(roots) - len(scored),
            "root_agree": agree_root, "root_disagreement_rate": round(1 - agree_root / len(roots), _ROUND),
            "quality_scored_where_roots_agree": len(same_root), "quality_agree": agree_quality,
            "quality_disagreement_rate": round(1 - agree_quality / len(same_root), _ROUND) if same_root else None,
            "root_and_quality_agree": joint,
            "joint_disagreement_rate": round(1 - joint / len(scored), _ROUND) if scored else None,
            "quality_error_classes": dict(sorted(Counter(
                _quality_error(_READER_QUALITY.get(r["reader"]["chord"].split(":")[1], "other"),
                               r["quality"]["name"]) for r in same_root
                if _READER_QUALITY.get(r["reader"]["chord"].split(":")[1]) != r["quality"]["name"]).items())),
            "rows": [f"{r['where']} hand {r['root']}:{r['quality']['name']} reader {r['reader']['chord']}"
                     for r in scored if not (r["reader"]["root_agrees"] and _READER_QUALITY.get(
                         r["reader"]["chord"].split(":")[1]) == r["quality"]["name"])]}


def stat_in_bar(p: Prelude, rows: list[dict]) -> dict:
    """Every bar the HAND grid changes root inside, with the beat of each change."""
    by_bar: dict[int, list[Span]] = {}
    for span in p.spans:
        by_bar.setdefault(span.bar, []).append(span)
    changes = sorted(bar for bar, spans in by_bar.items() if any(s.beat > 1 for s in spans) or len(spans) > 1)
    out: list[dict] = []
    for bar in changes:
        opening = [s for s in p.spans if s.start <= p.chain_part.bar_start(bar) < s.end]
        assert len(opening) == 1, f"{p.label} bar {bar}: {len(opening)} hand spans sound at its downbeat"
        later = [s for s in by_bar[bar] if s.beat > 1]
        out.append({"bar": bar, "at": p.chain_part.at(bar), "chords_in_bar": 1 + len(later),
                    "opens_on": opening[0].root_name, "change_beats": [s.beat for s in later],
                    "roots": [opening[0].root_name] + [f"{s.where} {s.root_name}" for s in later],
                    "qualities": [next(r["quality"]["name"] for r in rows if r["where"] == s.where)
                                  for s in [opening[0]] + later]})
    return {"bars": p.chain_part.bars, "bars_with_an_in_bar_change": len(out),
            "share": round(len(out) / p.chain_part.bars, _ROUND), "rows": out}


def stat_sevenths(rows: list[dict]) -> dict:
    """Preparation and resolution of every sounding seventh, split by whether the root then changes."""
    sevenths = [r for r in rows if r["seventh"] is not None]
    prepared = [r for r in sevenths if r["seventh"]["prepared"]]
    resolved = [r for r in sevenths if r["seventh"]["resolves_down_in_register"]]
    both = [r for r in sevenths if r["seventh"]["prepared"] and r["seventh"]["resolves_down_in_register"]]
    moving = [r for r in sevenths if r["seventh"]["root_changes"]]
    return {"spans_with_a_seventh": len(sevenths), "prepared": len(prepared), "resolves_down": len(resolved),
            "prepared_and_resolves": len(both),
            "prepared_any_pitch": sum(1 for r in sevenths if r["seventh"]["prepared_any"]),
            "resolves_any_pitch": sum(1 for r in sevenths if r["seventh"]["resolves_any"]),
            "next_root_differs": len(moving),
            "prepared_when_the_root_then_changes": sum(1 for r in moving if r["seventh"]["prepared"]),
            "resolves_when_the_root_then_changes": sum(1 for r in moving if r["seventh"]["resolves_down_in_register"]),
            "minor_seventh": sum(1 for r in sevenths if r["seventh"]["interval"] == _SEVENTHS[0]),
            "major_seventh": sum(1 for r in sevenths if r["seventh"]["interval"] == _SEVENTHS[1]),
            "rows": [f"{r['where']} {r['root']} {r['seventh']['principal']} "
                     f"{'prepared' if r['seventh']['prepared'] else 'unprepared'} "
                     f"{'resolves' if r['seventh']['resolves_down_in_register'] else 'unresolved'}"
                     for r in sevenths]}


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def span_notes(p: Prelude, span: Span) -> str:
    """The span's notes as pitch@slot, so a hand reading can be checked against the page."""
    return " ".join(f"{pitch_name(t.midi)}@{_slot(p.part, span, t.onset)}" for t in span.tones)


def validate_hand_spans(preludes: dict[str, Prelude], measured: dict[str, list[dict]]) -> dict:
    """Every `_HAND_SPANS` reading scored against the tool, with the span's notes printed."""
    agree, scored = Counter(), Counter()
    out: list[dict] = []
    for number, where, members, lowest, quality, remark in _HAND_SPANS:
        p = preludes[number]
        found = [(s, r) for s, r in zip(p.spans, measured[number]) if s.where == where]
        assert len(found) == 1, f"hand span BWV {number} {where}: {len(found)} spans there"
        span, row = found[0]
        tool_members = " ".join(m for m in _CORE if m in row["members"])
        tool_lowest = f"{row['lowest']['pitch']}:{row['lowest']['degree']}"
        checks = {"members_sounding": (members, tool_members), "lowest": (lowest, tool_lowest),
                  "quality": (quality, row["quality"]["name"])}
        for name, (hand, tool) in checks.items():
            if hand is None:
                continue
            scored[name] += 1
            agree[name] += hand == tool
        out.append({"span": f"BWV {number} {where}", "read": remark,
                    "notes": span_notes(p, span),
                    "disagree": {k: f"hand {h} / tool {t}" for k, (h, t) in checks.items()
                                 if h is not None and h != t}})
    return {"spans": len(out), "agree": {k: f"{agree[k]}/{scored[k]}" for k in sorted(scored)},
            "disagreements": sum(1 for r in out if r["disagree"]), "rows": out}


def validate_in_bar_settlements(preludes: dict[str, Prelude]) -> list[dict]:
    """The two bars the task settles by hand (BWV 1009 81 and 85), with every note of the bar."""
    out: list[dict] = []
    for number, bar, settlement, second_root in _IN_BAR_SETTLED:
        p = preludes[number]
        lo = p.chain_part.bar_start(bar)
        hi = lo + p.chain_part.bar_len
        inside = [(t, s) for s in p.spans for t in s.tones if lo <= t.onset < hi]
        assert inside, f"BWV {number} bar {bar}: no note sounds there"
        out.append({"bar": f"BWV {number} bar {bar}", "settlement": settlement,
                    "hand_grid_carries_a_second_root": any(s.bar == bar and s.beat > 1 for s in p.spans),
                    "hand_reading_needs_a_second_root": second_root,
                    "notes": " ".join(f"{pitch_name(t.midi)}@{(t.onset - lo) / p.part.currency}"  # lawcheck: L028 time over time, a conversion to currency units
                                      for t, _s in sorted(inside, key=lambda row: (row[0].onset, row[0].midi)))})
    return out


# ----------------------------------------------------------------------------------------------
# 6. Downbeats
# ----------------------------------------------------------------------------------------------

def _downbeat_roots(p: Prelude) -> list[tuple[int, int, CH.Key]]:
    """(bar, root pc, the bar's own local key) of the hand span sounding at each bar's downbeat."""
    out: list[tuple[int, int, CH.Key]] = []
    for bar in range(p.chain_part.bar_lo, p.chain_part.bar_hi + 1):
        at = p.chain_part.bar_start(bar)
        sounding = [s for s in p.spans if s.start <= at < s.end]
        assert len(sounding) == 1, f"{p.label} bar {bar}: {len(sounding)} hand spans sound at its downbeat"
        out.append((bar, sounding[0].root, p.keys[bar]))
    return out


def _bar_spans(rows: list[dict]) -> list[tuple[int, int]]:
    return [(int(r["bars"][0]), int(r["bars"][1])) for r in rows]


def _inside(line: int, spans: list[tuple[int, int]]) -> bool:
    """The bar line after bar `line` lies inside one of the spans."""
    return any(lo <= line and line + 1 <= hi for lo, hi in spans)


def stat_downbeats(p: Prelude, docs: dict[str, dict]) -> dict:
    """The downbeat grid, its links, and each bar line held or changed, by context (docstring 6)."""
    grid = _downbeat_roots(p)
    tokens = [roman(root_pc=pc, tonic_pc=key.tonic, tonic_mode=key.mode, token_mode="major") for _b, pc, key in grid]
    hand = docs["chains"]["validation"]["hand_roots"][p.label]["hand_reading"]
    devices = _bar_spans(hand["chains"]) + _bar_spans(hand["period_2_runs"])
    static = [(int(r["bars"][0]), int(r["bars"][1])) for r in docs["plan"]["g5_bass"][p.label]["pedal_edges"]["pedals"]
              if r["harmony"] == "static"]
    free: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    moves: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    held_lines = 0
    for (bar, pc, key), (_nb, npc, _nk), token, arriving in zip(grid, grid[1:], tokens, tokens[1:]):
        held = pc == npc
        held_lines += int(held)
        if _inside(bar, static) or _inside(bar, devices):
            continue
        free[key.mode][token]["held" if held else "changed"] += 1
        if not held:
            moves[key.mode][token][arriving] += 1
    distinct = [(pc, key) for i, (_b, pc, key) in enumerate(grid) if i == 0 or grid[i - 1][1] != pc]
    motions = Counter(CH._motion_pcs(a, ka, b, kb) for (a, ka), (b, kb) in zip(distinct, distinct[1:]))
    return {"bars": len(grid),
            "grid": " ".join(f"{b}:{PITCH_CLASS_NAMES[pc]}/{t}" for (b, pc, _k), t in zip(grid, tokens)),
            "degree_counts": dict(sorted(Counter(tokens).items())),
            "links": sum(motions.values()), "link_counts": dict(sorted(motions.items())),
            "bar_lines": len(grid) - 1, "held": held_lines,
            "static_pedal_bar_lines": sum(1 for b, *_ in grid[:-1] if _inside(b, static)),
            "device_bar_lines": sum(1 for b, *_ in grid[:-1] if _inside(b, devices)),
            "free_by_mode": {mode: {t: dict(sorted(c.items())) for t, c in sorted(by.items())}
                             for mode, by in free.items()},
            "free_moves_by_mode": {mode: {t: dict(sorted(c.items())) for t, c in sorted(by.items())}
                                   for mode, by in moves.items()}}


def _pooled_free_holds(blocks: list[dict]) -> dict:
    """The family's free bar lines by mode and leaving degree: held and changed counts, pooled."""
    out: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    for b in blocks:
        for mode, by in b["downbeats"]["free_by_mode"].items():
            for token, counts in by.items():
                out[mode][token].update(counts)
    return {mode: {t: {"held": c["held"], "changed": c["changed"]} for t, c in sorted(by.items())}
            for mode, by in out.items()}


def stat_applied(p: Prelude, rows: list[dict]) -> dict:
    """Per mode and degree, the spans before a perfect falling fifth: applied or plain (docstring 7)."""
    out: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    for span, row, following in zip(p.spans, rows, p.spans[1:]):
        key = p.keys[span.bar]
        token = roman(root_pc=span.root, tonic_pc=key.tonic, tonic_mode=key.mode, token_mode="major")
        quality = row["quality"]["name"]
        if (following.root - span.root) % _OCTAVE != _PERFECT_FALLING_FIFTH or token == _KEY_DOMINANT:
            continue
        if not row["quality"]["decidable"]:
            continue
        own_major = token in _MAJOR_TRIAD_DEGREES[key.mode]
        applied = quality == _DOMINANT_SEVENTH or (quality == _MAJOR and not own_major)
        out[key.mode][token]["applied" if applied else "plain"] += 1
    return {mode: {t: dict(sorted(c.items())) for t, c in sorted(by.items())} for mode, by in out.items()}


def _pooled_applied(blocks: list[dict]) -> dict:
    """The family's applied and plain spans before a perfect falling fifth, by mode and degree."""
    out: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    for b in blocks:
        for mode, by in b["applied_dominants"].items():
            for token, counts in by.items():
                out[mode][token].update(counts)
    return {mode: {t: {"applied": c["applied"], "plain": c["plain"]} for t, c in sorted(by.items())}
            for mode, by in out.items()}


def _pooled_free_moves(blocks: list[dict]) -> dict:
    """The family's free moves by mode, leaving degree and arriving degree, pooled."""
    out: dict[str, dict[str, Counter]] = {"major": defaultdict(Counter), "minor": defaultdict(Counter)}
    for b in blocks:
        for mode, by in b["downbeats"]["free_moves_by_mode"].items():
            for token, counts in by.items():
                out[mode][token].update(counts)
    return {mode: {t: dict(sorted(c.items())) for t, c in sorted(by.items())} for mode, by in out.items()}


# ----------------------------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------------------------

def measure(p: Prelude, docs: dict[str, dict]) -> dict:
    """Every statistic for one prelude, plus the row per hand span."""
    rows = [span_row(p, i) for i in range(len(p.spans))]
    return {"movement": p.movement, "bars": [p.chain_part.bar_lo, p.chain_part.bar_hi],
            "metre": p.part.metre, "home_key": p.chain_part.home.name,
            "currency_whole_notes": str(p.part.currency),
            "figure_window_whole_notes": None if p.part.figure_len is None else str(p.part.figure_len),
            "hand_spans": len(rows), "census": stat_census(rows), "rootless_and_thirdless": stat_rootless(rows),
            "lowest_note": stat_lowest_degrees(rows), "quality": stat_qualities(rows),
            "quality_weight_floor_sensitivity": stat_sensitivity(p),
            "reader_disagreement": stat_reader_disagreement(rows), "in_bar_changes": stat_in_bar(p, rows),
            "sevenths": stat_sevenths(rows), "downbeats": stat_downbeats(p, docs),
            "applied_dominants": stat_applied(p, rows), "rows": rows}


def family(measured: dict[str, dict]) -> dict:
    """The three preludes pooled: n = 3 pieces, so every count is printed beside its share."""
    blocks = [measured[n] for n in _FAMILY]
    spans = sum(b["hand_spans"] for b in blocks)
    pooled = {m: sum(b["census"]["member_sounds_weighted"][m] for b in blocks) for m in _MEMBERS}
    quality: Counter = Counter()
    for b in blocks:
        quality.update(b["quality"]["quality_counts"])
        quality.update(b["quality"]["other_counts"])
    return {"preludes": len(blocks), "hand_spans": spans,
            "member_sounds_weighted": pooled,
            "member_share_weighted": {m: round(pooled[m] / spans, _ROUND) for m in _MEMBERS},
            "third_never_sounds": sum(b["census"]["third_never_sounds"] for b in blocks),
            "root_never_sounds": sum(b["census"]["root_never_sounds"] for b in blocks),
            "triad_complete_in_first_figure_window": sum(
                b["census"]["triad_complete_in_first_figure_window"] for b in blocks),
            "quality_counts": dict(sorted(quality.items())),
            "undecidable": sum(b["quality"]["undecidable"] for b in blocks),
            "lowest_degree_counts": {d: sum(b["lowest_note"]["degree_counts"][d] for b in blocks)
                                     for d in _LOWEST_DEGREES},
            "bars_with_an_in_bar_change": sum(b["in_bar_changes"]["bars_with_an_in_bar_change"] for b in blocks),
            "downbeat_free_holds": _pooled_free_holds(blocks),
            "downbeat_free_moves": _pooled_free_moves(blocks),
            "applied_dominants": _pooled_applied(blocks),
            "sevenths": {k: sum(b["sevenths"][k] for b in blocks)
                         for k in ("spans_with_a_seventh", "prepared", "resolves_down", "prepared_and_resolves",
                                   "next_root_differs", "minor_seventh", "major_seventh")},
            "reader": {k: sum(b["reader_disagreement"][k] for b in blocks)
                       for k in ("reader_has_a_chord", "root_agree", "quality_scored_where_roots_agree",
                                 "quality_agree", "root_and_quality_agree")}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True, help="canonical.db (opened read-only)")
    ap.add_argument("--out", type=Path, default=_OUT, help="output YAML path")
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = open_ro(str(args.db))
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = STR._select(conn, _FAMILY)
    docs = {"implied_harmony": STR._harmony_doc(conn, args.db, ids), "arc": _load_yaml("arc"),
            "chains": _load_yaml("chains"), "plan": _load_yaml("plan")}
    _check_inputs(docs, stamp, ids)
    preludes = {number: build(conn, number, movement, docs) for number, movement in sorted(ids.items())}
    measured = {number: measure(p, docs) for number, p in preludes.items()}
    rows = {number: block["rows"] for number, block in measured.items()}
    doc = {
        "meta": {"measure": "M-A the chord census on the HAND-READ roots",
                 "tool": "tools/mine_cello_prelude_census.py",
                 "slice": {"catalog": "BWV", "catalog_numbers": list(_FAMILY), "ordinal": 1, "preferred": True,
                           "query": " ".join(STR._SELECT_SQL.split())},
                 "movement_ids": dict(sorted(ids.items())), "corpus": stamp,
                 "interpret_version": INTERPRET_VERSION,
                 "inputs": {name: {"path": f"data/mined/cello_preludes/{path.name}",
                                   "sha256": _sha256(path), "stamp": "asserted equal"}
                            for name, path in sorted(_INPUTS.items())},
                 "harmonic_authority": "the hand root grid _HAND_ROOTS in tools/mine_cello_prelude_chains.py, "
                                       "imported, never copied; the reader is scored, never trusted",
                 "parameters": {"member_min_weight_share": _MEMBER_MIN_WEIGHT_SHARE,
                                "sensitivity_shares": list(_SENSITIVITY_SHARES),
                                "resolution_steps_semitones": list(_RESOLUTION_STEPS)},
                 "notes": ["Bars are 1-based; `where` is bar.beat, `at` = (bar - 1) / bars.",
                           "A slot counts the part's currency (its modal IOI) from the SPAN's start.",
                           "Members are decided on the WEIGHTED reading; `sounding_all` is every struck interval.",
                           "n = 3 preludes: several devices below occur once, and the rows name them."]},
        "validation": {"hand_grid": validate_hand_grid(docs["chains"]),
                       "hand_spans": validate_hand_spans(preludes, rows),
                       "in_bar_settlements": validate_in_bar_settlements(preludes)},
        "family": family(measured),
        "preludes": {p.label: measured[number] for number, p in preludes.items()},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=160,
                                                 allow_unicode=False), encoding="utf-8")
    print(f"hand spans: {doc['validation']['hand_spans']['agree']}")
    for label, block in doc["preludes"].items():
        print(label, block["hand_spans"], "spans;", block["quality"]["quality_counts"],
              "reader quality disagreement", block["reader_disagreement"]["quality_disagreement_rate"])
    print(f"wrote {args.out}")
    return 0


_HEADER: str = (
    "# THE CHORD CENSUS on the HAND-READ ROOTS of Bach's solo-cello preludes (M-A).\n"
    "# Measured by tools/mine_cello_prelude_census.py. Family = BWV 1007, 1008, 1009; every span runs from one\n"
    "# HAND root change to the next (the grid in tools/mine_cello_prelude_chains.py, published by chains.yaml).\n"
    "# Which members sound, the lowest note's degree, the quality, the in-bar changes and the sevenths are all\n"
    "# [HAND] on the roots and [MEAS] on the notes. The M2 chord reader is used ONLY to be scored against this\n"
    "# census (`reader_disagreement`); its quality is not design-grade (cello_prelude.md S0, S7).\n"
    "# Members are decided at a weight floor (`meta.parameters.member_min_weight_share`), so every quality is\n"
    "# threshold-dependent [WEAK]: `quality_weight_floor_sensitivity` re-counts them at three floors, and each\n"
    "# row carries `quality_all_sounding`, the reading with no floor at all.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_census.py --db <main>\\corpus\\canonical.db\n"
)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
