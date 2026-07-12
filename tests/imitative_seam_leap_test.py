"""Finding #0150: short imitative genres must not overshoot the harpsichord's
physical leap ceiling at a section SEAM.

Two seams breached before the fix, in two different renderers:
  - `fantaisie_canon` at the EXPOSITION seam (bar 3.1) -- voice 0's subject
    descends low, then its counter-subject is placed high to sit over the
    answer, a 25-semitone jump. Fixed in the exordium octave chooser
    (`_find_safe_octave` now excludes octaves whose first note leaves the
    actuator's `max_leap` of the voice's preceding note).
  - `fughetta` at the FINAL-CADENCE seam (bar 31) -- a voice that led the last
    episode's upper line (a voice exchange) then grounds as the cadence bass,
    a 25+ semitone plunge. Fixed by re-seating the final cadence's octave from
    its realised predecessor (`_reseat_cadence_seams`, D002).

A third seam class, in `ricercar`, is covered here too (#0159):
  - `ricercar` at an EPISODE voice-exchange REP seam (bar 33, seed 42) -- a voice
    alternating leader (high) and uncross-shifted follower (low) across
    repetitions jumps past the ceiling at a rep boundary. Fixed by re-seating the
    later rep-line by whole octaves for register continuity
    (`reseat_rep_seams`, `src/episode/render_rep_reseat.py`).

All three seams are governed by the SAME ceiling the piece checker's `physical_leap`
fault enforces (`VoiceCapability.max_leap` <- harpsichord actuator = 24). This
asserts the short genres -- across a seed sweep -- carry no `physical_leap` fault,
that the `ricercar` rep-seam class is closed on the seeds where it applies, and
that the two longer imitative genres stay clean. Pre-fix, the seed-42 checks FAIL
(1 physical_leap error each).

Excluded from the ricercar assertions (a distinct, PRE-EXISTING voice-0 register
bug, not the rep-seam class this fix closes -- see #0160):
  - `ricercar --seed 13` is a pre-existing broken piece (baseline: 344 range +
    119 parallel_perfect faults; its leap is at an episode->episode boundary);
  - `ricercar --seed 1000` carries voice 0 out of the instrument range (pitch 91)
    and a rep seam with no compass-fitting octave shift.
Both live inside the #0160 register bug, so neither is asserted here.
"""

from driver import compose

_SWEEP_SEEDS: tuple[int, ...] = (42, 7, 1000, 1001)
# Seeds where ricercar is a valid piece AND the #0159 rep-seam class is the only
# physical_leap risk: the coordinator repro (42) and a clean acceptance seed (3331).
# Seeds 13 and 1000 sit inside the pre-existing voice-0 register bug (#0160), so
# neither is asserted here.
_RICERCAR_REP_SEAM_SEEDS: tuple[int, ...] = (42, 3331)


def _physical_leap_errors(genre: str, seed: int) -> list:
    """The physical_leap ERROR faults of one imitative compose (Dm)."""
    result = compose(
        brief_dict={"genre": genre, "home_key": "Dm", "seed": seed},
        output_dir=None, trace=False, humanise_profile=None,
    )
    return [
        f for f in result.faults
        if f.kind == "physical_leap" and f.severity == "error"
    ]


class CheckImitativeSeamLeap:
    def check_fantaisie_canon_exposition_seam_within_ceiling(self) -> None:
        assert _physical_leap_errors("fantaisie_canon", 42) == [], (
            "fantaisie_canon Dm seed 42 must carry no physical_leap fault "
            "(the bar-3.1 exposition seam, #0150)"
        )

    def check_fughetta_final_cadence_seam_within_ceiling(self) -> None:
        assert _physical_leap_errors("fughetta", 42) == [], (
            "fughetta Dm seed 42 must carry no physical_leap fault "
            "(the bar-31 final-cadence seam, #0150)"
        )

    def check_short_imitative_seed_sweep_no_physical_leap(self) -> None:
        for genre in ("fughetta", "fantaisie_canon"):
            for seed in _SWEEP_SEEDS:
                assert _physical_leap_errors(genre, seed) == [], (
                    f"{genre} Dm seed {seed} overshoots the physical leap "
                    f"ceiling at a section seam (#0150)"
                )

    def check_long_imitative_genres_stay_clean(self) -> None:
        for genre in ("fugue", "invention"):
            assert _physical_leap_errors(genre, 42) == [], (
                f"{genre} Dm seed 42 must remain free of physical_leap faults "
                f"(the #0150 fix must not regress the longer imitative genres)"
            )

    def check_ricercar_rep_seam_within_ceiling(self) -> None:
        for seed in _RICERCAR_REP_SEAM_SEEDS:
            assert _physical_leap_errors("ricercar", seed) == [], (
                f"ricercar Dm seed {seed} overshoots the physical leap ceiling "
                f"at an episode voice-exchange rep seam (#0159)"
            )
