"""LAYER 1 of the VM round-trip: the structural ledger, forked (T5a, S10.3).

`roundtrip.py` is calibrated to the proof `grammar_executor` -- one key, 4/4, two voices, at
probability 1.0. **Four of its predicates false-fail on the real device-schedule surface**, so
running it against a VM render would report a broken round trip that is really a mis-calibrated
gate. Each fork below ships a fixture the OLD predicate fails and the new one passes.

    1. ROOT MOTION.  Stock requires a strict `== 7`. The `_FIFTHS_CYCLE` is DIATONIC and
       contains a diminished fifth of 6 semitones, so a correct cycle fails. Accept {6, 7}.
    2. F.SCALE LOCATION.  Stock looks for >= 10 stepwise sixteenths in the CLOSE. The v1 close
       is a template stamp (S5.5/S7.5) and never emits them. The check moves to the bars where
       the realizer actually emits `F.scale`; **given none, it REFUSES rather than testing the
       close**, because a predicate aimed at the wrong bars is not a weaker check, it is a
       wrong one.
    3. VOICE SELECTION.  Stock hardcodes `track1 = bass, track0 = soprano`. A carrier-swap span
       inverts them, so the root would be read off the running voice. The bass is identified by
       REGISTER per bar -- the lowest-sounding voice -- which is what "bass" means and which
       survives the swap. (S10.3 names `span_frame._line_roles` as the authority; `analysis/`
       may not import the engine (A009), so the role crosses as DATA: pass `lead_roles` when
       the caller has them, else register decides.)

       **LAYER 1 uses REGISTER; LAYER 2 must use the PRESCRIBED role.** `recover(path)` takes
       a path and nothing else, deliberately -- that is what makes a structural ledger
       runnable on ANY `.note`, Bach's included, and threading a plan in would end it.
       `analysis/proof/corpus_check.py` resolves voice the same way for the same reason
       ("VOICE IS ASSIGNED BY REGISTER ... Voice 0 is the higher-sounding actuator").
       **The cost, named here because it otherwise falls between the two layers: register
       cannot catch a realizer that seated the runner BELOW the holder against the plan.**
       Those notes are self-consistent and this ledger would pass them. Catching that is
       LAYER 2's, where the prescription is present by construction.
    4. METRIC CONSONANCE.  Stock tests the soprano's strong-beat pcs against the set of pcs the
       soprano itself sounds in that bar -- **near-tautological**: a bar is consonant with
       itself unless a strong beat carries a pc no weak beat does. Test them against the
       BASS-ROOTED triad instead, matching `detect_rules.R.metricConsonance`. This is the fork
       that matters most: a tautological predicate is a gate that passes without checking.

**S3.1 governs.** A predicate outside its competence returns `checked=False` and the verdict
REFUSES; it never silently passes. `Verdict.holds` requires every element to have been checked
AND to hold, so an unchecked ledger can never read as a green one.

**What this is not.** It does not judge musical value -- `roundtrip.py` says so in its own
opening and it is just as true here. And a perfect loop round-trips perfectly: sixteen identical
bars recover every element. Boredom is `piece_boredom`'s instrument, never this one.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from common.constants import PITCH_CLASS_NAMES

_STRONG16: tuple[int, ...] = (0, 4, 8, 12)   # the four quarter-beats within a 16-slot bar
_RUNS_MIN: int = 8                           # onsets/bar that make a voice the RUNNING one
_HOLDS_MAX: int = 2                          # onsets/bar that make a voice the HOLDING one
_SCALE_STEPS_MIN: int = 10                   # stepwise intervals that make a span a scale
# FORK 1: the diatonic cycle's fifths are perfect (7) OR diminished (6). The stock `== 7`
# rejects the diminished fifth every diatonic descending-fifths cycle must contain.
_DESCENDING_FIFTHS: frozenset[int] = frozenset({6, 7})
_MAJOR_THIRD: int = 4
_PERFECT_FIFTH: int = 7
_STEP_MAX: int = 2                           # a step is a semitone or a tone
_LEAP_MIN: int = 3                           # a leap is a minor third or wider
_PC: int = 12


@dataclass(frozen=True)
class Recovery:
    """One recovered element. `checked=False` is a REFUSAL, never a pass (S3.1)."""
    element: str
    holds: bool
    evidence: str
    checked: bool = True


@dataclass(frozen=True)
class Verdict:
    """The whole round trip. `holds` requires every element CHECKED and holding."""
    recoveries: tuple[Recovery, ...]

    @property
    def holds(self) -> bool:
        return bool(self.recoveries) and all(r.checked and r.holds for r in self.recoveries)

    @property
    def broken(self) -> tuple[str, ...]:
        return tuple(r.element for r in self.recoveries if r.checked and not r.holds)

    @property
    def unchecked(self) -> tuple[str, ...]:
        return tuple(r.element for r in self.recoveries if not r.checked)


Bars = dict[int, dict[int, list[int]]]


def read_note(path: str) -> Bars:
    """`{bar: {track: [midi, ...]}}` from a raw `.note`, in onset order.

    Unchanged from the stock reader and deliberately so: compose already writes exactly this
    file, which is why LAYER 1 needs no ingest module of its own.
    """
    bars: dict[int, dict[int, list[tuple[float, int]]]] = defaultdict(
        lambda: defaultdict(list))
    for line in open(path, encoding="utf-8").read().splitlines()[1:]:
        fields = line.split(",")
        if len(fields) < 5:
            continue
        bars[int(fields[4])][int(fields[3])].append((float(fields[0]), int(fields[1])))
    for tracks in bars.values():
        for onsets in tracks.values():
            onsets.sort()
    return {bar: {tr: [m for _o, m in v] for tr, v in tracks.items()}
            for bar, tracks in bars.items()}


def bass_track(bar_tracks: dict[int, list[int]]) -> int:
    """FORK 3: the bass is the LOWEST-sounding voice of this bar, not a fixed track index.

    A carrier-swap span puts the runner below the holder, so a hardcoded `track1 = bass`
    reads the root off the running figure. Register is what "bass" means, and it survives
    the swap without the executor having to tell us.
    """
    assert bar_tracks, "bass_track: a bar with no voices has no bass"
    return min(bar_tracks, key=lambda tr: min(bar_tracks[tr]) if bar_tracks[tr] else _PC * 99)


def _roots(bars: Bars) -> dict[int, int]:
    """Each bar's root pitch class: the first note of its bass voice (fork 3)."""
    return {b: bars[b][bass_track(bars[b])][0] % _PC for b in bars}


def _intervals(midis: list[int]) -> list[int]:
    return [abs(b - a) for a, b in zip(midis, midis[1:])]


def _schedule(bars: Bars, root: dict[int, int], last: int) -> list[Recovery]:
    """D.sequence root motion and the D.close cadence."""
    # FORK 1: {6, 7}, not a strict 7.
    deltas = [(root[b] - root[b + 1]) % _PC for b in range(1, last - 2)]
    descends = bool(deltas) and all(d in _DESCENDING_FIFTHS for d in deltas)
    tonic = root[last]
    closes = root[last - 1] == (tonic + _PERFECT_FIFTH) % _PC and root[last] == tonic
    upper = [tr for tr in bars[last - 1] if tr != bass_track(bars[last - 1])]
    chord_pcs = {m % _PC for tr in upper for m in bars[last - 1][tr]}
    raised = (root[last - 1] + _MAJOR_THIRD) % _PC in chord_pcs
    return [
        Recovery(f"D.sequence.down (roots descend a diatonic 5th, bars 1..{last - 2})",
                 descends, " ".join(PITCH_CLASS_NAMES[root[b]] for b in range(1, last - 1))
                 or "no sequence bars"),
        Recovery(f"D.close (V->i cadence, bars {last - 1}-{last})", closes,
                 f"{PITCH_CLASS_NAMES[root[last - 1]]}->{PITCH_CLASS_NAMES[root[last]]}"),
        Recovery("  raised leading tone at V", raised,
                 f"3rd of {PITCH_CLASS_NAMES[root[last - 1]]} present"),
    ]


def _figures(bars: Bars, last: int, scale_bars: "tuple[int, ...] | None") -> list[Recovery]:
    """F.arpeggio in the sequence bars; F.scale only where the realizer emits it (fork 2)."""
    def runner(bar: int) -> list[int]:
        tracks = bars[bar]
        return max(tracks.values(), key=len) if tracks else []

    def leaps(bar: int) -> bool:
        ivs = _intervals(runner(bar))
        return sum(1 for iv in ivs if iv >= _LEAP_MIN) > sum(1 for iv in ivs if iv <= _STEP_MAX)

    out = [Recovery("F.arpeggio (leaps dominate in sequence bars)",
                    all(leaps(b) for b in range(1, last - 1)), "chord-tone leaps")]
    # FORK 2: the v1 close is a TEMPLATE STAMP and never emits >= 10 stepwise sixteenths, so
    # the stock close-located check false-fails. With no scale span named, REFUSE.
    if not scale_bars:
        out.append(Recovery(
            "F.scale (stepwise run where the realizer emits one)", False,
            "no scale-gather span named: the v1 close is a template stamp (S5.5/S7.5) and "
            "does not emit F.scale, so testing it there would fail a correct surface",
            checked=False))
        return out
    steps = sum(1 for b in scale_bars for iv in _intervals(runner(b))
                if 1 <= iv <= _STEP_MAX)
    out.append(Recovery(
        f"F.scale (stepwise run in bars {list(scale_bars)})", steps >= _SCALE_STEPS_MIN,
        f"{steps} stepwise intervals"))
    return out


def _rules(bars: Bars, root: dict[int, int]) -> list[Recovery]:
    """R.metricConsonance against the BASS-ROOTED chord (fork 4), and R.roleBraid."""
    consonant = True
    for bar, tracks in bars.items():
        bass = bass_track(tracks)
        # FORK 4: the triad ROOTED ON THE BASS, not the pcs the runner happens to sound.
        triad = {root[bar], (root[bar] + _MAJOR_THIRD) % _PC,
                 (root[bar] + _PERFECT_FIFTH) % _PC,
                 (root[bar] + _MAJOR_THIRD - 1) % _PC}          # major or minor third
        run = max((v for tr, v in tracks.items() if tr != bass), key=len, default=[])
        for i in _STRONG16:
            if i < len(run) and run[i] % _PC not in triad:
                consonant = False
    braided = all(
        max(len(v) for v in tracks.values()) >= _RUNS_MIN
        and min(len(v) for v in tracks.values()) <= _HOLDS_MAX
        for tracks in bars.values() if len(tracks) > 1)
    first = min(bars)
    counts = sorted((len(v) for v in bars[first].values()), reverse=True)
    return [
        Recovery("R.metricConsonance (strong beats are tones of the BASS-ROOTED chord)",
                 consonant, "tested against the bass root, not the runner's own pcs"),
        Recovery("R.roleBraid (one voice runs, one holds)", braided,
                 f"~{counts[0]} vs {counts[-1]} per bar" if len(counts) > 1 else "one voice"),
    ]


def recover(path: str, *, scale_bars: "tuple[int, ...] | None" = None) -> Verdict:
    """Recover the schedule, figures and rules from a VM render's `.note`.

    `scale_bars` names the bars where the realizer was told to emit `F.scale`. Omitted, that
    element reports UNCHECKED rather than being tested against the templated close (fork 2).
    """
    bars = read_note(path)
    assert bars, f"{path}: no notes to recover a grammar from"
    last = max(bars)
    assert last >= 4, (
        f"{path}: {last} bar(s) is too short to carry a sequence AND a close, so the round "
        f"trip would pass vacuously. REFUSING rather than passing (S3.1).")
    root = _roots(bars)
    return Verdict(recoveries=tuple(
        _schedule(bars, root, last) + _figures(bars, last, scale_bars) + _rules(bars, root)))
