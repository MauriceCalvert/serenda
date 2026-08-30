"""Census companion to auditB_dissonance.py: print EVERY dissonant pair at an
attack moment and which excuse fired, for manual verification."""
import json
from fractions import Fraction
from itertools import combinations

PATH = (r"C:\Users\Momo\AppData\Local\Temp\claude"
        r"\D--projects-Barok-barok-source-serenda"
        r"\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\out_woven_B.json")
BAR = Fraction(3, 4)
QUARTER = Fraction(1, 4)

with open(PATH, "r", encoding="utf-8") as fh:
    data = json.load(fh)

notes = []
for i, (on, du, name, midi, voice, prov) in enumerate(data["notes"]):
    on = Fraction(on)
    du = Fraction(du)
    notes.append({"i": i, "on": on, "du": du, "end": on + du,
                  "name": name, "midi": midi, "v": voice, "prov": prov})

byv = {}
for n in notes:
    byv.setdefault(n["v"], []).append(n)
for v, seq in byv.items():
    seq.sort(key=lambda n: n["on"])
    for idx, n in enumerate(seq):
        n["prev"] = seq[idx - 1] if idx > 0 else None
        n["next"] = seq[idx + 1] if idx + 1 < len(seq) else None


def sounding(t):
    return [n for n in notes if n["on"] <= t < n["end"]]


def is_dissonant(n1, n2, low_midi):
    iv = abs(n1["midi"] - n2["midi"]) % 12
    if iv in (1, 2, 6, 10, 11):
        return True, iv
    if iv == 5 and min(n1["midi"], n2["midi"]) == low_midi:
        return True, iv
    return False, iv


def contiguous_prev(n):
    p = n["prev"]
    return p if (p is not None and p["end"] == n["on"]) else None


def contiguous_next(n):
    x = n["next"]
    return x if (x is not None and n["end"] == x["on"]) else None


def excuse_a(n, t):
    if t % BAR == 0:
        return False
    p = contiguous_prev(n)
    x = contiguous_next(n)
    if p is None or x is None:
        return False
    return (abs(n["midi"] - p["midi"]) in (1, 2)
            and abs(x["midi"] - n["midi"]) in (1, 2))


def consonant_vs_all_at_own_attack(y):
    t0 = y["on"]
    snd = sounding(t0)
    low = min(n["midi"] for n in snd)
    for o in snd:
        if o["v"] == y["v"]:
            continue
        d, _ = is_dissonant(y, o, low)
        if d:
            return False
    return True


def excuse_b(y):
    x = contiguous_next(y)
    if x is None:
        return None
    if x["midi"] - y["midi"] not in (-1, -2):
        return None
    if not consonant_vs_all_at_own_attack(y):
        return None
    return x


def excuse_c(t, snd, low, n1, n2):
    if t % BAR == 0:
        return False
    iv = abs(n1["midi"] - n2["midi"]) % 12
    if iv != 5:
        return False
    if min(n1["midi"], n2["midi"]) != low:
        return False
    pcs = set((n["midi"] - low) % 12 for n in snd)
    sixth = pcs & {8, 9}
    return 5 in pcs and len(sixth) == 1


def bar_beat(t):
    bar = int(t // BAR) + 1
    beat = (t - (bar - 1) * BAR) / QUARTER + 1
    return bar, beat


times = sorted(set(n["on"] for n in notes))
counts = {"a": 0, "b": 0, "c": 0, "VIOLATION": 0, "skip_prior": 0}
for t in times:
    snd = sounding(t)
    if not snd:
        continue
    low = min(n["midi"] for n in snd)
    for n1, n2 in combinations(snd, 2):
        if n1["v"] == n2["v"]:
            continue
        d, iv = is_dissonant(n1, n2, low)
        if not d:
            continue
        attackers = [n for n in (n1, n2) if n["on"] == t]
        bar, beat = bar_beat(t)
        head = (f"bar {bar:2d} beat {beat} t={str(t):7s} "
                f"v{n1['v']}:{n1['name']:3s}({n1['midi']}) vs "
                f"v{n2['v']}:{n2['name']:3s}({n2['midi']}) cls={iv} low={low}")
        if not attackers:
            t_last = max(n1["on"], n2["on"])
            snd_last = sounding(t_last)
            low_last = min(n["midi"] for n in snd_last)
            d_last, _ = is_dissonant(n1, n2, low_last)
            if d_last:
                counts["skip_prior"] += 1
                continue
            verdict = "SUSTAINED-NEW"
        else:
            verdict = None
        excuse = None
        for n in attackers:
            if excuse_a(n, t):
                excuse = f"a(v{n['v']} pass: prev={contiguous_prev(n)['name']} next={contiguous_next(n)['name']})"
                break
        if excuse is None:
            for y in (n1, n2):
                if y["on"] < t:
                    r = excuse_b(y)
                    if r is not None:
                        excuse = f"b(v{y['v']} susp -> {r['name']}@{r['on']})"
                        break
        if excuse is None and excuse_c(t, snd, low, n1, n2):
            excuse = "c(6/4)"
        if excuse is None:
            counts["VIOLATION"] += 1
            excuse = "** NO EXCUSE **"
        else:
            counts[excuse[0]] += 1
        tag = verdict or ("ATT" + "".join(f"v{n['v']}" for n in attackers))
        print(f"{head}  [{tag}]  -> {excuse}")

print()
print(counts)
