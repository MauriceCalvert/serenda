# lawcheck: M008 an analysis/reporting CLI -- the detection plus the per-movement register table,
# read as one report; cutting it at a statement count would separate the numbers from the census
# that explains them.

"""Measure the REGISTER RELATIONSHIP of Bach's canonic pairs (canon subject SELECTION, 2026-09-14).

    python tools/research/mine_canon_register.py [--db corpus/canonical.db]

`canon_compass._keyboard_centres` plans how far apart a canon's two image voices sit: the upper
image on the keyboard tessitura anchor, the other transported from it by the real semitones of its
map's own offset. That plan has never been measured against Bach. This is that measurement, and it
decides a fork: if his canonic voices sit at about the NOMINAL interval the plan is aiming right
and a draw-time criterion may select toward it; if they sit a register apart, the plan's target is
wrong and no amount of selection fixes it.

**The pair is DETECTED, never assumed.** `tActuator.ordinal` is MIDI order, not register, and which
two of three actuators carry the canon is a property of the notes. So every ordered actuator pair is
scored for a strict time lag -- the follower's onset SET is the leader's, shifted by `lag` and
stretched by `scale` (augmentation) -- and the best-scoring pair wins. The PITCH relation is then
CLASSIFIED off the matched notes, not required for detection: a tonal canon's semitone difference is
not constant and an inverted canon's is not a difference at all, so requiring one would silently
drop exactly the movements the inverting presets model.

**The movement TITLE is the check, never the source.** A title is prose; the numbers come from the
notes and the title is printed beside them so a disagreement is visible. (The prior session filed
two findings on false roots by reading a label as if it were the data.)

Exit code 0 always: this is a measurement, not a gate.
"""

import argparse
import json
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_provenance import stamp_of, to_json

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/canon_register.yaml"
# A subject of one note has no median distinct from its own opening -- `smed` is 0 by
# construction, not by shape -- so it carries no evidence about where a subject's median sits.
# Structural, not a tuned floor: two notes is the least a median can differ from an opening.
_MIN_SUBJECT_NOTES: int = 2
# The population: every canon movement of two or three actuators -- a bare canonic pair, or the
# accompanied canon (pair plus free bass). The same population `tools/research/mine_canon_rhythm.py` mines.
# `genre` is the CORPUS's own label (canonical.db's column), a different namespace from data/genres.
_POPULATION_QUERY: str = (
    "SELECT ID FROM vMovement WHERE genre = 'canon' AND actuators IN (2, 3) ORDER BY ID")
# The finest notated position the quantised `Offset` carries (extract_canon_rhythm_io's own grid).
_OFFSET_GRID: int = 64
# Time-scale factors a canon's image may carry: none, augmentation, diminution. Art of Fugue
# 1080/24 is `per Augmentationem`, so 1 alone would miss it and call the movement undetectable.
_SCALES: tuple[Fraction, ...] = (Fraction(1), Fraction(2), Fraction(1, 2))
# How many of the leader's early onsets seed the lag hypothesis. The follower's first note answers
# some early leader note; 64 covers a long lead-in without sweeping the whole movement.
_LAG_SEEDS: int = 64
# A lag hypothesis is only meaningful if it puts most of the follower inside the leader's span.
_MIN_CONSIDERED_SHARE: float = 0.50
# A canon is STRICT: the follower's onsets are the leader's. Below this the pair is reported
# undetected rather than guessed at.
_MIN_ONSET_MATCH: float = 0.80
# A pitch relation is called CONSTANT when its two commonest values cover this share of the matched
# notes -- two, because a TONAL canon alternates a major and a minor size of the same interval.
_MIN_PITCH_SHARE: float = 0.80


def _median(values: list[int]) -> int:
    ordered: list[int] = sorted(values)
    return ordered[len(ordered) // 2]


def _streams(conn: sqlite3.Connection, movement: int) -> dict[int, dict[Fraction, list[int]]]:
    """Each actuator's notes as `onset -> pitches` (a chord attacks several at one onset).

    Junk notes are withheld (`tNoteJunk`); every other note is read, including the
    `durationDoubt = 1` ones -- the doubt is about LENGTH, and this measurement reads onset and
    pitch only, so withholding them would punch holes in the onset set the detector matches on."""
    out: dict[int, dict[Fraction, list[int]]] = {}
    for ordinal, offset, midi in conn.execute(
            "SELECT actuator_ordinal, Offset, midiNote FROM vNoteStrict "
            "WHERE movement = ? AND junk_reason IS NULL ORDER BY onset_tick", (movement,)):
        at: Fraction = Fraction(str(offset)).limit_denominator(_OFFSET_GRID)
        out.setdefault(int(ordinal), {}).setdefault(at, []).append(int(midi))
    return out


def _score_lag(
    *, lead: dict[Fraction, list[int]], foll: dict[Fraction, list[int]],
    lag: Fraction, scale: Fraction,
) -> tuple[float, list[tuple[int, int]]]:
    """`(onset match share, the matched (leader pitch, follower pitch) pairs)` for one hypothesis.

    Only single-note onsets contribute a pitch pair: a double stop has no one pitch, and guessing
    which of its notes carries the line would invent the very relation this classifies.

    The share is SYMMETRIC -- matched over the larger of the two voices' onsets in the mapped
    window -- because a canon's image has as many attacks as its model. Scoring only "what share of
    the follower landed" lets a sparse voice be declared an image of a dense one it merely fits
    inside: a 24-note bass, halved in time, lands every attack on a 63-note leader's grid and reads
    1.00. That is a coincidence of grids, not a derivation, and the count is what tells them apart."""
    lo, hi = min(lead), max(lead)
    matched: int = 0
    considered: int = 0
    pairs: list[tuple[int, int]] = []
    for f in sorted(foll):
        src: Fraction = (f - lag) / scale
        if src < lo or src > hi:
            continue
        considered += 1
        if src not in lead:
            continue
        matched += 1
        if len(lead[src]) == 1 and len(foll[f]) == 1:
            pairs.append((lead[src][0], foll[f][0]))
    if considered < _MIN_CONSIDERED_SHARE * len(foll):
        return 0.0, []
    src_lo: Fraction = (min(foll) - lag) / scale
    src_hi: Fraction = (max(foll) - lag) / scale
    modelled: int = sum(1 for t in lead if src_lo <= t <= src_hi)
    return matched / max(considered, modelled), pairs


def _best_pair(streams: dict[int, dict[Fraction, list[int]]]) -> dict | None:
    """The best-scoring hypothesis, or None when it does not reach `_MIN_ONSET_MATCH`."""
    best = _best_pair_unfiltered(streams)
    if best is None or best["match"] < _MIN_ONSET_MATCH:
        return None
    return best


def _best_pair_unfiltered(streams: dict[int, dict[Fraction, list[int]]]) -> dict | None:
    """The best-scoring (leader, follower, lag, scale) over every ordered actuator pair, WHATEVER
    it scores, or None when no ordered pair admits a positive lag at all. The lag must be POSITIVE:
    that is what makes one voice the leader and the other its image.

    Split from the threshold so a sub-threshold hypothesis can be REPORTED rather than reduced to
    the word "undetected" -- one scan, two readers (L017)."""
    best: dict | None = None
    for a, lead in streams.items():
        for b, foll in streams.items():
            if a == b:
                continue
            f0: Fraction = min(foll)
            for scale in _SCALES:
                for seed in sorted(lead)[:_LAG_SEEDS]:
                    lag: Fraction = f0 - scale * seed
                    if lag <= 0:
                        continue
                    share, pairs = _score_lag(lead=lead, foll=foll, lag=lag, scale=scale)
                    if best is None or share > best["match"]:
                        best = {"leader": a, "follower": b, "lag": lag, "scale": scale,
                                "match": share, "pairs": pairs}
    return best


def _relation(pairs: list[tuple[int, int]]) -> tuple[str, str, float]:
    """`(kind, value, share)` of the pitch relation between leader and follower.

    A DIRECT image holds `follower - leader` (one value real, two tonal); an INVERTED one holds
    `follower + leader` (the mirror axis). Both are tested and the stronger reported, so an
    inverting canon is classified rather than dropped."""
    if not pairs:
        return "unreadable", "-", 0.0
    diffs = Counter(f - l for l, f in pairs)
    sums = Counter(f + l for l, f in pairs)
    d_top = diffs.most_common(2)
    s_top = sums.most_common(2)
    d_share = sum(c for _, c in d_top) / len(pairs)
    s_share = sum(c for _, c in s_top) / len(pairs)
    if d_share >= s_share:
        return ("direct" if d_share >= _MIN_PITCH_SHARE else "loose-direct",
                "/".join(f"{v:+d}" for v, _ in d_top), d_share)
    return ("inverted" if s_share >= _MIN_PITCH_SHARE else "loose-inverted",
            "/".join(str(v) for v, _ in s_top), s_share)


def _gaps(*, streams: dict[int, dict[Fraction, list[int]]], found: dict) -> tuple[int, int]:
    """`(whole-movement gap, overlap-window gap)` in semitones.

    The WHOLE-movement gap is the engine's own analogue: a seat is one register decision over a
    whole voice. The OVERLAP gap re-reads it over the strict window alone, so a free coda outside
    the canon cannot move the number without saying so."""
    lead, foll = streams[found["leader"]], streams[found["follower"]]
    lead_all: list[int] = [p for ps in lead.values() for p in ps]
    foll_all: list[int] = [p for ps in foll.values() for p in ps]
    lo: Fraction = found["lag"]
    hi: Fraction = found["lag"] + found["scale"] * max(lead)
    lead_win: list[int] = [p for t, ps in lead.items() if lo <= t <= hi for p in ps]
    foll_win: list[int] = [p for t, ps in foll.items() if lo <= t <= hi for p in ps]
    whole: int = _median(foll_all) - _median(lead_all)
    window: int = (_median(foll_win) - _median(lead_win)) if lead_win and foll_win else whole
    return whole, window


def _spans(*, streams: dict[int, dict[Fraction, list[int]]], found: dict) -> tuple[int, int, int]:
    """`(leader span, follower span, range OVERLAP)` in semitones -- how much of the two voices'
    compasses is shared ground.

    The GAP is a difference of medians and says nothing about whether the voices occupy the same
    territory: two lines a fifth apart may share almost all of their range or none of it. The
    operator's ear judged exactly this ("more breathing room between voices"), so it is measured
    rather than inferred from the gap."""
    lead_all: list[int] = [p for ps in streams[found["leader"]].values() for p in ps]
    foll_all: list[int] = [p for ps in streams[found["follower"]].values() for p in ps]
    shared: int = min(max(lead_all), max(foll_all)) - max(min(lead_all), min(foll_all))
    return (max(lead_all) - min(lead_all), max(foll_all) - min(foll_all), max(0, shared))


def _subject(*, streams: dict[int, dict[Fraction, list[int]]], found: dict) -> tuple[int, int, int]:
    """The leader's SUBJECT -- its material through one lag, the span our draw composes -- as
    `(notes, ambitus semitones, median - opening)`.

    `median - opening` is the corpus counterpart of the engine's own `median(pitch_levels)`: a
    subject's pitch levels are stated against its opening degree (`canon_image` seats from
    `degrees[0]`), so this is the same quantity read off Bach. Where the opening onset carries a
    chord the TOP note is read as the line -- a canonic voice on a keyboard is written above its
    own accompaniment -- and the count of such movements is reported, never hidden."""
    lead = streams[found["leader"]]
    start: Fraction = min(lead)
    end: Fraction = start + found["lag"] / found["scale"]
    pitches: list[int] = [p for t, ps in lead.items() if start <= t < end for p in ps]
    assert pitches, (
        f"the leader sounds nothing in its own first lag ({start} to {end}); a canon's subject is "
        f"what the follower answers, so an empty one means the detected lag is wrong")
    return len(pitches), max(pitches) - min(pitches), _median(pitches) - max(lead[start])


def _pace(lead: dict[Fraction, list[int]]) -> Fraction:
    """The leader's PACE: the median interval between its consecutive attacks, in whole notes. An
    order statistic of one unit (time), so no note count is divided by a duration (L028). It is
    read over the whole leader, not the subject's first lag: a short-lag canon's first lag is a
    held note or two (BWV 1086, Goldberg 18 open on one), which says nothing of the line's pace,
    while the whole leader is the line the dux continuation must match."""
    onsets: list[Fraction] = sorted(lead)
    assert len(onsets) >= 2, "a canon leader with fewer than two attacks has no pace"
    gaps: list[Fraction] = sorted(b - a for a, b in zip(onsets, onsets[1:]))
    return gaps[len(gaps) // 2]


def _emit(*, rows: list[dict], stamp_json: str, movements: int, detected: int) -> str:
    """The mined bands as YAML: what the engine's selection layer DRAWS from (A003/D018 -- a band
    is data, never a constant). Hand-written rather than dumped so the header states what each
    number is and what it is NOT, exactly as `mine_canon_rhythm`'s emit does.

    The INVERTED band records `target: none` as a measured result. That is the load-bearing line
    in this file: an inverted canon's register is set by its mirror AXIS -- a pitch -- so there is
    no interval to aim at, and the scatter below is the evidence. Writing the scatter without the
    verdict would invite the next reader to average it into a target that does not exist."""
    direct = [r for r in rows if r["kind"].endswith("direct")]
    inverted = [r for r in rows if r["kind"].endswith("inverted")]
    shaped = [r for r in rows if r["s_n"] >= _MIN_SUBJECT_NOTES]
    errs = [r["gap"] - r["interval"] for r in direct]
    inv_gaps = sorted(r["gap"] for r in inverted)
    smeds = sorted(r["s_med"] for r in shaped)
    zero = sum(1 for v in smeds if v == 0)
    non_zero = [abs(v) for v in smeds if v != 0]
    paces = sorted(r["pace"] for r in rows)
    return (
        "# Canon REGISTER bands, mined by tools/research/mine_canon_register.py over the canon movements of\n"
        "# the canonical corpus (2 or 3 actuators). The canonic pair is DETECTED from the notes --\n"
        "# a strict time lag between two actuators -- never assumed from actuator ordinal, and the\n"
        "# movement title is the CHECK on that detection, never its source.\n"
        "#\n"
        "# `direct` (the follower is a transposition of the leader): the two voices' realised\n"
        "# median gap IS the canonic interval. Bach does not seat the image a register away from\n"
        "# its model. `gap_error` is the residue, and it is what a draw-time guard may bound.\n"
        "#\n"
        "# `inverted` (the follower is a mirror): there is NO target. gap = axis - 2*median(leader),\n"
        "# so a PITCH sets the register, not an interval, and Bach chose it freely per piece. Do not\n"
        "# average the scatter below into a number; it is not one.\n"
        "#\n"
        "# `subject_median_offset` is the SUBJECT's own shape: median minus opening, in semitones,\n"
        "# over the leader's material through one lag. It is the corpus counterpart of a composed\n"
        "# subject's median pitch level (pitch levels are stated against the opening degree).\n"
        "#\n"
        "# `leader_pace` is the leader's median interval between attacks, in whole notes, over its\n"
        "# whole line. The band is the interquartile range: Bach's typical canon leader.\n"
        "# Regenerable: python tools/research/mine_canon_register.py\n"
        "meta:\n"
        f"  corpus: {stamp_json}\n"
        f"  movements: {movements}\n"
        f"  detected: {detected}\n"
        f"  population: {_POPULATION_QUERY!r}\n"
        f"  min_subject_notes: {_MIN_SUBJECT_NOTES}\n"
        "direct:\n"
        f"  movements: {len(direct)}\n"
        f"  gap_error: {{min: {min(errs)}, max: {max(errs)}, "
        f"mean_abs: {sum(abs(e) for e in errs) / len(errs):.4f}}}\n"
        f"  gap_error_values: {errs}\n"
        "inverted:\n"
        f"  movements: {len(inverted)}\n"
        "  target: none\n"
        f"  gap_values: {inv_gaps}\n"
        "subject_median_offset:\n"
        f"  movements: {len(shaped)}\n"
        f"  values: {smeds}\n"
        f"  zero_share: {zero / len(smeds):.4f}\n"
        f"  mean_abs: {sum(abs(v) for v in smeds) / len(smeds):.4f}\n"
        f"  abs_band: [{min(non_zero)}, {max(non_zero)}]\n"
        "leader_pace:\n"
        f"  movements: {len(paces)}\n"
        f"  values: {[str(v) for v in paces]}\n"
        f"  median: '{paces[len(paces) // 2]}'\n"
        f"  band: ['{paces[len(paces) // 4]}', '{paces[3 * len(paces) // 4]}']\n")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=Path(_DEFAULT_DB))
    ap.add_argument("--out", type=Path, default=Path(_DEFAULT_OUT))
    args = ap.parse_args(argv)
    assert args.db.is_file(), (
        f"corpus DB not found: {args.db}. The canonical corpus is gitignored and lives in the "
        f"main checkout only (CLAUDE.md); run this measurement with --db pointing at it.")
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    movements: list[int] = [int(r[0]) for r in conn.execute(_POPULATION_QUERY)]
    assert movements, f"{args.db}: no 2- or 3-actuator canon movement to measure"
    print(f"{len(movements)} movements from {args.db}\n")
    print(f"{'mvt':>5} {'BWV/ord':>9} {'lag':>6} {'sc':>4} {'mch':>5} {'L>F':>5} "
          f"{'relation':>15} {'val':>9} {'shr':>5} {'GAP':>5} {'win':>5} "
          f"{'Lsp':>4} {'Fsp':>4} {'ovl':>4} {'sN':>4} {'samb':>5} {'smed':>5}  title")
    undetected: list[tuple[int, dict | None, str]] = []
    rows: list[dict] = []
    for mid in movements:
        num, ordinal, title = conn.execute(
            "SELECT catalog_number, ordinal, movement_title FROM vMovement WHERE ID = ?",
            (mid,)).fetchone()
        streams = _streams(conn, mid)
        found = _best_pair(streams)
        if found is None:
            undetected.append((mid, _best_pair_unfiltered(streams), f"{num}/{ordinal} {title}"))
            continue
        kind, value, share = _relation(found["pairs"])
        whole, window = _gaps(streams=streams, found=found)
        l_sp, f_sp, ovl = _spans(streams=streams, found=found)
        s_n, s_amb, s_med = _subject(streams=streams, found=found)
        rows.append({"mvt": mid, "kind": kind, "gap": whole, "s_n": s_n, "s_med": s_med,
                     "pace": _pace(streams[found["leader"]]),
                     "interval": int(value.split("/")[0]) if "direct" in kind else 0})
        print(f"{mid:>5} {str(num) + '/' + str(ordinal):>9} "
              f"{str(found['lag']):>6} {str(found['scale']):>4} {found['match']:>5.2f} "
              f"{found['leader']}>{found['follower']:<3} {kind:>15} {value:>9} {share:>5.2f} "
              f"{whole:>+5d} {window:>+5d} {l_sp:>4d} {f_sp:>4d} {ovl:>4d} "
              f"{s_n:>4d} {s_amb:>5d} {s_med:>+5d} {str(rows[-1]['pace']):>6}  {title}")
    for mid, best, label in undetected:
        # A sub-threshold hypothesis is REPORTED, not swallowed: "undetected" without the number
        # that fell short reads as "there is no canon here", which for 988/25 -- the very movement
        # `octave_accompanied` cites -- would be false.
        if best is None:
            print(f"  UNDETECTED: movement {mid} -- {label} (no positive-lag hypothesis)")
            continue
        kind, value, share = _relation(best["pairs"])
        print(f"  UNDETECTED: movement {mid} -- {label}; best hypothesis "
              f"{best['leader']}>{best['follower']} lag {best['lag']} scale {best['scale']} "
              f"match {best['match']:.2f} (floor {_MIN_ONSET_MATCH}) {kind} {value}")
    stamp_json: str = json.dumps(to_json(stamp_of(conn, args.db.name)))
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        _emit(rows=rows, stamp_json=stamp_json, movements=len(movements), detected=len(rows)),
        encoding="utf-8")
    print(f"\n{args.out}: {len(rows)} detected of {len(movements)}")
    print("\nGAP = median(follower) - median(leader) over the whole movement, semitones.")
    print("win = the same over the strict overlap window only.")
    print("Lsp/Fsp = each voice's own span; ovl = semitones of shared range.")
    print("sN/samb/smed = the SUBJECT (the leader through one lag): notes, ambitus, "
          "median minus opening.")
    print("relation: direct = follower-leader (one value real, two tonal); "
          "inverted = follower+leader (the mirror axis).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
