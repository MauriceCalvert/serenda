# lawcheck: M008 analysis tool -- the owed B3 change-beat measurement: one bar reading (mine_half_bar_clock's) and one flat function per statistic of the half-bar chord change, read as one report
"""mine_b3_change_beat -- the B3 CHANGE BEAT, both voices at once, in Bach's two-voice preludes.

    .venv\\Scripts\\python.exe tools\\research\\mine_b3_change_beat.py --db D:\\projects\\serenda\\corpus\\canonical.db

Owed by `output\\pruned_worktrees\\prelude-b3-refit\\continue_prelude_b3_beat.md` (main checkout) task 1 and
`docs/Tier3_Design/prelude_voices.md` sec 10 S0 ("measurement only; S1 does not act on the change beat").
Staged under data/mined/nvoice/b3_change_beat/.

POPULATION. prel2fig (the N=2 design population, one voice per stream, `nvoice_corpus`), in the metres where HEAD's
`theory.metre.has_half_bar` splits a bar: SIMPLE duple (4/4, 2/4, 2/2; the population the B3 prompt's numbers were
read in) and COMPOUND duple (6/8, 12/8, 12/16; tHarmony names compound bars poorly, so reported apart). Sub-strata:
`swap_dialogue` (the members `data/mined/preludes/break_grammar.yaml` gives that contract, read by catalogue label)
and `motion2`. The B3 prompt's own numbers came from every break-grammar member with the running voice taken as the
actuator with more onsets; this reads selected streams with the R1 runner, so they are references, not bands.

THE BAR READING is `tools/research/mine_half_bar_clock.py`'s (each notated beat's tHarmony root, a one-beat flicker
collapsed): a TWO-CHORD bar changes chord exactly once, at the half; a ONE-CHORD bar is the control. Its four
steps are COPIED here, not imported: they are that tool's privates, that tool is the committed B3 measurement
this one only reads beside, and promoting them would change a module outside this work's scope. The copy is
pinned to the original by a test that runs both on the same fixtures (`mine_b3_change_beat_test`), so a change
to either one fails loudly instead of forking the reading in silence.

POPULATION STATUS, stated because the two are not equal evidence. `prel2fig` and its sub-strata are the
PRIMARY reading: the design population, pinned before the data was read. `accepted_2v_preludes` (prel2fig +
lute + BWV 893) was added AFTER these numbers were first read, so it is a post-hoc widening and is staged
APART, under its own key, PENDING AN OPERATOR RULING; nothing may read it as the measurement. `inv2fig` is
staged as a comparison population, as it always was.

MEASURES, per two-chord bar whose next downbeat exists (runner context = the bar's R1 runner set):
  * the CHANGE BEAT = [half, half + one felt beat): for root, third and fifth of the second chord, which voice sounds
    it and WHEN -- held over the half, attacked at the half, later in the beat, or absent (earliest of the voices);
  * the second HALF: root / third / fifth stated by any voice; in lone-runner bars how the runner and the companion
    divide the chord (the member sets each sounds in the half);
  * the LOWER voice: attacks the half or not; its move INTO the half (repeat, tritone); its travel from the half to
    the next downbeat (interval bins, tritone); its approach into that downbeat from its last onset (tritone);
    whether it sounds the next bar's root there; its last pitch before the downbeat against the next root (pc interval);
  * RESTATEMENT: whether a voice's second half repeats its first exactly (same rhythm and pitches), transposed
    (same rhythm and intervals), or in contour (same rhythm and interval signs); two-chord bars against one-chord bars.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import nvoice_corpus as nc
import texture_grammar_stats as st
from theory.metre import has_half_bar, is_compound_metre

_REPO = Path(__file__).resolve().parents[2]
BREAK_GRAMMAR = _REPO / "data" / "mined" / "preludes" / "break_grammar.yaml"
TOPIC = "b3_change_beat"
SWAP_DIALOGUE = "swap_dialogue"
SIMPLE, COMPOUND = "simple_duple", "compound_duple"
TRITONE = 6
GRID = 96                   # mine_half_bar_clock's `_GRID`: tHarmony's float onsets and spans, back on their
#                             quantised grid. Copied with the bar reading; the copy is pinned by its test.
PRIMARY = "primary_design_population"
WIDENING = "widening_pending_an_operator_ruling"
COMPARISON = "comparison_population"
PRIMARY_TAGS = ("prel2fig", "prel2fig_swap_dialogue", "motion2")
WIDENING_TAGS = ("accepted_2v_preludes",)
COMPARISON_TAGS = ("inv2fig_comparison",)
POPULATION_STATUS = {
    PRIMARY: ("prel2fig (the sec 10 S0 N=2 design population) and its sub-strata prel2fig_swap_dialogue and "
              "motion2. Pinned before the data was read; this is the measurement."),
    WIDENING: ("accepted_2v_preludes = prel2fig + lute + BWV 893, every accepted 2-stream prelude a half-bar "
               "metre reaches. Selection-compliant, but added AFTER these numbers were first read: a post-hoc "
               "widening, staged for a ruling and NOT to be read as the measurement (sec 10 S0 defect list)."),
    COMPARISON: "inv2fig, the two-voice inventions, staged as a comparison population only.",
}
MEMBER_NAMES = nc.CHORD_MEMBER_NAMES
TIMING = ("held_over_half", "attacked_at_half", "later_in_beat", "absent")
BINS = ((0, "repeat"), (2, "step"), (4, "third"), (5, "fourth"), (6, "tritone"), (7, "fifth"), (9, "sixth"),
        (11, "seventh"), (12, "octave"))
BEYOND = "beyond_octave"
TOP, BASS = 0, 1
RESTAGED = {
    "when": "2026-09-17, the sec 10 S0 B3 change-beat defect fixes",
    "changed_values": ("none. Every one of the 882 staged cells holds the value it held before, and the bar "
                       "kinds per population are the same counts."),
    "changed_shape": [
        "change_beat.yaml is GROUPED BY POPULATION STATUS: `primary_design_population` (prel2fig and its "
        "sub-strata), `widening_pending_an_operator_ruling` (accepted_2v_preludes = prel2fig + lute + BWV 893, "
        "added after the first reading) and `comparison_population` (inv2fig). The widening was staged beside "
        "the design population as an equal before, with nothing saying it was post-hoc.",
        "the bar reading is this tool's own copy of mine_half_bar_clock's four steps, pinned to the original "
        "by a test that runs both, instead of calling that tool's privates.",
        "each bar's reading is taken once per piece from a BarRoots reader built once, instead of rebuilding "
        "the quantised window grid for every bar and reading each bar twice.",
    ],
    "2026-09-18": [
        "ADDED the provenance field `metre_change_check`; no measured value touched. nvoice_corpus's "
        "metre-change census covers the eleven populations THAT module pins, and its reading said 'no pinned "
        "member of any population changes metre'. `accepted_2v_preludes` is the twelfth pinned population, it "
        "is defined here, and BWV 893.1 belongs to no other -- so the claim reached a movement nobody had "
        "measured. It is measured now, by the census's own function "
        "(`nvoice_corpus.members_that_change_metre`), over both populations this tool reads.",
    ],
}

REFERENCES = {"root_any_voice_in_change_beat": ".90 all contracts / .91 swap_dialogue",
              "root_lower_voice_in_change_beat": ".60 / .54", "third_any_voice_in_change_beat": ".88 / .94",
              "fifth_any_voice_in_change_beat": ".81 / .87", "root_and_third_in_second_half": ".84 / .91",
              "exact_second_half_repeat": "about 1 bar in 100",
              "lower_voice_repeats_into_the_half_as_peer": ".06-.08", "peer_tritone_into_next_downbeat": ".05"}


def contracts(path: Path = BREAK_GRAMMAR) -> dict[str, str]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows = raw.get("preludes") if isinstance(raw, dict) else None
    assert isinstance(rows, dict) and rows, f"{path}: no `preludes` member rows"
    out = {}
    for label, row in rows.items():
        assert isinstance(row, dict) and isinstance(row.get("contract"), str), f"{path}: member {label} names no contract"
        out[str(label)] = row["contract"]
    return out


def contract_of(key: nc.MovementKey, table: dict[str, str]) -> str:
    """The break grammar labels movements 'BWV <number>' (first movements); anything else is refused, never guessed."""
    assert key.ordinal == 1, f"{key.label}: the break grammar names first movements only"
    label = f"{key.catalog} {key.number}"
    assert label in table, f"{BREAK_GRAMMAR}: {label} has no contract row"
    return table[label]


def size_bin(semitones: int) -> str:
    size = abs(semitones)
    return next((name for top, name in BINS if size <= top), BEYOND)


def quantise(value: float) -> Fraction:
    """mine_half_bar_clock's `_q`, copied (module docstring): a tHarmony float back onto the corpus's grid."""
    return Fraction(value).limit_denominator(GRID)


def collapse(roots: Sequence[int]) -> list[int]:
    """mine_half_bar_clock's `_collapse`, copied: a single-beat chord between two equal roots is the figure's
    neighbour tone, not a harmony."""
    out = list(roots)
    for i in range(1, len(out) - 1):
        if out[i - 1] == out[i + 1] and out[i] != out[i - 1]:
            out[i] = out[i - 1]
    return out


def changes(roots: Sequence[int]) -> list[int]:
    """mine_half_bar_clock's `_changes`, copied: the beat indices at which a new chord starts (0 first)."""
    return [0] + [i for i in range(1, len(roots)) if roots[i] != roots[i - 1]]


@dataclass(frozen=True)
class BarRoots:
    """One movement's chord windows, quantised ONCE, read bar by bar (`mine_half_bar_clock._bar_roots`).

    The windows are quantised on construction, so a piece costs one pass over its windows and each bar a
    binary search per beat -- the reading is per bar, but the grid is not rebuilt for every bar of it."""
    starts: tuple[Fraction, ...]
    ends: tuple[Fraction, ...]
    labels: tuple[tuple[int, str], ...]
    bar_len: Fraction                      # the bar, in whole notes
    beat: Fraction                         # one notated beat, in whole notes
    beats: int                             # how many of them a bar holds (the metre numerator)

    def __post_init__(self) -> None:
        assert len(self.starts) == len(self.ends) == len(self.labels), "BarRoots: one start and end per window"
        assert list(self.starts) == sorted(self.starts), "BarRoots: the chord windows must be in onset order"
        assert self.bar_len > 0 and self.beat > 0 and self.beats >= 1, (
            f"BarRoots: a bar of {self.bar_len} in {self.beats} beats of {self.beat} is not a metre")
        assert self.bar_len / self.beat == self.beats, (
            f"BarRoots: a bar of {self.bar_len} does not hold {self.beats} beats of {self.beat}")

    def bar(self, bar_index: int) -> list[tuple[int, str]] | None:
        """Each notated beat's (root, quality) in this bar, or None where any beat is unnamed."""
        assert bar_index >= 0, f"BarRoots.bar: bar index {bar_index} is negative"
        start = self.bar_len * bar_index
        out: list[tuple[int, str]] = []
        for k in range(self.beats):
            t = start + k * self.beat
            i = bisect.bisect_right(self.starts, t) - 1
            if i < 0 or t >= self.ends[i]:
                return None
            out.append(self.labels[i])
        return out


def bar_roots(windows: Sequence[nc.ChordWindow], piece: nc.NVoicePiece) -> BarRoots:
    rows = [(quantise(w.onset), quantise(w.end - w.onset), int(w.root_pc), str(w.quality)) for w in windows]
    return BarRoots(starts=tuple(r[0] for r in rows), ends=tuple(r[0] + r[1] for r in rows),
                    labels=tuple((r[2], r[3]) for r in rows), bar_len=Fraction(piece.time_num, piece.time_den),
                    beat=Fraction(1, piece.time_den), beats=piece.time_num)


def bar_kind(named: Sequence[tuple[int, str]] | None, time_num: int) -> str | None:
    if named is None:
        return None
    starts = changes(collapse([r for r, _ in named]))
    if len(starts) == 1:
        return "one"
    return "two" if len(starts) == 2 and starts[1] == time_num // 2 else "other"


def member_pcs(root: int, quality: str) -> dict[str, int]:
    return nc.chord_member_pcs(root, quality)


def overlapping(stream: nc.Stream, start: float, end: float) -> list[nc.Note]:
    return [n for n in stream.notes if n.off < end - nc.EPS and n.end > start + nc.EPS]


def timing(notes: Sequence[nc.Note], pc: int, half: float) -> str:
    hits = [n for n in notes if n.pitch % nc.PITCH_CLASSES == pc]
    if any(n.off < half - nc.EPS for n in hits):
        return TIMING[0]
    if any(abs(n.off - half) < nc.EPS for n in hits):
        return TIMING[1]
    return TIMING[2] if hits else TIMING[3]


def halves(stream: nc.Stream, start: float, half: float, end: float) -> tuple[list[tuple[float, int]], list[tuple[float, int]]]:
    """(offset from its half's start, highest pitch) per onset, first half and second half."""
    top: dict[float, int] = {}
    for n in stream.notes:
        if start - nc.EPS <= n.off < end - nc.EPS:
            top[n.off] = max(top.get(n.off, -1), n.pitch)
    first = [(round(o - start, st.ONSET_PLACES), p) for o, p in sorted(top.items()) if o < half - nc.EPS]
    second = [(round(o - half, st.ONSET_PLACES), p) for o, p in sorted(top.items()) if o >= half - nc.EPS]
    return first, second


def restatement(first: Sequence[tuple[float, int]], second: Sequence[tuple[float, int]]) -> str:
    if not first or [o for o, _ in first] != [o for o, _ in second]:
        return "different_rhythm"
    if [p for _, p in first] == [p for _, p in second]:
        return "exact"
    steps_a = [b - a for (_, a), (_, b) in zip(first, first[1:])]
    steps_b = [b - a for (_, a), (_, b) in zip(second, second[1:])]
    if len(first) >= 2 and steps_a == steps_b:
        return "transposed"
    return "same_contour" if len(first) >= 2 and _signs(steps_a) == _signs(steps_b) else "same_rhythm_only"


def _signs(steps: Sequence[int]) -> list[int]:
    return [(x > 0) - (x < 0) for x in steps]


def last_onset_top(notes: Sequence[nc.Note]) -> nc.Note:
    """The highest note of the latest onset among `notes` (sorted by onset)."""
    assert notes, "last_onset_top: no notes"
    return max((n for n in notes if abs(n.off - notes[-1].off) < nc.EPS), key=lambda n: n.pitch)


class Tally:
    """Counters keyed by (stratum, runner context, measure)."""

    def __init__(self) -> None:
        self.shares: dict[tuple[str, ...], list[int]] = collections.defaultdict(lambda: [0, 0])
        self.dists: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)

    def hit(self, keys: Sequence[tuple[str, ...]], measure: str, value: bool) -> None:
        for key in keys:
            cell = self.shares[(*key, measure)]
            cell[0] += bool(value)
            cell[1] += 1

    def count(self, keys: Sequence[tuple[str, ...]], measure: str, value: str) -> None:
        for key in keys:
            self.dists[(*key, measure)][value] += 1


def _context(piece: nc.NVoicePiece, b: int) -> str:
    runners = piece.runners(b)
    return "+".join(("top", "bass")[r] for r in runners) or "no_runner"


def change_beat(t: Tally, keys: Sequence[tuple[str, ...]], piece: nc.NVoicePiece, b: int, members: dict[str, int]) -> None:
    start, end = piece.bar_span(b)
    half = start + piece.bar_len / 2
    units = nc.COMPOUND_BEAT_UNITS if is_compound_metre((piece.time_num, piece.time_den)) else 1
    beat_end = half + units / piece.time_den
    in_beat = [overlapping(piece.voices[r], half, beat_end) for r in (TOP, BASS)]
    in_half = [overlapping(piece.voices[r], half, end) for r in (TOP, BASS)]
    lone = piece.lone_runner(b)
    for name in MEMBER_NAMES[:3]:
        pc = members[name]
        when = [timing(in_beat[r], pc, half) for r in (TOP, BASS)]
        t.count(keys, f"{name}_change_beat_earliest", min(when, key=TIMING.index))
        t.hit(keys, f"{name}_any_voice_in_change_beat", any(w != TIMING[3] for w in when))
        t.hit(keys, f"{name}_lower_voice_in_change_beat", when[BASS] != TIMING[3])
        t.hit(keys, f"{name}_upper_voice_in_change_beat", when[TOP] != TIMING[3])
        t.hit(keys, f"{name}_in_second_half", any(n.pitch % nc.PITCH_CLASSES == pc for r in (TOP, BASS) for n in in_half[r]))
        if lone is not None:
            t.count(keys, f"{name}_change_beat_by_runner", when[lone])
            t.count(keys, f"{name}_change_beat_by_companion", when[1 - lone])
    half_pcs = {n.pitch % nc.PITCH_CLASSES for r in (TOP, BASS) for n in in_half[r]}
    t.hit(keys, "root_and_third_in_second_half", members["root"] in half_pcs and members["third"] in half_pcs)
    if lone is None:
        return
    roles = {pc: name for name, pc in members.items()}
    sets = ["+".join(sorted({roles[n.pitch % nc.PITCH_CLASSES] for n in in_half[r] if n.pitch % nc.PITCH_CLASSES in roles},
                            key=MEMBER_NAMES.index)) or "none" for r in (lone, 1 - lone)]
    t.count(keys, "second_half_division", f"runner:{sets[0]} | companion:{sets[1]}")


def lower_voice(t: Tally, keys: Sequence[tuple[str, ...]], piece: nc.NVoicePiece, b: int, next_root: int | None) -> None:
    start, end = piece.bar_span(b)
    half = start + piece.bar_len / 2
    bass = piece.voices[BASS]
    role = "peer" if piece.lone_runner(b) == TOP else "figure" if piece.lone_runner(b) == BASS else "other"
    lkeys = [(*k, role) for k in keys]
    attacks = piece.attack_at(BASS, half)
    t.hit(lkeys, "lower_attacks_the_half", attacks)
    before = [n for n in bass.notes if n.off < half - nc.EPS]
    at_half = piece.sounding_at(BASS, half)
    if attacks and before and at_half is not None:
        move = at_half.pitch - last_onset_top(before).pitch
        t.count(lkeys, "lower_move_into_the_half", size_bin(move))
        t.hit(lkeys, "lower_repeats_into_the_half", move == 0)
    arrival = piece.sounding_at(BASS, end)
    if at_half is None or arrival is None:
        return
    t.count(lkeys, "lower_half_to_next_downbeat", size_bin(arrival.pitch - at_half.pitch))
    t.hit(lkeys, "lower_half_to_next_downbeat_tritone", abs(arrival.pitch - at_half.pitch) % nc.PITCH_CLASSES == TRITONE)
    last = [n for n in bass.notes if n.off < end - nc.EPS]
    if piece.attack_at(BASS, end) and last:
        approach = arrival.pitch - last_onset_top(last).pitch
        t.count(lkeys, "lower_approach_into_next_downbeat", size_bin(approach))
        t.hit(lkeys, "lower_approach_into_next_downbeat_tritone", abs(approach) % nc.PITCH_CLASSES == TRITONE)
    if next_root is None:
        return
    t.hit(lkeys, "lower_sounds_next_root_at_downbeat", arrival.pitch % nc.PITCH_CLASSES == next_root)
    t.count(lkeys, "lower_last_pitch_minus_next_root_pc", str((last_onset_top(last).pitch - next_root) % nc.PITCH_CLASSES) if last else "none")
    t.count(lkeys, "lower_half_pitch_minus_next_root_pc", str((at_half.pitch - next_root) % nc.PITCH_CLASSES))


def restatements(t: Tally, keys: Sequence[tuple[str, ...]], piece: nc.NVoicePiece, b: int, kind: str) -> None:
    start, end = piece.bar_span(b)
    half = start + piece.bar_len / 2
    lone = piece.lone_runner(b)
    verdicts = {}
    for r, name in ((TOP, "top"), (BASS, "bass")):
        verdicts[name] = restatement(*halves(piece.voices[r], start, half, end))
        t.count(keys, f"{kind}_chord_bar_restatement_{name}", verdicts[name])
        if lone is not None:
            t.count(keys, f"{kind}_chord_bar_restatement_{'runner' if r == lone else 'companion'}", verdicts[name])
    t.hit(keys, f"{kind}_chord_bar_both_voices_exact", verdicts["top"] == verdicts["bass"] == "exact")


@dataclass(frozen=True)
class Loaded:
    """A selected piece, its chord windows, and the population tags it is tallied under."""
    piece: nc.NVoicePiece
    windows: tuple[nc.ChordWindow, ...]
    tags: tuple[str, ...]


def measure(pieces: Sequence[Loaded]) -> tuple[Tally, dict]:
    t = Tally()
    counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for item in pieces:
        piece = item.piece
        metre = (piece.time_num, piece.time_den)
        if not has_half_bar(metre):
            continue
        stratum = COMPOUND if is_compound_metre(metre) else SIMPLE
        pops = [f"{tag}|{stratum}" for tag in item.tags]
        reader = bar_roots(item.windows, piece)
        readings = [reader.bar(b) for b in range(piece.n_bars)]
        for b in range(piece.n_bars - 1):
            named = readings[b]
            kind = bar_kind(named, piece.time_num)
            for pop in pops:
                counts[pop][kind or "unnamed"] += 1
            if kind not in ("one", "two"):
                continue
            context = _context(piece, b)
            keys = [(pop, c) for pop in pops for c in ("any_runner_context", context)]
            restatements(t, keys, piece, b, kind)
            if kind != "two":
                continue
            root, quality = named[piece.time_num // 2]
            change_beat(t, keys, piece, b, member_pcs(root, quality))
            following = readings[b + 1]
            lower_voice(t, keys, piece, b, None if following is None else collapse([r for r, _ in following])[0])
    return t, counts


def status_of(population_key: str) -> str:
    """Which reading a `<tag>|<stratum>` key belongs to. An unknown tag throws: a population with no stated
    status would be staged as if it were the measurement."""
    tag = population_key.split(st.KEY_SEPARATOR)[0]
    for status, tags in ((PRIMARY, PRIMARY_TAGS), (WIDENING, WIDENING_TAGS), (COMPARISON, COMPARISON_TAGS)):
        if tag in tags:
            return status
    raise AssertionError(f"status_of: population {tag!r} has no stated status; add it to one of the tag lists")


def record(t: Tally, counts: Mapping[str, collections.Counter]) -> dict[str, object]:
    """The tallies as one report, GROUPED BY POPULATION STATUS (module docstring): the design population's
    tables under `primary_design_population`, the post-hoc widening apart and labelled, the comparison last."""
    tables: dict[str, dict[str, object]] = {}
    for key, (hits, n) in sorted(t.shares.items()):
        tables.setdefault(st.key_text(key[:-1]), {})[key[-1]] = {"hits": hits, "n": n, "share": st.share(hits, n)}
    for key, counter in sorted(t.dists.items()):
        n = sum(counter.values())
        tables.setdefault(st.key_text(key[:-1]), {})[key[-1]] = {
            "n": n, "shares": {k: st.share(v, n) for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))}}
    out: dict[str, object] = {"population_status": POPULATION_STATUS}
    for status in (PRIMARY, WIDENING, COMPARISON):
        out[status] = {
            "bar_kinds": {k: dict(v) for k, v in sorted(counts.items()) if status_of(k) == status},
            "tables": {k: v for k, v in tables.items() if status_of(k) == status}}
    return out


# The twelfth pinned population, declared in `data/selection/populations.yaml` like the other eleven:
# a population that lived in this file escaped the metre-change census entirely, which is the hole the
# S0 fix workflow reported (see `populations.yaml` `bar_clock.metre_changes`).
ACCEPTED_2V_PRELUDES = nc.population("accepted_2v_preludes")


def tags_of(key: nc.MovementKey, table: dict[str, str]) -> tuple[str, ...]:
    """prel2fig members carry their contract sub-population (asserted); the widening and inv2fig carry their own tag."""
    tags = ["accepted_2v_preludes"]
    if key in nc.population("prel2fig").members:
        tags.append("prel2fig")
        tags += ["prel2fig_swap_dialogue"] if contract_of(key, table) == SWAP_DIALOGUE else []
        tags += ["motion2"] if key in nc.population("motion2").members else []
    return tuple(tags)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Measure the B3 change beat in Bach's two-voice preludes and stage it.")
    ap.add_argument("--db", required=True, help="canonical.db (the main checkout's corpus folder)")
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    table = contracts()
    loaded = [Loaded(p, nc.chord_windows(conn, ns.db, p.movement_id), tags_of(p.key, table))
              for p in nc.load_population(conn, ACCEPTED_2V_PRELUDES)]
    loaded += [Loaded(p, nc.chord_windows(conn, ns.db, p.movement_id), ("inv2fig_comparison",))
               for p in nc.load_population(conn, nc.population("inv2fig"))]
    tally, counts = measure(loaded)
    out = nc.staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    report = {"references_from_the_b3_prompt": REFERENCES, "caveats": [nc.CAVEAT_0471], **record(tally, counts)}
    (out / "change_beat.yaml").write_text(yaml.safe_dump(report, sort_keys=False, width=120), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/mine_b3_change_beat.py",
                        populations={"accepted_2v_preludes": ACCEPTED_2V_PRELUDES.members, "prel2fig": nc.population("prel2fig").members,
                                     "motion2": nc.population("motion2").members, "inv2fig_comparison": nc.population("inv2fig").members},
                        extra={"restaged": RESTAGED, "population_status": POPULATION_STATUS,
                               "contracts": {k.label: contract_of(k, table) for k in nc.population("prel2fig").members},
                               "metres": {x.piece.key.label: f"{x.piece.time_num}/{x.piece.time_den}" for x in loaded},
                               "metre_change_check": {
                                   "members_that_change_metre": nc.members_that_change_metre(
                                       conn, (ACCEPTED_2V_PRELUDES, nc.population("inv2fig"))),
                                   "reading": (
                                       "the census's own test (nvoice_corpus.members_that_change_metre) over the "
                                       "populations THIS tool reads: populations/populations.yaml "
                                       "`bar_clock.metre_changes` censuses the eleven populations nvoice_corpus "
                                       "pins, and accepted_2v_preludes is the twelfth, defined here. An empty "
                                       "list means no member carries a tMovementMetre row, so every bar clock "
                                       "this tool uses is one its movement keeps for the whole movement; a "
                                       "named member would be a hard stop, not a caveat.")},
                               "prompt": "main checkout output/pruned_worktrees/prelude-b3-refit/continue_prelude_b3_beat.md"})
    for pop, kinds in sorted(counts.items()):
        print(pop, dict(kinds))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
