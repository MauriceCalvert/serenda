# lawcheck: M008 analysis tool
"""mine_register_frame -- the S0 register-authority mining CLI (register_authority_specs.md
sec 3). Runs M1-M5 over the strict-2-voice slice, prints the sec 11 MEASURED tables (with the
pre-registered shuffle-null controls), and writes the per-slice hull artefact
`data/mined/<slice>/register_frame.yaml` (grammar: spec sec 9.1).

One pass loads each movement once and folds it into every instrument. Instruments:
`mine_register_m1.py ... _m5.py`; shared reading `mine_register_common.py` /
`mine_register_harmony.py`. Pre-registration: `planner_authority_measurements.md` sec 11.

Usage (run from the checkout holding corpus/canonical.db, or pass --db):
  .venv\\Scripts\\python.exe tools\\research\\mine_register_frame.py --db corpus\\canonical.db --tables
  .venv\\Scripts\\python.exe tools\\research\\mine_register_frame.py --db corpus\\canonical.db --slice prelude
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean, median, pstdev

from analysis.io.barring import partition_barrable
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.paths import mined_dir
from common.constants_rank import RANK_BASS, RANK_TOP, ROW_OF_RANK
from planner.register_frame_load import REGISTER_FRAME_FILE
from planner.register_rank_rows import SCHEMA_ROWS

from mine_register_common import (MovementRef, open_ro, quantiles, strict_two_voice,
                                  two_voice)
from mine_register_harmony import (cadence_bars, cadence_onsets, close_bars, final_cadence,
                                   grid_of, harmony_rows, key_area_starts, movement_class,
                                   prevailing_root_by_bar)
import mine_register_m1 as M1
import mine_register_m2 as M2
import mine_register_m3 as M3
import mine_register_m4 as M4
import mine_register_m5 as M5

_DEFAULT_DB = "corpus/canonical.db"
_HULL_MIN = 16
_DISPERSION_TRIALS = 4000
_SHUFFLE_TRIALS = 2000
_MIN_SEAM_N = 40          # below this a per-type reach bound is reported, not trusted (sec 11.4)
_SLICE_FOLDER = {"prelude": "preludes", "invention": "inventions"}


def _is_imitative(mc) -> bool:
    return mc.texture == "imitative" or mc.form_type == "fugue"


# --- one pass over the population ---------------------------------------------

@dataclass  # L022-exempt: mutable one-pass accumulator, field-appended during the scan
class Scan:
    m1: list = field(default_factory=list)        # (ref, MovementM1, gather{voice:val}, close_len)
    m5: list = field(default_factory=list)        # (ref, MovementM5)
    seam: M4.SeamTally = field(default_factory=M4.SeamTally)
    m3_obs: list = field(default_factory=list)    # per movement: list[WinObs]
    entries: list = field(default_factory=list)   # M2 (imitative only)
    role_disagree: int = 0
    n_scanned: int = 0


def scan(conn, refs: list[MovementRef]) -> Scan:
    s = Scan()
    for ref in refs:
        mid = ref.movement_id
        tv = two_voice(conn, mid)
        grid = grid_of(conn, mid)
        close = close_bars(conn, mid, grid)
        fc = final_cadence(conn, mid)
        exclude = close | ({fc[0]} if fc is not None else set())
        imit = _is_imitative(movement_class(conn, mid))
        s.n_scanned += 1
        s.role_disagree += int(tv.role_disagrees)
        M4.measure(tv, set(cadence_bars(conn, mid)), prevailing_root_by_bar(conn, mid, grid),
                   s.seam, imitative=imit)
        hrows = harmony_rows(conn, mid, grid)
        if hrows:
            s.m3_obs.append(M3.observe(tv, hrows, cadence_onsets(conn, mid),
                                       key_area_starts(conn, mid)))
        gather = {"upper": None, "lower": None}
        if fc is not None:
            m5 = M5.measure(tv, close, fc[0])
            s.m5.append((ref, m5))
            gather = {"upper": m5.upper.final_rel_home, "lower": m5.lower.final_rel_home}
        m1 = M1.measure(tv, exclude)
        if m1 is not None:
            s.m1.append((ref, m1, gather, len(close)))
        if imit:
            s.entries += M2.measure(tv)
    return s


# --- statistics ---------------------------------------------------------------

def _ols(xs, ys) -> tuple[float, float]:
    mx, my = mean(xs), mean(ys)
    d = sum((x - mx) ** 2 for x in xs)
    if d == 0:
        return (0.0, my)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / d
    return (slope, my - slope * mx)


def _m3_shuffle_null(m3_obs, trials: int = _SHUFFLE_TRIALS) -> dict:
    """Root-share(arrival) - root-share(interior), tested against a within-movement context
    shuffle (movement-clustered -- the sec 7 non-independence control)."""
    def lift(rows):
        a = [r for c, r in rows if c == "arrival"]
        i = [r for c, r in rows if c == "interior"]
        ra = sum(a) / len(a) if a else 0.0
        ri = sum(i) / len(i) if i else 0.0
        return ra - ri
    per_mvt = []
    for obs in m3_obs:
        rows = [(o.context, 1 if o.member == "root" else 0)
                for o in obs if not o.withheld and o.member is not None]
        if rows:
            per_mvt.append(rows)
    observed = lift([r for rows in per_mvt for r in rows])
    rng = random.Random(0)
    ge = 0
    for _ in range(trials):
        pool = []
        for rows in per_mvt:
            ctx = [c for c, _ in rows]
            rng.shuffle(ctx)
            pool += [(ctx[k], rows[k][1]) for k in range(len(rows))]
        if lift(pool) >= observed:
            ge += 1
    return {"observed": observed, "p": ge / trials}


def _m4_shuffle_null(seam: M4.SeamTally, trials: int = _SHUFFLE_TRIALS) -> dict:
    """entry/gather reach p99 - continuation reach p99, vs a global type-label shuffle."""
    pairs = [(e, abs(m)) for e in M4.EVENTS for m in seam.moves[e]]
    labels = [p[0] for p in pairs]
    mags = [p[1] for p in pairs]

    def sep(lbls):
        cont = [mags[k] for k in range(len(mags)) if lbls[k] == "continuation"]
        big = [mags[k] for k in range(len(mags)) if lbls[k] in ("entry", "gather")]
        return (quantiles(cont, (0.99,))[0] if cont else 0.0,
                quantiles(big, (0.99,))[0] if big else 0.0)
    c99, b99 = sep(labels)
    observed = b99 - c99
    rng = random.Random(1)
    shuf = list(labels)
    ge = 0
    for _ in range(trials):
        rng.shuffle(shuf)
        sc, sb = sep(shuf)
        if (sb - sc) >= observed:
            ge += 1
    return {"observed": observed, "p": ge / trials}


def _seam_bound_rows(seam: M4.SeamTally) -> dict:
    """Corpus-wide per-type reach bounds (physical, so slice-independent) + n; a type below
    _MIN_SEAM_N is reported but its p95/p99 are not trusted as a hard ledger bound (sec 11.4)."""
    out = {}
    for e in M4.EVENTS:
        absmv = [abs(m) for m in seam.moves[e]]
        q = quantiles(absmv, (0.5, 0.95, 0.99)) if absmv else [float("nan")] * 3
        out[e] = {"p50": q[0], "p95": q[1], "p99": q[2], "n": len(absmv),
                  "trusted": len(absmv) >= _MIN_SEAM_N}
    return out


# --- dispersion (design sec 12 risk 3) ------------------------------------------

def _capped_simplex(rng: random.Random, k: int, max_weight: float = 0.5) -> list[float]:
    while True:
        cuts = sorted(rng.random() for _ in range(k - 1))
        w = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, k - 1)] + [1 - cuts[-1]]
        if max(w) <= max_weight:
            return w


def _dispersion(values: list[float], k: int = 3, trials: int = _DISPERSION_TRIALS) -> float:
    corpus_sd = pstdev(values) if len(values) > 1 else 0.0
    if corpus_sd == 0.0 or len(values) < k:
        return float("nan")
    rng = random.Random(0)
    blended = []
    for _ in range(trials):
        rows = rng.sample(values, k)
        blended.append(sum(w * v for w, v in zip(_capped_simplex(rng, k), rows)))
    return round(pstdev(blended) / corpus_sd, 3)


# --- artefact -----------------------------------------------------------------

def _fmt(x, nd=2):
    return "null" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def _voice_yaml(v: M1.VoiceM1, gather) -> str:
    return ("{home: %s, home_sd: %s, shape: %s, apex_h: %s, apex_frac: %s, "
            "opening: %s, gather: %s, half_delta: %s}") % (
        _fmt(v.home), _fmt(v.home_sd), v.shape, _fmt(v.apex_h), _fmt(v.apex_frac, 3),
        _fmt(v.opening), _fmt(gather), _fmt(v.half_delta))


# The artefact's two ROWS (the parts core's K7, nvoice_parts.md S10.6 item 70): the corpus's top and bass ranks,
# written under the row names the keyboard formation's parts read (`common.constants_rank.ROW_OF_RANK`), the FIRST
# row carrying the apex span and the quantile-drawn fields.
_UPPER: str = ROW_OF_RANK[RANK_TOP]
_LOWER: str = ROW_OF_RANK[RANK_BASS]


def _artefact_yaml(*, slice_name: str, stamp: dict, vectors: list, seam_rows: dict,
                   dispersion: dict, floor_exception: str | None,
                   apex_slope: float) -> str:
    lines = [
        f"# regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_register_frame.py "
        f"--db corpus\\canonical.db --slice {slice_name}",
        "# S0 register-authority hull artefact (register_authority_specs.md sec 9.1); "
        "never yaml.dump. seam_bounds are corpus-wide (reach is physical); a type with "
        "trusted:false is under the min-n floor -- S1 uses a robust default for it. apex_h "
        "is raw ceiling-home; de-trend with apex_h_log_slope * ln(bars) (design sec 3.2). "
        "Keyed by ROW name (`schema: rows`, the parts core's K7): the FIRST row of `rows:` carries the frame's apex "
        "span and its quantile-drawn fields (apex_h, opening); the dispersion states apex_h and opening for that row "
        "alone, and planner/register_frame_load enforces it.",
        "corpus_stamp:",
        f"  schema: {stamp['schema']}", f"  db_label: {stamp['db_label']}",
        f"  derivations: {stamp['derivations']}",
        f"schema: {SCHEMA_ROWS}",
        f"slice: {slice_name}",
        f"population: {len(vectors)}",
        f"rows: [{_UPPER}, {_LOWER}]",
        f"apex_h_log_slope: {_fmt(apex_slope, 3)}",
    ]
    if floor_exception:
        lines.append(f"floor_exception: {floor_exception}")
    lines.append("movements:")
    for ref, m1, gather, _ in vectors:
        lines += [f"  - movement: [{ref.catalog}, {ref.catalog_number!r}, {ref.ordinal}]", f"    work: {ref.work!r}",
                  f"    bars: {m1.total_bars}", "    rows:",
                  f"      {_UPPER}: {_voice_yaml(m1.upper, gather['upper'])}",
                  f"      {_LOWER}: {_voice_yaml(m1.lower, gather['lower'])}",
                  f"    gap_q: {{{_UPPER}_{_LOWER}: [{_fmt(m1.gap_q[0])}, {_fmt(m1.gap_q[1])}, {_fmt(m1.gap_q[2])}]}}"]
    lines.append("seam_bounds:")
    for e in M4.EVENTS:
        r = seam_rows[e]
        lines.append(f"  {e}: {{p50: {_fmt(r['p50'])}, p95: {_fmt(r['p95'])}, "
                     f"p99: {_fmt(r['p99'])}, n: {r['n']}, trusted: {str(r['trusted']).lower()}}}")
    lines.append("dispersion:")
    for f, ratio in dispersion.items():
        lines.append(f"  {f}: {_fmt(ratio, 3)}")
    return "\n".join(lines) + "\n"


def _write_slice(slice_name: str, vectors: list, stamp: dict, seam_rows: dict,
                 apex_slope: float, floor_exception: str | None) -> None:
    disp = {
        f"home_{_UPPER}": _dispersion([v[1].upper.home for v in vectors]),
        f"home_{_LOWER}": _dispersion([v[1].lower.home for v in vectors]),
        f"apex_h_{_UPPER}": _dispersion([v[1].upper.apex_h for v in vectors]),
        f"opening_{_UPPER}": _dispersion([v[1].upper.opening for v in vectors
                                          if v[1].upper.opening is not None]),
    }
    text = _artefact_yaml(slice_name=slice_name, stamp=stamp, vectors=vectors,
                          seam_rows=seam_rows, dispersion=disp,
                          floor_exception=floor_exception, apex_slope=apex_slope)
    out = Path(mined_dir(_SLICE_FOLDER.get(slice_name, slice_name))) / REGISTER_FRAME_FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    flag = "" if len(vectors) >= _HULL_MIN else f"  *** UNDER FLOOR {len(vectors)} < {_HULL_MIN} ***"
    print(f"  wrote {out}  (population {len(vectors)}){flag}")


# --- report (the sec 11 MEASURED tables) -----------------------------------------

def _print_tables(s: Scan) -> None:
    from collections import Counter
    print(f"\n### sec.11 MEASURED -- strict-2-voice barrable, scanned {s.n_scanned}\n")
    print(f"role assignment (median vs mean) DISAGREE on {s.role_disagree}/{s.n_scanned} "
          f"movements (the sec 11.0 caveat; the home comparison against sec 1's mean-based centres "
          f"crosses this).")

    # M1
    pilot = [(r, m1) for r, m1, _, _ in s.m1 if m1.total_bars >= 16]
    su, sl = Counter(), Counter()
    for _, m1 in pilot:
        su[m1.upper.shape] += 1
        sl[m1.lower.shape] += 1
    hu = [m1.upper.home for _, m1, _, _ in s.m1]
    hl = [m1.lower.home for _, m1, _, _ in s.m1]
    fa = sorted(m1.upper.first_attain for _, m1 in pilot)
    ap_slope, _ = _ols([m1.log_bars for _, m1 in pilot],
                       [m1.upper.apex_h for _, m1 in pilot])
    print(f"\n**M1** pilot n={len(pilot)}. home upper mean {mean(hu):.2f} / lower {mean(hl):.2f}.")
    up_t1 = "PASS" if abs(mean(hu) - 71.5) <= 1.0 else "FAIL"
    lo_t1 = "PASS" if abs(mean(hl) - 54.0) <= 1.0 else "FAIL"
    print(f"  T1: lower {mean(hl):.2f} vs 54.0 -> {lo_t1}; upper {mean(hu):.2f} vs 71.5 -> {up_t1}")
    print(f"  upper shape {dict(su)}; first_attain median {fa[len(fa)//2]:.3f}")
    print(f"  apex_h ~ log(bars) slope = {ap_slope:.2f} st/ln-bar (S1 de-trends with this)")

    # M3
    m3 = _m3_report(s.m3_obs)
    print(f"\n**M3** windows {m3['n']}; upper-underdetermined (withheld) {m3['withheld_pct']:.1f}%.")
    for ctx in ("arrival", "interior"):
        print(f"  {ctx:9} n={m3[ctx+'_n']}: " + " ".join(
            f"{k} {m3[ctx][k]:.1f}%" for k in ("root", "third", "fifth", "seventh", "other")))
    print(f"  root-lift (arrival - interior) = {m3['null']['observed']*100:.1f}pp, "
          f"shuffle-null p = {m3['null']['p']:.3f}")
    print(f"  tHarmony cross-check: upper-derived root == tHarmony root in {m3['agree']:.1f}% "
          f"(the circular reading would give arrival root {m3['tharm_arrival_root']:.1f}%)")

    # M4
    print("\n**M4** seam reach by type (|move| p50/p95/p99, n):")
    rows = _seam_bound_rows(s.seam)
    tot = sum(s.seam.counts.values()) or 1
    for e in M4.EVENTS:
        r = rows[e]
        t = "" if r["trusted"] else "  (n<40: not a trusted bound)"
        print(f"  {e:14} {s.seam.counts[e]:5} ({100*s.seam.counts[e]/tot:.1f}%)  "
              f"p50 {r['p50']:.1f} p95 {r['p95']:.1f} p99 {r['p99']:.1f}  n={r['n']}{t}")
    fence, unc = M4.unclassified_fence(s.seam)
    print(f"  UNCLASSIFIED (continuation beyond Tukey fence {fence:.1f}st): "
          f"{100*len(unc)/tot:.2f}% ({len(unc)} seams)")
    m4n = _m4_shuffle_null(s.seam)
    print(f"  type separation (entry/gather p99 - continuation p99) = {m4n['observed']:.1f}st, "
          f"shuffle-null p = {m4n['p']:.3f}")

    # M5
    lf = [m5.lower.final_rel_home for _, m5 in s.m5 if m5.lower.final_rel_home is not None]
    uf = [m5.upper.final_rel_home for _, m5 in s.m5 if m5.upper.final_rel_home is not None]
    sl_ = [m5.lower.slope for _, m5 in s.m5 if m5.lower.slope is not None]
    hg = [m5.lower.hinge for _, m5 in s.m5 if m5.lower.hinge is not None]
    print(f"\n**M5** final-cadence movements {len(s.m5)}; with close window {len(sl_)}.")
    print(f"  admission target (final bar - home): lower median {median(lf):.2f} / upper "
          f"{median(uf):.2f}")
    if sl_:
        print(f"  gather (close window): lower slope median {median(sl_):.2f} st/bar; "
              f"hinge median {median(hg):.2f} (min {min(hg):.1f}) -- the PREFERRED measure")

    # M2
    br = [e.displacement for e in s.entries if e.breath]
    nb = [e.displacement for e in s.entries if not e.breath]
    print(f"\n**M2** entries {len(s.entries)} (imitative slice). *precision floor: the ~30-entry "
          f"gold-sample hand-audit (--gold) is owed before this split is frozen.*")
    if br:
        print(f"  breath-present {len(br)}: displacement median {sorted(br)[len(br)//2]}")
    if nb:
        print(f"  breath-absent  {len(nb)}: displacement median {sorted(nb)[len(nb)//2]}")


def _m3_report(m3_obs) -> dict:
    from collections import Counter
    by = {"arrival": Counter(), "interior": Counter()}
    th_arr = Counter()
    n = withheld = agree = agree_tot = 0
    for obs in m3_obs:
        for o in obs:
            n += 1
            if o.withheld:
                withheld += 1
            elif o.member is not None:
                by[o.context][o.member] += 1
            if o.tharm_member is not None and o.context == "arrival" and not o.withheld:
                th_arr[o.tharm_member] += 1   # SAME non-withheld windows -> apples-to-apples
            if o.upper_root is not None and o.tharm_root is not None:
                agree_tot += 1
                agree += int(o.upper_root == o.tharm_root)
    out = {"n": n, "withheld_pct": 100 * withheld / max(1, n),
           "agree": 100 * agree / max(1, agree_tot),
           "null": _m3_shuffle_null(m3_obs)}
    for ctx in ("arrival", "interior"):
        tot = sum(by[ctx].values()) or 1
        out[ctx + "_n"] = sum(by[ctx].values())
        out[ctx] = {k: 100 * by[ctx][k] / tot
                    for k in ("root", "third", "fifth", "seventh", "other")}
    out["tharm_arrival_root"] = 100 * th_arr["root"] / max(1, sum(th_arr.values()))
    return out


def _print_gold(s: Scan, conn, refs) -> None:
    print("\n### GOLD SAMPLE -- M2 entries (confirm each is a genuine subject restatement)")
    shown = 0
    for r in refs:
        if shown >= 30 or not _is_imitative(movement_class(conn, r.movement_id)):
            continue
        tv = two_voice(conn, r.movement_id)
        head, ents = M2.subject_head(tv), M2.measure(tv)
        if not ents:
            continue
        print(f"  {r.work} id{r.movement_id}: head{head}")
        for e in ents[:4]:
            rows = tv.upper if e.voice == "upper" else tv.lower
            print(f"    {e.voice} bar{rows[e.note_index].bar} disp{e.displacement} "
                  f"{'BREATH' if e.breath else 'no-breath'}")
            shown += 1
    fence, unc = M4.unclassified_fence(s.seam)
    print(f"\n### GOLD SAMPLE -- M4 UNCLASSIFIED (|move|>fence {fence:.1f}st; echo candidates)")
    for mid, bar, move in unc[:20]:
        print(f"    id{mid} bar{bar} move{move}")


# --- CLI ----------------------------------------------------------------------

def _opt(argv, flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv: list[str]) -> int:
    db = _opt(argv, "--db", _DEFAULT_DB)
    slice_name = _opt(argv, "--slice")
    floor_exc = _opt(argv, "--floor-exception")
    conn = open_ro(db)
    require_current_interpret(conn, db)
    stamp = to_json(stamp_of(conn, db))
    all_refs = strict_two_voice(conn)
    barrable = set(partition_barrable(conn, tuple(r.movement_id for r in all_refs)).barrable)
    refs = [r for r in all_refs if r.movement_id in barrable]
    print(f"strict-2-voice barrable population: {len(refs)}")
    s = scan(conn, refs)
    if "--gold" in argv:
        _print_gold(s, conn, refs)
        return 0
    if "--tables" in argv or slice_name is None:
        _print_tables(s)
    if slice_name is not None:
        vectors = [row for row in s.m1 if row[0].effective_genre == slice_name]
        assert vectors, (f"slice {slice_name!r} selected no movements (effective genres: "
                         f"{sorted({r.effective_genre for r, *_ in s.m1})})")
        seam_rows = _seam_bound_rows(s.seam)
        ap_slope, _ = _ols([m1.log_bars for _, m1, _, _ in s.m1 if m1.total_bars >= 16],
                           [m1.upper.apex_h for _, m1, _, _ in s.m1 if m1.total_bars >= 16])
        print(f"\nslice {slice_name!r}: {len(vectors)} movements")
        _write_slice(slice_name, vectors, stamp, seam_rows, ap_slope, floor_exc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
