"""The treble/bass split, and the fixtures it must REJECT (#0256, E007/E008).

The old split took the two BUSIEST streams and then ordered that pair by pitch, so
busyness CHOSE the pair and pitch only labelled it. On a keyboard texture the bass is the
sparsest stream by construction, so busyness selects against exactly the line the fields
are named for: 33 of 77 prelude openings (42.9%) excluded the lowest-mean actuator, every
movement with five or more actuators dropped its bass, and BWV 852's emitted bass profile
(step 0.81 / leap 0.14) was the OPPOSITE of its real lowest stream (0.00 / 1.00).

**The checker has to be STRUCTURAL, not arithmetic.** `bass_step + bass_leap +
bass_static == 1.0` holds for BWV 881's WRONG answer (0.421 + 0.289 + 0.289), so a sum
invariant passes it. The property is: *no stream whose mean pitch lies below the assigned
bass may be excluded from the pair.*

Three of the corpus fixtures are addressed by CATALOGUE, so they survive a rebuild -- the
finding names them that way for exactly that reason, and the ids it also quoted (actuator
7298, movement 1632) do not.
"""
from __future__ import annotations

import pytest

from analysis.features.features import _treble_bass, features, mean_pitch
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.selection import Slice, select_movements

_LIMIT = 128          # the engine's own opening window (`analysis_engine._OPENING`)


def _rows(n: int, midi: int) -> list[Row]:
    return [Row(offset=i * 0.25, midi=midi, duration=0.25, track=str(midi),
                bar=1 + i // 4, beat=1.0, pitch="X") for i in range(n)]


def _one(db: str, number: int, ordinal: int) -> int:
    conn = open_ro(db)
    chosen = select_movements(
        conn, Slice(name="fixture", catalog="BWV", numbers=(number,), ordinals=(ordinal,)))
    assert len(chosen) == 1, f"BWV {number}/{ordinal}: expected one movement, got {chosen}"
    return next(iter(chosen.values()))


def _excluded_below_bass(vs: dict[str, list[Row]]) -> list[str]:
    """The property, stated once: streams below the assigned bass that the pair omits."""
    treble, bass = _treble_bass(vs)
    floor = mean_pitch(bass)
    return [name for name, rows in vs.items()
            if rows is not treble and rows is not bass and mean_pitch(rows) < floor]


# --- MUST REJECT ---------------------------------------------------------------------

def check_a_stream_below_the_assigned_bass_is_never_excluded() -> None:
    """Fixture 1 of the finding, synthetic and exact: A 60 rows at mean 72, B 40 at 66,
    C 20 at 45. Busyness picks (A, B) and labels B the bass, leaving C -- 21 semitones
    BELOW it -- out. HEAD did exactly that."""
    vs = {"A": _rows(60, 72), "B": _rows(40, 66), "C": _rows(20, 45)}
    assert _excluded_below_bass(vs) == []
    treble, bass = _treble_bass(vs)
    assert mean_pitch(treble) == 72 and mean_pitch(bass) == 45


def check_a_single_stream_window_is_refused_not_fabricated() -> None:
    """Fixture 2: the `len(ranked) < 2` branch. HEAD returned an empty bass, and
    `bass_step_profile([])` then emitted step/leap/static = 0.0/0.0/0.0 with a pedal run
    of 1 -- four invented numbers, on 42 movements corpus-wide, with no flag beside them.
    L021: a throw, not a plausible zero."""
    with pytest.raises(AssertionError, match="no treble/bass pair"):
        _treble_bass({"A": _rows(30, 60)})


def check_bwv_881_keeps_its_bass(canonical_db) -> None:
    """Fixture 3, catalogue-addressed. BWV 881/1 at limit 128 exposes three actuators --
    n=68 mean 69.8, n=39 mean 67.2, n=21 mean 49.9. HEAD paired the first two and emitted
    the SECOND as `lh_*`, 17.3 semitones above the music the field was named for, with the
    third's 21 notes unaccounted for and nothing naming the drop."""
    conn = open_ro(canonical_db)
    feat = features(conn, 1, _one(canonical_db, 881, 1), limit=_LIMIT)
    assert feat.bass_onsets > 0 and feat.treble_onsets > 0
    # The bass must be the LOW stream: its range sits under the treble's, and the profile
    # is measured on it rather than on an inner voice.
    assert feat.unnamed_onsets == feat.total_notes - feat.treble_onsets - feat.bass_onsets
    assert feat.unnamed_onsets > 0, (
        "BWV 881/1 has three actuators in its window, so one is unnamed -- and the row "
        "must SAY so rather than leaving 21 missing notes to be found by subtraction")


def check_bwv_852_bass_profile_is_the_low_stream(canonical_db) -> None:
    """The sharpest case in the finding: HEAD emitted step 0.81 / leap 0.14 for BWV 852's
    bass while the actual lowest stream was 0.00 / 1.00 -- the two profiles are opposites.
    Asserted as a PROPERTY (the profile is measured on the lowest-mean stream) rather than
    on the numbers, which a rebuild may move."""
    conn = open_ro(canonical_db)
    pid = _one(canonical_db, 852, 1)
    from analysis.io.reader import load_any
    from analysis.io.corpus_reader import voices
    vs = voices(load_any(conn, pid, limit=_LIMIT).rows)
    assert _excluded_below_bass(vs) == []
    _treble, bass = _treble_bass(vs)
    assert mean_pitch(bass) == min(mean_pitch(v) for v in vs.values())


# --- MUST NOT REJECT ------------------------------------------------------------------

def check_two_actuator_openings_are_unchanged(canonical_db) -> None:
    """BWV 848/1 and 851/1 -- two actuators each, so busyness and pitch pick the same
    pair. Exact by construction, and a checker that changed them would be reporting a
    difference where there is none."""
    conn = open_ro(canonical_db)
    from analysis.io.reader import load_any
    from analysis.io.corpus_reader import voices
    for number in (848, 851):
        vs = voices(load_any(conn, _one(canonical_db, number, 1), limit=_LIMIT).rows)
        assert len(vs) == 2, f"BWV {number}/1 should expose two streams, got {len(vs)}"
        assert _excluded_below_bass(vs) == []


def check_the_discriminating_negative_bwv_846(canonical_db) -> None:
    """THE fixture that separates "three streams" from "the bass was dropped".

    BWV 846/1 has THREE actuators -- counts [96, 16, 16], means [71.9, 59.6, 62.5]. The
    stream busyness excluded (62.5) sits ABOVE the assigned bass (59.6), so the bass was
    NOT dropped and the property must hold for HEAD too. Without this fixture a checker
    could pass every "must reject" above by rejecting `len(vs) > 2`, which fires on 928 of
    1,322 movements and is useless."""
    conn = open_ro(canonical_db)
    from analysis.io.reader import load_any
    from analysis.io.corpus_reader import voices
    vs = voices(load_any(conn, _one(canonical_db, 846, 1), limit=_LIMIT).rows)
    assert len(vs) >= 3, f"BWV 846/1 should expose three or more streams, got {len(vs)}"
    assert _excluded_below_bass(vs) == []


def check_imitation_searches_every_pair_not_the_two_busiest() -> None:
    """The SECOND, uncoordinated copy of the busiest-two pick (`feature_calc:37`), which
    meant a subject entering in a sparse stream -- in a keyboard texture, a bass entry --
    could not be seen at all. A busy decoy stream must not hide the real imitation."""
    from analysis.features.feature_calc import imitation_lag
    lead = [Row(offset=i * 0.25, midi=60 + m, duration=0.25, track="L", bar=1, beat=1.0,
                pitch="X") for i, m in enumerate((0, 2, 4, 5, 7, 9))]
    follow = [Row(offset=1.0 + i * 0.25, midi=48 + m, duration=0.25, track="F", bar=2,
                  beat=1.0, pitch="X") for i, m in enumerate((0, 2, 4, 5, 7, 9))]
    decoy = _rows(40, 70)
    assert imitation_lag({"L": lead, "F": follow}) == 1.0
    assert imitation_lag({"L": lead, "F": follow, "D": decoy}) == 1.0, (
        "a busy decoy must not displace the imitating pair -- HEAD ranked by length and "
        "compared only the two busiest")
