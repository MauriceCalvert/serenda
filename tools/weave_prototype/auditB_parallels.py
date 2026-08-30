"""Independent parallels audit of out_woven_B.json.

Law implemented (parallels dimension only):
- Per voice pair, moments = time points where BOTH voices sound and at least one
  of the pair attacks.
- At two SUCCESSIVE moments, if both sonorities are the same perfect class
  (P8-class = 0 semis mod 12; P5-class = 7 semis mod 12 AND diatonic-5th letter
  distance) and BOTH voices changed midi pitch -> violation, UNLESS either voice
  has a single contiguous rest of >= 1/8 whole-note strictly between the moments.
"""
import json
from fractions import Fraction
from itertools import combinations

PATH = (r"C:\Users\Momo\AppData\Local\Temp\claude"
        r"\D--projects-Barok-barok-source-serenda"
        r"\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\out_woven_B.json")

BAR = Fraction(3, 4)
BREATH = Fraction(1, 8)
LETTERS = "CDEFGAB"


def main() -> None:
    with open(PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    notes = []
    for row in data["notes"]:
        onset, dur, name, midi, voice, prov = row
        onset = Fraction(onset)
        dur = Fraction(dur)
        assert dur > 0, f"zero/negative duration: {row}"
        assert name[0] in LETTERS, f"bad spelled name: {row}"
        notes.append((onset, dur, name, int(midi), int(voice), prov))

    vids = sorted({n[4] for n in notes})
    per_voice = {v: sorted((n for n in notes if n[4] == v), key=lambda n: n[0])
                 for v in vids}

    # sanity: monophonic voices (no overlapping notes within one voice)
    rests = {}  # voice -> list of (gap_start, gap_end) contiguous rest spans
    for v, vn in per_voice.items():
        gaps = []
        for i in range(1, len(vn)):
            prev_end = vn[i - 1][0] + vn[i - 1][1]
            cur_on = vn[i][0]
            assert cur_on >= prev_end, (
                f"voice {v} overlap: {vn[i-1]} then {vn[i]}")
            if cur_on > prev_end:
                gaps.append((prev_end, cur_on))
        rests[v] = gaps

    def sounding(v, t):
        """The note of voice v sounding at time t, or None."""
        hit = [n for n in per_voice[v] if n[0] <= t < n[0] + n[1]]
        assert len(hit) <= 1, f"voice {v} polyphonic at {t}: {hit}"
        return hit[0] if hit else None

    def perfect_class(na, nb):
        """'P8' (0 mod 12), 'P5' (7 mod 12 + letter 5th), or None."""
        semis = abs(na[3] - nb[3])
        mod = semis % 12
        if mod == 0:
            return "P8"
        if mod != 7:
            return None
        lo, hi = (na, nb) if na[3] < nb[3] else (nb, na)
        letter_dist = (LETTERS.index(hi[2][0]) - LETTERS.index(lo[2][0])) % 7
        return "P5" if letter_dist == 4 else None

    def breath_between(v, t1, t2):
        """A single rest span >= 1/8 lying strictly between t1 and t2."""
        for gs, ge in rests[v]:
            if gs >= t1 and ge <= t2 and (ge - gs) >= BREATH:
                return True
        return False

    def bar_pos(t):
        bar = int(t // BAR) + 1
        pos = t - (bar - 1) * BAR
        return bar, pos

    report = {}
    violations = []
    for a, b in combinations(vids, 2):
        attack_times = sorted({n[0] for n in per_voice[a]}
                              | {n[0] for n in per_voice[b]})
        moments = []
        for t in attack_times:
            na = sounding(a, t)
            nb = sounding(b, t)
            if na is None or nb is None:
                continue
            if na[0] != t and nb[0] != t:
                continue  # neither of the pair attacks here
            moments.append((t, na, nb))

        n_perfect = 0
        n_p5 = 0
        n_p8 = 0
        pair_viols = []
        prev = None
        for t, na, nb in moments:
            pc = perfect_class(na, nb)
            if pc is not None:
                n_perfect += 1
                if pc == "P5":
                    n_p5 += 1
                else:
                    n_p8 += 1
            if prev is not None:
                t0, na0, nb0, pc0 = prev
                if (pc is not None and pc0 == pc
                        and na0[3] != na[3] and nb0[3] != nb[3]
                        and not breath_between(a, t0, t)
                        and not breath_between(b, t0, t)):
                    bar0, pos0 = bar_pos(t0)
                    bar1, pos1 = bar_pos(t)
                    pair_viols.append({
                        "pair": f"v{a}-v{b}",
                        "class": pc,
                        "from": {"t": str(t0), "bar": bar0, "pos": str(pos0),
                                 f"v{a}": f"{na0[2]}({na0[3]})",
                                 f"v{b}": f"{nb0[2]}({nb0[3]})",
                                 "semis": abs(na0[3] - nb0[3])},
                        "to": {"t": str(t), "bar": bar1, "pos": str(pos1),
                               f"v{a}": f"{na[2]}({na[3]})",
                               f"v{b}": f"{nb[2]}({nb[3]})",
                               "semis": abs(na[3] - nb[3])},
                        "prov_from": [na0[5], nb0[5]],
                        "prov_to": [na[5], nb[5]],
                    })
            prev = (t, na, nb, pc)

        report[f"v{a}-v{b}"] = {
            "moments": len(moments),
            "perfect_sonorities": n_perfect,
            "P5_class": n_p5,
            "P8_class": n_p8,
            "violations": len(pair_viols),
        }
        violations.extend(pair_viols)

    total_span = max(n[0] + n[1] for n in notes)
    out = {
        "file": "out_woven_B.json",
        "dimension": "parallels",
        "notes_total": len(notes),
        "voices": vids,
        "span_whole_notes": str(total_span),
        "bars_covered": int(total_span / BAR) + (0 if total_span % BAR == 0 else 1),
        "per_pair": report,
        "violations": violations,
    }
    print(json.dumps(out, indent=1))


main()
