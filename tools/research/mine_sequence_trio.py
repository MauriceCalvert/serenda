# lawcheck: M008 analysis tool -- the R15 sequence-trio instrument: per-bar readers, population tallies and the pre-registered verdict are one measurement read together
"""mine_sequence_trio -- R15: what Bach's voices do in 3-voice SEQUENCE bars.

Design: docs/Tier3_Design/prelude_voices.md revision 4 -- sec 9 R15 ((d) measure first, and the one-path
constraint), sec 4.4 device table (HEAD's sequence family: `spun_parallel` shadow, `spun_suspension` on V/V),
sec 10 S0 "Sequence trio (R15)". Stages data/mined/nvoice/sequence_trio_3v/ (sequence_trio.yaml, provenance.json).

POPULATIONS (tools/research/nvoice_corpus.py): fig13 (R2; 846 out); fig13_no_0405 (#0405: the device recovery spells roots
against the catalogue home key, so 873.1 and 966.1 are run out once); BWV 846.1 alone (its own texture, reported,
never pooled); prel2fig (N=2 through the same code: the one-path constraint asks whether HEAD's 2-voice sequence
family is Bach's own at N=2).

DEVICE RECOVERY is HEAD's, never re-implemented: `analysis.device.detect_slice.analyse_piece` on the LIVE movement,
then `nvoice_corpus.device_labels_from`'s most-specific precedence (`RULE_TEXT` states the rule).

Every definition (`DEFINITIONS`) and the verdict rule (`VERDICT_RULE`) were written before the first run, with the
expectations pre-registered in `data/mined/nvoice/sequence_trio_3v/preregistration.yaml`, which this tool READS
(#0524: a prediction is data, not code -- the operator's 2026-09-18 ruling). The design states no band for R15, so
those expectations are this tool's INFERENCE, not design predictions; a miss is reported, never tuned away.

  .venv\\Scripts\\python.exe tools\\research\\mine_sequence_trio.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import bisect
import collections
import math
import sqlite3
import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

import yaml

from analysis.device.detect_slice import analyse_piece
from analysis.io.corpus_provenance import stamp_of, to_json
from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_PERFECT_SEMITONE_CLASSES
from theory.metre import is_strong_beat_onset

import nvoice_corpus as nc
import nvoice_preregistration as pre
from nvoice_rank import CLASS_PRINCIPAL, CLASS_RUNNER, CLASS_SECONDARY, RANK_NAMES
import texture_grammar_stats as st

TOPIC = "sequence_trio_3v"
OUTPUT_FILE = "sequence_trio.yaml"
SEQUENCE_DEVICES = ("D.sequence.up", "D.sequence.down")
BASELINE_EXCLUDED = ("D.close", "D.solo", "D.pedal")   # a cadence, one voice, a held bass: not comparison texture
STRATUM_SEQUENCE = "sequence"
STRATUM_BASELINE = "baseline"
# A007: the rank vocabulary AND the companion class have ONE home, `nvoice_rank`.
CONFIG_NONE = "none"
CONFIG_MULTI = "multi"
CLASS_NO_LONE = "no_lone_runner"
PAIR_RUNNER_PRINCIPAL = "runner_principal"
PAIR_RUNNER_SECONDARY = "runner_secondary"
PAIR_PRINCIPAL_SECONDARY = "principal_secondary"
THIRD_CLASSES = frozenset({3, 4})
SIXTH_CLASSES = frozenset({8, 9})
IMPERFECT_CLASSES = PIECE_CONSONANT_SEMITONE_CLASSES - PIECE_PERFECT_SEMITONE_CLASSES
assert THIRD_CLASSES | SIXTH_CLASSES == IMPERFECT_CLASSES, "thirds + sixths must be common.constants' imperfect set"
BASS_DISSONANCE: Mapping[int, str] = {10: "7th", 11: "7th", 5: "4th", 1: "2nd", 2: "2nd"}
TEXTBOOK: Mapping[str, tuple[str, frozenset[int]]] = {
    "7th": ("7-6", SIXTH_CLASSES), "4th": ("4-3", THIRD_CLASSES), "2nd": ("9-8", frozenset({0}))}
STEP_DOWN_SEMITONES = (1, 2)
PREP_HELD = "held"          # sounding into the beat from an earlier onset (a tie)
PREP_RESTRUCK = "restruck"  # struck on the beat at the pitch sounding up to it
PREP_STRUCK = "struck"      # struck on the beat, not prepared
SHADOW_MIN_PAIRS = 2        # one co-attack pair cannot show parallel MOTION
SHADOW_SHARE_MIN = 0.5      # "at least half": the least-authored majority rule
IDIOM_SE_MULTIPLE = 2.0     # sec 4.3's backoff criterion: a cell differs only beyond 2 binomial SE of the child
AC_ADDED_TRIALS = IDIOM_SE_MULTIPLE ** 2   # Agresti-Coull at z = IDIOM_SE_MULTIPLE: z^2 trials, half of them hits
SPAN_SHORT, SPAN_HALF, SPAN_BAR = "short", "half_bar", "bar"
MIDDLE_TACET, MIDDLE_HELD, MIDDLE_SHADOW, MIDDLE_INDEPENDENT = "tacet", "held", "shadow", "independent"
ROUND = 3

RULE_TEXT = (
    "HEAD analysis.device.detect_seq via detect_slice.analyse_piece, voice-count blind: each half bar's harmony is the "
    "best-fit triad over ALL voices, duration-weighted (in-triad weight - 0.4 x out-of-triad weight; "
    "device_labels._implied); a bar's root is its FIRST-half root as a diatonic index against the corpus-stated home "
    "key (device_probe.piece_key); a sequence is a maximal run of >= 3 consecutive body bars whose diatonic root step "
    "between successive bars is constant and non-zero (folded to [-3, 3]); steps +3 / -1 / -2 are D.sequence.down, "
    "-3 / +1 / +2 D.sequence.up. Labels then take nvoice_corpus.DEVICE_PRECEDENCE (close > solo > pedal > seq.up > "
    "seq.down > modulate > imitate > trade): a sequence bar that is also a close, solo or pedal bar is not a sequence "
    "bar here; the raw detector count is staged beside.")
DEFINITIONS: Mapping[str, str] = {
    "bars": "bar index b = bar b+1; the movement's last bar is left out (the close is its own object, sec 4.9).",
    "strata": f"sequence = precedence label in {list(SEQUENCE_DEVICES)}; baseline = every other body bar except "
              f"{list(BASELINE_EXCLUDED)}.",
    "runner": "R1 (16th time-coverage >= half the bar), nvoice_corpus. Config = the lone runner's rank name, "
              "'none' or 'multi'.",
    "principal": "the register bass unless it runs, else the top (sec 2); secondaries = the other non-runner ranks.",
    "pair_motion": "co-attacks = onsets both voices strike (exact); consecutive co-attack pairs are PARALLEL when both "
                   "verticals are thirds {3,4} or both sixths {8,9} and both voices move the same non-zero direction. "
                   "The vertical is the SOUNDING interval class (`sounding_class`: abs semitone difference mod 12, the "
                   "interval read up from whichever voice sounds lower), so tenths count as thirds and a crossing is "
                   "read as it is heard, never as its inversion.",
    "shadow": f"a voice shadows a partner in a bar when >= {SHADOW_MIN_PAIRS} co-attack pairs, at least half of them "
              "parallel, and at least half of the voice's own onsets co-attacked by the partner (HEAD spun_parallel: "
              "every shadow note co-attacks the figure in parallel 6ths).",
    "root": "the register bass sounds the tHarmony window's root at the downbeat (any note of its onset group); "
            "root time share = time the bass sounds a window root / time it sounds.",
    "suspension_vs_bass": "at each strong beat (theory.metre.is_strong_beat_onset) an upper voice's note is a 7th "
                          "{10,11}, 4th {5} or 2nd/9th {1,2} ABOVE the sounding register bass -- the directed class "
                          "`class_above` = (note - bass) mod 12, so a voice that has crossed below the bass reads the "
                          "interval it makes above it and never that interval's inversion -- PREPARED (held into "
                          "the beat, or re-struck at the pitch sounding up to it) and its next onset before the next "
                          "strong beat steps down 1-2 semitones to 6th {8,9} (7-6), 3rd {3,4} (4-3) or unison/octave "
                          "(9-8) over the bass sounding then. Chain = a suspension on consecutive strong beats in "
                          "the same voice.",
    "runner_lean": "HEAD spun_suspension's idiom: a non-runner's prepared note is dissonant against the runner's "
                   "sounding note at a strong beat and its next onset before the next strong beat steps down 1-2 "
                   "semitones to a consonance with the runner's note sounding then. Consonance is MUTUAL, so it is "
                   "read on the SOUNDING class (`sounding_class`, up from whichever note is lower) and not above "
                   "either voice: PIECE_CONSONANT_SEMITONE_CLASSES holds 7 and not 5, so a direction read here would "
                   "call the lower voice's fourth a fifth.",
    "sevenths": "a strong beat whose tHarmony window is a seventh quality; carriers = ranks sounding the seventh's pc "
                "at the beat, by preparation and note length; stratified by the window's row span (#0404): short "
                "< half bar <= half_bar < bar <= bar. tHarmony labels sevenths generously (sec 3.5 caveat).",
    "middle_behaviour": "N=3, lone OUTER runner: the middle (the secondary) is tacet (T) > held (H) > shadow (of the "
                        "runner) > independent (any other sounding role), exclusive in that order; suspension and "
                        "runner_lean are flags beside.",
    "signatures": "per lone-outer-runner bar at N=3. a: the principal shadows the runner OR leans on it (HEAD's "
                  "2-voice sequence family) AND the middle sounds without shadowing (held or line). b: the middle "
                  "shadows the runner AND the register bass sounds the root at the downbeat. c: the middle carries "
                  "a suspension vs the bass. N=2: a2 = the principal shadows or leans.",
}
VERDICT_RULE = (
    f"An option is SUPPORTED when its signature share over lone-outer-runner SEQUENCE bars exceeds its share over "
    f"lone-outer-runner BASELINE bars by more than {IDIOM_SE_MULTIPLE:g} binomial SE of the sequence share (sec 4.3's "
    f"backoff criterion). The SE is the AGRESTI-COULL one at z = {IDIOM_SE_MULTIPLE:g} (share re-estimated over "
    f"n + z^2 trials with z^2 / 2 hits added): the plain SE sqrt(p(1-p)/n) is 0 at an observed share of 0 or 1, where "
    f"any positive difference cleared the bound however small the sample -- a defect of this rule as first written, "
    f"corrected and recomputed (see `revisions`), with every verdict unchanged. Among supported options the data "
    f"favour the largest sequence share. None supported = no option is a distinguishable Bach sequence idiom in the "
    f"population, a negative result.")
# The E1-E5 expectations are DATA (#0524): `data/mined/nvoice/sequence_trio_3v/preregistration.yaml`, read
# before anything is measured. The DEFINITIONS and the VERDICT_RULE above stay code -- those are the rules
# this tool EXECUTES, and several are built from its own constants, so a YAML copy could only drift.
REGISTRATION_SCHEMA = "nvoice_sequence_trio_preregistration"
REGISTRATION_VERSION = 1
_REGISTRATION_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "basis", "expectations")
_EXPECTATION_KEYS = ("id", "expectation")


def preregistered(topic: str) -> dict[str, str]:
    """E1-E5, in the file's order (the staged `preregistered_inference` keeps it). External data: checked."""
    where = f"{nc.staged_dir(topic) / pre.REGISTRATION_FILE}"
    body = pre.read(nc.staged_dir(topic), schema=REGISTRATION_SCHEMA, version=REGISTRATION_VERSION,
                    keys=_REGISTRATION_KEYS)
    rows = pre.rows(body, "expectations", keys=_EXPECTATION_KEYS, where=where)
    assert rows, f"{where}: `expectations` is empty; the registration states E1-E5 or it is not a registration"
    out = {pre.text(r, "id", where=where): pre.text(r, "expectation", where=where) for r in rows}
    assert len(out) == len(rows), f"{where}: `expectations` repeats an id; each is stated once"
    return out

# R15's own option text against the signature this tool measured. The measured signature is the REGISTERED one and
# stays the verdict's; where it is looser than the option text, the strict reading is measured beside it (below,
# `SIGNATURE_STRICT_NOTE`) so the owed ruling reads both. R15 is not re-decided here.
STRICT_SUFFIX = "_strict"
SIGNATURE_DIVERGENCE: Mapping[str, str] = {
    "a": "NONE. R15(a) is 'the principal carries HEAD's 2-voice sequence family while the middle sounds a line'; the "
         "signature reads exactly that: shadow (spun_parallel) OR lean (spun_suspension) in the principal, and the "
         "middle held or independent (not shadowing).",
    "b": "LOOSER. R15(b) asks that the register bass HOLD the root under the middle's shadow; the signature asks only "
         "that the bass SOUND a window root at the downbeat (`root_downbeat`), a held or a struck root alike. The "
         f"strict reading is measured as b{STRICT_SUFFIX} (root_downbeat AND the bass's R1 role is H).",
    "c": "LOOSER. R15(c) asks for a suspension CHAIN in the middle (suspensions on consecutive strong beats in one "
         "voice, the `chains` definition); the signature counts ANY single textbook suspension in the bar. The strict "
         f"reading is measured as c{STRICT_SUFFIX} (the bar carries a middle suspension that lies in a chain).",
    "a2": "NONE at N=2: a2 is R15(a)'s principal clause alone, the only clause a 2-voice texture has (no middle).",
}
SIGNATURE_STRICT_NOTE = (
    "R15's OPTION TEXT read strictly, beside the registered signatures, because R15 is an OWED operator ruling and "
    "both readings are evidence for it: b_strict adds the bass HOLDING the root, c_strict requires the middle's "
    "suspension to lie in a chain, a_strict is a as registered (no divergence). NOT pre-registered and NOT a verdict: "
    "the 2-SE comparison is shown for each so the two readings can be compared, and `verdict` above is computed on "
    "the registered signatures only. See `signature_divergence_from_r15_option_text`.")
REVISIONS: tuple[str, ...] = (
    "2026-09-17 post-run fixes (S0 verifier findings, prelude_voices.md sec 10 'Sequence and profile'); the corpus "
    "stamp and the populations are unchanged, every table is re-derived from the same DB.",
    "(1) VERDICT SE: the plain binomial SE of the sequence share is 0 at an observed share of 0 or 1, so any positive "
    "difference read as 'supported' at any n (latent here: option b's sequence share was 0 and its difference "
    "negative). It is now the Agresti-Coull SE at z = 2. Recomputed at the 2026-09-17 re-run: fig13 a .052->.054, "
    "b .000->.029, c .031->.040; fig13_no_0405 a .053->.055, b .000->.029, c .032->.041; bwv846_own_texture a/b/c "
    ".000->.192; prel2fig a2 .041 (moved inside the third place). NO verdict changed -- every option stays NOT "
    "SUPPORTED in every population, and each conclusion stays the negative result.",
    "(2) INTERVAL CLASS: abs(a - b) mod 12 was read where the definition says 'above the register bass', which returns "
    "the inversion when a voice crosses below the bass (a note 2 semitones under the bass read as a 2nd, not as the "
    "7th it makes above it). The directed `class_above` is now read for the bass figure (suspension kind, resolution "
    "target); `sounding_class` (abs, up from the lower note) is kept where the judgement is mutual -- the pair-motion "
    "vertical and the runner-lean dissonance -- because PIECE_CONSONANT_SEMITONE_CLASSES holds 7 and not 5, so a "
    "directed read there would call a lower voice's fourth a fifth. Measured effect at the re-run: ONE beat moved, in "
    "suspensions_vs_bass / baseline / mid / secondary (fig13 2nd 17->16 and 7th 26->27; fig13_no_0405 2nd 17->16 and "
    "7th 24->25) -- a middle note under the register bass, now read as the 7th it makes above it. No textbook "
    "suspension, chain, signature, evidence row, pair-motion, shadow, lean, root or seventh count moved.",
    "(3) R15's option text vs the measured signatures is now stated per option "
    "(`signature_divergence_from_r15_option_text`) and the strict reading is staged beside every signature table "
    "(`signatures_strict_r15_text`). No registered definition was changed and no verdict was re-decided.",
    "(4) The duplicated quantile helper is gone: quantiles are the shared texture_grammar_stats definition, at this "
    "tool's 3 places (unchanged values).",
)


# --- per-bar readers ------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class PairMotion:
    upper_onsets: int
    lower_onsets: int
    coattacks: int
    pairs: int        # consecutive co-attack pairs
    parallel: int     # of those, parallel thirds or parallel sixths in similar motion
    imperfect: int    # co-attacks sounding a third or a sixth


def class_above(upper: int, lower: int) -> int:
    """The interval class from `lower` UP TO `upper` (directed): a crossed voice reads the interval it makes above
    its partner, never that interval's inversion. Read wherever a figure is named 'above the bass'."""
    return (upper - lower) % nc.PITCH_CLASSES


def sounding_class(a: int, b: int) -> int:
    """The class of the interval two notes SOUND -- up from whichever is lower, so tenths count as thirds. Read
    wherever the judgement is mutual (a vertical's quality, a dissonance between two voices)."""
    return abs(a - b) % nc.PITCH_CLASSES


def pair_motion(upper: nc.VoiceBar, lower: nc.VoiceBar) -> PairMotion:
    """The two voices' co-attacks in one bar, and how many consecutive pairs move in parallel thirds or sixths."""
    assert len(upper.onsets) == len(upper.pitches) and len(lower.onsets) == len(lower.pitches), (
        "pair_motion: a VoiceBar's onsets and pitches must align one pitch per onset")
    up, low = dict(zip(upper.onsets, upper.pitches)), dict(zip(lower.onsets, lower.pitches))
    common = sorted(set(up) & set(low))
    classes = [sounding_class(up[t], low[t]) for t in common]
    parallel = sum(1 for a, b, ca, cb in zip(common, common[1:], classes, classes[1:])
                   if ({ca, cb} <= THIRD_CLASSES or {ca, cb} <= SIXTH_CLASSES) and (up[b] - up[a]) * (low[b] - low[a]) > 0)
    return PairMotion(upper_onsets=len(up), lower_onsets=len(low), coattacks=len(common),
                      pairs=max(0, len(common) - 1), parallel=parallel,
                      imperfect=sum(1 for c in classes if c in IMPERFECT_CLASSES))


def shadows(motion: PairMotion, *, voice_is_upper: bool) -> bool:
    own = motion.upper_onsets if voice_is_upper else motion.lower_onsets
    return (motion.pairs >= SHADOW_MIN_PAIRS and motion.parallel >= SHADOW_SHARE_MIN * motion.pairs
            and own > 0 and motion.coattacks >= SHADOW_SHARE_MIN * own)


def strong_beats(piece: nc.NVoicePiece, bar: int) -> tuple[float, ...]:
    """Absolute offsets of the bar's strong beats (HEAD theory.metre)."""
    start, _ = piece.bar_span(bar)
    metre = (piece.time_num, piece.time_den)
    positions = [Fraction(k, piece.time_den) for k in range(piece.time_num)]
    return tuple(start + float(p) for p in positions if is_strong_beat_onset(onset=p, metre=metre))


def note_before(stream: nc.Stream, t: float) -> nc.Note | None:
    """The highest note of the latest onset strictly before t that still sounds up to t."""
    j = bisect.bisect_left(stream.notes, t - nc.EPS, key=lambda n: n.off) - 1
    group: list[nc.Note] = []
    while j >= 0 and (not group or abs(stream.notes[j].off - group[0].off) < nc.EPS):
        group.append(stream.notes[j])
        j -= 1
    live = [n for n in group if n.end >= t - nc.EPS]
    return max(live, key=lambda n: n.pitch) if live else None


def next_note(stream: nc.Stream, t: float) -> nc.Note | None:
    """The highest note of the first onset strictly after t."""
    i = bisect.bisect_right(stream.notes, t + nc.EPS, key=lambda n: n.off)
    return stream.notes[i] if i < len(stream.notes) else None   # notes sort (off, -pitch): first is highest


def preparation(stream: nc.Stream, note: nc.Note, t: float) -> str:
    if note.off < t - nc.EPS:
        return PREP_HELD
    before = note_before(stream, t)
    return PREP_RESTRUCK if before is not None and before.pitch == note.pitch else PREP_STRUCK


def group_pcs(stream: nc.Stream, t: float) -> frozenset[int]:
    """Pitch classes of the onset group sounding at t (all its notes, not only the highest)."""
    j = bisect.bisect_right(stream.notes, t + nc.EPS, key=lambda n: n.off) - 1
    group: list[nc.Note] = []
    while j >= 0 and (not group or abs(stream.notes[j].off - group[0].off) < nc.EPS):
        group.append(stream.notes[j])
        j -= 1
    return frozenset(n.pitch % nc.PITCH_CLASSES for n in group if n.end > t + nc.EPS)


@dataclass(frozen=True)
class BeatNote:
    rank: int
    at: float
    bass_kind: str | None     # 7th / 4th / 2nd above the register bass, None when consonant or the bass is silent
    prepared: str
    textbook: str | None      # 7-6 / 4-3 / 9-8 when prepared, dissonant and resolved so
    other_resolution: bool    # prepared dissonance stepping down to another consonance
    length: float


def _step_down(piece: nc.NVoicePiece, rank: int, note: nc.Note, t: float, bound: float) -> nc.Note | None:
    nxt = next_note(piece.voices[rank], t)
    if nxt is None or nxt.off >= bound - nc.EPS or note.pitch - nxt.pitch not in STEP_DOWN_SEMITONES:
        return None
    return nxt


def beat_notes(piece: nc.NVoicePiece, bar: int) -> list[BeatNote]:
    """Every upper voice sounding at a strong beat: its interval over the register bass and whether it suspends."""
    bass = len(piece.voices) - 1
    beats = strong_beats(piece, bar)
    _, end = piece.bar_span(bar)
    out: list[BeatNote] = []
    for i, t in enumerate(beats):
        bound = beats[i + 1] if i + 1 < len(beats) else end
        low = piece.sounding_at(bass, t)
        for rank in range(bass):
            note = piece.sounding_at(rank, t)
            if note is None:
                continue
            prepared = preparation(piece.voices[rank], note, t)
            kind = BASS_DISSONANCE.get(class_above(note.pitch, low.pitch)) if low is not None else None
            nxt = _step_down(piece, rank, note, t, bound) if kind is not None and prepared != PREP_STRUCK else None
            low2 = piece.sounding_at(bass, nxt.off) if nxt is not None else None
            ic2 = class_above(nxt.pitch, low2.pitch) if nxt is not None and low2 is not None else None
            textbook = TEXTBOOK[kind][0] if kind is not None and ic2 in TEXTBOOK[kind][1] else None
            other = textbook is None and ic2 is not None and ic2 in PIECE_CONSONANT_SEMITONE_CLASSES
            out.append(BeatNote(rank, t, kind, prepared, textbook, other, note.end - note.off))
    return out


def runner_lean(piece: nc.NVoicePiece, bar: int, rank: int, runner: int) -> bool:
    """HEAD spun_suspension's lean, read in Bach: a prepared dissonance against the runner resolving down a step."""
    beats = strong_beats(piece, bar)
    _, end = piece.bar_span(bar)
    for i, t in enumerate(beats):
        bound = beats[i + 1] if i + 1 < len(beats) else end
        note, fig = piece.sounding_at(rank, t), piece.sounding_at(runner, t)
        if note is None or fig is None or preparation(piece.voices[rank], note, t) == PREP_STRUCK:
            continue
        if sounding_class(note.pitch, fig.pitch) in PIECE_CONSONANT_SEMITONE_CLASSES:
            continue
        nxt = _step_down(piece, rank, note, t, bound)
        fig2 = piece.sounding_at(runner, nxt.off) if nxt is not None else None
        if fig2 is not None and sounding_class(nxt.pitch, fig2.pitch) in PIECE_CONSONANT_SEMITONE_CLASSES:
            return True
    return False


def span_class(span: float, bar_len: float) -> str:
    assert span > 0 and bar_len > 0, f"span_class: a chord row span ({span}) and a bar ({bar_len}) must have length"
    if span < bar_len / 2 - nc.EPS:  # lawcheck: L028 half a bar in whole notes against a row span in whole notes: one unit
        return SPAN_SHORT
    return SPAN_HALF if span < bar_len - nc.EPS else SPAN_BAR


@dataclass(frozen=True)
class SeventhBeat:
    span_class: str
    carriers: tuple[tuple[int, str, float], ...]   # (rank, preparation, note length in whole notes)


def seventh_beats(piece: nc.NVoicePiece, windows: Sequence[nc.ChordWindow], bar: int) -> tuple[int, list[SeventhBeat]]:
    """(strong beats with a chord window, those whose window is a seventh quality with who sounds the seventh)."""
    observed, out = 0, []
    for t in strong_beats(piece, bar):
        w = nc.chord_at(windows, t)
        observed += w is not None
        if w is None or not nc.is_seventh(w):
            continue
        seventh = nc.seventh_pc(w)
        carriers = []
        for rank, stream in enumerate(piece.voices):
            note = sounding_with_pc(stream, t, seventh)
            if note is not None:
                carriers.append((rank, preparation(stream, note, t), note.end - note.off))
        out.append(SeventhBeat(span_class(w.end - w.onset, piece.bar_len), tuple(carriers)))
    return observed, out


def sounding_with_pc(stream: nc.Stream, t: float, pc: int) -> nc.Note | None:
    j = bisect.bisect_right(stream.notes, t + nc.EPS, key=lambda n: n.off) - 1
    group: list[nc.Note] = []
    while j >= 0 and (not group or abs(stream.notes[j].off - group[0].off) < nc.EPS):
        group.append(stream.notes[j])
        j -= 1
    hits = [n for n in group if n.end > t + nc.EPS and n.pitch % nc.PITCH_CLASSES == pc]
    return hits[0] if hits else None


def root_time(piece: nc.NVoicePiece, windows: Sequence[nc.ChordWindow], rank: int, bar: int) -> tuple[float, float]:
    """(time the voice sounds a window root, time it sounds) inside the bar."""
    start, end = piece.bar_span(bar)
    notes = piece.voices[rank].notes
    i = max(0, bisect.bisect_right(notes, start + nc.EPS, key=lambda n: n.off) - 1)
    while i > 0 and abs(notes[i - 1].off - notes[i].off) < nc.EPS:
        i -= 1
    spans: dict[float, tuple[float, set[int]]] = {}
    for n in notes[i:bisect.bisect_left(notes, end - nc.EPS, key=lambda n: n.off)]:
        a, z = max(n.off, start), min(n.end, end)
        if z > a + nc.EPS:
            prior = spans.get(a, (z, set()))
            spans[a] = (max(prior[0], z), prior[1] | {n.pitch % nc.PITCH_CLASSES})
    rooted = sounding = 0.0
    for a, (z, pcs) in spans.items():
        sounding += z - a
        rooted += sum(min(z, w.end) - max(a, w.onset) for w in windows
                      if w.onset < z - nc.EPS and w.end > a + nc.EPS and w.root_pc in pcs)
    return rooted, sounding


# --- one bar, one piece ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class TrioBar:
    key: nc.MovementKey
    bar: int
    stratum: str
    config: str
    runner: int | None
    principal: int | None
    secondaries: tuple[int, ...]
    roles: tuple[str, ...]
    pairs: Mapping[str, tuple[PairMotion, bool]]   # pair class -> (motion, the companion/sparser voice is the upper)
    shadow: Mapping[int, bool]                     # non-runner rank -> shadows the runner
    lean: Mapping[int, bool]                       # non-runner rank -> leans on the runner
    root_downbeat: bool | None
    root_time: tuple[float, float]
    strong: tuple[float, ...]
    beats: tuple[BeatNote, ...]
    observed_beats: int
    sevenths: tuple[SeventhBeat, ...]


def config_of(piece: nc.NVoicePiece, bar: int) -> tuple[str, int | None]:
    runners = piece.runners(bar)
    names = RANK_NAMES[len(piece.voices)]
    if len(runners) == 1:
        return names[runners[0]], runners[0]
    return (CONFIG_NONE if not runners else CONFIG_MULTI), None


def _pairs(piece: nc.NVoicePiece, bar: int, runner: int, principal: int,
           secondaries: Sequence[int]) -> dict[str, tuple[PairMotion, bool]]:
    cells = piece.bars[bar]

    def motion(a: int, b: int, voice: int) -> tuple[PairMotion, bool]:
        upper, lower = min(a, b), max(a, b)
        return pair_motion(cells[upper], cells[lower]), voice == upper

    out = {PAIR_RUNNER_PRINCIPAL: motion(runner, principal, principal)}
    for s in secondaries[:1]:   # N <= 3 here: one secondary
        out[PAIR_RUNNER_SECONDARY] = motion(runner, s, s)
        sparser = s if len(cells[s].onsets) <= len(cells[principal].onsets) else principal
        out[PAIR_PRINCIPAL_SECONDARY] = motion(principal, s, sparser)
    return out


def measure_bar(piece: nc.NVoicePiece, windows: Sequence[nc.ChordWindow], bar: int, stratum: str) -> TrioBar:
    voices = len(piece.voices)
    assert voices in RANK_NAMES, f"{piece.key.label}: the sequence trio reads 2 or 3 voices, got {voices}"
    config, runner = config_of(piece, bar)
    bass = voices - 1
    principal = None if runner is None else (bass if runner != bass else 0)
    secondaries = () if runner is None else tuple(r for r in range(voices) if r not in (runner, principal))
    pairs = {} if runner is None else _pairs(piece, bar, runner, principal, secondaries)
    companions = () if runner is None else (principal, *secondaries)
    shadow: dict[int, bool] = {}
    for c in companions:
        motion, companion_upper = pairs[PAIR_RUNNER_PRINCIPAL if c == principal else PAIR_RUNNER_SECONDARY]
        shadow[c] = shadows(motion, voice_is_upper=companion_upper)
    start, _ = piece.bar_span(bar)
    bass_pcs, window = group_pcs(piece.voices[bass], start), nc.chord_at(windows, start)
    observed, sevenths = seventh_beats(piece, windows, bar)
    return TrioBar(key=piece.key, bar=bar, stratum=stratum, config=config, runner=runner, principal=principal,
                   secondaries=secondaries, roles=tuple(c.role for c in piece.bars[bar]), pairs=pairs, shadow=shadow,
                   lean={c: runner_lean(piece, bar, c, runner) for c in companions},
                   root_downbeat=None if not bass_pcs or window is None else window.root_pc in bass_pcs,
                   root_time=root_time(piece, windows, bass, bar), strong=strong_beats(piece, bar),
                   beats=tuple(beat_notes(piece, bar)),
                   observed_beats=observed, sevenths=tuple(sevenths))


def stratum_of(label: str) -> str | None:
    if label in SEQUENCE_DEVICES:
        return STRATUM_SEQUENCE
    return None if label in BASELINE_EXCLUDED else STRATUM_BASELINE


ChainHits = set[tuple[nc.MovementKey, int, int, float]]   # (movement, bar, rank, beat) of a chained suspension


def chains(bars: Sequence[TrioBar]) -> ChainHits:
    """(movement, bar, rank, beat) of every suspension with another in the same voice on the next or previous strong
    beat of adjacent measured bars (chains of >= 2). `bars` are one movement's."""
    assert len({b.key for b in bars}) <= 1, "chains: read one movement at a time; bar numbers collide across movements"
    order = sorted({(b.bar, t) for b in bars for t in b.strong})
    index = {pos: i for i, pos in enumerate(order)}
    hits = {(n.rank, index[(b.bar, n.at)]): (b.key, b.bar, n.rank, n.at) for b in bars for n in b.beats if n.textbook}

    def linked(rank: int, i: int, j: int) -> bool:
        return (rank, j) in hits and abs(order[i][0] - order[j][0]) <= 1

    return {hit for (rank, i), hit in hits.items() if linked(rank, i, i - 1) or linked(rank, i, i + 1)}


# --- tallies ----------------------------------------------------------------------------------------------------------

def share(hits: int, n: int) -> float | None:
    assert 0 <= hits <= n, f"share: {hits} hits out of {n} is not a proportion"
    return round(hits / n, ROUND) if n else None


def quantiles(values: Sequence[float]) -> list[float] | None:
    """The shared S0 quantiles (texture_grammar_stats, one definition), at this tool's places: note lengths in whole
    notes, where a 16th is 0.062."""
    return st.quantiles(values, st.QUANTILES_DEFAULT, places=ROUND)


def class_of(bar: TrioBar, rank: int) -> str:
    if bar.runner is None:
        return CLASS_NO_LONE
    if rank == bar.runner:
        return CLASS_RUNNER
    return CLASS_PRINCIPAL if rank == bar.principal else CLASS_SECONDARY


def middle_class(bar: TrioBar) -> str:
    middle = bar.secondaries[0]
    role = bar.roles[middle]
    if role == nc.ROLE_TACET:
        return MIDDLE_TACET
    if role == nc.ROLE_HELD:
        return MIDDLE_HELD
    return MIDDLE_SHADOW if bar.shadow[middle] else MIDDLE_INDEPENDENT


def signatures(bar: TrioBar) -> dict[str, bool]:
    """R15's three options as per-bar flags (N=3, lone outer runner); N=2 has only a2."""
    if len(bar.roles) == 2:
        return {"a2": bar.shadow[bar.principal] or bar.lean[bar.principal]}
    middle = bar.secondaries[0]
    sounding_line = middle_class(bar) in (MIDDLE_HELD, MIDDLE_INDEPENDENT)
    suspends = any(n.textbook for n in bar.beats if n.rank == middle)
    return {"a": (bar.shadow[bar.principal] or bar.lean[bar.principal]) and sounding_line,
            "b": bar.shadow[middle] and bool(bar.root_downbeat),
            "c": suspends}


def strict_signatures(bar: TrioBar, in_chain: ChainHits) -> dict[str, bool]:
    """R15's option TEXT read strictly, beside the registered `signatures` (SIGNATURE_STRICT_NOTE): b adds the bass
    HOLDING the root, c requires the middle's suspension to lie in a chain, a is a as registered. Not registered,
    and it decides nothing -- R15 is the operator's, owed."""
    loose = signatures(bar)
    if len(bar.roles) == 2:
        return {f"a2{STRICT_SUFFIX}": loose["a2"]}
    middle, bass = bar.secondaries[0], len(bar.roles) - 1
    chained = any((bar.key, bar.bar, n.rank, n.at) in in_chain for n in bar.beats if n.rank == middle and n.textbook)
    return {f"a{STRICT_SUFFIX}": loose["a"],
            f"b{STRICT_SUFFIX}": bar.shadow[middle] and bool(bar.root_downbeat) and bar.roles[bass] == nc.ROLE_HELD,
            f"c{STRICT_SUFFIX}": chained}


def outer_runner(bar: TrioBar) -> bool:
    return bar.runner is not None and bar.runner in (0, len(bar.roles) - 1)


@dataclass(frozen=True)
class IdiomTest:
    option: str
    seq_hits: int
    seq_n: int
    base_hits: int
    base_n: int

    def __post_init__(self) -> None:
        assert 0 <= self.seq_hits <= self.seq_n and 0 <= self.base_hits <= self.base_n, (
            f"IdiomTest {self.option}: hits must lie in [0, n], got {self.seq_hits}/{self.seq_n}, "
            f"{self.base_hits}/{self.base_n}")

    @property
    def seq_share(self) -> float | None:
        return self.seq_hits / self.seq_n if self.seq_n else None

    @property
    def se(self) -> float | None:
        """AGRESTI-COULL SE of the sequence share at z = IDIOM_SE_MULTIPLE: the share is re-estimated over
        n + z^2 trials with z^2 / 2 hits added, so it is never 0 at an observed share of 0 or 1. The plain
        SE sqrt(p(1-p)/n) collapses there, and every positive difference then cleared the bound."""
        if not self.seq_n:
            return None
        n = self.seq_n + AC_ADDED_TRIALS
        p = (self.seq_hits + AC_ADDED_TRIALS / 2) / n
        return math.sqrt(p * (1 - p) / n)

    @property
    def supported(self) -> bool:
        if not self.seq_n or not self.base_n:
            return False
        return self.seq_hits / self.seq_n - self.base_hits / self.base_n > IDIOM_SE_MULTIPLE * self.se

    def record(self) -> dict[str, object]:
        return {"sequence": [self.seq_hits, self.seq_n, share(self.seq_hits, self.seq_n)],
                "baseline": [self.base_hits, self.base_n, share(self.base_hits, self.base_n)],
                "se_sequence": None if self.se is None else round(self.se, ROUND),
                "se_rule": "agresti_coull", "supported": self.supported}


def idiom_tests(bars: Sequence[TrioBar]) -> list[IdiomTest]:
    pool = [b for b in bars if outer_runner(b)]
    options = sorted({k for b in pool for k in signatures(b)})
    out = []
    for option in options:
        seq = [signatures(b)[option] for b in pool if b.stratum == STRATUM_SEQUENCE]
        base = [signatures(b)[option] for b in pool if b.stratum == STRATUM_BASELINE]
        out.append(IdiomTest(option, sum(seq), len(seq), sum(base), len(base)))
    return out


def conclude(tests: Sequence[IdiomTest]) -> dict[str, object]:
    supported = sorted((t for t in tests if t.supported), key=lambda t: -(t.seq_share or 0.0))
    if not supported:
        return {"supported": [], "favoured": None,
                "reading": "no option's signature exceeds its baseline by 2 SE: none is a distinguishable sequence "
                           "idiom in this population (negative result)"}
    return {"supported": [t.option for t in supported], "favoured": supported[0].option,
            "reading": f"favoured {supported[0].option} ({supported[0].seq_hits}/{supported[0].seq_n})"}


def _add(counter: collections.Counter, key: object, value: int = 1) -> None:
    counter[key] += value


def tally(bars: Sequence[TrioBar]) -> dict[str, object]:
    """Every table for one population's bars (both strata)."""
    in_chain = set().union(*(chains([b for b in bars if b.key == k]) for k in {b.key for b in bars})) if bars else set()
    names = RANK_NAMES[len(bars[0].roles)] if bars else RANK_NAMES[3]
    counts: collections.Counter = collections.Counter()
    for b in bars:
        _add(counts, ("bars", b.stratum))
        _add(counts, ("config", b.stratum, b.config))
    return {"bars": {s: counts[("bars", s)] for s in (STRATUM_SEQUENCE, STRATUM_BASELINE)},
            "runner_config": _config_table(counts),
            "roles": _roles_table(bars, names),
            "pairs": _pairs_table(bars),
            "register_bass_root": _root_table(bars, names),
            "suspensions_vs_bass": _suspension_table(bars, names, in_chain),
            "runner_lean": _lean_table(bars, names),
            "strong_beat_sevenths": _seventh_table(bars, names),
            "middle_behaviour": _middle_table(bars, names) if names == RANK_NAMES[3] else None,
            "signatures": _signature_table(bars, names),
            "signatures_strict_r15_text": _strict_signature_table(bars, names, in_chain),
            "post_hoc": _post_hoc_table(bars, names) if names == RANK_NAMES[3] else None,
            "sequence_bar_evidence": _evidence(bars, names)}


def _config_table(counts: collections.Counter) -> dict[str, dict[str, object]]:
    out: dict[str, dict[str, object]] = {}
    for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
        total = counts[("bars", stratum)]
        cells = {k[2]: v for k, v in counts.items() if k[0] == "config" and k[1] == stratum}
        out[stratum] = {c: [n, share(n, total)] for c, n in sorted(cells.items())}
    return out


def _roles_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    counter: collections.Counter = collections.Counter()
    for b in (b for b in bars if b.runner is not None):
        for rank in (b.principal, *b.secondaries):
            _add(counter, (b.stratum, names[b.runner], class_of(b, rank), names[rank], b.roles[rank]))
    return _nest(counter, "role")


def _nest(counter: collections.Counter, leaf: str) -> dict[str, object]:
    """{stratum: {runner: {class: {rank: {role: [n, share]}}}}} with shares over the leaf's parent."""
    parents: collections.Counter = collections.Counter()
    for key, n in counter.items():
        parents[key[:-1]] += n
    out: dict[str, object] = {}
    for key, n in sorted(counter.items()):
        node = out
        for part in key[:-2]:
            node = node.setdefault(part, {})
        node.setdefault(key[-2], {})[key[-1]] = [n, share(n, parents[key[:-1]])]
    return out


def _pairs_table(bars: Sequence[TrioBar]) -> dict[str, object]:
    sums: dict[tuple[str, str, str], list[int]] = collections.defaultdict(lambda: [0] * 6)
    for b in (b for b in bars if b.runner is not None):
        names = RANK_NAMES[len(b.roles)]
        for pair, (m, voice_upper) in b.pairs.items():
            cell = sums[(b.stratum, names[b.runner], pair)]
            own = m.upper_onsets if voice_upper else m.lower_onsets
            for i, v in enumerate((1, own, m.coattacks, m.pairs, m.parallel, int(shadows(m, voice_is_upper=voice_upper)))):
                cell[i] += v
    out: dict[str, object] = {}
    for (stratum, runner, pair), (n, own, co, pairs, par, shadow_bars) in sorted(sums.items()):
        out.setdefault(stratum, {}).setdefault(runner, {})[pair] = {
            "bars": n, "voice_onsets_coattacked": [min(co, own), own, share(min(co, own), own)],
            "parallel_pairs": [par, pairs, share(par, pairs)], "shadow_bars": [shadow_bars, share(shadow_bars, n)]}
    return out


def _root_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    out: dict[str, object] = {}
    for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
        for runner in (*names, CONFIG_NONE, CONFIG_MULTI):
            cell = [b for b in bars if b.stratum == stratum and b.config == runner]
            known = [b for b in cell if b.root_downbeat is not None]
            hits = sum(1 for b in known if b.root_downbeat)
            bass = len(names) - 1
            held = sum(1 for b in known if b.root_downbeat and b.roles[bass] == nc.ROLE_HELD)
            rooted, sounding = sum(b.root_time[0] for b in cell), sum(b.root_time[1] for b in cell)
            if cell:
                out.setdefault(stratum, {})[runner] = {
                    "root_at_downbeat": [hits, len(known), share(hits, len(known))],
                    "held_root": [held, len(known), share(held, len(known))],
                    "root_time_share": round(rooted / sounding, ROUND) if sounding else None}
    return out


def _suspension_table(bars: Sequence[TrioBar], names: Sequence[str], in_chain: ChainHits) -> dict[str, object]:
    cells: dict[tuple[str, str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for b in bars:
        for n in b.beats:
            c = cells[(b.stratum, names[n.rank], class_of(b, n.rank))]
            c["observed"] += 1
            c[f"dissonant_{n.bass_kind}"] += n.bass_kind is not None
            c["prepared_dissonant"] += n.bass_kind is not None and n.prepared != PREP_STRUCK
            c[f"textbook_{n.textbook}"] += n.textbook is not None
            c["textbook_in_chain"] += (b.key, b.bar, n.rank, n.at) in in_chain
            c["other_step_down"] += n.other_resolution
    out: dict[str, object] = {}
    for (stratum, rank, klass), c in sorted(cells.items()):
        textbook = sum(v for k, v in c.items() if k.startswith("textbook_") and k != "textbook_in_chain")
        out.setdefault(stratum, {}).setdefault(rank, {})[klass] = {
            "observed_beats": c["observed"],
            "dissonant_vs_bass": {k[len("dissonant_"):]: v for k, v in sorted(c.items()) if k.startswith("dissonant_") and v},
            "prepared_dissonant": c["prepared_dissonant"],
            "suspensions": {k[len("textbook_"):]: v for k, v in sorted(c.items())
                            if k.startswith("textbook_") and k != "textbook_in_chain" and v},
            "suspension_rate": share(textbook, c["observed"]), "in_chains": c["textbook_in_chain"],
            "other_step_down": c["other_step_down"]}
    return out


def _lean_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    counter: collections.Counter = collections.Counter()
    for b in (b for b in bars if b.runner is not None):
        for rank, leans in b.lean.items():
            _add(counter, (b.stratum, names[b.runner], class_of(b, rank), "leans" if leans else "no_lean"))
    return _nest(counter, "lean")


def _seventh_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    out: dict[str, object] = {}
    for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
        cell = [b for b in bars if b.stratum == stratum]
        observed = sum(b.observed_beats for b in cell)
        by_span: dict[str, object] = {}
        for span in (SPAN_SHORT, SPAN_HALF, SPAN_BAR):
            beats = [(b, s) for b in cell for s in b.sevenths if s.span_class == span]
            carriers = collections.Counter((names[r], class_of(b, r), prep) for b, s in beats for r, prep, _ in s.carriers)
            lengths = [length for _, s in beats for _, _, length in s.carriers]
            sounded = sum(1 for _, s in beats if s.carriers)
            by_span[span] = {"labelled_seventh_beats": len(beats), "sounded": [sounded, share(sounded, len(beats))],
                             "carriers": {"/".join(k): v for k, v in sorted(carriers.items())},
                             "carrier_note_length_q10_50_90": quantiles(lengths)}
        labelled = sum(v["labelled_seventh_beats"] for v in by_span.values())
        out[stratum] = {"strong_beats_with_a_window": observed,
                        "labelled_seventh_share": share(labelled, observed), "by_row_span": by_span}
    return out


def _middle_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    counter: collections.Counter = collections.Counter()
    flags: collections.Counter = collections.Counter()
    for b in (b for b in bars if outer_runner(b)):
        middle = b.secondaries[0]
        _add(counter, (b.stratum, names[b.runner], middle_class(b)))
        _add(flags, (b.stratum, names[b.runner], "suspends"), int(any(n.textbook for n in b.beats if n.rank == middle)))
        _add(flags, (b.stratum, names[b.runner], "leans_on_runner"), int(b.lean[middle]))
        _add(flags, (b.stratum, names[b.runner], "bars"))
    out = _nest(counter, "class")
    for (stratum, runner, flag), n in flags.items():
        if flag != "bars":
            node = out.setdefault(stratum, {}).setdefault(f"{runner}_flags", {})
            node[flag] = [n, share(n, flags[(stratum, runner, "bars")])]
    return out


def _signature_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    out: dict[str, object] = {}
    for seat in (names[0], names[-1]):
        cell = [b for b in bars if outer_runner(b) and names[b.runner] == seat]
        for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
            rows = [signatures(b) for b in cell if b.stratum == stratum]
            options = sorted({k for r in rows for k in r})
            out.setdefault(stratum, {})[seat] = {o: [sum(r[o] for r in rows), len(rows), share(sum(r[o] for r in rows), len(rows))]
                                                 for o in options}
    return out


def _strict_signature_table(bars: Sequence[TrioBar], names: Sequence[str], in_chain: ChainHits) -> dict[str, object]:
    """The same signature table on R15's option TEXT (`strict_signatures`), with the 2-SE comparison shown per option
    so the owed ruling can weigh both readings. Not pre-registered: nothing here is a verdict."""
    out: dict[str, object] = {"note": SIGNATURE_STRICT_NOTE,
                              "divergence_from_registered": dict(SIGNATURE_DIVERGENCE)}
    for seat in (names[0], names[-1]):
        cell = [b for b in bars if outer_runner(b) and names[b.runner] == seat]
        for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
            rows = [strict_signatures(b, in_chain) for b in cell if b.stratum == stratum]
            options = sorted({k for r in rows for k in r})
            out.setdefault(stratum, {})[seat] = {
                o: [sum(r[o] for r in rows), len(rows), share(sum(r[o] for r in rows), len(rows))] for o in options}
    out["pooled_outer_runner_comparison"] = _strict_comparison(bars, in_chain)
    return out


def _strict_comparison(bars: Sequence[TrioBar], in_chain: ChainHits) -> dict[str, object]:
    """The verdict rule's arithmetic on the strict readings, labelled: it is NOT the registered test."""
    pool = [b for b in bars if outer_runner(b)]
    out: dict[str, object] = {}
    for option in sorted({k for b in pool for k in strict_signatures(b, in_chain)}):
        seq = [strict_signatures(b, in_chain)[option] for b in pool if b.stratum == STRATUM_SEQUENCE]
        base = [strict_signatures(b, in_chain)[option] for b in pool if b.stratum == STRATUM_BASELINE]
        row = IdiomTest(option, sum(seq), len(seq), sum(base), len(base)).record()
        out[option] = {**{k: v for k, v in row.items() if k != "supported"},
                       "would_clear_2_se_on_this_unregistered_reading": row["supported"]}
    return out


def companion_pair_parallel(bar: TrioBar) -> bool:
    """POST HOC (added after the first read of the tables; no verdict): the principal and the secondary shadow each
    other, the sparser voice in parallel thirds or sixths with the other."""
    pair = bar.pairs.get(PAIR_PRINCIPAL_SECONDARY)
    return pair is not None and shadows(pair[0], voice_is_upper=pair[1])


def _post_hoc_table(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, object]:
    out: dict[str, object] = {"note": "post hoc: recorded after the first read of the tables; not a pre-registered "
                                      "option and carries no verdict"}
    for stratum in (STRATUM_SEQUENCE, STRATUM_BASELINE):
        for seat in (names[0], names[-1]):
            cell = [b for b in bars if b.stratum == stratum and outer_runner(b) and names[b.runner] == seat]
            hits = sum(companion_pair_parallel(b) for b in cell)
            out.setdefault(stratum, {})[seat] = {"companion_pair_parallel": [hits, len(cell), share(hits, len(cell))]}
    return out


def _evidence(bars: Sequence[TrioBar], names: Sequence[str]) -> dict[str, list[str]]:
    """Which lone-outer-runner SEQUENCE bars carry each flag (movement, 1-based bar), so they can be read or heard."""
    out: dict[str, list[str]] = collections.defaultdict(list)
    for b in (b for b in bars if b.stratum == STRATUM_SEQUENCE and outer_runner(b)):
        tag = f"{b.key.label} b{b.bar + 1} ({names[b.runner]} runs)"
        for option, hit in signatures(b).items():
            out[f"signature_{option}"] += [tag] if hit else []
        out["principal_leans_on_runner"] += [tag] if b.lean[b.principal] else []
        out["principal_shadows_runner"] += [tag] if b.shadow[b.principal] else []
        out["post_hoc_companion_pair_parallel"] += [tag] if companion_pair_parallel(b) else []
    return dict(out)

# --- population run ---------------------------------------------------------------------------------------------------

def detected_labels(conn: sqlite3.Connection, db_path: str,
                    keys: Sequence[nc.MovementKey]) -> tuple[dict[nc.MovementKey, dict[int, str]], dict[nc.MovementKey, dict[int, str]]]:
    """(precedence labels, raw sequence labels) from HEAD's DETECT on the live movements, read through
    nvoice_corpus.device_labels_from with this run's own ids as its feats."""
    ids = nc.resolve(conn, keys)
    stamp = to_json(stamp_of(conn, db_path))
    detected = [analyse_piece(conn, ids[k]) for k in keys]
    args = {"feats": [{"n": ids[k], "cat": k.catalog, "num": k.number, "ord": k.ordinal} for k in keys]}
    provenance = {"corpus": stamp, "movements": [ids[k] for k in keys]}
    raw = [dict(p, devices=[d for d in p["devices"] if d["name"] in SEQUENCE_DEVICES]) for p in detected]
    source = "live analysis.device.detect_slice.analyse_piece"
    return (nc.device_labels_from(args, {"corpus": stamp, "pieces": detected}, provenance, source=source),
            nc.device_labels_from(args, {"corpus": stamp, "pieces": raw}, provenance, source=source))


def require_windows(key: nc.MovementKey, windows: Sequence[nc.ChordWindow]) -> tuple[nc.ChordWindow, ...]:
    """A movement's tHarmony rows, refused when empty or out of onset order (every root and seventh reads them)."""
    assert windows, f"{key.label}: no tHarmony rows; the interpret layer did not run for this movement"
    assert all(a.onset <= b.onset for a, b in zip(windows, windows[1:])), f"{key.label}: tHarmony rows out of onset order"
    return tuple(windows)


def measure_population(conn: sqlite3.Connection, db_path: str, pieces: Sequence[nc.NVoicePiece],
                       labels: Mapping[nc.MovementKey, Mapping[int, str]]) -> list[TrioBar]:
    out: list[TrioBar] = []
    for piece in pieces:
        windows = require_windows(piece.key, nc.chord_windows(conn, db_path, piece.movement_id))
        for bar in range(piece.n_bars - 1):
            stratum = stratum_of(labels[piece.key].get(bar, ""))
            if stratum is not None:
                out.append(measure_bar(piece, windows, bar, stratum))
    return out


def device_record(keys: Sequence[nc.MovementKey], labels: Mapping[nc.MovementKey, Mapping[int, str]],
                  raw: Mapping[nc.MovementKey, Mapping[int, str]]) -> dict[str, object]:
    rows = {}
    for k in keys:
        seq = sorted(b + 1 for b, lab in labels[k].items() if lab in SEQUENCE_DEVICES)
        pre_empted = collections.Counter(labels[k].get(b, "") for b in raw[k] if labels[k].get(b, "") not in SEQUENCE_DEVICES)
        rows[k.label] = {"sequence_bars_1based": seq, "raw_detector_sequence_bars": len(raw[k]),
                         "pre_empted_by": dict(pre_empted)}
    return rows


def negative_results(tests: Sequence[IdiomTest]) -> list[str]:
    """Every option the data do not support, written into the artefact with its counts."""
    return [f"option {t.option} not supported: sequence {t.seq_hits}/{t.seq_n} vs baseline {t.base_hits}/{t.base_n}, "
            f"difference not beyond {IDIOM_SE_MULTIPLE:g} SE" for t in tests if not t.supported]


def population_record(conn: sqlite3.Connection, db_path: str, pop: nc.Population,
                      pieces: Sequence[nc.NVoicePiece]) -> dict[str, object]:
    labels, raw = detected_labels(conn, db_path, pop.members)
    bars = measure_population(conn, db_path, pieces, labels)
    tests = idiom_tests(bars)
    return {"members": [k.as_triple() for k in pop.members], "voices": pop.voices,
            "device_recovery": device_record(pop.members, labels, raw), "tables": tally(bars),
            "verdict": {"tests": {t.option: t.record() for t in tests}, "conclusion": conclude(tests),
                        "negative_results": negative_results(tests)}}


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="R15: measure Bach's 3-voice sequence trio and stage the result.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--topic", default=TOPIC)
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    fig13 = nc.load_population(conn, nc.population("fig13"))
    own = nc.without(nc.population("fig3"), [k for k in nc.population("fig3").members if k not in nc.movement_set("own_texture_846")], name="bwv846_own_texture",
                     design_bars=None, cite="R2: BWV 846.1, its own texture, reported and never pooled")
    runs = ((nc.population("fig13"), fig13),
            (nc.population("fig13_no_0405"), tuple(p for p in fig13 if p.key in nc.population("fig13_no_0405").members)),
            (own, nc.load_population(conn, own)),
            (nc.population("prel2fig"), nc.load_population(conn, nc.population("prel2fig"))))
    record = {"design": "docs/Tier3_Design/prelude_voices.md rev 4: sec 9 R15, sec 10 S0", "device_rule": RULE_TEXT,
              "definitions": dict(DEFINITIONS), "verdict_rule": VERDICT_RULE,
              "signature_divergence_from_r15_option_text": dict(SIGNATURE_DIVERGENCE),
              "preregistered_inference": preregistered(ns.topic), "revisions": list(REVISIONS),
              "caveats": [nc.CAVEAT_0471],
              "populations": {pop.name: population_record(conn, ns.db, pop, pieces) for pop, pieces in runs}}
    out = nc.staged_dir(ns.topic)
    out.mkdir(parents=True, exist_ok=True)
    (out / OUTPUT_FILE).write_text(yaml.safe_dump(record, sort_keys=False, width=120), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/mine_sequence_trio.py",
                        populations={pop.name: pop.members for pop, _ in runs}, extra={"revisions": list(REVISIONS)})
    for pop, _ in runs:
        verdict = record["populations"][pop.name]["verdict"]
        print(f"{pop.name:20} {verdict['conclusion']['reading']}")
        for option, test in verdict["tests"].items():
            print(f"    {option}: {test}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
