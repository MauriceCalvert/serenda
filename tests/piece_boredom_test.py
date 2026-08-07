"""Fixtures for the boredom dashboard (T0b).

Every checker here ships something it must REJECT (E007): a refusal that must fire, a
band that must not form from two samples, a verdict that must not be taken over nothing.
The rule under test throughout is `vm_implementation.md` S3.1 -- **a gate that cannot
check must REFUSE, never pass** -- so the fixtures that matter most are the ones proving
`Unchecked` is not quietly treated as a score.
"""
from __future__ import annotations

from analysis.io.corpus_reader import Row, pitch_name
from analysis.piece.piece_boredom import (
    MIN_BARS,
    Profile,
    Unchecked,
    ambitus_spread,
    bass_change,
    figure_mix_refusal,
    harmonic_change,
    profile,
    recurrence_histogram,
)
from analysis.piece.piece_dashboard import SCORED, Band, band, bands, verdict
from analysis.piece.piece_mutants import BAR_LEN, MUTANTS
from analysis.piece.piece_profile import grid_unit
from analysis.piece.piece_recurrence import Recall

_GRID = 0.0625


def _rows(bars: int, *, per_bar: int = 8, track: str = "v0") -> list[Row]:
    """A plain ascending run, `per_bar` notes a bar on the semiquaver lattice."""
    out: list[Row] = []
    for b in range(1, bars + 1):
        for i in range(per_bar):
            # lawcheck: L028 bar index -> whole notes via BAR_LEN, slot -> whole notes via
            # _GRID; both operands are already whole-note units, and midi is a pitch count.
            offset = (b - 1) * BAR_LEN + i * _GRID
            midi = 60 + (i % 12)
            out.append(Row(offset=offset, midi=midi, duration=_GRID, track=track,
                           bar=b, beat=1.0, pitch=pitch_name(midi)))
    return out


def _profile(rows: list[Row]) -> "Profile | Unchecked":
    return profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))


class CheckRefusals:
    def check_too_few_bars_refuses_rather_than_scoring(self) -> None:
        """REJECT fixture: a piece below MIN_BARS must not come back with numbers."""
        got = _profile(_rows(MIN_BARS - 1))
        assert isinstance(got, Unchecked), (
            f"a {MIN_BARS - 1}-bar piece must REFUSE, not score -- got {got!r}")
        assert "MIN_BARS" in got.reason, got.reason

    def check_too_few_notes_refuses(self) -> None:
        """REJECT fixture: below MIN_NOTES a bar's shape matches too much to mean anything."""
        got = profile(_rows(1, per_bar=2), bar_len=BAR_LEN, grid=_GRID)
        assert isinstance(got, Unchecked), f"a 2-note piece must REFUSE -- got {got!r}"

    def check_ambitus_refuses_with_one_window(self) -> None:
        """A spread over a single phrase window is not a spread."""
        got = ambitus_spread(_rows(2), bar_len=BAR_LEN)
        assert isinstance(got, Unchecked), f"one window must REFUSE -- got {got!r}"

    def check_figure_mix_always_refuses_and_names_why(self) -> None:
        """The mix needs decorated Toks, which no render can produce until T5a's ingest."""
        got = figure_mix_refusal()
        assert isinstance(got, Unchecked)
        assert "ingest" in got.reason, got.reason


class CheckBand:
    def check_two_samples_cannot_form_a_band(self) -> None:
        """REJECT fixture: a spread needs three values; two must refuse, not interpolate."""
        profiles = [p for p in (_profile(_rows(MIN_BARS)),) * 2 if isinstance(p, Profile)]
        got = band(profiles, "notes_per_bar")
        assert isinstance(got, Unchecked), f"two samples must REFUSE -- got {got!r}"

    def check_band_edges_are_real_values(self) -> None:
        """Nearest-rank, no interpolation: every edge is a value some piece really has."""
        profiles = [p for p in (_profile(_rows(MIN_BARS, per_bar=n)) for n in (4, 8, 12, 16))
                    if isinstance(p, Profile)]
        got = band(profiles, "notes_per_bar")
        assert isinstance(got, Band), got
        seen = {p.notes_per_bar for p in profiles}
        assert got.lo in seen and got.hi in seen, (got, seen)


class CheckVerdict:
    def check_unchecked_measure_is_never_counted_as_inside(self) -> None:
        """REJECT fixture, and the load-bearing one: a measure with no band must land in
        `unchecked`, never in `inside` -- an unchecked measure is not evidence of health."""
        got = _profile(_rows(MIN_BARS))
        assert isinstance(got, Profile)
        call = verdict(got, {m: Unchecked(m, "no sample") for m in SCORED})
        assert isinstance(call, Unchecked), (
            f"a verdict over zero comparable measures must REFUSE -- got {call!r}")

    def check_out_of_band_is_reported_per_measure(self) -> None:
        profiles = [p for p in (_profile(_rows(MIN_BARS, per_bar=n)) for n in (8, 9, 10))
                    if isinstance(p, Profile)]
        reference = bands(profiles)
        sparse = _profile(_rows(MIN_BARS, per_bar=2))
        assert isinstance(sparse, Profile)
        call = verdict(sparse, reference)
        assert not isinstance(call, Unchecked) and call.rejected, call
        assert "notes_per_bar" in call.out, call


class CheckRecurrence:
    def check_histogram_counts_pairs_by_distance(self) -> None:
        found = [Recall(kind="literal", bar_a=1, bar_b=3, shifts=(0,)),
                 Recall(kind="literal", bar_a=2, bar_b=4, shifts=(0,)),
                 Recall(kind="transposed", bar_a=1, bar_b=9, shifts=(2,))]
        assert recurrence_histogram(found) == {2: 2, 8: 1}

    def check_scattered_recalls_are_visible_at_distance(self) -> None:
        """The whole point: the literal-repeat law sees CONSECUTIVE loops, so a recall at
        distance 8 is exactly what it misses and this histogram must not."""
        got = recurrence_histogram([Recall(kind="literal", bar_a=1, bar_b=9, shifts=(0,))])
        assert set(got) == {8}, got


class CheckHarmonicStasis:
    """T0b part (b) names harmonic stasis as a thing the suite must catch. It did not:
    `drone` was rejected only because its cell cycles, so `recurrent_bars` caught it for
    REPEATING. These fixtures pin the measures that catch it for its HARMONY."""

    def check_drone_moving_is_caught_and_only_harmonically(self) -> None:
        """THE reject fixture (E007). This mutant never repeats a bar, so every repetition
        measure sits inside Bach; it SURVIVED the whole dashboard before the harmonic
        measures existed. It must now be caught, and caught by them."""
        rows = MUTANTS["drone_moving"]()
        got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
        assert isinstance(got, Profile)
        assert got.recurrent_bars == 0.0, (
            f"the near-miss must NOT be catchable by repetition, or it is not a near "
            f"miss: {got}")
        assert got.bass_change == 0.0, f"its bass never moves: {got}"

    def check_drone_is_caught_on_its_harmony_not_only_its_repetition(self) -> None:
        """The original drone must now fail a HARMONIC measure too -- otherwise the
        harmonic hole is still open and `drone` still passes for the wrong reason."""
        rows = MUTANTS["drone"]()
        got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
        assert isinstance(got, Profile)
        assert got.bass_change == 0.0, f"a drone's bass pitch class never changes: {got}"

    def check_bass_change_is_not_masked_by_a_moving_upper_part(self) -> None:
        """Why `bass_change` exists separately: over a held bass, a moving upper part keeps
        the all-voices pc-set changing every bar, so the whole-texture measures read
        healthy while the harmony is dead."""
        rows = MUTANTS["drone"]()
        got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
        assert isinstance(got, Profile)
        assert got.harmonic_change > 0.5, (
            f"the all-voices measure is fooled here -- that is the point of measuring the "
            f"bass apart from it: {got}")

    def check_harmonic_measures_refuse_on_a_single_bar(self) -> None:
        single = _rows(1)
        assert isinstance(harmonic_change(single, bar_len=BAR_LEN), Unchecked)
        assert isinstance(bass_change(single, bar_len=BAR_LEN), Unchecked)


class CheckMutants:
    def check_loop_is_seen_as_repetition_not_merely_as_flat(self) -> None:
        """The control. A one-bar loop must fail the STRUCTURAL measures -- shape
        vocabulary and recurrence -- not only the density ones, or the instrument is
        detecting uniformity rather than repetition."""
        rows = MUTANTS["loop"]()
        got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
        assert isinstance(got, Profile)
        assert got.shape_ratio < 0.2, f"16 copies of one bar must collapse the shape vocabulary: {got}"
        assert got.recurrent_bars == 1.0, f"every bar recalls every other: {got}"

    def check_every_mutant_profiles_through_the_same_detector(self) -> None:
        """No mutant gets a special path; one that needed one would not be evidence."""
        for name, build in MUTANTS.items():
            rows = build()
            got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
            assert isinstance(got, Profile), f"{name} refused: {got}"

    def check_random_walk_is_structurally_indistinguishable(self) -> None:
        """The recorded HOLE: a stepwise random walk with clean voice-leading sits inside
        Bach on shape vocabulary and recurrence. Whatever rejects it is not a measure of
        whether it is music. This fixture pins the limitation so it is not forgotten."""
        rows = MUTANTS["random_walk"]()
        got = profile(rows, bar_len=BAR_LEN, grid=grid_unit(rows))
        assert isinstance(got, Profile)
        assert got.shape_ratio == 1.0 and got.recurrent_bars == 0.0, (
            f"the walk repeats nothing, so repetition measures cannot catch it: {got}")
