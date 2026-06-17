"""DIAGNOSTIC REPRODUCER for #0028: does a parallel-clean CS exist for a
gesture-led subject? Drives the REAL generation pipeline, captures every
CS solution the solver naturally produces across rhythms (enumeration
widened past the production early-exit), and runs each subject+CS through
the exact L017 realised-pitch statement walk (generate._pair_statement_faults).
No source edits; pure monkeypatch instrumentation.

Run from the repo root:  python tools/lab/_falsify_cs.py <seed>
Result (2026-06-17): clean CS are abundant AND in-budget for the dropped
gesture seeds (44: 9/10 clean in first 10), so the gesture drop is a
SELECTION bug, not infeasibility. See #0028 'Falsification (2026-06-17)'.
Re-run after the selection-filter fix to confirm gestures render."""
from __future__ import annotations

import logging
import sys
from fractions import Fraction
from types import SimpleNamespace

sys.path.insert(0, "src")

import driver
from brief.brief_resolver import resolve
from subject_generator import continuation as C
from subject_generator import countersubject as CS
from subject_generator import generate as G
from subject_generator import solver as S

logging.basicConfig(level=logging.ERROR)

# Widen CS enumeration so "does a clean CS exist" gets a real sample.
CS.CS_FEASIBLE_EARLY_EXIT = 9999
CS.CS_RHYTHM_CANDIDATES_MAX = 9999

_cur = SimpleNamespace(cand=None)
# records: list of (cand, cs_degrees, cs_pitch_levels, cs_durations)
_cs_solutions: list[tuple] = []

_real_search = G.search_continuations
_real_solve = CS.solve_pitch_sequence


def _wrapped_search(*a, **k):
    for cand in _real_search(*a, **k):
        _cur.cand = cand
        yield cand


def _wrapped_solve(ctx):
    sol = _real_solve(ctx)
    if sol is not None and getattr(ctx, "zone_tag", None) == "cs" and _cur.cand is not None:
        deg, pls = sol
        _cs_solutions.append((_cur.cand, list(deg), list(pls), list(ctx.durations)))
    return sol


G.search_continuations = _wrapped_search
CS.solve_pitch_sequence = _wrapped_solve


def _subject_fields(cand):
    sd = list(cand.km_degrees) + list(cand.fort_degrees) + list(cand.kad_degrees)
    su = list(cand.km_durations) + list(cand.fort_rhythm) + list(cand.kad_rhythm)
    return sd, su, list(cand.pitch_levels)


def _walk_clean(cand, cs_deg, cs_pls, cs_dur, brief, metre) -> bool:
    sd, su, spl = _subject_fields(cand)
    pair = SimpleNamespace(
        subject_degrees=sd, subject_durations=su, subject_pitch_levels=spl,
        cs1_degrees=cs_deg, cs1_durations=[Fraction(x) for x in cs_dur],
        cs1_pitch_levels=cs_pls, metre=metre, home_key=brief.home_key,
    )
    for key in G._pair_gate_keys(brief=brief):
        if G._pair_statement_faults(pair=pair, key=key):
            return False
    return True


def main() -> int:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
    brief_dict = {"genre": "invention", "affect": "Freude", "seed": seed}
    brief = resolve(genres_dir=driver.GENRES_DIR, affects_dir=driver.AFFECTS_DIR,
                    brief=brief_dict)
    print(f"brief: genre={brief.genre} affect={brief.affect} "
          f"home_key={brief.home_key} seed={seed} metre={brief.metre}")
    try:
        pair = G.generate(brief=brief)
        print(f"generate() returned: gesture={pair.gesture}")
    except AssertionError as exc:
        print(f"generate() asserted: {str(exc).splitlines()[0]}")

    # Group captured CS solutions per subject candidate.
    by_cand: dict[int, list] = {}
    cand_meta: dict[int, object] = {}
    for cand, cs_deg, cs_pls, cs_dur in _cs_solutions:
        key = id(cand)
        by_cand.setdefault(key, []).append((cs_deg, cs_pls, cs_dur))
        cand_meta[key] = cand

    # PRODUCTION_BUDGET: solver early-exits after this many feasible CS,
    # picks best-by-score among them. Order here = capture order = the
    # complementarity-sorted rhythm iteration order production also uses.
    PRODUCTION_BUDGET = 10
    print(f"\nsubject candidates that reached a CS solve: {len(by_cand)}")
    for key, sols in by_cand.items():
        cand = cand_meta[key]
        flags = [_walk_clean(cand, d, p, u, brief, brief.metre) for d, p, u in sols]
        clean_all = sum(flags)
        clean_budget = sum(flags[:PRODUCTION_BUDGET])
        first_clean = next((i for i, f in enumerate(flags) if f), None)
        tag = f"GESTURE={cand.gesture}" if cand.gesture else "enumerated"
        print(f"  [{tag:42s}] km={tuple(cand.km_degrees)} "
              f"CS={len(sols):3d}  clean_all={clean_all:3d}  "
              f"clean_in_first{PRODUCTION_BUDGET}={clean_budget}  "
              f"first_clean_idx={first_clean}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
