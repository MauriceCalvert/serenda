"""The harmonic-journey minting layer (design section 11.3): the per-span key schedule
(`canon_schedule`) and the home-lattice inflection the mint applies for a station
(`canon_image._region_tables`, exercised through the public `images`). `key_plan: journey` is
parked off in every shipped genre, so this is the layer's reachability + correctness proof.
"""

from fractions import Fraction

from canon.canon_image import images
from canon.canon_schedule import SpanSlot, key_at, key_spans
from common.domain_canon import TransportMap
from weave.weave_line import WeaveLine


def _line() -> WeaveLine:
    # Four ascending steps from the tonic: degrees 1..4, contour 0..3, so pitch level 3 is the
    # 4th degree (F in C) -- the one the dominant raises.
    return WeaveLine(degrees=(1, 2, 3, 4), durations=(Fraction(1, 4),) * 4,
                     pitch_levels=(0, 1, 2, 3), name="S")


def _direct() -> TransportMap:
    return TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=False, level=0,
                        inversion=False, axis=1, mode="tonal")


def check_key_spans_tiles_stations():
    spans = key_spans(key_journey=[(1, "C"), (9, "G"), (14, "C")],
                      body_end=Fraction(16), bar_length=Fraction(1))
    assert [(s.start, s.end, s.key) for s in spans] == [
        (Fraction(0), Fraction(8), "C"),
        (Fraction(8), Fraction(13), "G"),
        (Fraction(13), Fraction(16), "C"),
    ]


def check_single_station_is_one_span():
    spans = key_spans(key_journey=[(1, "C")], body_end=Fraction(8), bar_length=Fraction(1))
    assert spans == (SpanSlot(start=Fraction(0), end=Fraction(8), key="C"),)


def check_key_at_reads_the_station_and_clamps_the_tail():
    spans = key_spans(key_journey=[(1, "C"), (9, "G"), (14, "C")],
                      body_end=Fraction(16), bar_length=Fraction(1))
    assert key_at(spans=spans, onset=Fraction(0)) == "C"
    assert key_at(spans=spans, onset=Fraction(8)) == "G"
    assert key_at(spans=spans, onset=Fraction(13)) == "C"
    assert key_at(spans=spans, onset=Fraction(99)) == "C"   # past body_end -> the home return


def check_journey_mint_sounds_the_station_leading_tone():
    """The dominant station raises the home 4th to its leading tone (C->G: F->F#), by home-lattice
    ALTERATION not re-root -- the tonic C stays C (no transposition leap), only F sharpens."""
    line = _line()
    home = images(line=line, key="C", seat_octave=5, m=_direct(), voice=0,
                  span=line.total, role="S", body_end=None)
    keyed = images(line=line, key="C", seat_octave=5, m=_direct(), voice=0,
                   span=line.total, role="S", body_end=None,
                   key_at=lambda o: "G", gen_base=Fraction(0))
    # Degree 1 (the tonic C) is unchanged; degree 4 (F, pitch level 3) is raised a semitone to F#.
    assert keyed[0].pitch == home[0].pitch, "the tonic must not move (no re-root transposition)"
    assert keyed[3].pitch == home[3].pitch + 1, "the 4th must sharpen to the dominant's leading tone"
