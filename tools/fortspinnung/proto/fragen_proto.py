# lawcheck: M008 a throwaway audition prototype (not engine code)
"""FRAGEN prototype: re-spin a composed woven piece's episodes from FRAGEN chains, for Bob and the operator's ear.

Cells = every 2-4-note contiguous slice of the subject's head and tail and both countersubjects, plus inversions and
diminutions (FRAGEN, Barok `motifs/fragen.py`). Chains = 2-3 cells filling one bar, joined by a step or a third, no
stall (a long note mid-chain), no plain scale. Each episode: a LEADER chain (busy), a FOLLOWER chain (complementary
rhythm, interlock <= .6), a BASS chain (quavers or longer, its own register), each bar's chain starting on a chord tone
of the plan's root for that bar; chain set A laps (the plan's sequence), then set B (new figures, leader/follower
swapped), the last bar set C. Gated: no added hard fault (the weave's pair gate) against the piece around it, no unison
attack between parts, every note inside the part's band.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\proto\\fragen_proto.py <piece dir> <row stem> <out dir>
"""
from __future__ import annotations

import csv
import itertools
import random
import re
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import yaml

sys.path[:0] = ["src", "."]
from checker.pair_scope import PAIR_DEFAULT  # noqa: E402
from checker.piece_checker import check_piece  # noqa: E402
from common.constants import FULL_MIDI_RANGE  # noqa: E402
from common.constants_piece import PAIR_GATE_HARD_KINDS  # noqa: E402
from common.domain import Note  # noqa: E402
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key  # noqa: E402

BAR = F(1)
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
LIB = Path("data/counterpoint/subjects/4-4_1bar_bar_3v/subject_prizes.yaml")


# ----------------------------------------------------------------------------------------------- material
def row_lines(stem: str) -> dict[str, tuple[tuple[F, ...], tuple[int, ...]]]:
    doc = yaml.safe_load(LIB.read_text(encoding="utf-8"))
    rows = [x for v in doc.values() if isinstance(v, list) for x in v if isinstance(x, dict) and "stem" in x]
    r = next(x for x in rows if x["stem"] == stem)
    def line(p): return tuple(F(d) for d in r[f"{p}_durations"]), tuple(r[f"{p}_pitch_levels"])
    s_d, s_p = line("subject")
    out = {"CS1": line("cs"), "CS2": line("cs2")}
    starts = [sum(s_d[:i], F(0)) for i in range(len(s_d))]
    k = sum(1 for t in starts if t < F(1, 2))
    out["Shead"], out["Stail"] = (s_d[:k], s_p[:k]), (s_d[k:], s_p[k:])
    return out


def cells(lines) -> list[tuple[str, tuple[F, ...], tuple[int, ...]]]:
    out = {}
    for name, (durs, pls) in lines.items():
        for i in range(len(durs)):
            for n in (2, 3, 4):
                if i + n > len(durs):
                    continue
                d, steps = durs[i:i + n], tuple(b - a for a, b in zip(pls[i:i + n], pls[i + 1:i + n]))
                for inv in (False, True):
                    for dim in (False, True):
                        dd = tuple(x / 2 for x in d) if dim else d
                        if min(dd) < F(1, 16):
                            continue
                        st = tuple(-s for s in steps) if inv else steps
                        out.setdefault((dd, st), f"{name}{'i' if inv else ''}{'d' if dim else ''}")
    return [(lab, d, s) for (d, s), lab in out.items()]


def chains(cs, *, min_dur: F, max_notes: int, min_notes: int, stall: F = F(3, 16)) -> list[tuple[str, tuple[F, ...], tuple[int, ...]]]:
    """Bar-filling chains of 2-3 cells, every note >= *min_dur*, joined by a step or a third."""
    pool = [c for c in cs if min(c[1]) >= min_dur]
    by_total: dict[F, list] = {}
    for c in pool:
        by_total.setdefault(sum(c[1], F(0)), []).append(c)
    out = {}
    def add(parts, joins):
        durs, levels = [], []
        for k, (lab, d, s) in enumerate(parts):
            start = 0 if k == 0 else levels[-1] + joins[k - 1]
            lv = [start]
            for x in s:
                lv.append(lv[-1] + x)
            durs += d
            levels += lv
        if not (min_notes <= len(durs) <= max_notes):
            return
        if any(d > stall for d in durs[:-1]):
            return   # FRAGEN's stall: a long note mid-chain
        steps = [b - a for a, b in zip(levels, levels[1:])]
        if len(set(steps)) == 1 and abs(steps[0]) == 1:
            return   # a plain scale
        if max(levels) - min(levels) > 7 or any(steps[i] == steps[i + 1] == 0 for i in range(len(steps) - 1)):
            return
        out.setdefault((tuple(durs), tuple(levels)), "+".join(p[0] for p in parts))
    for a in pool:
        ta = sum(a[1], F(0))
        for b in by_total.get(BAR - ta, []):
            for j in (-2, -1, 1, 2):
                add((a, b), (j,))
        for b in pool:
            tb = ta + sum(b[1], F(0))
            if tb >= BAR:
                continue
            for c in by_total.get(BAR - tb, []):
                if len({a[0][:2], b[0][:2], c[0][:2]}) < 2:
                    continue
                for j1, j2 in ((-1, 1), (1, -1), (-2, 1), (2, -1), (-1, -2), (1, 2)):
                    add((a, b, c), (j1, j2))
    return [(lab, d, lv) for (d, lv), lab in out.items()]


# ----------------------------------------------------------------------------------------------- the piece
def read_note(path: Path) -> list[Note]:
    with path.open(encoding="utf-8") as f:
        return [Note(pitch=int(r["midi"]), onset=F(r["offset"]).limit_denominator(192),
                     duration=F(r["duration"]).limit_denominator(192), voice=int(r["track"]), degree=1)
                for r in csv.DictReader(f)]


def episodes(trace: Path) -> list[dict]:
    out = []
    for line in trace.read_text(encoding="utf-8").splitlines():
        m = re.match(r"L2 Episode bars (\d+)-(\d+) (\S+) -> (\S+).*band v0=\((\d+),(\d+)\) v1=\((\d+),(\d+)\) "
                     r"v2=\((\d+),(\d+)\).*roots=(\d+)", line)
        if m:
            g = m.groups()
            out.append({"lo": int(g[0]), "hi": int(g[1]), "key": g[2],
                        "bands": {0: (int(g[4]), int(g[5])), 1: (int(g[6]), int(g[7])), 2: (int(g[8]), int(g[9]))},
                        "roots": [int(c) for c in g[10]]})
    return out


def hard(notes: list[Note]) -> Counter:
    faults = check_piece(notes=sorted(notes, key=lambda n: (n.onset, n.voice)), metre=(4, 4),
                         voice_ranges=dict.fromkeys({n.voice for n in notes}, FULL_MIDI_RANGE), pairs=PAIR_DEFAULT)
    return Counter((f.kind, f.onset, tuple(f.voices)) for f in faults if f.kind in PAIR_GATE_HARD_KINDS)


def unisons(notes: list[Note]) -> bool:
    """Two parts attacking the same pitch together, or one attacking a pitch another holds."""
    for a, b in itertools.combinations(notes, 2):
        if a.voice != b.voice and a.pitch == b.pitch and a.onset < b.onset + b.duration and b.onset < a.onset + a.duration:
            return True
    return False


# ----------------------------------------------------------------------------------------------- realisation
class Key:
    def __init__(self, key: str) -> None:
        self.root_pc, mode = parse_key(key=key)
        self.minor = mode != "major"
        self.scale = MINOR_SCALE_ST if self.minor else MAJOR_SCALE_ST

    def midi(self, pos: int, raise7: bool) -> int:
        m = diatonic_pos_to_midi(pos=pos, root_pc=self.root_pc, scale=self.scale)
        return m + 1 if raise7 and self.minor and pos % 7 == 6 else m   # lawcheck: L028 a degree on the seven-degree circle

    def pos_of(self, midi: int) -> int:
        best = min(range(0, 75), key=lambda p: abs(diatonic_pos_to_midi(pos=p, root_pc=self.root_pc, scale=self.scale) - midi))
        return best


def place(chain, key: Key, start_pos: int, onset: F, voice: int, raise7: bool) -> list[Note]:
    _lab, durs, levels = chain
    out, t = [], onset
    for d, lv in zip(durs, levels):
        out.append(Note(pitch=key.midi(start_pos + lv, raise7), onset=t, duration=d, voice=voice, degree=1))
        t += d
    return out


def starts(key: Key, root: int, prev_midi: int, band: tuple[int, int], chain) -> list[int]:
    """First-note positions on a chord tone of *root*, nearest the part's previous pitch, whole chain in band."""
    cand = []
    for pos in range(0, 75):
        if (pos - (root - 1)) % 7 not in (0, 2, 4):   # lawcheck: L028 a degree on the seven-degree circle
            continue
        ms = [key.midi(pos + lv, False) for lv in chain[2]]
        if band[0] <= min(ms) and max(ms) <= band[1]:
            cand.append((abs(key.midi(pos, False) - prev_midi), pos))
    return [p for _d, p in sorted(cand)][:3]


def attack_set(chain) -> set[F]:
    t, out = F(0), set()
    for d in chain[1]:
        out.add(t)
        t += d
    return out


def realise_bars(sets, ep, key: Key, prev: dict[int, int], bar0: int) -> list[Note] | None:
    """Each bar's chains (sets[b] = {voice: chain}) at the bar's root: a lap moves by the root step; a new chain joins."""
    out, last_start, last_chain = [], {}, {}
    for b, chosen in enumerate(sets):
        root = ep["roots"][2 * b]
        raise7 = ep["roots"][2 * b] in (5, 7)
        for v, ch in chosen.items():
            if last_chain.get(v) is ch:
                step = ((root - ep["roots"][2 * (b - 1)]) % 7)
                step = step if step <= 3 else step - 7
                pos = last_start[v] + step
            else:
                opts = starts(key, root, prev[v], ep["bands"][v], ch)
                if not opts:
                    return None
                pos = opts[0]
            notes = place(ch, key, pos, (bar0 + b) * BAR, v, raise7)
            if not all(ep["bands"][v][0] - 2 <= n.pitch <= ep["bands"][v][1] + 2 for n in notes):
                return None
            out += notes
            last_start[v], last_chain[v], prev[v] = pos, ch, notes[-1].pitch
    return out


def main(argv: list[str]) -> int:
    piece, stem, out_dir = Path(argv[0]), argv[1], Path(argv[2])
    name = piece.name
    notes = read_note(piece / f"{name}.note")
    lines = row_lines(stem)
    cs = cells(lines)
    lead_pool = sorted(chains(cs, min_dur=F(1, 16), max_notes=12, min_notes=8), key=lambda c: c[0])
    foll_pool = sorted(chains(cs, min_dur=F(1, 16), max_notes=7, min_notes=4, stall=F(1, 4)), key=lambda c: c[0])
    bass_pool = sorted((c for c in chains(cs, min_dur=F(1, 8), max_notes=8, min_notes=3, stall=F(1, 2))
                        if all(d % F(1, 8) == 0 for d in c[1])), key=lambda c: c[0])   # the pedal's quaver grid
    print(f"cells {len(cs)}; chains: leader {len(lead_pool)}, follower {len(foll_pool)}, bass {len(bass_pool)}")
    used: set = set()
    report = []
    for i, ep in enumerate(episodes(piece / f"{name}.trace")):
        key = Key(ep["key"])
        bar0, n = ep["lo"] - 1, ep["hi"] - ep["lo"] + 1
        lo, hi = bar0 * BAR, (bar0 + n) * BAR
        context = [cut(x, lo) for x in notes if not (lo <= x.onset < hi) and lo - 2 * BAR <= x.onset < hi + 2 * BAR]
        nxt = {v: min((x for x in notes if x.voice == v and x.onset >= hi), key=lambda x: x.onset, default=None)
               for v in (0, 1, 2)}
        base = hard(context)
        prev = {v: max((x for x in notes if x.voice == v and x.onset < lo), key=lambda x: x.onset).pitch for v in (0, 1, 2)}
        lead_v, foll_v = (0, 1) if i % 2 == 0 else (1, 0)   # lawcheck: L028 the manuals alternate by episode count
        plan = [0] * min(2, n - 1) + [1] * max(0, n - 1 - min(2, n - 1)) + [2]   # A A B .. C
        got = search(ep, key, bar0, plan, lead_v, foll_v, prev, context, base, lead_pool, foll_pool, bass_pool, used, nxt)
        if got is None:
            report.append(f"bars {ep['lo']}-{ep['hi']}: NO clean FRAGEN episode -- original kept")
            continue
        new, labels = got
        notes = [x for x in notes if not (lo <= x.onset < hi)] + new
        # a note sounding INTO the episode from before is cut at its start
        notes = [cut(x, lo) for x in notes]
        report.append(f"bars {ep['lo']}-{ep['hi']} ({ep['key']}): leader track {lead_v}, follower {foll_v}, bass 2; {labels}")
    out_dir.mkdir(parents=True, exist_ok=True)
    write_note(sorted(notes, key=lambda x: (x.onset, x.voice, x.pitch)), out_dir / f"{name}.note")
    write_mid(notes, piece / f"{name}.mid", out_dir / f"{name}.mid")
    (out_dir / "episodes.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


def cut(x: Note, lo: F) -> Note:
    """*x* cut at *lo* when it sounds into it from before."""
    return x if not (x.onset < lo < x.onset + x.duration) else Note(
        pitch=x.pitch, onset=x.onset, duration=lo - x.onset, voice=x.voice, degree=1)


def lands(full: list[Note], nxt: dict) -> bool:
    """Every part's last episode note within a major sixth of its next note (the join into the entry)."""
    for v, n in nxt.items():
        mine = [x for x in full if x.voice == v]
        if n is not None and mine and abs(max(mine, key=lambda x: x.onset).pitch - n.pitch) > 9:
            return False
    return True


def search(ep, key, bar0, plan, lead_v, foll_v, prev, context, base, lead_pool, foll_pool, bass_pool, used, nxt):
    """Greedy per figure (A, B, C): leader + bass first, then the follower, each gated with the episode so far."""
    chosen_sets: dict[int, dict[int, tuple]] = {}
    labels = []
    for fig in sorted(set(plan)):
        lv, fv = (lead_v, foll_v) if fig != 1 else (foll_v, lead_v)
        ok = False
        rng = random.Random(1000 + len(used) * 31 + fig)
        leads = [c for c in lead_pool if c[0] not in used and len(families(c)) >= 2 and families(c)[0] not in opened[-1:]]
        rng.shuffle(leads)
        basses = [c for c in bass_pool if c[0] not in used]
        rng.shuffle(basses)
        for lch in leads[:40]:
            for bch in basses[:30]:
                trial = dict(chosen_sets)
                trial[fig] = {lv: lch, 2: bch}
                part = realise_bars([trial.get(f, {}) | {} for f in plan if f in trial], ep, key, dict(prev), bar0)
                if part is None or unisons(part) or (hard(context + part) - base):
                    continue
                for fch in [c for c in sorted(foll_pool, key=lambda c: len(attack_set(c) & attack_set(lch)) / len(c[1]))
                            if c[0] not in used][:60]:
                    if len(attack_set(fch) & attack_set(lch)) / len(fch[1]) > 0.6:
                        break
                    trial[fig] = {lv: lch, 2: bch, fv: fch}
                    full = realise_bars([trial[f] for f in plan if f in trial], ep, key, dict(prev), bar0)
                    if full is None or unisons(full) or (fig == max(plan) and not lands(full, nxt)):
                        continue
                    if hard(context + full) - base:
                        continue
                    chosen_sets = trial
                    used.update((lch[0], fch[0], bch[0]))
                    opened.append(families(lch)[0])
                    labels.append(f"{'ABC'[fig]}: lead {lch[0]} / follow {fch[0]} / bass {bch[0]}")
                    ok = True
                    break
                if ok:
                    break
            if ok:
                break
        if not ok:
            return None
    return realise_bars([chosen_sets[f] for f in plan], ep, key, dict(prev), bar0), "; ".join(labels)


opened: list[str] = []   # each figure's opening cell family so far: a new figure opens on another


def families(chain) -> list[str]:
    """The source family of each cell of a chain, in order (inversion / diminution marks dropped)."""
    return [re.sub(r"[id]+$", "", lab) for lab in chain[0].split("+")]


def rotate(xs, k):
    k %= max(1, len(xs))
    return xs[k:] + xs[:k]


def write_note(notes: list[Note], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("offset,midi,duration,track,bar,beat,pitch\n")
        for x in notes:
            bar = int(x.onset // BAR) + 1
            beat = float((x.onset - (bar - 1) * BAR) * 4 + 1)
            f.write(f"{float(x.onset):g},{x.pitch},{float(x.duration):g},{x.voice},{bar},{beat:.2f},"
                    f"{NAMES[x.pitch % 12]}{x.pitch // 12 - 1}\n")


def write_mid(notes: list[Note], template: Path, path: Path) -> None:
    import mido
    src = mido.MidiFile(template)
    out = mido.MidiFile(type=1, ticks_per_beat=src.ticks_per_beat)
    out.tracks.append(src.tracks[0])
    tpw = src.ticks_per_beat * 4
    for v in range(len(src.tracks) - 1):
        old = src.tracks[v + 1]
        chan = next(m.channel for m in old if m.type == "note_on")
        head = [m.copy(time=0) for m in old if not m.is_meta and m.type not in ("note_on", "note_off")]
        events = []
        for x in (n for n in notes if n.voice == v):
            events.append((int(x.onset * tpw), 1, mido.Message("note_on", channel=chan, note=x.pitch, velocity=58)))
            events.append((int((x.onset + x.duration) * tpw), 0, mido.Message("note_off", channel=chan, note=x.pitch, velocity=0)))
        track = mido.MidiTrack(head)
        t = 0
        for tick, _o, msg in sorted(events, key=lambda e: (e[0], e[1])):
            track.append(msg.copy(time=tick - t))
            t = tick
        track.append(mido.MetaMessage("end_of_track", time=0))
        out.tracks.append(track)
    out.save(path)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
