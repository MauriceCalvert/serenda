"""Independent dissonance audit of out_woven_B.json.

Law (dissonance dimension only):
- Dissonant pair = 2nds/7ths/9ths + compounds (|d| mod 12 in {1,2,10,11}),
  tritone (6 mod 12), and 4th-class (5 mod 12) ONLY when the pair is against
  the lowest currently-sounding voice (pair's lower pitch == overall lowest
  sounding pitch at that instant).
- At an attack, a dissonant pair is legal iff:
  (a) an attacking member is step-approached AND step-left (1-2 semis),
      contiguous both sides, and its onset is NOT a bar start; or
  (b) a sustained member was consonant vs everything at its own attack and
      its next contiguous note steps DOWN 1-2 semis (suspension); or
  (c) the pair is a 4th-over-bass inside a COMPLETE consonant 6/4 triad
      (sixth above the bass actually sounding), not at a bar start.
- A suspension's resolution must not be attacked simultaneously by another
  voice at the same pitch class.

Moments audited: every distinct onset. Pairs with an attacking member are
adjudicated there. Sustained+sustained pairs are only adjudicated if they
BECAME dissonant at this instant through a bass change (they were consonant
at the later member's own attack) - otherwise they were already adjudicated
at that earlier attack.
"""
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
        assert idx == 0 or seq[idx - 1]["end"] <= n["on"], \
            ("same-voice overlap", v, str(n["on"]))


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
    """n attacks at t: step-approached and step-left, contiguous, not bar start."""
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
    """y is a sustained member: suspension. Returns resolution note or None."""
    x = contiguous_next(y)
    if x is None:
        return None
    step = x["midi"] - y["midi"]
    if step not in (-1, -2):
        return None
    if not consonant_vs_all_at_own_attack(y):
        return None
    return x


def excuse_c(t, snd, low, n1, n2):
    """4th-over-bass inside complete consonant 6/4, not at bar start."""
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


findings = []
susp_used = {}   # note id -> (suspension note, resolution note)
flagged_pairs = set()

times = sorted(set(n["on"] for n in notes))
for t in times:
    snd = sounding(t)
    if not snd:
        continue
    low = min(n["midi"] for n in snd)
    for n1, n2 in combinations(snd, 2):
        if n1["v"] == n2["v"]:
            continue
        key = (n1["i"], n2["i"])
        if key in flagged_pairs:
            continue
        d, iv = is_dissonant(n1, n2, low)
        if not d:
            continue
        attackers = [n for n in (n1, n2) if n["on"] == t]
        bar, beat = bar_beat(t)
        desc = (f"bar {bar} beat {beat} (onset {t}): "
                f"v{n1['v']} {n1['name']}({n1['midi']}) vs "
                f"v{n2['v']} {n2['name']}({n2['midi']}) "
                f"= {abs(n1['midi']-n2['midi'])} semis (class {iv})")
        if attackers:
            ok = None
            for n in attackers:
                if excuse_a(n, t):
                    ok = f"(a) passing/neighbour v{n['v']}"
                    break
            if ok is None:
                for y in (n1, n2):
                    if y["on"] < t:
                        r = excuse_b(y)
                        if r is not None:
                            ok = f"(b) suspension v{y['v']}"
                            susp_used[y["i"]] = (y, r)
                            break
            if ok is None and excuse_c(t, snd, low, n1, n2):
                ok = "(c) consonant 6/4"
            if ok is None:
                flagged_pairs.add(key)
                why = []
                for n in attackers:
                    p = contiguous_prev(n)
                    x = contiguous_next(n)
                    why.append(
                        f"attacker v{n['v']}: prev="
                        + (f"{p['name']}({p['midi']}) contiguous" if p else "rest/none")
                        + ", next="
                        + (f"{x['name']}({x['midi']}) contiguous" if x else "rest/none")
                        + (", AT BAR START" if t % BAR == 0 else ""))
                findings.append({
                    "where": desc,
                    "prov": [n1["prov"], n2["prov"]],
                    "detail": "; ".join(why),
                })
        else:
            # both sustained: dissonant now - was it dissonant when the later
            # member attacked? If yes it was adjudicated then; skip.
            t_last = max(n1["on"], n2["on"])
            snd_last = sounding(t_last)
            low_last = min(n["midi"] for n in snd_last)
            d_last, _ = is_dissonant(n1, n2, low_last)
            if d_last:
                continue
            ok = None
            for y in (n1, n2):
                r = excuse_b(y)
                if r is not None:
                    ok = f"(b) suspension v{y['v']}"
                    susp_used[y["i"]] = (y, r)
                    break
            if ok is None and excuse_c(t, snd, low, n1, n2):
                ok = "(c) consonant 6/4"
            if ok is None:
                flagged_pairs.add(key)
                findings.append({
                    "where": desc + " [became dissonant via bass change, no member attacking]",
                    "prov": [n1["prov"], n2["prov"]],
                    "detail": "sustained+sustained pair newly 4th-against-bass/dissonant; no (b)/(c) excuse",
                })

# Suspension resolution doubling check
for yid, (y, r) in susp_used.items():
    for o in notes:
        if o["v"] == r["v"]:
            continue
        if o["on"] == r["on"] and o["midi"] % 12 == r["midi"] % 12:
            bar, beat = bar_beat(r["on"])
            findings.append({
                "where": (f"bar {bar} beat {beat} (onset {r['on']}): suspension "
                          f"v{y['v']} {y['name']} resolves to {r['name']}({r['midi']}) "
                          f"doubled at attack by v{o['v']} {o['name']}({o['midi']})"),
                "prov": [y["prov"], r["prov"], o["prov"]],
                "detail": "suspension resolution attacked simultaneously by another voice at same pitch class",
            })

print(json.dumps({"n_findings": len(findings), "findings": findings}, indent=1))

# Also dump a full classification census for sanity
n_diss = 0
for t in times:
    snd = sounding(t)
    if not snd:
        continue
    low = min(n["midi"] for n in snd)
    for n1, n2 in combinations(snd, 2):
        if n1["v"] == n2["v"]:
            continue
        if any(n["on"] == t for n in (n1, n2)):
            d, _ = is_dissonant(n1, n2, low)
            if d:
                n_diss += 1
print(f"# dissonant pairs with an attacking member across all onsets: {n_diss}")
