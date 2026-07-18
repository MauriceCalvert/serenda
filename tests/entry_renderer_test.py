"""Entry renderer checks -- fragmentation repetition windows (#0010)."""

from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair, SubjectZones
from entry.entry_renderer import render_entry


def _pair_with_long_cs_head() -> GeneratedSubjectPair:
    """Lead head spans 3/4; CS first three durations also sum to 3/4,
    so the delayed fourth CS note lands exactly on the next
    repetition's first CS onset -- the #0010 overlap shape."""
    subject_degrees: list[int] = [1, 2, 7, 3, 5, 4, 6, 3]
    subject_durations: list[Fraction] = [
        Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4),
        Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 2),
    ]
    cs_degrees: list[int] = [3, 4, 2, 1, 7, 6, 5, 1]
    cs_durations: list[Fraction] = [
        Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 8),
        Fraction(1, 8), Fraction(1, 4), Fraction(1, 4), Fraction(1, 2),
    ]
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=list(subject_degrees),
        answer_durations=list(subject_durations),
        answer_type="octave",
        cs1_degrees=cs_degrees,
        cs1_durations=cs_durations,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 1, -1, 2, 4, 3, 5, 2],
        cs1_pitch_levels=[0, 1, -1, -2, -3, -4, -5, -2],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8,
            codetta_end=None,
        ),
        home_key="Am",
        metre=(4, 4),
    )


def check_anacrusis_delays_only_the_subject_entrance() -> None:
    """v1.2 item 6: the lead's first note is delayed and shortened by
    the breath; its later onsets and the CS line are untouched."""
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    spec: EntrySpec = EntrySpec(
        bar=5, local_key="Am", lead_voice=0, treatment="statement",
        register={0: (55, 85), 1: (40, 70)}, delay=None, entry_bars=2,
        octaves={0: [5] * len(pair.subject_degrees),
                 1: [4] * len(pair.cs1_degrees)},
    )
    breath: Fraction = Fraction(1, 8)
    plain = render_entry(spec=spec, pair=pair, bar_length=Fraction(1))
    breathed = render_entry(
        spec=spec, pair=pair, bar_length=Fraction(1), anacrusis=breath,
    )
    plain_lead = sorted(
        [n for n in plain if n.voice == 0], key=lambda n: n.onset,
    )
    breathed_lead = sorted(
        [n for n in breathed if n.voice == 0], key=lambda n: n.onset,
    )
    assert breathed_lead[0].onset == plain_lead[0].onset + breath
    assert breathed_lead[0].duration == plain_lead[0].duration - breath
    assert [n.onset for n in breathed_lead[1:]] == [
        n.onset for n in plain_lead[1:]
    ]
    plain_cs = sorted([n for n in plain if n.voice == 1], key=lambda n: n.onset)
    breathed_cs = sorted(
        [n for n in breathed if n.voice == 1], key=lambda n: n.onset,
    )
    assert [(n.onset, n.duration) for n in plain_cs] == [
        (n.onset, n.duration) for n in breathed_cs
    ]


def check_inversion_octaves_survive_register_without_tonic() -> None:
    """#0011: a register narrower than an octave that contains no
    octave of the opening degree (no D inside (76, 84) for Dm) must
    not crash the mirror's forward line."""
    from planner.entry_planner import _inversion_octaves

    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    inv_degrees, octaves = _inversion_octaves(
        pair=pair, key="Dm", register=(76, 84), instrument_range=(29, 89),
    )
    assert len(inv_degrees) == len(pair.subject_degrees)
    assert len(octaves) == len(pair.subject_degrees)


def check_fragmentation_cs_stays_inside_its_repetition() -> None:
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    spec: EntrySpec = EntrySpec(
        bar=17, local_key="Am", lead_voice=1, treatment="fragmentation",
        register={0: (40, 70), 1: (55, 85)}, delay=None, entry_bars=2,
        octaves={1: [5] * len(pair.subject_degrees),
                 0: [4] * len(pair.cs1_degrees)},
    )
    notes = render_entry(spec=spec, pair=pair, bar_length=Fraction(1))
    by_voice: dict[int, list] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice, vnotes in by_voice.items():
        vnotes.sort(key=lambda n: n.onset)
        for a, b in zip(vnotes, vnotes[1:]):
            assert a.onset + a.duration <= b.onset, (
                f"voice {voice}: note at {a.onset} (+{a.duration}) "
                f"overlaps note at {b.onset} (#0010)"
            )


def check_stretto_lead_strikes_the_downbeat() -> None:
    """Finding 0170: a stretto states the subject in BOTH voices, so there is
    no free counter-subject flowing across the entry-bar downbeat. The lead
    therefore takes NO entrance breath -- it strikes beat 1 -- while the
    imitating voice keeps its breath at the delayed entry. Beat 1 of an
    off-beat entry must carry a fresh onset (0/22 bare in Bach's inventions)."""
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    delay: Fraction = Fraction(1, 4)
    spec: EntrySpec = EntrySpec(
        bar=5, local_key="Am", lead_voice=0, treatment="stretto",
        register={0: (55, 85), 1: (40, 70)}, delay=delay, entry_bars=2,
        octaves={0: [5] * len(pair.subject_degrees),
                 1: [4] * len(pair.subject_degrees)},
    )
    start: Fraction = Fraction(4)  # (bar - 1) * bar_length, bar_length = 1
    breath: Fraction = Fraction(1, 8)
    breathed = render_entry(
        spec=spec, pair=pair, bar_length=Fraction(1), anacrusis=breath,
    )
    lead = sorted([n for n in breathed if n.voice == 0], key=lambda n: n.onset)
    follower = sorted(
        [n for n in breathed if n.voice == 1], key=lambda n: n.onset,
    )
    # The lead strikes beat 1 (no breath) at full first-note duration.
    assert lead[0].onset == start, (
        f"stretto lead did not strike beat 1: onset {lead[0].onset}"
    )
    assert lead[0].duration == pair.subject_durations[0], (
        f"stretto lead first note was shortened by a breath: "
        f"{lead[0].duration} != {pair.subject_durations[0]}"
    )
    # The imitating voice still breathes at its delayed entry.
    assert follower[0].onset == start + delay + breath, (
        f"stretto follower did not breathe at its delayed entry: "
        f"onset {follower[0].onset}"
    )
    # The entry-bar downbeat carries a fresh onset.
    assert any(n.onset == start for n in breathed), (
        "no fresh onset on the stretto entry-bar downbeat (0170 fault)"
    )
