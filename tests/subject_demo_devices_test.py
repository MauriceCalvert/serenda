"""The transform devices: which pairs are devices, what each transform does to a line, and how clean sections
are counted as distinct devices."""
from fractions import Fraction

from midi.subject_demo_devices import device_items, device_pairs, transformed
from subject_generator.subject_dcp_clean_audition import device_classes

_LINE = ([1, 2, 3, 1], [Fraction(1, 8)] * 3 + [Fraction(1, 4)], [0, 1, 2, 0], [0, 0, 1, 0])


def check_the_plain_pair_and_its_rescaled_twin_are_no_devices() -> None:
    """MUST-REJECT: the upright pair, and both lines augmented (or both diminished), is only the upright pair at
    another speed, so it is never offered as a device."""
    pairs = {frozenset(pair) for pair in device_pairs()}
    assert frozenset({("Subject", ""), ("Countersubject", "")}) not in pairs
    assert frozenset({("Subject", "augmented"), ("Countersubject", "augmented")}) not in pairs
    assert frozenset({("Subject", "diminished"), ("Countersubject", "diminished")}) not in pairs
    assert frozenset({("Subject", "inverted"), ("Countersubject", "inverted")}) in pairs, "the inverted pair is one"
    assert frozenset({("Subject", ""), ("Subject", "augmented")}) in pairs, "a line against its augmentation is one"
    assert len(device_items()) == 8 and len(pairs) == len(device_pairs()), "no pair is offered twice"


def check_a_scaling_changes_only_the_values_and_an_inversion_drops_the_alteration() -> None:
    degrees, durations, levels, alteration = _LINE
    aug = transformed(_LINE, "augmented")
    assert aug[1] == [value * 2 for value in durations] and aug[0] == degrees and aug[3] == alteration
    dim = transformed(_LINE, "diminished")
    assert dim[1] == [value / 2 for value in durations] and dim[2] == levels
    inv_degrees, inv_durations, inv_levels, inv_alteration = transformed(_LINE, "inverted")
    assert inv_levels == [-level for level in levels] and inv_durations == durations
    assert inv_degrees[0] == degrees[0] and inv_alteration is None


def check_every_stretto_delay_is_one_device_and_a_dirty_section_counts_for_nothing() -> None:
    labels = ["Subject", "Direct stretto @ 1/4 (q=0.8)", "Direct stretto @ 1/2 (q=0.7)", "Mirror stretto @ 1/4 (q=0.9)",
              "Invertible @ 8 (CS over S, shift 21)", "Invertible @ 10 (CS over S, shift 23)",
              "Device: Subject + Subject augmented", "Device: Subject + Subject diminished"]
    everything = tuple(range(len(labels)))
    assert device_classes(labels, everything) == frozenset({
        "Direct stretto", "Mirror stretto", "Invertible @ 8", "Invertible @ 10",
        "Device: Subject + Subject augmented", "Device: Subject + Subject diminished"})
    assert device_classes(labels, (0, 6)) == frozenset({"Device: Subject + Subject augmented"}), (
        "only the clean sections count, and the subject alone is no device")
