"""The counterpoint gate (problem doc S1). Binary: a surface has zero errors or not.

Error categories implemented (generic species/baroque):
  parallel_perfect        consecutive P5/P8-class between a voice pair, both moving
  unprepared_dissonance   dissonant attack that is no valid NCT, against a note
                          that is no valid suspension
  masked_resolution       a suspension's resolution pitch-class attacked by
                          another voice at the resolution onset
  exposed_2_7_over_sustain  the unprepared case where the clash is a 2nd/7th
                          against a sustained note (subcategory of the above)
  bad_leap                melodic interval outside the legal set (contiguous notes)
  compass                 note outside its voice's register band
  literal_repeat          a voice stating an identical bar >= LIT_BARS times
                          consecutively, or an identical contour >= CONTOUR_BARS

Dissonance law (unified):
  A dissonant pair at an attack moment is excused iff
    (a) the attacking note is a valid passing/neighbor tone: approached AND left
        by step (contiguous, no rest), pattern passing or neighbor, at metric
        strength <= 2 (never on the bar start); or
    (b) the sustained note is a valid suspension: consonant at its own attack,
        immediately resolving down by step (m2/M2) at its next note; or
    (c) the pair is a P4 over the bass whose full vertical is a consonant 6/4
        triad at strength <= 1; or
    (d) both notes are valid NCTs per (a).
  P4 is dissonant only against the lowest sounding voice; between uppers it is
  consonant. d5/A4 are dissonant everywhere.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from pitch_model import Metre, Note

LIT_BARS = 3        # identical (pitch+rhythm) consecutive bars -> error at this count
CONTOUR_BARS = 4    # identical contour consecutive bars -> error at this count

# legal melodic moves as (diatonic size |d7 diff|, |semis|); sixths ascending only
_LEGAL_STEPS: Set[Tuple[int, int]] = {(0, 0), (1, 1), (1, 2), (2, 3), (2, 4),
                                      (3, 5), (4, 7), (7, 12)}
_LEGAL_ASC_ONLY: Set[Tuple[int, int]] = {(5, 8), (5, 9)}


@dataclass(frozen=True)
class Fault:
    kind: str
    t: Fraction
    detail: str

    def show(self, metre: Metre) -> str:
        bar = metre.bar_index(self.t) + 1
        pos = self.t - (bar - 1) * metre.bar
        return f"[{self.kind}] bar {bar} pos {pos}: {self.detail}"


def _is_step(a: Note, b: Note) -> bool:
    return abs(a.sp.d7 - b.sp.d7) == 1 and abs(a.sp.midi - b.sp.midi) in (1, 2)


def _pair_quality(lo: Note, hi: Note) -> Tuple[int, int]:
    size = (hi.sp.d7 - lo.sp.d7) % 7
    semis = (hi.sp.midi - lo.sp.midi) % 12
    return size, semis


def _is_perfect_class(size: int, semis: int) -> Optional[str]:
    if size == 0 and semis == 0:
        return "P8"
    if size == 4 and semis == 7:
        return "P5"
    return None


def _is_consonant(size: int, semis: int, vs_bass: bool) -> bool:
    if size == 0 and semis == 0:
        return True
    if size == 2 and semis in (3, 4):
        return True
    if size == 5 and semis in (8, 9):
        return True
    if size == 4 and semis == 7:
        return True
    if size == 3 and semis == 5:
        return not vs_bass
    return False


class _VoiceSeq:
    def __init__(self, notes: List[Note]):
        self.notes = notes
        self.by_on: Dict[Fraction, int] = {n.on: i for i, n in enumerate(notes)}

    def prev_contig(self, i: int) -> Optional[Note]:
        if i == 0:
            return None
        p = self.notes[i - 1]
        return p if p.off == self.notes[i].on else None

    def next_contig(self, i: int) -> Optional[Note]:
        if i + 1 >= len(self.notes):
            return None
        nx = self.notes[i + 1]
        return nx if self.notes[i].off == nx.on else None


def _valid_nct(seq: _VoiceSeq, i: int, metre: Metre) -> bool:
    n = seq.notes[i]
    if metre.strength(n.on) >= 3:
        return False
    p, nx = seq.prev_contig(i), seq.next_contig(i)
    if p is None or nx is None:
        return False
    return _is_step(p, n) and _is_step(n, nx)


def _valid_suspension(seq: _VoiceSeq, i: int, sounding_at_attack: List[Note]) -> Optional[Note]:
    """If notes[i] works as a suspension, return its resolution note."""
    n = seq.notes[i]
    others = [o for o in sounding_at_attack if o.voice != n.voice]
    if others:
        bass = min(others + [n], key=lambda x: x.sp.midi)
        for o in others:
            lo, hi = (o, n) if o.sp.midi <= n.sp.midi else (n, o)
            size, semis = _pair_quality(lo, hi)
            if not _is_consonant(size, semis, lo is bass):
                return None
    nx = seq.next_contig(i)
    if nx is None:
        return None
    down = n.sp.d7 - nx.sp.d7 == 1 and n.sp.midi - nx.sp.midi in (1, 2)
    return nx if down else None


def check(notes: Sequence[Note], metre: Metre,
          compass: Dict[int, Tuple[int, int]]) -> List[Fault]:
    faults: List[Fault] = []
    by_voice: Dict[int, List[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    seqs = {v: _VoiceSeq(sorted(ns, key=lambda x: x.on)) for v, ns in by_voice.items()}

    # --- melodic: compass + leaps ---
    for v, seq in seqs.items():
        lo, hi = compass[v]
        for i, n in enumerate(seq.notes):
            if not lo <= n.sp.midi <= hi:
                faults.append(Fault("compass", n.on, f"v{v} {n.sp.name()} outside [{lo},{hi}]"))
            p = seq.prev_contig(i)
            if p is None:
                continue
            size = abs(n.sp.d7 - p.sp.d7)
            semis = abs(n.sp.midi - p.sp.midi)
            asc = n.sp.midi > p.sp.midi
            ok = (size, semis) in _LEGAL_STEPS or (asc and (size, semis) in _LEGAL_ASC_ONLY)
            if not ok:
                faults.append(Fault("bad_leap", n.on,
                                    f"v{v} {p.sp.name()}->{n.sp.name()} (size {size}, semis {semis})"))

    # --- vertical scan at every attack moment ---
    onsets = sorted({n.on for n in notes})
    all_sorted = sorted(notes, key=lambda n: n.on)
    resolutions: List[Tuple[Note, Note]] = []  # (suspension, resolution)
    for t in onsets:
        sounding = [n for n in all_sorted if n.on <= t < n.off]
        if len(sounding) < 2:
            continue
        attacking = [n for n in sounding if n.on == t]
        bass = min(sounding, key=lambda n: n.sp.midi)
        for i in range(len(sounding)):
            for j in range(i + 1, len(sounding)):
                a, b = sounding[i], sounding[j]
                if a.voice == b.voice:
                    continue
                if a.on != t and b.on != t:
                    continue  # pair already judged at the later of their attacks
                lo, hi = (a, b) if a.sp.midi <= b.sp.midi else (b, a)
                size, semis = _pair_quality(lo, hi)
                if _is_consonant(size, semis, lo is bass):
                    continue
                excused = False
                # (c) consonant 6/4 triad, up to half-bar strength (cadential/passing
                # 6/4). The sixth must actually be present: a bare fourth is NOT a 6/4.
                if size == 3 and semis == 5 and lo is bass and metre.strength(t) <= 2:
                    kinds = set()
                    for s in sounding:
                        sz = (s.sp.d7 - bass.sp.d7) % 7
                        sm = (s.sp.midi - bass.sp.midi) % 12
                        kinds.add((sz, sm))
                    complete = (5, 8) in kinds or (5, 9) in kinds
                    if complete and kinds <= {(0, 0), (3, 5), (5, 8), (5, 9)}:
                        excused = True
                # (a)/(d) attacking NCTs
                for n in (a, b):
                    if excused:
                        break
                    if n.on == t and _valid_nct(seqs[n.voice], seqs[n.voice].by_on[t], metre):
                        excused = True
                # (b) sustained suspension
                if not excused:
                    for n in (a, b):
                        if n.on == t:
                            continue
                        seq = seqs[n.voice]
                        idx = seq.by_on[n.on]
                        snd_at = [x for x in all_sorted if x.on <= n.on < x.off]
                        res = _valid_suspension(seq, idx, snd_at)
                        if res is not None:
                            resolutions.append((n, res))
                            excused = True
                            break
                if not excused:
                    sus = a if a.on != t else (b if b.on != t else None)
                    if sus is not None and size in (1, 6):
                        kind = "exposed_2_7_over_sustain"
                    else:
                        kind = "unprepared_dissonance"
                    faults.append(Fault(kind, t,
                                        f"v{lo.voice} {lo.sp.name()} vs v{hi.voice} {hi.sp.name()} "
                                        f"(size {size}, semis {semis})"))

    # --- masked resolutions ---
    for sus, res in resolutions:
        for n in all_sorted:
            if n.voice != res.voice and n.on == res.on and n.sp.midi % 12 == res.sp.midi % 12:
                faults.append(Fault("masked_resolution", res.on,
                                    f"v{res.voice} resolution {res.sp.name()} doubled by v{n.voice} attack"))

    # --- parallels: successive both-sounding attack moments per pair. The
    # chain resets only on a real breath (a rest >= RESET_REST in either
    # voice); a 16th-note lift does not erase consecutive perfects. ---
    RESET_REST = Fraction(1, 8)
    voices = sorted(seqs)
    for vi in range(len(voices)):
        for vj in range(vi + 1, len(voices)):
            va, vb = voices[vi], voices[vj]
            prev: Optional[Tuple[Note, Note, str, Fraction]] = None
            for t in onsets:
                na = _sounding_of(seqs[va], t)
                nb = _sounding_of(seqs[vb], t)
                if na is None or nb is None:
                    continue
                if na.on != t and nb.on != t:
                    continue
                if prev is not None and (_max_gap(seqs[va], prev[3], t) >= RESET_REST
                                         or _max_gap(seqs[vb], prev[3], t) >= RESET_REST):
                    prev = None
                lo, hi = (na, nb) if na.sp.midi <= nb.sp.midi else (nb, na)
                size, semis = _pair_quality(lo, hi)
                perf = _is_perfect_class(size, semis)
                if prev is not None and perf is not None:
                    pa, pb, pperf = prev[0], prev[1], prev[2]
                    moved_a = pa.sp.midi != na.sp.midi
                    moved_b = pb.sp.midi != nb.sp.midi
                    if pperf == perf and moved_a and moved_b:
                        faults.append(Fault("parallel_perfect", t,
                                            f"v{va}/v{vb} {pperf}->{perf} "
                                            f"({pa.sp.name()},{pb.sp.name()})->({na.sp.name()},{nb.sp.name()})"))
                if perf is not None:
                    prev = (na, nb, perf, t)
                else:
                    prev = None

    # --- literal repetition ---
    n_bars = 0
    for n in notes:
        n_bars = max(n_bars, metre.bar_index(n.off - metre.grid) + 1)
    for v, seq in seqs.items():
        bars: List[Tuple] = []
        contours: List[Tuple] = []
        for b in range(n_bars):
            t0, t1 = b * metre.bar, (b + 1) * metre.bar
            ns = [n for n in seq.notes if t0 <= n.on < t1]
            bars.append(tuple((n.on - t0, n.dur, n.sp.midi) for n in ns))
            contours.append(tuple((n.on - t0, n.dur) for n in ns)
                            + tuple(b2.sp.midi - a2.sp.midi for a2, b2 in zip(ns, ns[1:])))
        for kind, arr, cap in (("literal_repeat", bars, LIT_BARS),
                               ("literal_repeat", contours, CONTOUR_BARS)):
            run = 1
            for b in range(1, n_bars):
                if arr[b] and arr[b] == arr[b - 1]:
                    run += 1
                    if run == cap:
                        what = "bar" if cap == LIT_BARS else "contour"
                        faults.append(Fault(kind, Fraction(b) * metre.bar,
                                            f"v{v} identical {what} x{cap} ending bar {b + 1}"))
                else:
                    run = 1
    return faults


def _max_gap(seq: _VoiceSeq, t0: Fraction, t1: Fraction) -> Fraction:
    """Longest silent stretch of this voice strictly inside (t0, t1)."""
    gap = Fraction(0)
    cursor = t0
    for n in seq.notes:
        if n.off <= t0:
            continue
        if n.on >= t1:
            break
        if n.on > cursor:
            gap = max(gap, n.on - cursor)
        cursor = max(cursor, n.off)
    if cursor < t1:
        gap = max(gap, t1 - cursor)
    return gap


def _sounding_of(seq: _VoiceSeq, t: Fraction) -> Optional[Note]:
    for n in seq.notes:
        if n.on <= t < n.off:
            return n
        if n.on > t:
            return None
    return None
