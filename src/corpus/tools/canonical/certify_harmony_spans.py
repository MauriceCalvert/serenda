"""The beat-windowed chord identifier's certify battery (harmonic_grammar_campaign.md 5.7).

Split from `certify_harmony` under M008; the seam is what the checks are ABOUT -- these gate
the SPANS the section-5.7 identifier writes (their beat alignment, their coalescing, their
dyad residue, the BWV 846/1 calibration, and the withheld coverage), while `certify_harmony`
gates the harmonic READING (home anchor, leading tone, final cadence).

THESE CHECKS FAIL AGAINST A PRE-5.7 tHarmony BY DESIGN (E007: each ships the fixture it must
reject, and the reject fixture for four of them IS the retired build -- median span one
sixteenth, 8.37 spans/bar on BWV 846/1, 43.6% of rows on the bare-dyad 0.667 signature,
nothing withheld). A DB interpreted by the old pass does not certify under this gate; re-run
`canonical_interpret` over it.

The beat floor and the root coalescence govern the IDENTIFIER, so they read only its rows: a
movement whose harmony is TRANSCRIBED from an expert score (method `dcml`, dcml_programme.md S2,
ruling R3) names chords where the annotator heard them -- a passing chord inside a beat, an
inversion change on one root -- and neither is the defect these gates exist to catch.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from corpus.tools.canonical.certify_types import INTERPRETATION_INVARIANT, Violation
from corpus.tools.canonical.decorate_rows import movement_metre
from corpus.tools.canonical.interpret_read import notes
from corpus.tools.canonical.interpret_score_labels import METHOD as SCORE_METHOD
from corpus.tools.canonical.interpret_windows import beat_windows
from corpus.tools.canonical.quantise_rebar import bar_and_beat

# BWV 846/1 is the calibration that removes all argument: 35 bars whose harmony every edition
# reads as ONE chord per bar (campaign section 5.6). The ceiling leaves room for an honest
# second chord in a bar, never for the retired 8.37.
_BWV846_SPANS_PER_BAR_MAX = 1.3
# Bars 1-12, the piece's actual harmony as (root_pc, quality), each at confidence 1.0.
# Bar 12 reads E DIMINISHED, not the section 5.7 simulation's Edim7 (campaign section 5.8):
# the bar's full-sonority beats hold {C#,E,G,A#}, and a diminished seventh is SYMMETRIC --
# all four roots tie at exactly 1.0, so those windows are withheld and absorbed, and only
# the unambiguous E-triad beats (1.0 against a 0.75 rival) may vote. The simulation's
# seventh was the absorbed windows voting -- the same mechanism that flipped a C-major run
# to C minor in the adversarial-pass fixture.
_BWV846_OPENING: tuple[tuple[int, str], ...] = (
    (0, "major"), (2, "minor7"), (7, "dom7"), (0, "major"), (9, "minor"), (2, "dom7"),
    (7, "major"), (0, "major7"), (9, "minor7"), (2, "dom7"), (7, "major"),
    (4, "diminished"))
# The bare-dyad signature: a span whose whole evidence is two pitch classes of a triad scores
# exactly 2/3. The retired scorer left 43.6% of rows there (51.2% on preludes); the windowed
# identifier merges dyad instants into spans whose third sounds somewhere, so the residue is
# gated low (measured 3.5% on the 2026-08-04 pass).
_DYAD_SHARE_MAX = 0.10
# A share needs a denominator before it is evidence: the 12-window test fixture legitimately
# reads mostly dyads and mostly silence, and gating it would gate the fixture's SIZE, not the
# identifier. Both statistical gates arm at one thousand observations -- orders below the
# corpus (about 325k windows, 162k spans) and far above any fixture.
_EVIDENCE_MIN = 1000
# The withholding band (campaign section 5.7's sixth check): the identifier may not buy its
# segmentation number with silence, so the silence is gated too. The band is CORPUS-WIDE and
# the per-movement shares are reported beside it, because the per-movement tail is honest
# music rather than a defect: the 2026-08-04 calibration read the corpus at 25.7% uncovered
# (mass-weighted, this check's own arithmetic; 28.0% by window count) with per-movement
# p50 22.8% / p90 46.2% / p99 84.1%, and the 100% movements are the four tiny BWV 1087 canons
# and the monophonic BWV 1002 Double -- a solo line whose beats genuinely name no chord. A
# ceiling under 100% per movement would fail honest repertoire; the corpus ceiling at 0.35
# still catches any build that buys segmentation with silence at scale.
_WITHHELD_CORPUS_MAX = 0.35
_SPAN_EPS = 1e-6


def check_chord_spans(conn: sqlite3.Connection) -> list[Violation]:
    """The four violation-only span gates, one call for the invariant-14 aggregator."""
    return (_check_span_beat_floor(conn) + _check_root_runs_coalesced(conn)
            + _check_dyad_signature_share(conn) + _check_bwv846_calibration(conn))


def _check_span_beat_floor(conn: sqlite3.Connection) -> list[Violation]:
    """No chord span is shorter than one notated beat of its movement's metre.

    The retired segmenter's median span was one SIXTEENTH (93.2% under a quarter) because a
    passing tone flipping a memoryless argmax opened a new span. The windowed identifier
    builds spans from whole beat windows, so a sub-beat span can only mean the window grid
    was bypassed."""
    found = []
    for movement, shortest, spans in conn.execute(
            "SELECT movement, MIN(span), COUNT(*) FROM tHarmony WHERE method <> ? GROUP BY movement",
            (SCORE_METHOD,)):
        metre = movement_metre(conn, int(movement))
        if not metre.usable:
            found.append(Violation(invariant=INTERPRETATION_INVARIANT,
                                   subject=f"movement {movement}", message=(
                f"carries {spans} harmony spans but its metre map is unusable "
                f"({metre.reason}). Harmony is beat-windowed, so a movement whose beat the "
                f"corpus refused cannot carry a chord span -- the withholding cascade was "
                f"bypassed")))
            continue
        beat = float(min(Fraction(1, seg.den) for seg in metre.segments))
        if float(shortest) < beat - _SPAN_EPS:
            found.append(Violation(invariant=INTERPRETATION_INVARIANT,
                                   subject=f"movement {movement}", message=(
                f"holds a chord span of {float(shortest)} whole notes against a shortest "
                f"notated beat of {beat}. A span is a run of whole beat windows; shorter "
                f"means the identifier's window grid was bypassed and the salami defect "
                f"(median span one sixteenth, campaign section 5.6) is back")))
    return found


def _check_root_runs_coalesced(conn: sqlite3.Connection) -> list[Violation]:
    """No two consecutive spans of a movement share a root -- and therefore no quality ever
    alternates inside a run of one root.

    The reject fixture is the section 5.7 first simulation, which read bar 2 of BWV 846/1 as
    `D dom7 / D minor7 / D dom7 / D minor7`: a same-root quality tie broken per window by
    template iteration order. Roots coalesce BEFORE the quality is decided (element 4), so
    adjacent same-root rows cannot exist in an honest build."""
    found = []
    for movement, pairs in conn.execute(
            "SELECT movement, COUNT(*) FROM (SELECT movement, root_pc, LAG(root_pc) OVER "
            "(PARTITION BY movement ORDER BY onset) AS prev FROM tHarmony WHERE method <> ?) "
            "WHERE root_pc = prev GROUP BY movement", (SCORE_METHOD,)):
        found.append(Violation(invariant=INTERPRETATION_INVARIANT,
                               subject=f"movement {movement}", message=(
            f"holds {pairs} adjacent chord-span pair(s) sharing one root. Spans coalesce on "
            f"ROOT with the quality decided once over the run (campaign section 5.7, element "
            f"4); adjacent same-root rows are the un-coalesced state whose quality alternated "
            f"by template order -- `D dom7 / D minor7 / D dom7 / D minor7` in the rejected "
            f"first simulation")))
    return found


def _check_dyad_signature_share(conn: sqlite3.Connection) -> list[Violation]:
    """Spans resting on the bare-dyad signature (confidence exactly 2/3) stay rare.

    The retired scorer put 43.6% of all rows (51.2% of prelude rows) at fit exactly 0.667 --
    every chord inferred from two pitch classes of a triad, tie-broken by iteration order.
    Beat windows merge those instants into spans whose third sounds somewhere, so the residue
    is gated below 10% -- corpus-wide, once there is a corpus to measure (the evidence floor
    keeps a 1-row fixture from reading as 100% dyadic)."""
    total, dyadic = conn.execute(
        "SELECT COUNT(*), COUNT(*) FILTER (WHERE confidence BETWEEN 0.6665 AND 0.6675) "
        "FROM tHarmony").fetchone()
    if int(total) < _EVIDENCE_MIN:
        return []
    share = int(dyadic) / int(total)
    if share < _DYAD_SHARE_MAX:
        return []
    return [Violation(invariant=INTERPRETATION_INVARIANT, subject="tHarmony", message=(
        f"rests {int(dyadic)} of {int(total)} spans ({share:.1%}) on the bare-dyad signature "
        f"(confidence exactly 0.667) against a ceiling of {_DYAD_SHARE_MAX:.0%}. That share "
        f"was 43.6% under the retired instantaneous scorer -- a chord per two-note sonority, "
        f"decided by template order (campaign section 5.6)"))]


def _check_bwv846_calibration(conn: sqlite3.Connection) -> list[Violation]:
    """BWV 846/1 reads about one chord per bar, and its opening reads the actual harmony.

    The calibration that removes all argument (campaign section 5.6): thirty-five bars whose
    harmony every edition reads identically. The retired build gave 8.37 spans/bar across 10
    roots and alternated qualities inside bars; both clauses reject it. Skipped when the DB
    does not carry the movement, and skipped when its 846/1 is shorter than the twelve
    calibration bars -- the synthetic certify fixture registers as BWV 846 ordinal 1 at three
    bars, and demanding the real prelude's opening of it would fail every fixture corpus
    (caught by the 2026-08-04 adversarial pass)."""
    row = conn.execute(
        "SELECT ID FROM vMovement WHERE catalog = 'BWV' AND catalog_number = '846' "
        "AND ordinal = 1").fetchone()
    if row is None:
        return []
    movement = int(row[0])
    spans = [(float(onset), int(root), str(quality)) for onset, root, quality in conn.execute(
        "SELECT onset, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset",
        (movement,))]
    if not spans:
        return []                    # the whole-movement withholding cascade already reported
    last_bar = int(conn.execute(
        "SELECT MAX(n.bar) FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
        "WHERE a.movement = ?", (movement,)).fetchone()[0])
    if last_bar < len(_BWV846_OPENING):
        return []                    # not the prelude: a synthetic corpus wearing its number
    metre = movement_metre(conn, movement)
    assert metre.usable, f"BWV 846/1 (movement {movement}) carries harmony but no usable metre"
    bars = [bar_and_beat(offset=Fraction(onset), metre=metre)[0] for onset, _, _ in spans]
    found = []
    per_bar = len(spans) / last_bar
    if per_bar > _BWV846_SPANS_PER_BAR_MAX:
        found.append(Violation(invariant=INTERPRETATION_INVARIANT,
                               subject=f"movement {movement} (BWV 846/1)", message=(
            f"carries {len(spans)} chord spans over {last_bar} bars = {per_bar:.2f}/bar "
            f"against a ceiling of {_BWV846_SPANS_PER_BAR_MAX}. Every edition reads this "
            f"prelude at one chord per bar; the retired build read 8.37 (campaign section "
            f"5.6), and this movement is the calibration that removes all argument")))
    opening: dict[int, list[tuple[int, str]]] = {}
    for (onset, root, quality), bar in zip(spans, bars):
        if 1 <= bar <= len(_BWV846_OPENING):
            opening.setdefault(bar, []).append((root, quality))
    for bar, expected in enumerate(_BWV846_OPENING, start=1):
        got = opening.get(bar, [])
        if got != [expected]:
            found.append(Violation(invariant=INTERPRETATION_INVARIANT,
                                   subject=f"movement {movement} (BWV 846/1)", message=(
                f"reads bar {bar} as {got or 'nothing'} where the piece states "
                f"{expected} (root_pc, quality). Bars 1-12 are C, Dm7, G7, C, Am, D7, G, "
                f"Cmaj7, Am7, D7, G, Edim7 in every edition, and the section 5.7 simulation "
                f"reproduced them at confidence 1.0 -- a disagreement is the identifier "
                f"regressing, not the piece changing")))
    return found


def check_withholding_band(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    """The withheld share, computed per movement, reported, and banded (section 5.7's sixth
    check): the identifier may not buy its segmentation number with silence.

    The universe is every beat window intersecting a movement's sounding extent -- recomputed
    here through the SAME `beat_windows` the identifier used, so the gate and the pass cannot
    drift (A007). Covered mass is what tHarmony spans claim; the rest is withheld. The BAND is
    corpus-wide (the per-movement tail is honest music -- see the constant); the per-movement
    shares are the REPORT, worst movements named. Movements whose whole harmony layer was
    withheld (no key areas) are the cascade's business, not this band's."""
    shares: list[tuple[float, int, int]] = []          # (share, movement, windows)
    total_universe = 0.0
    total_covered = 0.0
    for (movement,) in conn.execute("SELECT DISTINCT movement FROM tKeyArea ORDER BY movement"):
        metre = movement_metre(conn, int(movement))
        if not metre.usable:
            continue                 # _check_span_beat_floor names any harmony rows it holds
        rows = notes(conn, int(movement))
        sound_lo = min(n.offset for n in rows)
        sound_hi = max(n.offset + n.duration for n in rows)
        windows = beat_windows(metre, sound_lo, sound_hi)
        universe = float(sum(hi - lo for lo, hi in windows))
        covered = float(conn.execute(
            "SELECT COALESCE(SUM(span), 0) FROM tHarmony WHERE movement = ?",
            (int(movement),)).fetchone()[0])
        shares.append((max(0.0, 1.0 - covered / universe), int(movement), len(windows)))
        total_universe += universe
        total_covered += covered
    if not shares:
        return [], []
    found = []
    corpus_share = max(0.0, 1.0 - total_covered / total_universe)
    armed = sum(w for _, _, w in shares) >= _EVIDENCE_MIN
    if armed and corpus_share > _WITHHELD_CORPUS_MAX:
        found.append(Violation(invariant=INTERPRETATION_INVARIANT, subject="tHarmony", message=(
            f"withholds {corpus_share:.1%} of the corpus beat-window universe against a "
            f"declared ceiling of {_WITHHELD_CORPUS_MAX:.0%} (honest reading 2026-08-04: "
            f"25.7%). A low spans-per-bar number bought by naming almost nothing is the "
            f"section 5.7 reject fixture -- the silence is gated with the segmentation")))
    ordered = sorted(share for share, _, _ in shares)
    worst = sorted(shares, reverse=True)[:3]

    def pct(q: float) -> str:
        return f"{ordered[min(len(ordered) - 1, int(q * len(ordered)))]:.1%}"

    return found, [
        f"harmony withholding: corpus {corpus_share:.1%} of the beat-window universe; per "
        f"movement p10 {pct(0.10)} / median {pct(0.50)} / p90 {pct(0.90)}; worst "
        + ", ".join(f"movement {m} {s:.1%}" for s, m, _ in worst)
        + ("" if armed else f"; band DISARMED below {_EVIDENCE_MIN} windows of evidence")]
