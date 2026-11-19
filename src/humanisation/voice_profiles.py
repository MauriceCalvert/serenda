"""Per-voice humanisation: each voice shaped by the profile of the instrument that plays it.

A consort of different instruments (flute + harpsichord) is humanised voice by voice -- the flute
phrased as a flute, the harpsichord as a harpsichord (operator ruling 2026-09-15,
docs/Tier3_Design/consort_hand_binding.md section 3). One profile for every voice is the degenerate
case and runs exactly the stages it always ran.

- The analysis contexts are built once over the whole ensemble by the caller; they read no profile.
- Voices are grouped by EQUAL profile. Timing and articulation run over the WHOLE ensemble once per
  group and each note keeps its own group's result: a note's shaping reads the ensemble's attacks
  (the rubato is sampled at every attack, a gate reaches to the next attack in the note's voice) and
  its own profile.
- Dynamics are fitted PER GROUP: the velocity window is the instrument's, so the voices of one
  instrument share one fit (their balance kept) while another instrument fits its own window. Balance
  across instruments belongs to the consort's level seats and duck (render_mix.md section 4.4).
- One ensemble plays ONE tempo: the rubato arch and the final ritardando are tempo terms, so the
  profiles must agree on them (`_assert_one_tempo`); the player terms stay per voice.
"""
from collections.abc import Callable, Mapping

from humanisation.analysis import NoteContext, PerfNote
from humanisation.articulation import apply_articulation
from humanisation.chords import snap_chord_onsets
from humanisation.dynamics import apply_dynamics
from humanisation.profile import HumanisationProfile
from humanisation.timing import apply_timing, space_attacks

# One profile for every voice, or one per voice (a consort's per-voice `profile`).
ProfileBinding = HumanisationProfile | Mapping[int, HumanisationProfile]
_Group = tuple[HumanisationProfile, frozenset[int]]


def profile_groups(profile: ProfileBinding, voices: set[int]) -> list[_Group]:
    """The sounding *voices* grouped by equal profile, in voice order: one group holding every
    voice for a single profile. A mapping must name every sounding voice, and its profiles must
    agree on the ensemble tempo."""
    if isinstance(profile, HumanisationProfile):
        return [(profile, frozenset(voices))]
    missing: list[int] = sorted(voices - set(profile))
    assert not missing, (
        f"per-voice humanisation names voices {sorted(profile)} but voices {missing} sound; "
        f"give every sounding voice a profile")
    groups: list[tuple[HumanisationProfile, set[int]]] = []
    for voice in sorted(voices):
        same: list[set[int]] = [members for p, members in groups if p == profile[voice]]
        if same:
            same[0].add(voice)
            continue
        groups.append((profile[voice], {voice}))
    _assert_one_tempo([p for p, _ in groups])
    return [(p, frozenset(members)) for p, members in groups]


def profile_of(profile: ProfileBinding, voice: int) -> HumanisationProfile:
    """The profile *voice* is humanised through: the one profile, or its own entry in a per-voice mapping
    (which must name it, as `profile_groups` requires of every sounding voice)."""
    if isinstance(profile, HumanisationProfile):
        return profile
    assert voice in profile, (
        f"per-voice humanisation names voices {sorted(profile)} but voice {voice} sounds; give every sounding "
        f"voice a profile")
    return profile[voice]


def melody_selector(profile: ProfileBinding) -> str:
    """The owner selector of the part that sings (the style's `melody:`): one for the ensemble, so a per-voice
    mapping's profiles must agree on it (they share the piece's one style). The caller resolves it on the piece's
    formation (`Formation.select`); the analysis reads the resolved part, never a voice number."""
    selectors: set[str] = (
        {profile.melody} if isinstance(profile, HumanisationProfile) else {p.melody for p in profile.values()})
    assert len(selectors) == 1, (
        f"the voices' humanise profiles name the melody by {sorted(selectors)}; one part sings for the whole "
        f"ensemble, so every profile must carry its style's one `melody:` -- humanise every voice in one style")
    return next(iter(selectors))


def _assert_one_tempo(profiles: list[HumanisationProfile]) -> None:
    """Refuse profiles that would put one ensemble on two tempo arches (module docstring)."""
    tempi: dict[str, tuple[object, ...]] = {
        p.name: ("timing" in p.enabled_models, p.timing.rubato_max_accel, p.timing.rubato_max_decel,
                 p.timing.rubato_peak_position, p.timing.rubato_cadence_start,
                 p.timing.rubato_final_decel, p.timing.rubato_final_window_whole)
        for p in profiles}
    assert len(set(tempi.values())) == 1, (
        f"the voices' humanise profiles disagree on the ensemble tempo -- (timing enabled, "
        f"rubato_max_accel, rubato_max_decel, rubato_peak_position, rubato_cadence_start, "
        f"rubato_final_decel, rubato_final_window_whole) = {tempi}. One ensemble plays one tempo: "
        f"give these instrument profiles the same rubato_* fields, or leave them to the style")


def _each_group(perf: list[PerfNote], groups: list[_Group],
                stage: Callable[[HumanisationProfile], list[PerfNote]]) -> list[PerfNote]:
    """Run *stage* over the whole ensemble once per group; each note keeps its own group's result."""
    out: list[PerfNote] = list(perf)
    for profile, voices in groups:
        shaped: list[PerfNote] = stage(profile)
        assert len(shaped) == len(perf), f"a stage returned {len(shaped)} notes for {len(perf)}"
        out = [shaped[i] if perf[i].voice in voices else note for i, note in enumerate(out)]
    return out


def _dynamics_by_group(perf: list[PerfNote], contexts: list[NoteContext], groups: list[_Group],
                       intensity: float) -> list[PerfNote]:
    """Dynamics fitted per group, into that group's own velocity window (module docstring)."""
    out: list[PerfNote] = list(perf)
    for profile, voices in groups:
        if "dynamics" not in profile.enabled_models:
            continue
        index: list[int] = [i for i, note in enumerate(perf) if note.voice in voices]
        shaped: list[PerfNote] = apply_dynamics(
            [perf[i] for i in index], [contexts[i] for i in index], profile, intensity)
        for i, note in zip(index, shaped):
            out[i] = note
    return out


def shape_ensemble(*, base_perf: list[PerfNote], contexts: list[NoteContext],
                   profile: ProfileBinding, tempo_bpm: int, intensity: float) -> list[PerfNote]:
    """Timing, the chord-onset snap, dynamics and articulation over the ensemble, each voice
    through its own profile."""
    groups: list[_Group] = profile_groups(profile, {note.voice for note in base_perf})
    timed: list[PerfNote] = _each_group(base_perf, groups, lambda p: (
        apply_timing(base_perf, contexts, p, tempo_bpm, intensity)
        if "timing" in p.enabled_models else base_perf))
    snapped: list[PerfNote] = snap_chord_onsets(timed, base_perf)
    spaced = space_attacks(snapped, base_perf)
    dynamic: list[PerfNote] = _dynamics_by_group(spaced, contexts, groups, intensity)
    return _each_group(dynamic, groups, lambda p: (
        apply_articulation(dynamic, contexts, p, intensity)
        if "articulation" in p.enabled_models else dynamic))
