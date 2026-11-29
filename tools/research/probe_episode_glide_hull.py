"""Does the PLAN state the register an episode's material actually occupies? (#0515)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_episode_glide_hull.py <genre> <key>:<seed> ...

#0518 made the episode carrier's band ENDPOINTS plan-stated (`driver_spans.planned_stamp_pitches`)
and measured that the share of episode notes outside `EpisodeSpec.register` did not move: 21%
before and after. That share is #0515's, and this probe asks the question behind it -- IS there a
plan-time statement of where an episode's material sits, and how wide is it?

Three windows per episode-voice, all held against the same notes:

  * BAND -- `EpisodeSpec.register`, what the plan claims today (`episode_planner_register.
    _compute_register`, an arc interpolation over the tension curve). The control: it must
    reproduce the known 21%.
  * GLIDE HULL -- the convex hull of the centres `render_carrier_frame.interpolated_centre`
    can take over the episode, computed from the plan alone: the voice's planned arrival pitch and
    its planned departure pitch, each held inside the compass by the band's reach. The
    interpolation is monotone in the rep's position, so its image is exactly the closed interval
    between the two held endpoints -- which is why the HULL is statable at plan time even though
    the per-rep centre is not (rep onsets advance by what each rep's PATH realised,
    `episode_renderer`'s `cumulative_offset += rep_out.advance`).
  * HULL + REACH -- the same hull opened by R semitones each side, reported over a range of R so
    the reach the material needs is read off the data rather than assumed.

Mechanical only -- it reports where the notes are, never whether they belong there.
"""
# lawcheck: M008 a measurement script -- one function per statistic, one per column of the census
import statistics
import sys
from pathlib import Path
from fractions import Fraction

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from common.domain import EpisodeSpec, Note, Scoring
from driver import ComposeResult, compose
from driver_spans import (plan_spans, planned_pitches_before, planned_pitches_within,
                          planned_stamp_pitches)
from episode.render_carrier_frame import BAND_REACH_SEMITONES
from planner.episode_band_seats import episode_bands

_REACHES: tuple[int, ...] = tuple(range(0, 15))


def _held(*, pitch: int, compass: tuple[int, int]) -> int:
    """*pitch* held inside *compass* by the band's reach -- `interpolated_centre`'s own hold."""
    lo, hi = compass
    return min(max(pitch, lo + BAND_REACH_SEMITONES), hi - BAND_REACH_SEMITONES)


def _glide_hull(*, arrival: int | None, departure: int | None,
                compass: tuple[int, int]) -> tuple[int, int] | None:
    """The interval every rep's band centre lies in, or None when the voice touches neither seam.

    `interpolated_centre` reads *arrival* to *departure* by the rep's position and holds the
    result in the compass; a voice absent from one seam holds the other end. Interpolation is
    monotone and the hold is monotone, so the image is the interval between the held endpoints."""
    if arrival is None and departure is None:
        return None
    start: int = arrival if arrival is not None else departure
    end: int = departure if departure is not None else start
    a, b = _held(pitch=start, compass=compass), _held(pitch=end, compass=compass)
    return (min(a, b), max(a, b))


def _episode_notes(*, notes: list[Note], voice: int, start: Fraction,
                   end: Fraction) -> list[int]:
    """The pitches *voice* sounds inside [start, end)."""
    return [n.pitch for n in notes if n.voice == voice and start <= n.onset < end]


def _outside(*, pitches: list[int], window: tuple[int, int]) -> float:
    """The share of *pitches* below or above *window*."""
    low, high = window
    return sum(1 for p in pitches if p < low or p > high) / len(pitches)


def _seams(*, ep: EpisodeSpec, stamped, spans,
           bl: Fraction) -> tuple[dict[int, int], dict[int, int], Fraction, Fraction]:
    """(arrival, departure, ep_start, ep_end) for one episode -- `driver_pipeline.episode_seam_inputs`' own rule."""
    ep_start: Fraction = (ep.start_bar - 1) * bl + ep.start_offset
    ep_end: Fraction = (ep.start_bar - 1) * bl + ep.bars * bl
    nxt = next((s for s in spans
                if s.start == ep_end and not s.name.startswith("episode")), None)
    departure: dict[int, int] = ({} if nxt is None
                                 else planned_pitches_within(stamped, nxt.start, nxt.end))
    return planned_pitches_before(stamped, ep_start), departure, ep_start, ep_end


def _rows(*, genre: str, key: str, seed: int) -> list[dict]:
    """One row per episode-voice of one composed piece."""
    result: ComposeResult = compose({"genre": genre, "home_key": key, "seed": seed},
                                    output_dir=None, trace=False, humanise_profile=None)
    scoring: Scoring = result.scoring
    bl: Fraction = result.plan.bar_length
    spans = plan_spans(result.plan)
    stamped = planned_stamp_pitches(plan=result.plan, pair=result.pair, brief=result.brief,
                                    scoring=scoring)
    out: list[dict] = []
    for ep in sorted(result.plan.episodes, key=lambda e: e.start_bar):
        arrival, departure, ep_start, ep_end = _seams(ep=ep, stamped=stamped, spans=spans, bl=bl)
        for voice, band in sorted(ep.register.items()):
            inst = scoring.assignments[voice]
            hull = _glide_hull(arrival=arrival.get(voice), departure=departure.get(voice),
                               compass=(inst.sounding_low, inst.sounding_high))
            pitches = _episode_notes(notes=result.notes, voice=voice, start=ep_start, end=ep_end)
            if not pitches:
                continue
            out.append({"piece": f"{genre} {key}/{seed}", "bars": f"{ep.start_bar}+{ep.bars}",
                        "voice": voice, "band": band, "hull": hull, "pitches": pitches,
                        "span": (min(pitches), max(pitches)),
                        "dp": _dp_window(plan=result.plan, ep=ep, voice=voice, bl=bl),
                        "seats": episode_bands(episode=ep, scoring=scoring)[voice],
                        "seams": _seam_targets(plan=result.plan, ep=ep, voice=voice, bl=bl)})
    return out


def _target(*, plan, voice: int, bar: int, bl: Fraction) -> int | None:
    """The SEAT the solved script gives (voice, bar), or None where the genre has no script,
    the bar is off the piece, or the voice is tacet there."""
    script = plan.register_script
    if script is None or voice not in script.bars or not 1 <= bar <= len(script.bars[voice]):
        return None
    window = script.window(voice=voice, bar=bar, bar_length=bl, onset=(bar - 1) * bl)
    return None if window is None else window.target


def _seam_targets(*, plan, ep: EpisodeSpec, voice: int,
                  bl: Fraction) -> tuple[tuple[int | None, int | None], ...]:
    """((outside, inside), ...) seat pairs at the episode's OPENING and CLOSING boundaries.

    `plan_invariants_register._reach` compares `abs(after.target - before.target)` across a bar
    boundary against the M4 bound, so these are exactly the two numbers a reach row is built
    from for this episode."""
    last: int = ep.start_bar + ep.bars - 1
    return (
        (_target(plan=plan, voice=voice, bar=ep.start_bar - 1, bl=bl),
         _target(plan=plan, voice=voice, bar=ep.start_bar, bl=bl)),
        (_target(plan=plan, voice=voice, bar=last + 1, bl=bl),
         _target(plan=plan, voice=voice, bar=last, bl=bl)),
    )


def _dp_window(*, plan, ep: EpisodeSpec, voice: int, bl: Fraction) -> tuple[int, int] | None:
    """The hull of the register DP's OWN per-bar windows over the episode, or None when the
    genre declares no `register_slice` (the script covers only invention and the preludes).

    This is the window `register_script_costs._episode_span` claims -- #0515's named scope -- as
    the solved script states it, so it carries the DP's CHOSEN seat and not merely the candidate
    set. `window()` is passed the bar's own onset because an episode bar may carry an event."""
    script = plan.register_script
    if script is None or voice not in script.bars:
        return None
    wins = [script.window(voice=voice, bar=bar, bar_length=bl, onset=(bar - 1) * bl)
            for bar in range(ep.start_bar, ep.start_bar + ep.bars)]
    live = [w for w in wins if w is not None]
    return (min(w.lo for w in live), max(w.hi for w in live)) if live else None


def _widened(*, rows: list[dict], which: str, reach: int) -> tuple[float, float]:
    """(median width, mean share outside) for *which* window opened by *reach* each side."""
    wins = [(r[which][0] - reach, r[which][1] + reach) for r in rows]
    shares = [_outside(pitches=r["pitches"], window=w) for r, w in zip(rows, wins)]
    return statistics.median(w[1] - w[0] for w in wins), 100 * statistics.mean(shares)


def _pick(*, seats: tuple[tuple[int, int, int], ...], home: float) -> tuple[int, int]:
    """The (lo, hi) of the chord-root seat nearest *home* -- what the DP's node cost picks when
    its edges are slack, so it is the seat the home ALONE determines."""
    root, lo, hi = min(seats, key=lambda s: abs(s[0] - home))
    return (lo, hi)


def _lattice(*, rows: list[dict]) -> None:
    """What the root-seat lattice permits: the seat a GLIDE-centred home picks, against the
    seat today's frame home picks, against the best any candidate could do.

    The DP's episode candidates are one per tonic octave, so they are 12 semitones apart while
    the window is 12 wide. The best-achievable column is the CEILING on any re-anchoring: if the
    glide-picked seat already reaches it, moving the home is the whole fix; if the ceiling itself
    sits above the band's share, the lattice is the bound and no home helps."""
    width: float = statistics.median(r["seats"][0][2] - r["seats"][0][1] for r in rows)
    print(f"  {'seat chosen by':<26} {'median width':>12} {'notes outside':>14}")
    today = [_outside(pitches=r["pitches"], window=r["dp"]) for r in rows]
    glide = [_outside(pitches=r["pitches"],
                      window=_pick(seats=r["seats"], home=_centre(r["hull"]))) for r in rows]
    best = [min(_outside(pitches=r["pitches"], window=(lo, hi)) for _root, lo, hi in r["seats"])
            for r in rows]
    banded = [_outside(pitches=r["pitches"],
                       window=_pick(seats=r["seats"], home=_centre(r["band"]))) for r in rows]
    for name, shares in (("today (the DP's own)", today), ("a BAND-centred home", banded),
                         ("a glide-centred home", glide), ("the BEST candidate", best)):
        print(f"  {name:<26} {width:>12.0f} {100 * statistics.mean(shares):>13.0f}%")
    print(f"  candidates per episode-voice: median "
          f"{statistics.median(len(r['seats']) for r in rows):.0f}")
    # Integrity check on the row above: `assemble_script` fills each span's bars in order, so an
    # ENTRY span overlapping an episode's bars would overwrite it and the `dp` hull would be the
    # entry's line window, not the episode's. An episode window is the band's width at a root
    # seat, so a width mismatch is exactly that contamination.
    dirty: int = sum(1 for r in rows
                     if r["dp"][1] - r["dp"][0] != r["seats"][0][2] - r["seats"][0][1])
    print(f"  rows whose DP hull is NOT the episode span's own width "
          f"(an overlapping span overwrote it): {dirty} of {len(rows)}")


_M4_SEQUENCE_WALK_REACH: int = 10


def _seam_census(*, rows: list[dict]) -> None:
    """What the SHARED SEAT SPACE buys, priced at the ledger rows it exists to make meaningful.

    `plan_invariants_register._reach` compares `abs(after.target - before.target)`. Today both
    span kinds state that target as a chord ROOT. Stating the episode's at the BAND's own centre
    instead -- the window that measures 20% outside rather than 40% -- moves the episode's target
    off the lattice its neighbours are on, so the difference across the seam picks up the band's
    offset from the root and reads as a register move nobody made. `entry_line_seats` records the
    MIRROR of this experiment (the entry stated in the episode's convention: four spurious
    `reach 12 > 10` rows on invention C/1000); this is the direction #0515 would take."""
    today: int = 0
    banded: int = 0
    seams: int = 0
    for r in rows:
        band_seat: int = round(_centre(r["band"]))
        for outside, inside in r["seams"]:
            if outside is None or inside is None:
                continue
            seams += 1
            today += abs(inside - outside) > _M4_SEQUENCE_WALK_REACH
            banded += abs(band_seat - outside) > _M4_SEQUENCE_WALK_REACH
    print(f"\nledger REACH rows at an episode boundary, over {seams} provable seams "
          f"(bound {_M4_SEQUENCE_WALK_REACH}):")
    print(f"  episode seat stated as a chord ROOT (today):   {today} rows over bound")
    print(f"  episode seat stated at the BAND's own centre:  {banded} rows over bound")


def _centre(window: tuple[int, int]) -> float:
    """A window's midpoint."""
    return (window[0] + window[1]) / 2


def _anchors(*, rows: list[dict]) -> None:
    """How far each window's CENTRE sits from the centre the material actually occupies.

    The width question and the ANCHOR question are separate, and this is the second one: a
    window can be the right size and in the wrong place. The material's own centre is the
    midpoint of what the voice sounded over the episode."""
    print(f"  {'window':<26} {'median |centre - material|':>28}  mean")
    for which in ("band", "dp", "hull"):
        off = [abs(_centre(r[which]) - _centre(r["span"])) for r in rows]
        print(f"  {which:<26} {statistics.median(off):>28.1f}  {statistics.mean(off):.1f}")


def _report(rows: list[dict]) -> None:
    """Print both windows' widths and overflow shares, each opened over the same reaches.

    The band is widened TOO, which is the control that separates a better-PLACED window from a
    merely wider one: if the hull only wins because it is broader, the band reaches the same
    share at the same width."""
    stated = [r for r in rows if r["hull"] is not None]
    print(f"episode-voices: {len(rows)}; the plan states a glide hull for {len(stated)} "
          f"({100 * len(stated) / len(rows):.0f}%), none for {len(rows) - len(stated)}")
    print(f"{'reach':>6}  {'BAND width':>10} {'outside':>8}   {'HULL width':>10} {'outside':>8}")
    for reach in _REACHES:
        bw, bs = _widened(rows=rows, which="band", reach=reach)
        hw, hs = _widened(rows=stated, which="hull", reach=reach)
        print(f"{reach:>6}  {bw:>10.0f} {bs:>7.0f}%   {hw:>10.0f} {hs:>7.0f}%")
    dp = [r for r in stated if r["dp"] is not None]
    if dp:
        dw, ds = _widened(rows=dp, which="dp", reach=0)
        print(f"\nthe register DP's OWN window (_episode_span, #0515's scope), {len(dp)} rows: "
              f"width {dw:.0f}, {ds:.0f}% outside")
        _lattice(rows=dp)
        _anchors(rows=dp)
        _seam_census(rows=dp)
    realised = [r["span"][1] - r["span"][0] for r in stated]
    hulls = [r["hull"][1] - r["hull"][0] for r in stated]
    print(f"\nmedian REALISED span of an episode-voice: {statistics.median(realised):.0f} semitones, "
          f"against a median GLIDE width of {statistics.median(hulls):.0f}")
    below = [max(r["hull"][0] - r["span"][0], 0) for r in stated]
    above = [max(r["span"][1] - r["hull"][1], 0) for r in stated]
    print(f"overshoot BELOW the hull: median {statistics.median(below):.0f}, "
          f"mean {statistics.mean(below):.1f}, max {max(below)}")
    print(f"overshoot ABOVE the hull: median {statistics.median(above):.0f}, "
          f"mean {statistics.mean(above):.1f}, max {max(above)}")
    flat: int = sum(1 for r in stated if r["hull"][1] - r["hull"][0] <= 2)
    print(f"glides 2 semitones wide or less (the seams state no travel): {flat} of {len(stated)}")
    over = [max(b, a) for b, a in zip(below, above)]
    print(f"median overshoot past the bare hull: {statistics.median(over):.0f}, "
          f"mean {statistics.mean(over):.1f}, max {max(over)}")
    worst = max(stated, key=lambda r: max(r["hull"][0] - r["span"][0],
                                          r["span"][1] - r["hull"][1], 0))
    print(f"worst: {worst['piece']} ep {worst['bars']} v{worst['voice']} "
          f"hull {worst['hull']} realised {worst['span']}")


def main(argv: list[str]) -> int:
    """probe_episode_glide_hull.py <genre> <key>:<seed> [<key>:<seed> ...]"""
    assert len(argv) >= 3, "usage: probe_episode_glide_hull.py <genre> <key>:<seed> ..."
    rows: list[dict] = []
    for piece in argv[2:]:
        key, _, seed = piece.partition(":")
        assert seed, f"{piece!r} is not <key>:<seed>"
        rows.extend(_rows(genre=argv[1], key=key, seed=int(seed)))
    for row in rows:
        print(f"  {row['piece']:<20} ep {row['bars']:<7} v{row['voice']} "
              f"band {row['band']} hull {row['hull']} realised {row['span']}")
    _report(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
