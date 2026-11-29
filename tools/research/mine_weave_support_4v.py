# lawcheck: M008 analysis tool -- one CLI: a reproduction stop on the sinfonias, the 4-part measure, one artefact and its provenance
"""mine_weave_support_4v -- WHICH TWO parts support while two weave, over Bach's 4-part keyboard lines (the N=4
episode fold, `weave_support`).

    .venv\\Scripts\\python.exe tools\\research\\mine_weave_support_4v.py --db D:\\projects\\serenda\\corpus\\canonical.db

The 3-part grammar (`data/mined/sinfonias/weave_grammar.yaml`, `support_role_identity`) counts, over the quarter
beats where exactly two of three voices attack, which voice does NOT attack. At four parts the same read names a
PAIR: of the quarter beats where exactly two of four attack, which two hold. The population is `trusted4` (the 93
trusted 4-line keyboard/organ movements, `data/selection/populations.yaml`, read in rank order, 0 = top), and the
roles are soprano, alto, tenor, bass top to bottom (`weave_parts.TESSITURA_ROLES_4`).

The read is ATTACK-only, so it does not depend on a note's notated length. That matters: the same population's
notated durations are articulation-contaminated (in its 4-actuator WTC members 28% of the gaps a rest read finds are
shorter than an eighth of a beat, and median cells come out at 1-2 beats against the sinfonias' 2.75-6.75), so no
cell-length target is staged here; `weave_rest_pass` states its 4-part principle instead.

REPRODUCTION STOP: the same function over the 15 sinfonias (`mine_sinfonia_weave.load_sinfonia`) must reproduce
the staged 3-part shares to 0.1 points, else nothing is written and the run exits 2.
"""
from __future__ import annotations

import argparse
import itertools
import sys
from collections import Counter
from pathlib import Path
from typing import Sequence

import yaml

import mine_sinfonia_weave as msw
import nvoice_corpus as nc
from nvoice_code_state import REPO
from nvoice_provenance import staged_dir, write_provenance

TOOL = "tools/research/mine_weave_support_4v.py"
TOPIC = "weave_support_4v"
ARTEFACT = "weave_support_4v.yaml"
POPULATION = "trusted4"
ROLES_4: tuple[str, ...] = ("soprano", "alto", "tenor", "bass")
BEAT = 0.25          # a quarter note in whole notes: the 3-part grammar's grid
_EPS = 1e-6
_TOLERANCE = 0.1     # percentage points: the reproduction stop on the sinfonias


def support_sets(onsets: Sequence[Sequence[float]], span: float) -> Counter:
    """Over each quarter beat in [0, span): when exactly two voices attack, the tuple of the voices (top-first
    indices) that do NOT -- the supporting set."""
    out: Counter = Counter()
    n = len(onsets)
    t = 0.0
    while t < span - _EPS:
        attacking = [v for v in range(n) if any(t - _EPS <= o < t + BEAT - _EPS for o in onsets[v])]
        if len(attacking) == 2:
            out[tuple(v for v in range(n) if v not in attacking)] += 1
        t += BEAT
    return out


def percent(counts: Counter, keys: Sequence[tuple[int, ...]]) -> dict[tuple[int, ...], float]:
    total = sum(counts.values())
    assert total > 0, "support_sets found no two-attack beat: the population is empty or unreadable"
    return {k: round(100 * counts[k] / total, 1) for k in keys}


def sinfonia_control(conn, db: str) -> list[str]:
    """The reproduction stop: the 3-part shares, re-read by `support_sets`, against the staged grammar."""
    counts: Counter = Counter()
    for mid in msw.sinfonia_ids(conn, db):
        mv = msw.load_sinfonia(conn, mid)
        counts += support_sets([[r.offset for r in mv.voices[role]] for role in msw.ROLES], mv.span)
    got = percent(counts, [(i,) for i in range(len(msw.ROLES))])
    staged = yaml.safe_load((REPO / "data/mined/sinfonias/weave_grammar.yaml").read_text(encoding="utf-8"))
    want = staged["weave"]["support_role_identity"]
    return [f"{role}: re-read {got[(i,)]} vs staged {want[role]}" for i, role in enumerate(msw.ROLES)
            if abs(got[(i,)] - want[role]) > _TOLERANCE]


def four_part(conn) -> tuple[dict[str, float], int, int]:
    pieces = nc.load_population(conn, nc.population(POPULATION))
    counts: Counter = Counter()
    for p in pieces:
        assert len(p.voices) == len(ROLES_4), f"{p.key.label}: {len(p.voices)} lines, not four"
        counts += support_sets([[n.off for n in v.notes] for v in p.voices], max(n.end for v in p.voices for n in v.notes))
    pairs = list(itertools.combinations(range(len(ROLES_4)), 2))
    shares = percent(counts, pairs)
    return {"+".join(ROLES_4[i] for i in k): v for k, v in shares.items()}, len(pieces), sum(counts.values())


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="The 4-part support-pair shares (the N=4 episode fold).")
    ap.add_argument("--db", required=True, help="canonical.db, opened read-only (main checkout: corpus\\canonical.db)")
    ap.add_argument("--out", type=Path, default=staged_dir(TOPIC), help="the staging folder")
    ns = ap.parse_args(argv)
    out = ns.out.resolve()
    assert out.is_relative_to(REPO), f"--out {out}: stage inside the checkout {REPO}"
    conn = nc.open_ro(ns.db)
    misses = sinfonia_control(conn, ns.db)
    for miss in misses:
        print(f"FAIL STOP  sinfonia control: {miss}")
    if misses:
        print("STOPPED: support_sets does not reproduce the 3-part grammar; nothing was written.", file=sys.stderr)
        return 2
    shares, movements, beats = four_part(conn)
    body = {
        "roles": list(ROLES_4),
        "population": {"name": POPULATION, "movements": movements, "two_attack_beats": beats},
        "support_pair_identity": shares,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / ARTEFACT).write_text(
        "# regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_weave_support_4v.py --db corpus\\canonical.db\n"
        "# Of the quarter beats where exactly two of four lines attack, which PAIR holds (percent).\n"
        + yaml.safe_dump(body, sort_keys=False, width=120), encoding="utf-8")
    write_provenance(out, conn=conn, db_path=ns.db, tool=TOOL,
                     populations={POPULATION: nc.population(POPULATION).members})
    print(f"staged {ARTEFACT} in {out}: {shares}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
