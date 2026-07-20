"""Falsifiable tests for the spun_parallel texture + the per-device texture map (textural contrast,
elaboration_rhetoric #3).

spun_parallel shadows each figure note a diatonic 6th on the support's side -> locked parallel 6ths,
imperfect by construction (no parallel perfects). The device_schedule routes DIFFERENT devices to
DIFFERENT spin textures (sequence -> parallel 6ths, modulate -> melody+accompaniment, trade -> free
counterpoint), so the piece contrasts section-to-section instead of one monotonous fabric.
"""
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from device_schedule.grammar_recipes import load_recipes
from driver import compose
from figuration._skeleton import key_pos_midi
from figuration.figuration_spun_parallel import spin_bar_parallel

_S: Fraction = Fraction(1, 16)


def check_shadow_is_a_sixth_below_only_on_the_8th_grid_and_never_a_perfect():
    """The shadow partners the 8th-GRID figure notes (half density, not every 16th) a diatonic 6th
    BELOW (soprano-led), always an imperfect interval (never a unison/octave/fifth) -- parallel 6ths
    with no parallel perfects by construction. Falsifiable: shadowing every 16th (the pre-feedback
    'too much parallel rhythm') would partner all 5 notes; a chromatic/octave shadow shows a perfect."""
    pos_midi = key_pos_midi("C")
    fig = [(0 * _S, _S, 72, 1), (1 * _S, _S, 76, 3), (2 * _S, _S, 79, 5),
           (3 * _S, _S, 77, 4), (4 * _S, _S, 74, 2)]           # C5 E5 G5 F5 D5 (degrees 1 3 5 4 2)
    on_grid = [f for f in fig if f[0] % Fraction(1, 8) == 0]   # onsets 0, 2*_S, 4*_S -> C5 G5 D5
    notes, _last = spin_bar_parallel(
        fig_notes=fig, sup_base_pos=60, fig_is_upper=True,
        inst_low=29, inst_high=89, prev_pos=None, pos_midi=pos_midi)
    assert len(notes) == len(on_grid) == 3, \
        f"the shadow strikes only the 8th-grid notes (half density), got {len(notes)}"
    for (fo, _fd, fm, _fg), (so, _sd, sm, _sg) in zip(on_grid, notes):
        assert so == fo, "the shadow is co-incident with its 8th-grid figure note"
        assert sm < fm, "the shadow stays below the high-leading figure (no crossing, L004)"
        assert (fm - sm) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES, \
            f"a diatonic-6th shadow must be imperfect, got interval {fm - sm}"


def check_bass_led_shadow_sits_above_the_low_figure():
    """When the figure leads LOW (bass-led), the shadow sits ABOVE it -- still a 6th, still imperfect,
    still no crossing. Falsifiable: a fixed-direction shadow would cross the figure here."""
    pos_midi = key_pos_midi("C")
    fig = [(0 * _S, _S, 48, 1), (1 * _S, _S, 52, 3)]            # C3 E3, low
    notes, _last = spin_bar_parallel(
        fig_notes=fig, sup_base_pos=60, fig_is_upper=False,
        inst_low=29, inst_high=89, prev_pos=None, pos_midi=pos_midi)
    for (_fo, _fd, fm, _fg), (_so, _sd, sm, _sg) in zip(fig, notes):
        assert sm > fm, "bass-led: the shadow sits above the low figure"
        assert (sm - fm) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES, "still an imperfect 6th"


def check_devices_are_mapped_to_distinct_spin_textures():
    """The base recipes route different devices to different spin textures (data-authored A003).
    Falsifiable: the pre-feature grammar stamped every spin device with one family. The sequence's
    AUTHORED DEFAULT is the parallel-sixth idiom; it auto-upgrades to spun_suspension per span only
    where a V/V lands (device_schedule_model._auto_texture_sequences, 2026-07-20). The modulate thins to
    a plain held support; the trade dialogues."""
    dev = load_recipes().devices
    assert dev["D.sequence.down"].figure_family == "spun_parallel"   # authored DEFAULT (auto-upgrades)
    assert dev["D.sequence.up"].figure_family == "spun_parallel"
    assert dev["D.modulate"].figure_family == "spun_gesture"
    assert dev["D.trade"].figure_family == "spun_dialogue"
    fams = {dev[d].figure_family for d in ("D.sequence.down", "D.modulate", "D.trade")}
    assert len(fams) == 3, f"the three fortspinnung devices must stay texturally distinct, got {fams}"


def check_textured_piece_composes_clean_and_parallel_free():
    """A textured fortspinnung (suspension-chain sequences + melody-accomp modulations + dialogue
    trades) composes with NO parallel perfects between the voices on this seed -- the held support
    consults the shared find_pair_parallels authority. Falsifiable: a support that ignored the veto
    would plane into octaves/fifths over a descending spin, which the checker would flag here."""
    r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
                output_dir=None, total_bars=30, trace=False, humanise_profile=None)
    v0 = [n for n in r.notes if n.voice == 0]
    v1 = [n for n in r.notes if n.voice == 1]
    assert find_pair_parallels(v0, v1, 0, 1) == [], "the textured piece must be parallel-perfect free"
