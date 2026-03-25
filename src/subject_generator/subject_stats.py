"""Analyse generated subjects: viability, episode capacity, scorer, zone summary.

Usage:
    python tools/subject_stats.py [--affect Freude] [--genre invention]
                                   [--n 5] [--seed 0]

Generates N subjects (seeds base to base+N-1) and prints a structured
report for each, separated by a horizontal rule.  No file output.
"""
import argparse
import logging
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.brief.brief_resolver import resolve
from src.common.domain import GeneratedSubjectPair, ResolvedBrief, SubjectPair
from src.subject_generator.generate import generate

_CHECKER_AVAILABLE: bool = False
_SCORER_AVAILABLE: bool = False

try:
    from src.subject_generator.subject_checker import check_pair, compute_cell_stretch_map
    _CHECKER_AVAILABLE = True
except ImportError:
    pass

try:
    from src.subject_generator.subject_scorer import score as score_subject
    _SCORER_AVAILABLE = True
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Constants (L002)
# ---------------------------------------------------------------------------

CANONICAL_KEYS: list[str] = [
    "C", "G", "D", "A", "E", "F", "Am", "Em", "Bm", "Dm", "Gm",
]

GENRES_DIR:  Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"

RULE_WIDTH:             int = 80
VIABILITY_LABEL_WIDTH:  int = 14
VIABILITY_COL_WIDTH:    int = 12
INVENTION_FLOOR_CELL_A: int = 6

FUGUE_PRIORITY: tuple[tuple[str, float], ...] = (
    ("stretto_viability",    0.30),
    ("inversion_consonance", 0.25),
    ("tonal_answer_compat",  0.20),
    ("cell_independence",    0.12),
    ("melodic_quality",      0.08),
    ("cell_sequenceability", 0.05),
)

INVENTION_PRIORITY: tuple[tuple[str, float], ...] = (
    ("cell_sequenceability", 0.30),
    ("inversion_consonance", 0.25),
    ("harmonic_clarity",     0.18),
    ("cell_independence",    0.12),
    ("melodic_quality",      0.10),
    ("stretto_viability",    0.05),
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers (alphabetical)
# ---------------------------------------------------------------------------

def _bar_length(metre: tuple[int, int]) -> Fraction:
    """Bar length in whole-note units."""
    return Fraction(metre[0], metre[1])


def _cell_label(delay: Fraction, transposition: int) -> str:
    """Compact (transposition, delay) pair label, ASCII only."""
    sign = "+" if transposition >= 0 else ""
    return f"({sign}{transposition},{delay})"


def _fault_cell(faults_for_cell: list[Any]) -> str:
    """Format one viability grid cell: CLEAN or first-fault annotation."""
    if not faults_for_cell:
        return "CLEAN"
    fault = faults_for_cell[0]
    interval = "5th" if fault.interval_st % 12 == 7 else "8ve"
    return f"F:{fault.onset_to} {interval}"


def _to_subject_pair(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> SubjectPair:
    """Build a SubjectPair for subject_checker from a GeneratedSubjectPair."""
    assert len(brief.inversion_distances) >= 1, "inversion_distances must not be empty"
    stretto_offsets: list[tuple[Fraction, float]] = []
    if brief.stretto != "none":
        km_offset: Fraction = sum(
            pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0),
        )
        stretto_offsets = [(km_offset, 1.0)]
    cs2_inversion_interval: int | None = (
        brief.inversion_distances[1] if len(brief.inversion_distances) > 1 else None
    )
    return SubjectPair(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        bar_length=_bar_length(metre=pair.metre),
        inversion_interval=brief.inversion_distances[0],
        skeleton=[],
        harmonic_annotation=[],
        tonal_answer_mutations=[],
        answer_type=pair.answer_type,
        stretto_offsets=stretto_offsets,
        cs2_degrees=pair.cs2_degrees,
        cs2_durations=pair.cs2_durations,
        cs2_inversion_interval=cs2_inversion_interval,
        cs2_skeleton=None,
    )


def _zone_duration(durations: list[Fraction], start: int, end: int) -> Fraction:
    """Sum durations for notes in slice [start, end)."""
    total = Fraction(0)
    for dur in durations[start:end]:
        total += dur
    return total

# ---------------------------------------------------------------------------
# Section printers (alphabetical)
# ---------------------------------------------------------------------------

def _print_episode_capacity(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> None:
    """Print episode capacity from compute_cell_stretch_map."""
    print("Episode Capacity")
    if not _CHECKER_AVAILABLE:
        print("  [subject_checker not available -- T8 pending]")
        return
    subject_pair = _to_subject_pair(pair=pair, brief=brief)
    cell_map = compute_cell_stretch_map(pair=subject_pair)
    a_items = sorted(cell_map.cell_a_clean, key=lambda x: (x[0], x[1]))
    a_count = len(a_items)
    a_list = "  ".join(_cell_label(delay=d, transposition=t) for t, d in a_items)
    print(f"  Cell A clean: {a_count}")
    print(f"    {a_list or '(none)'}")
    floor_tag = "OK" if a_count >= INVENTION_FLOOR_CELL_A else "WARNING"
    print(f"  [{floor_tag}: cell_a_clean={a_count}, floor={INVENTION_FLOOR_CELL_A}]")
    if cell_map.cell_b_clean is None:
        print("  Cell B clean: none extractable")
    else:
        b_items = sorted(cell_map.cell_b_clean, key=lambda x: (x[0], x[1]))
        b_count = len(b_items)
        b_list = "  ".join(_cell_label(delay=d, transposition=t) for t, d in b_items)
        print(f"  Cell B clean: {b_count}")
        print(f"    {b_list or '(none)'}")


def _print_header(pair: GeneratedSubjectPair, brief: ResolvedBrief, seed: int) -> None:
    """Print the subject header block."""
    total_dur = _zone_duration(
        durations=pair.subject_durations,
        start=0,
        end=len(pair.subject_durations),
    )
    bars = total_dur / _bar_length(metre=pair.metre)
    bars_str = str(int(bars)) if bars.denominator == 1 else str(bars)
    print(f"Affect:   {brief.affect:<18}  Genre:    {brief.genre}")
    print(f"Key:      {brief.home_key:<18}  Mode:     {brief.mode}")
    print(f"Seed:     {seed:<18}  Archetype:{brief.archetype}")
    print(f"Bars:     {bars_str:<18}  Stretto:  {brief.stretto}")


def _print_rule() -> None:
    """Print a horizontal separator."""
    print("-" * RULE_WIDTH)


def _print_score(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> None:
    """Print scorer breakdown from subject_scorer.score."""
    print("Scorer Breakdown")
    if not _SCORER_AVAILABLE:
        print("  [subject_scorer not available -- T8 pending]")
        return
    result = score_subject(pair=pair, brief=brief)
    priority = FUGUE_PRIORITY if result.genre_type == "fugue" else INVENTION_PRIORITY
    field_map: dict[str, float] = {
        "stretto_viability":    result.stretto_viability,
        "inversion_consonance": result.inversion_consonance,
        "tonal_answer_compat":  result.tonal_answer_compat,
        "harmonic_clarity":     result.tonal_answer_compat,
        "cell_independence":    result.cell_independence,
        "melodic_quality":      result.melodic_quality,
        "cell_sequenceability": result.cell_sequenceability,
    }
    print(f"  genre_type: {result.genre_type}")
    print(f"  {'Rank':<5}  {'Component':<24}  {'Score':>6}  {'Weight':>7}")
    print(f"  {'----':<5}  {'---------':<24}  {'-----':>6}  {'------':>7}")
    for rank, (name, weight) in enumerate(priority, start=1):
        value = field_map.get(name, 0.0)
        print(f"  {rank:<5}  {name:<24}  {value:>6.3f}  {weight:>7.2f}")
    print(f"  {'':35}  {result.overall:>6.3f}  (overall)")


def _print_stats(pair: GeneratedSubjectPair, brief: ResolvedBrief, seed: int) -> None:
    """Print the full per-subject report."""
    _print_header(pair=pair, brief=brief, seed=seed)
    print("")
    _print_viability(pair=pair, brief=brief)
    print("")
    _print_episode_capacity(pair=pair, brief=brief)
    print("")
    _print_score(pair=pair, brief=brief)
    print("")
    _print_zone_summary(pair=pair, brief=brief)


def _print_viability(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> None:
    """Print the contrapuntal viability grid (treatments x canonical keys)."""
    print("Contrapuntal Viability")
    if not _CHECKER_AVAILABLE:
        print("  [subject_checker not available -- T8 pending]")
        return
    subject_pair = _to_subject_pair(pair=pair, brief=brief)
    validity_map = check_pair(pair=subject_pair, keys=CANONICAL_KEYS)
    rows: list[tuple[str, str, Fraction | None]] = [
        ("statement", "statement", None),
        ("inversion", "inversion", None),
    ]
    for offset, _ in subject_pair.stretto_offsets:
        rows.append((f"stretto@{offset}", "stretto", offset))
    indent = "  "
    header_pad = " " * VIABILITY_LABEL_WIDTH
    key_hdrs = "".join(k.center(VIABILITY_COL_WIDTH) for k in CANONICAL_KEYS)
    print(f"{indent}{header_pad}{key_hdrs}")
    for label, treatment, stretto_offset in rows:
        cells: list[str] = []
        for key in CANONICAL_KEYS:
            cell_faults = [
                f for f in validity_map.faults
                if f.treatment == treatment
                and f.key == key
                and f.stretto_offset == stretto_offset
            ]
            cells.append(_fault_cell(faults_for_cell=cell_faults).ljust(VIABILITY_COL_WIDTH))
        print(f"{indent}{label.ljust(VIABILITY_LABEL_WIDTH)}{''.join(cells)}")


def _print_zone_summary(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> None:
    """Print zone note counts, durations, stretto offset, answer type, codetta."""
    print("Zone Summary")
    z = pair.zones
    d = pair.subject_durations
    kop = _zone_duration(durations=d, start=0,              end=z.kopfmotiv_end)
    fsp = _zone_duration(durations=d, start=z.kopfmotiv_end,    end=z.fortspinnung_end)
    kad = _zone_duration(durations=d, start=z.fortspinnung_end, end=z.kadenz_end)
    kop_n = z.kopfmotiv_end
    fsp_n = z.fortspinnung_end - z.kopfmotiv_end
    kad_n = z.kadenz_end - z.fortspinnung_end
    print(f"  Kopfmotiv:    {kop_n} notes   total={kop}")
    print(f"  Fortspinnung: {fsp_n} notes   total={fsp}")
    print(f"  Kadenz:       {kad_n} notes   total={kad}")
    if z.codetta_end is not None:
        cod = _zone_duration(durations=d, start=z.kadenz_end, end=z.codetta_end)
        cod_n = z.codetta_end - z.kadenz_end
        print(f"  Codetta:      {cod_n} notes   total={cod}")
    else:
        print("  Codetta:      absent")
    km_off: Fraction = sum(
        pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0),
    )
    print(f"  Stretto offset: {km_off}")
    print(f"  Answer type:    {pair.answer_type}")

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Generate N subjects and print a viability report for each."""
    parser = argparse.ArgumentParser(description="Subject viability stats")
    parser.add_argument("--affect", default="Freude",    help="Affect name (default: Freude)")
    parser.add_argument("--genre",  default="invention", help="Genre (default: invention)")
    parser.add_argument("--n",      type=int, default=5, help="Subjects to generate (default: 5)")
    parser.add_argument("--seed",   type=int, default=0, help="Base seed (default: 0)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    for i in range(args.n):
        seed = args.seed + i
        if i > 0:
            _print_rule()
        brief = resolve(
            genres_dir=GENRES_DIR,
            affects_dir=AFFECTS_DIR,
            brief={"genre": args.genre, "affect": args.affect, "seed": seed},
        )
        try:
            pair = generate(brief=brief)
        except RuntimeError as err:
            print(f"seed={seed}: generate failed: {err}")
            continue
        _print_stats(pair=pair, brief=brief, seed=seed)


if __name__ == "__main__":
    main()
