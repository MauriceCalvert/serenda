# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Formal-plan span specs: entries, episodes, gait, figuration."""

from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain_lane import LaneDoor
from common.domain_line_plan import LinePlanDoor

if TYPE_CHECKING:
    from common.domain_brief import ResolvedBrief
    from common.domain_harmony import RootPinRule
    from weave.weaver_station_stretto import StrettoOption
# FigurationSpec lives in its own module now (M008 / finding #0250); re-exported here
# so importers are unchanged.
from common.domain_plan_figuration import FigurationSpec as FigurationSpec
from common.domain_lead import LeadSchedule as LeadSchedule
# PairedSkeleton likewise (W6 section 3.1: this module was at the M008 cap and EpisodeSpec
# gained `sequence_step`); re-exported so importers are unchanged.
from common.domain_skeleton import PairedSkeleton as PairedSkeleton

# The entry treatments an emitter renders (entry_renderer_treatments._emit_treatment). Narrowed
# 2026-09-15 (operator ruling): imitation, augmentation, diminution and dialogue_invert were named
# here but reached `assert False` in the emitter.
TREATMENT_VOCABULARY: frozenset[str] = frozenset({
    "statement",
    "stretto",
    "inversion",
    "fragmentation",
    # The duetto's mirror stretto (duetto_genre.md Device C): the leader states the prime
    # subject, the follower its own MELODIC INVERSION at a certified delay -- the subject against
    # its reflection. Proposed only under a declared device schedule (off by default everywhere;
    # declared by the duetto, and by the invention since the 2026-09-22 ruling).
    "mirror_stretto",
})

# The grail DEVICE treatments (duetto_genre.md S3): the certified two-voice techniques the
# duetto exhibits. They share the self-imitation vertical exemptions (their vertical is the
# device, not a free register choice) and the deploy-or-throw contract (S4.1) -- a scheduled one
# that cannot seat throws, never silently degrading to a statement.
GRAIL_DEVICE_TREATMENTS: frozenset[str] = frozenset({"stretto", "mirror_stretto"})


@dataclass(frozen=True)
class DeviceSchedule:
    """The device-exhibition schedule (duetto_genre.md S3), threaded from the brief to the entry
    and episode planners so the display devices deploy over the existing imitative spans (S1.1).

    Declared by the genre file's `duetto:` block -- a SCHEMA key read for every genre, not a genre
    pick (M010). The duetto declares all four knobs; the INVENTION declares `deploy_exchange: [8]`
    and `deploy_mirror_stretto: true` under the operator's 2026-09-22 ruling (#0496 axis 1), which
    reversed 2026-08-16's "inventions are not stretto pieces". Every genre that declares no block
    builds none (the planners receive None), so its planning is byte-identical (additive proof
    S1.5)."""
    deploy_exchange:        tuple[int, ...] = ()   # certified interval numbers to exchange, build order
    deploy_mirror_stretto:  bool = False           # stage the mirror stretto at the climax
    pseudo_third_voice:     bool = False            # parallel-3rd/10th swell over the 10th-exchange span
    implied_polyphony:      bool = False            # two-band compound-melody episodes (Device E, S3.3b)

    @property
    def any_scheduled(self) -> bool:
        """Whether this genre schedules ANY grail device -- the deploy-or-throw switch (S4.1):
        a scheduled device that cannot seat throws instead of silently degrading to a plain
        invention. False for every genre without a device schedule."""
        return (
            bool(self.deploy_exchange)
            or self.deploy_mirror_stretto
            or self.pseudo_third_voice
            or self.implied_polyphony
        )

    @classmethod
    def from_brief(cls, brief: "ResolvedBrief") -> "DeviceSchedule":
        """The device schedule a resolved brief carries (duetto_genre.md S3); all knobs at their
        byte-neutral defaults for a brief whose genre declares no `duetto:` block, so
        `any_scheduled` is False there."""
        return cls(
            deploy_exchange=brief.deploy_exchange,
            deploy_mirror_stretto=brief.deploy_mirror_stretto,
            pseudo_third_voice=brief.pseudo_third_voice,
            implied_polyphony=brief.implied_polyphony,
        )

@dataclass(frozen=True)
class EntrySpec:
    bar:        int                          # 1-based
    local_key:  str                          # key string, e.g. "C", "Am"
    lead_voice: int                          # 0-based: the PLANNED lead part (the parts a stretto sounded: `sounding_parts`)
    treatment:  str                          # see TREATMENT_VOCABULARY
    register:   dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    delay:      Fraction | None              # stretto/imitation offset in WHOLE-NOTE units (added to the entry's onset:
                                             # entry_renderer_treatments / _mirror); None for all other treatments
    entry_bars: int                          # bars CLAIMED: ceil(sum(pair.subject_durations) / pair.bar_length). It does NOT count `delay` -- OWNERSHIP is in bars and stays so; the delay's extra time is `overhang` below (#0500)
    octaves:    dict[int, list[int]]         # voice_index -> [octave per note in that voice's rendered sequence]
    # (offset from the entry's start, key) at 0 and at each key change INSIDE the entry; empty when the whole
    # entry sounds in local_key. Set only on the exposition's tonal answer, whose head notes answered at the
    # fourth sound in the home key and the rest in the dominant (#0436).
    key_windows: tuple[tuple[Fraction, str], ...] = ()
    # WHY this entry is here (common.domain_development.ENTRY_CAUSES) -- the exposition's chain,
    # a key-journey arrival, a trade cell, the far-point pile, a panel's departure or landing, the
    # peroration. Empty only on a bare test DTO; plan_invariants_development refuses an imitative
    # plan whose development entry carries none (fingerprints W1).
    cause:       str = ""
    # The ExhibitionLedger ordinal this entry EXHIBITS, or None for a plain statement. The ledger
    # holds each certified device x offset once, so this is the record that it was placed here and
    # nowhere else (fingerprints W2).
    combination: int | None = None
    # How far PAST its claimed bars this entry's material sounds, in whole-note units (#0500).
    # A delayed entry's follower starts `delay` in and still owes the whole subject, so it needs
    # `delay + subject_span` while `entry_bars` grants `ceil(subject_span / bar_length)`. The
    # shortfall is this. OWNERSHIP is untouched -- the entry still claims whole bars and the plan's
    # integer partition still tiles exactly -- only the moment the NEXT span may be entered moves,
    # which it carries as its own `start_offset`. Widening `entry_bars` instead is the reverted
    # 2026-09-20 attempt: an entry that claims a bar it does not fill leaves the remainder silent.
    # 0 for every undelayed, unslid entry, which is every entry of every genre off the stretto path.
    # A delayed entry's is rounded up to the beat and includes `carry` (rulings 2026-09-28).
    overhang:    Fraction = Fraction(0)
    # How far INTO `bar` this entry actually begins, in whole-note units (#0526) -- the exact
    # symmetric partner of `EpisodeSpec.start_offset` below, which #0500 built for the episode
    # and not for the entry. Non-zero only where the PRECEDING entry is delayed and overhangs
    # the bar this one owns: its follower is still finishing its subject there, so this entry
    # may not open until it stops. The material SLIDES entire -- it is never compressed -- so a
    # slid entry's own `overhang` grows by the same amount and the chain is walked to a free bar
    # before any of it is granted (`stretto_tail.slide_chain_admissible`). The walk is bar
    # arithmetic, so the TIME is bounded where the chain is laid out: the far-point pile breaks
    # into waves that keep this under one claim (`planner.pile_waves`, operator ruling 2026-09-28),
    # asserted on every built entry, and an episode left no room is refused where its room is
    # computed (`episode_planner_build._plan_one_episode`).
    # OWNERSHIP is untouched, exactly as with the episode: the entry still claims whole bars and
    # the plan's integer partition still tiles exactly. Only the moment of ENTRY moves, which is
    # why it is a Fraction and not another bar. 0 everywhere off the delayed path.
    start_offset: Fraction = Fraction(0)
    # How much of `overhang` the LEADER alone sounds, holding cs1's last note after its follower
    # has finished, so that the span after it -- an entry or an episode -- opens on a beat
    # (rulings 2026-09-28; `pile_waves.entry_handoff`). Under one beat; 0 on every undelayed entry.
    carry:       Fraction = Fraction(0)
    # The parts that SOUNDED the subject at this entry when that differs from `lead_voice` alone -- a stretto:
    # its lead, then the part that answered it. Written where the body is realised: on the woven path by
    # `driver_weave.sounded_strettos` for a stretto the weave DEPLOYED (nvoice_parts.md S10.6 item 150: only the
    # weaver's search knows which parts a planned stretto deployed on), on the block path by
    # `entry_renderer.rendered_strettos` for every `stretto` and `mirror_stretto`, its lead and the companion
    # the renderer answers on (item 164). Read ONLY by the mix (`mix_resolve_timeline`, which asserts its shape
    # and exempts these parts over the entry's sounding window, item 165). None = `lead_voice` alone.
    sounding_parts: tuple[int, ...] | None = None
    # Complete seats certified on the registered woven plan, in preference order.
    stretto_options: tuple["StrettoOption", ...] = ()
    # A VARIED statement (docs/Tier3_Design/toccata/toccata_implement.md S4a, V; his "the next bar is a variation, not
    # a simple transposition"): its VARIANTS, ranked, each the pitch levels every line of the complex (subject, CS1,
    # CS2) sounds, each line's rhythm and first level kept, drawn at plan time (`planner.entry_variation`, S4c item 0).
    # The weave seats the variants in rank order, then the plain complex (`weaver_station.statement_candidates`); the
    # record names the one that sounded (`EntryRealisation.variant`). None = the plain complex.
    varied:      tuple[tuple[tuple[int, ...], ...], ...] | None = None

@dataclass(frozen=True)
class EpisodeSpec:
    start_bar:              int
    bars:                   int
    from_key:               str
    to_key:                 str
    lead_voice:             int
    # The episode's planned FOLLOWER: its lead's companion (`common.imitative_parts.companion`, nvoice_parts.md
    # S10.6 item 122), planned once here and read by the register events, the episode render (`pair_other`)
    # and the device recovery. The exchange swaps the two.
    follower_voice:         int
    skeleton:               PairedSkeleton
    transposition_interval: int                          # signed diatonic steps per repetition
    repetition_count:       int
    fragmentation_schedule: tuple[int, ...]              # per repetition: skeleton notes to use
    transform_schedule:     tuple[str, ...]              # per repetition: leader transform name
    follower_transform_schedule: tuple[str, ...]         # per repetition: follower transform name
    register:               dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    opening_octave:         dict[int, int]               # voice_index -> opening octave (planner decides)
    pl_offset:              int = 0                       # diatonic shift applied to all PLs (register drift)
    exchange_at:            int | None = None             # rep index where voices swap material; None = no exchange
    # The CERTIFIED double-counterpoint interval this episode EXHIBITS (8/10/12), for the duetto's
    # ordered display (duetto_genre.md Device B). When set, the exchange reps seat the CS lifted a
    # genuine 10th/12th above the subject (AoF Canon alla Decima/Duodecima), not a generic swap.
    # None = the invention's generic ambitus-chosen exchange (byte-identical for every other genre).
    exchange_interval:      int | None = None
    # Device D (duetto_genre.md S3.3a): swell to a near-three-voice texture over THIS episode by
    # doubling the subject (the upper/leader line) a diatonic 3rd above as a chord member in its own
    # voice -- Fux's "third part in thirds", the 10th-invertibility's own gift. Set True only on the
    # duetto's 10th-exchange episodes (schedule.pseudo_third_voice and exchange_interval == 10);
    # False for every other episode of every genre, so the emit is byte-identical off the device.
    pseudo_third_voice:     bool = False
    # How far INTO `start_bar` this episode actually begins, in whole-note units (#0500).
    # Non-zero only where the preceding entry is DELAYED and its material overhangs the bar
    # this episode owns: the entry's follower is still finishing its subject there and its
    # leader is carrying cs1's tail under it, so the episode may not open until they stop.
    # OWNERSHIP is unchanged -- the episode still claims `bars` whole bars and the plan's
    # integer partition still tiles exactly -- this moves only the moment of ENTRY, which is
    # why it is a Fraction and not another bar. 0 everywhere off the delayed path.
    start_offset:           Fraction = Fraction(0)
    # Device E (duetto_genre.md S3.3b): realise THIS development episode's running voice as a
    # two-band COMPOUND MELODY (a chord-tone axis alternating with a chord tone a fifth away), so one
    # line implies two and the pair reads near-three-voice. Set True only on the duetto's non-exchange
    # running episodes; False everywhere else, so every other episode of every genre is byte-identical.
    implied_polyphony:      bool = False
    target_pitch_level:     tuple[int, int] | None = None  # (upper_pl, lower_pl) endpoint for free passage
    # The moving-bass HARMONY under the episode: one root DEGREE (in from_key) per HALF-bar,
    # so `len == 2 * bars`. A grammar walk (planner.progression_planner.plan_episode_progression)
    # gives the span a real descending sequence instead of one held transposition-root triad, so the
    # tiling chord-tone figure sees fresh chord tones every half-bar and stops re-stating one chord
    # across the bar (operator ruling 2026-08-21: episodes need real harmonic motion). Populated by
    # the imitative model AFTER plan_episodes (it lives above both the planner and episode layers, so
    # it can call the grammar walker the episode layer must not import). Empty only on a bare test DTO;
    # the grid builder ASSERTS it present -- there is no held-chord fallback (L021).
    harmonic_progression:   tuple[int, ...] = ()
    # The walked DEVICE this episode realises: `link` inside a ground block, `dominant_prep` after
    # the peroration, else the panel's own device (`D.sequence.up`, `D.modulate`, ...). It chooses
    # the episode's skeleton source, its lead voice and whether it carries an exchange -- the three
    # index clocks it replaces (fingerprints W1). Empty only on a bare test DTO.
    device:                 str = ""
    # A same-key D.sequence panel's per-UNIT diatonic step, drawn from the slice's floor-3 run
    # histogram (planner.sequence_progression; W6 section 3.1). A unit is one bar, or a statement's
    # own bars when it is longer; every repetition is transposed by the unit it opens in
    # (common.episode_transposition). 0 off a sequence panel, where only `transposition_interval`
    # moves the line.
    sequence_step:          int = 0
    # The episode's PLANNED ROOT-STATEMENT rule (operator ruling 2026-09-28; the #0381 contract the
    # spun spans already carry): the formation's FOUNDATION (the parts core's K6, S38) stands on the
    # ROOT of every home chord that starts on a strong beat (`ROOT_PIN_WINDOW_TONIC`). Stamped on
    # every episode by `planner.root_pin.stamp_episode_root_pins`; the chord-outlining carrier honours
    # it when the foundation is the voice arpeggiating (a supporting bass already opens each chord on
    # its root). None
    # only on a bare test DTO, which owes no root and renders as before.
    root_pin:               "RootPinRule | None" = None
    # The walked episode's AUTHORED variation (docs/Tier3_Design/toccata/toccata_implement.md S4c; drawn at plan time by
    # `planner.episode_variation`, the capriccio's fugue alone; empty = the walk as before): `material`, the complex's
    # lines varied, the runs' windows cut from them first (item 6, filler of the ideas' KIND); `laps`, per bar, the
    # second lap's (strikes changed, at the join), (0, False) plain (item 2, the little excursions); `returns`, the plan
    # index of an earlier episode whose runs this one restates (item 5).
    material:               tuple[tuple[int, ...], ...] | None = None
    laps:                   tuple[tuple[int, bool], ...] = ()
    returns:                int | None = None

    def __post_init__(self) -> None:
        assert self.follower_voice != self.lead_voice, (
            f"episode at bar {self.start_bar}: its follower is its lead's companion, another part, but both are "
            f"part {self.lead_voice}; plan the follower with common.imitative_parts.companion")

    def pair_other(self, voice: int) -> int:
        """The other member of the episode's PLANNED pair (`lead_voice`, `follower_voice`): whom a repetition led
        by *voice* is followed by, the exchange swapping the two (nvoice_parts.md S10.6 item 122). The render
        context, the emit path and the pseudo-third read it."""
        assert voice in (self.lead_voice, self.follower_voice), (
            f"episode at bar {self.start_bar}: voice {voice} is not in its planned pair (lead {self.lead_voice}, "
            f"follower {self.follower_voice}); only the pair's two parts carry the skeleton's two lines")
        return self.follower_voice if voice == self.lead_voice else self.lead_voice

@dataclass(frozen=True)
class GaitVariant:
    """The per-piece melodic-surface choices for the periodic gait (the
    minuet's tune), drawn in the planner (A005: RNG in the planner) so a
    piece's tune varies by seed yet renders deterministically. The renderer
    maps each choice onto whatever legal candidates the metre/key admit
    (the ranks index modulo the candidate count), so EVERY variant yields a
    valid tune by construction -- there is no illegal draw. One variant per
    piece: a minuet has a single recurring motif, so the choice is shared
    across the body's spans, not redrawn per span."""
    motif_rank:      int       # rank into the ranked statement-motif candidates (primary cell)
    secondary_rank:  int       # rank of the contrasting secondary statement cell
    rhythm_plan_rank: int      # which per-phrase arrangement of primary/secondary
    cadence_rank:    int       # rank into the ranked cadence-cell candidates
    peak_fraction:   Fraction  # where the phrase arch peaks (fraction of the phrase)
    peak_steps:      int       # diatonic steps the arch climbs to its peak
    # A chosen opening head gesture, drawn in the planner and carried to the
    # renderer so the executor stays RNG-free (A005). Carried as primitive fields,
    # NOT a GestureSeed, because common.domain cannot import
    # subject_generator.gestures (which imports domain -- a cycle). The melody core
    # that drew these was deleted under vm_implementation.md D3; `surface/` is the
    # remaining reader, and every dance genre leaves them empty.
    head_name:       str = ""                       # "" = no head chosen
    head_intervals:  tuple[int, ...] = ()           # the head's signed diatonic intervals
    head_durations:  tuple[Fraction, ...] = ()      # the head's coupled rhythm
    # The PLANNER's per-bar register targets (concert MIDI), one per bar of the
    # WHOLE piece, tracing the global register trajectory -- set up front so each
    # bar's register base follows the piece's overall shape rather than being
    # re-pinned to a fixed centre every bar (the return-to-norm fix). Empty = legacy
    # gait. Produced by figure_register_trajectory.plan_figure_register.
    register_targets: tuple[int, ...] = ()   # melody voice (gait/periodic + the spun FIGURE)
    bass_targets:     tuple[int, ...] = ()   # gait/periodic BASS trajectory (melody_skeleton); S2
                                             # leaves this UNPRODUCED -- the register authority uses
                                             # `lanes` below, a DIFFERENT voice + contract
    # The register plan's LANE DOOR (prelude_voices.md S4.3, S1.0 C14): voice -> (bar, window index)
    # -> WindowLane, one lane per chord window the plan seats a voice in -- at S1.0 the walk/support
    # voice of every spun bar: the DP seat and its window at w=0, the derived seat at a split bar's
    # later window. It replaced the per-bar `walk_targets`/`walk_window` pair (S2, S13.7). A
    # DEDICATED field, NOT `bass_targets`: the walk is the SUPPORT voice (the UPPER voice in the
    # bass-led case), a different voice and contract than the gait `bass_targets` that
    # `register.melody_skeleton` reads (Chaz S2 review). The spun seat aims the support at its
    # window's lane target; the moving peer prefers the lane's (lo, hi) as a ranked key it can escape
    # (the owed-ears Bb/15 seam). None until attach_register_plan stamps it, and on every variant no spun
    # render reads (the periodic Form's). There is no plan-less spun path since S1.1a (prelude_voices.md
    # S10): the seat and the peer refuse a spun span whose door is None, and a rendered window its door
    # holds no lane for (HEAD's "a stamped walk_targets of zeros" rule). Produced by
    # planner.register_lanes, read-only once stamped.
    lanes: LaneDoor | None = None
    # The LINE-PLAN DOOR (figure_memory.md S3.5): part -> (bar, window index) -> PlannedWindow, every planned note of
    # every spun chord window with its seat class, role and provenance. None until fill 1 (planner.spun_runner_plan)
    # stamps it in the model's build_spans; fill 2 (planner.spun_lines) adds the principal after the register plan.
    # It replaced the figure entry's `figure_entries` (item 172). Stamped read-only on every span's carrier by
    # planner.spun_line_door; the render reads it and nothing else (realizer.spun_gesture).
    line_plan: LinePlanDoor | None = None

