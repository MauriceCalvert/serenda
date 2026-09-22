# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""FigurationSpec -- one figuration span. Split out of domain_plan (M008 / finding #0250):
it is much the biggest span spec and the one field-adding traffic grows, so it gets its own
module. domain_plan re-exports it, so every `from common.domain_plan import FigurationSpec`
importer is unchanged."""
from dataclasses import dataclass
from common.constants import FIGURATION_LEAD_ROLES


@dataclass(frozen=True)
class FigurationSpec:
    """One figuration span: the unit of placement of a span-tiled body.

    The non-imitative sibling of EpisodeSpec: it carries span
    *placement* only (start_bar, bars, the local key it sounds in, and
    the upper figuring voice), never a subject-derived skeleton. The
    periodic, device_schedule and prelude_arch models plan these spans
    (the canon Forms use them as ground cycles); their content is
    generated from the progression-driven harmonic grid -- by the periodic
    gait (`gait/`) or the VM (`realizer/`) -- not by sequencing a
    PairedSkeleton. First specified for the prelude figuration Form, whose
    figuration_renderer T10 excised (docs/Tier3_Design/prelude_probe.md
    S4.3-4.5, design doc retired at 6d27e2b8)."""
    start_bar:    int                # 1-based
    bars:         int                # bars covered
    from_key:     str                # local key the span sounds in (constant across the span)
    lead_voice:   int                # the figuring (upper) voice; the other supports the bass
    progression:  tuple[int, ...]    # one root degree per bar (the model-supplied
                                     # through-composed harmony; len == bars)
    gait_variant: "GaitVariant | None" = None  # periodic model only: the per-piece
                                     # melodic variety draw (None for the prelude,
                                     # which renders a figure, not a gait)
    # `melody_develops` stood here: a DEVELOPMENT-span marker for the binary's second half,
    # read by the melody core that D3 deleted. It had no production writer or reader left --
    # only the test builder and `tests/periodic_fortspinnung_test.py`, which had not COLLECTED
    # since T1 took `_mark_development_span` out from under it. Deleted at P1a, whose
    # `relief_bars` takes its statement (this module is 8 over the M008 cap, so a field can only
    # be added against one that leaves).
    # Which REGISTER carries the running figure this span (finding #0072, the
    # BWV 856 trade). "soprano" (the default) runs the fast figure in the HIGH
    # register over a slow melodic walking line below; "bass" runs the figure
    # in the LOW register under a slow melodic line above. The figure voice is
    # always the louder-attacking line and the slow line its melodic complement;
    # which voice INDEX each maps to is owned by the renderer, which keeps voice
    # 0 above voice 1 (L004). Defaults to "soprano" so a non-trading prelude is
    # byte-identical. Validated against FIGURATION_LEAD_ROLES at construction.
    lead_role:    str = "soprano"
    # The per-SPAN figure family (genre_taxonomy.md Phase 4, the sectional Form):
    # each block of a sectional piece carries its OWN idiom, so the figure family
    # can vary span-to-span (arpeggio here, chordal there -- block contrast &
    # return). None (the default) means "use the brief's whole-piece figure_family"
    # -- byte-identical for every figuration/periodic/ground span, which never sets
    # it. Only the sectional model populates it.
    figure_family: "str | None" = None
    # Drone-bass idiom (periodic gait only, the Rameau musette): the fixed pedal
    # pitch (concert MIDI) the gait bass re-strikes on every strong beat, held
    # unchanged across the WHOLE span -- the home key's tonic, a bagpipe drone
    # under the moving harmony, NOT the per-bar chord root. One pitch then sounds
    # continuously for the whole span, so the checker's _is_pedal_at auto-exempts
    # the melody's dissonances over it (R015 as amended). Planner-computed once
    # from brief.home_key (A005). None (the default) means no drone -- the bass
    # picks a fresh chord tone per beat -- so every existing periodic/figuration
    # span is byte-identical.
    drone_pitch:  int | None = None
    # The spun_dialogue peer's per-piece rhythm grammar (dialogue spans only): the drawn
    # peer:figure density and this metre's slot-weight profile, resolved in the planner
    # (peer_rhythm_source.stamp_peer_grammar) and read by realizer.spun_peer -- plain domain
    # data so the executor never imports the planner (A009). None (the default) leaves every
    # non-dialogue span byte-identical; only the moving peer reads it.
    peer_grammar: "PeerBarGrammar | None" = None
    # The pedal idiom's per-bar bass mode (pedal render only): the ABSOLUTE bars that
    # WALK (a voice-led walking bass) rather than DRONE (a held tonic pedal) -- the
    # seed-drawn drone/walk span layout. None (the default) means not a spanned
    # pedal piece; every other span leaves it None and is byte-identical.
    pedal_walk_bars: "frozenset[int] | None" = None
    # The pedal idiom's per-bar upper SURFACE (pedal render only, #0165): the ABSOLUTE DRONE
    # bars whose figure runs a stepwise cascade instead of the broken chord -- the mined
    # ~40% scale share of real pedal points, seed-drawn in the planner (A005,
    # composition_model.pedal_surface). Walk bars are never in it: a stepwise run over a
    # MOVING bass is the classic parallel generator, while over the oblique drone it cannot
    # form one. None/empty (the default) leaves every span all-arpeggio and byte-identical.
    pedal_scale_bars: "frozenset[int] | None" = None
    # The pedal idiom's drone scale DEGREE (pedal render only): 1 = the tonic drone (the
    # default, byte-identical for every existing pedal/gait span); 5 = the DOMINANT pedal,
    # the WTC prelude's GATHER phase (the bass gathers onto a held dominant as the tension
    # arrival before the tonic-pedal close, WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269). Only the
    # prelude-arch model's gather span sets it to 5.
    pedal_degree: int = 1
    # THROUGH-COMPOSED (continuous) span (#0152): the span's harmony lives ENTIRELY
    # in the HarmonicGrid -- a modulating, off-bar (chord-grained) slot stream -- not
    # in a per-bar ``progression``, and it is rendered by the idiom's own continuous
    # generator (the fortspinnung tower) rather than the shared bar-tiled figure
    # engine. It is therefore a first-class span kind, NOT a bar-tiled
    # FigurationSpec with a placeholder degree list. The fortspinnung idiom sets it;
    # a continuous span carries an EMPTY progression (asserted below). Distinct from
    # the brief-level ``continuous_flow`` (keep only the final cadence): this marks
    # the SPAN's harmony source, that marks the piece's cadence policy. False (the
    # default) leaves every figure-engine span byte-identical.
    continuous:   bool = False
    # The prelude-arch's INVARIANT spun cell (spun_gesture family only): the mined
    # head gesture drawn per seed in the planner and spun -- shape AND coupled rhythm,
    # tiled -- through each of this span's chords (the HEAD states it, the two SPIN
    # spans sequence it through the descending fifths, carrier-swapped by lead_role).
    # None (the default) for every other family/genre, which never sets it -- so they
    # are byte-identical; the spun_gesture renderer asserts it is present (A005: the
    # planner must have drawn and carried the cell).
    spun_cell:    "GestureCell | None" = None
    # The derivation prelude's render-identity pin (prelude_derivation): compute the
    # bar-keyed figure decisions (the rotation-arch parity, the per-bar rhythm relief)
    # as if this bar were ``anchor_bar``, so an echo/sequence/recall renders its SOURCE
    # bar's sweep and the derivation relationship is AUDIBLE -- not scrambled by bar
    # parity (the "ledger says echo, music plays a transposition" defect, operator
    # 2026-07-21). None (the default) keys off the actual bar -- byte-identical.
    anchor_bar:   "int | None" = None
    # How a spun span DEVELOPS the cell (the grammar's travel/develop rework, 2026-07-13;
    # device-schedule VM, 2026-07-15). None (the default) = STATE the whole cell tiled (byte-
    # identical for spun_gesture and every non-develop span). "descend" = a rosalia: restate the
    # cell as a DESCENDING diatonic sequence (each statement a step below the last) so the
    # material TRAVELS instead of rotating in place. "ascend" = the MIRROR rosalia (each
    # statement a step ABOVE the last), so D.sequence.up genuinely rises rather than folding onto
    # D.sequence.down. The SPIN/SWAP/TRANSIT development devices set descend/ascend; the
    # STATE/RESTATE statement devices leave it None.
    spun_develop: "str | None" = None
    # The cantabile-arioso surface schedule (written for the arioso idiom, retired 2026-09-15,
    # #0375; arioso_prelude.md): the
    # planner-drawn per-bar rhythm classes + accompaniment voicing the arioso renderer
    # reads. None (the default) for every other genre/idiom, which never sets it -- so
    # they are byte-identical; render_arioso asserts it is present (A005: the planner
    # must have drawn and carried it).
    arioso_plan:  "AriosoPlan | None" = None
    # Developing-variation ON for this spun span (elaboration_rhetoric.md #1/#4): the figure
    # BREATHES -- augmented relief bars break the uniform running-note ribbon so the surface
    # develops instead of tiling one rhythm. False (the default) for every genre that has not
    # opted in, so they are byte-identical; the device_schedule Form sets it True.
    elaborate:    bool = False
    # WHICH bars breathe (elaborate spans only, P1a): the ABSOLUTE bars whose figure states an
    # AUGMENTED cell instead of the running one, drawn per piece in the planner
    # (`planner.relief_schedule`) off the measured slice population -- pooled 5.14%, median
    # 2.4%, 26 of 78 movements never (planner_authority_measurements.md S10). It replaced an
    # authored `bar % 3`, which was L028 family 2, ran six and a half times the corpus rate,
    # and sat in exact phase with the carrier swap's role period so the bass never received
    # the running figure. None (the default) means no schedule was drawn; an `elaborate` span
    # must carry one and `spun_elaboration` refuses without it, because an absent draw is a
    # planner fault and must never read as "no relief" (A005).
    relief_bars:  "frozenset[int] | None" = None
    # Corrected 2026-09-15 -- the five fields below (companion, anchor_root, subject_line,
    # register_octave, breathe) are a kept render capability with no producer: the rondo_perpetuo
    # Form that set companion/subject_line/register_octave/breathe was excised with its genre at
    # 5fc1bbd9 (2026-08-25), and no FigurationSpec constructor in src/ sets any of the five today,
    # so each rides its default. Read "the rondo perpetuo sets" below as history.
    # The span's PINNED companion (holder) name, overriding the mined pedal draw
    # (realize_span._realize_bar). None (the default) leaves the draw untouched, so every
    # existing span is byte-identical. The rondo perpetuo sets "root_kick" -- a bass that STATES
    # each bar's chord root (the moving circle-of-fifths bass), which the voice-led walk does
    # not. Validated by companion_of's dispatch assert at render, not here (domain must not
    # import the realizer's companion table).
    companion:    "str | None" = None
    # s/violin-capriccio: emit the figure as a SINGLE-voice bariolage (the low chord root recurs as
    # the pedal, the ladder rungs climb between) instead of the root-excluded sweep. False (the
    # default) leaves every keyboard span byte-identical. The rondo perpetuo sets it True and tacets its
    # companion, so one violin plays the "bass note then arpeggio" line without a double-stop.
    anchor_root:  bool = False
    # s/violin-capriccio: this span STATES its `spun_cell` as a scalar SUBJECT line (once per bar +
    # rest, realize_broken_chord -> realize_subject) rather than tiling an arpeggio. False (the
    # default) leaves every span byte-identical; the rondo perpetuo's development sections set it True and
    # carry the section's TRANSFORMED subject in `spun_cell`.
    subject_line: bool = False
    # s/violin-capriccio: lift a `subject_line` statement by this many DIATONIC OCTAVES above the
    # lowest-note-on-root seat, so the rondo perpetuo's register ARC ranges the violin's tessitura (0 =
    # the low seat, the default -> every other span byte-identical). realize_subject fits the lift
    # to the instrument compass at source (re-octaves down if the top would overflow -- born in
    # compass, never clamped), so an over-ambitious request degrades gracefully rather than throwing.
    register_octave: int = 0
    # s/violin-capriccio: a BREATH bar -- state the (broad) cell and DO NOT run on to the barline, so
    # a short rest is left at the bar end (operator: 'the odd short rest might help to breathe'; Bob:
    # 'a place to breathe'). False (the default) fills the bar edge-to-edge (moto perpetuo).
    breathe: bool = False
    # #0207 arc: extra SEMITONES of compass headroom the figure seat must reserve above its diatonic
    # summit, for a span whose top arpeggio tone is CHROMATICALLY RAISED. The seat reserves only the
    # DIATONIC summit reach (register.skeleton.octave_seats), but the render snaps a raised chord tone
    # a semitone higher (realize_ladder, #0294) -- so a gather bar whose summit is the raised #4 would
    # be born a semitone over the ceiling. Reserving it makes the whole gather re-octave down at source
    # in the rare key where the diatonic summit already sits at the ceiling (never a clamp; L003/L025).
    # 0 (the default) leaves every non-gather span byte-identical.
    summit_headroom: int = 0
    # The span's PLANNED ROOT-STATEMENT rule (#0381, operator ruling 2026-09-21): which of this
    # span's chord windows pin the slot root, and to which voice. Stamped on EVERY spun span by
    # `planner.root_pin.stamp_root_pins` and read by the span renderer, which resolves it into the
    # window's concrete `RootPin` -- plain domain data so the executor never imports the planner
    # (A009), exactly like `peer_grammar`. None (the default) for every non-spun span, which owes
    # no root statement and is byte-identical; `render_spun_span` REFUSES a spun span without one,
    # because an absent stamp is a planner fault and must never read as "no root obligation" (A005).
    root_pin:     "RootPinRule | None" = None
    # The span's PLANNED figure OPENINGS (#0415, operator ruling 2026-09-22 "re-voice the figure's
    # anchor"): one per bar of THIS span, in bar order, each the diatonic offset above the bar's
    # seated chord root that the bar's figure opens on -- the root (0) for a bass figure or a
    # root-opening family, a third (2) or a fifth (4 above / -3 below) for an upper one. Stamped on
    # every spun span by `planner.figure_register_trajectory.stamp_figure_register` (the anchor line
    # is `planner.figure_anchor_line`) and read by `realizer.spun_bar` through
    # `register.span_frame.fig_anchor_offset`. Empty (the default) = no plan: the legacy fixed
    # opening (`realizer.spun_cell.figure_opening_offset`), byte-identical for every span that
    # never had one. A span is carried whole or not at all (asserted below).
    anchor_offsets: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        assert not self.anchor_offsets or len(self.anchor_offsets) == self.bars, (
            f"FigurationSpec at bar {self.start_bar} carries {len(self.anchor_offsets)} planned "
            f"figure openings for {self.bars} bars -- the anchor line stamps one per bar of the "
            f"span or none; fix stamp_figure_register, never pad or truncate here.")
        assert self.spun_develop in (None, "descend", "ascend"), (
            f"FigurationSpec.spun_develop must be None, 'descend' or 'ascend', got "
            f"{self.spun_develop!r} -- extend the develop modes in the renderer first")
        assert self.lead_role in FIGURATION_LEAD_ROLES, (
            f"FigurationSpec.lead_role must be one of "
            f"{sorted(FIGURATION_LEAD_ROLES)}, got {self.lead_role!r}; fix the "
            f"figuration model's span builder, not the spec"
        )
        # A continuous (through-composed) span carries no per-bar progression: its
        # harmony is the HarmonicGrid's modulating slots, read at render time by the
        # idiom's own generator. A non-empty progression here would be a placeholder
        # lie (the pre-#0152 fortspinnung span) -- reject it at construction so the
        # span vocabulary stays honest.
        assert not (self.continuous and self.progression), (
            f"a continuous FigurationSpec carries an EMPTY progression -- its harmony "
            f"lives in the HarmonicGrid, not a per-bar degree list; got "
            f"progression={self.progression!r}. Build the modulating grid (the tower's "
            f"slots), do not fabricate a bar-tiled progression."
        )
