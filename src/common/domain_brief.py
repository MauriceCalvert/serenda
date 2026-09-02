# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The resolved-brief aggregate dataclass (see common.domain facade)."""

from dataclasses import dataclass
from common.constants import (
    DEFAULT_TEMPO_BPM,
    GROUND_DEGREES,
    HUMANISATION_DEFAULT_INTENSITY,
    INTRICACY_DEFAULT,
    LEAD_STRATEGY_DEFAULT,
)
from common.domain_canon import CanonLock, CanonSpec
from common.domain_instrument import (
    IntervalVocabulary,
)
from common.domain_surface import SurfaceRecipe

@dataclass(frozen=True)
class ResolvedBrief:
    genre:                  str
    affect:                 str
    mode:                   str              # "major" | "minor"
    home_key:               str
    subject_key_path:       list[str]        # concrete key strings
    answer_key_path:        list[str] | None # None unless subject_modulates
    archetype:              str
    metre:                  tuple[int, int]
    voice_count:            int
    subject_length_bars:    int              # fixed subject length in bars
    inversion_distances:    list[int]
    stretto:                str              # "none" | "optional" | "expected" | "required"
    opening_degree:         int              # 1 or 5
    harmonic_rhythm:        str              # "bar" | "half_bar" | "beat"
    scope:                  str              # "short" | "medium" | "extended"
    opening_octave:         int
    codetta:                str              # "none" | "optional" | "required"
    subject_modulates:      bool
    answer_interval:        int              # 5 (5th) or 8 (octave)
    exordium:               str              # recipe name, e.g. "standard_exposition"
    seed:                   int
    sequenceability_weight: float            # from affect; in [0.0, 1.0]
    rhythmic_archetype:     str              # from affect
    notes_per_bar:          tuple[int, int]  # from affect: (min, max) target notes per bar
    contour:                str              # from affect: "arch" | "ascending" | "descending" | "mixed"
    interval_vocabulary:    IntervalVocabulary
    # Humanisation expressive intensity in [0, 1], owned by the genre
    # (performance is otherwise out of scope; humanisation is the
    # exception). The single knob the operator twiddles per genre; it
    # scales the whole performance layer at render time.
    humanisation_intensity: float = HUMANISATION_DEFAULT_INTENSITY
    # Playback tempo (quarter-note BPM), owned by the genre like the
    # humanisation knob: a dance carries its characteristic speed. The CLI
    # may override it; absent both, DEFAULT_TEMPO_BPM applies. Derived in the
    # planner from tempo_term x metre x notes_per_bar (finding #0065) when the
    # genre/CLI declare no explicit tempo.
    tempo_bpm:              int = DEFAULT_TEMPO_BPM
    # Tempo *character* sourced from the affect tables (finding #0065): an
    # Italian tempo term (e.g. "Allegro", "Grave") or None. The engraved score
    # prints the term (never a bare number); None means "leave the score
    # unmarked" -- the honest default for an urtext Bach invention, where a
    # fabricated marking would be less authentic than nothing. The bpm above
    # is derived FROM this term (intent flows down, D002/D005), not bucketed
    # from the number.
    tempo_term:             str | None = None
    # The composition_model (Form axis): the spine-grammar selector
    # (docs/Tier3_Design/genre_pluralism.md). "imitative" is today's
    # subject/answer machine; "figuration" is the prelude (all-figuration,
    # no subject). Many genres share one model. Defaults to "imitative" so
    # every existing genre and construction site is unaffected.
    composition_model:      str = "imitative"
    # The figure family for the figuration model (Probe 2, the #0070 idiom
    # lock): "arpeggio" (broken chord) or "chromatic" (chromatic neighbours).
    # Deterministic per piece (A005). Inert for the imitative model.
    figure_family:          str = "arpeggio"
    # The Occasion vector (genre_taxonomy.md S3): the piece's title / rhetorical
    # function (prelude, minuet, fugue, ...). Resolved from `genre`/`--occasion`
    # via the legality matrix; informational on the brief (the occasion's
    # legal-form gate has already fired in the resolver). Defaults to the genre
    # name so every pre-taxonomy construction site is unaffected.
    occasion:               str = ""
    # The Idiom vector (genre_taxonomy.md S3): the surface manner. Seed-drawn or
    # pinned from the (occasion, Form) legal set. On the figuration Form it
    # selects the content generator (broken_chord/chromatic/... via the figure
    # engine, `fortspinnung` via the tower); inert on Forms not yet idiom-wired.
    # None only for a container Form (assembly). Defaults to broken_chord, the
    # historical figuration surface, so an un-migrated brief is byte-identical.
    idiom:                  str | None = "broken_chord"
    # The ground for the variation Form (genre_taxonomy.md Phase 3): the recurring
    # substrate degrees, one per bar. A chaconne uses a HARMONIC ground (the
    # default i-iv-V-i); a passacaglia a recurring BASS line (the descending
    # lament tetrachord i-VII-VI-V). Read from the genre YAML `ground:` field;
    # defaults to GROUND_DEGREES so chaconne/folia are byte-identical. Inert off
    # the variation Form.
    ground_degrees:         tuple[int, ...] = GROUND_DEGREES
    # Figure-trading opt-in (finding #0072, figuration model only): when True the
    # running figure alternates between the soprano and bass registers across
    # spans (the BWV 856 trade -- the lead voice runs the fast figure while the
    # other sings a slow melodic walking line, roles trading between spans).
    # Defaults off so a composed prelude is byte-identical; an opt-in auditioned
    # by ear. Inert for every non-figuration model.
    figure_trading:         bool = False
    # Harmonic-shape selector for the figuration model (opt-in per genre YAML). "cycle"
    # (default) is the historical per-span descending-fifths walk (byte-identical);
    # "wtc_arc" is the whole-body single tonic-anchored arc -- a tonic-prolongation head,
    # one directed excursion, a dominant pedal and a tonic close (846) -- so the WTC
    # prelude harmony reposes and travels instead of churning one root per bar. Inert for
    # every non-figuration model.
    harmonic_shape:         str = "cycle"
    # The DEEP GRAMMAR this genre consumes (E2, analysis_harness.md S7.4): a name under
    # `data/grammars/` whose package registers a body renderer through
    # `grammar.grammar_registry`. When set it OVERRIDES the Form model's body at the one
    # dispatch point (`composition_model.base.render_body`); it does not imply a form, and
    # per-form orchestration stays in the model (S7.3).
    #
    # None for every genre today, which is what makes the bridge byte-identical: the
    # dispatch calls straight through to the model. It is None rather than "" because the
    # absence is a real state and an empty string would have to be tested for separately
    # from an unregistered name -- and an unregistered name must THROW, never fall back.
    grammar:                str | None = None
    # The Instrumentation axis (docs/Tier3_Design/three_voice_texture.md, TV-3): one
    # monophonic instrument file name per voice, e.g.
    # ("recorder_soprano", "recorder_alto", "recorder_tenor"). When set, the
    # driver scores each voice on its own instrument (a consort) instead of
    # the default harpsichord RH/LH pair. None = the keyboard default; len
    # equals voice_count when present.
    instrumentation:                 tuple[str, ...] | None = None
    # The consort (render_mix spec section 2): a named data/consorts/<name>.yaml
    # that binds an instrument to each voice AND carries the render mix (profile /
    # mix / pan / send / balance). It SUPERSEDES instrumentation (operator ruling
    # 2026-06-26): the binding drives the same Scoring instrumentation does, while the mix
    # half drives the post-engraving render. None = no consort (instrumentation or the
    # keyboard default). Mutually exclusive with instrumentation.
    consort:               str | None = None
    # Optional human TITLE (NAME) for the piece -- the clean name it carries in place of the
    # genre id in the engraved "<name> in <Key>"; e.g. "Bach_ritornello"
    # for the bwv1054 concerto-allegro (a GENERATED ritornello piece, not literally BWV 1054).
    # Sourced from the genre YAML `title:` OR the --title CLI flag (which overrides the YAML).
    # Two consumers read it: the ENGRAVED score title (ScoreHeader.display_title, underscores
    # read as spaces, the " in <Key>" tail ALWAYS appended -- so a set title still tracks the
    # home key) and the PUBLISH naming -- when set the publish stem is `NNN_<title>_<Key>_<Mode>`
    # with no consort suffix, when None the historical `NNN_<Genre>_<Key>_<Mode>[_<Consort>]`
    # applies and the engraved title falls back to the genre-derived name, so every genre that
    # names none is unchanged.
    title:                  str | None = None
    # The Form-axis lead-rotation strategy (Phase 4): how the lead hands off
    # across the development/peroration entries. "round_robin" is the
    # historical fixed alternation; "woven" is seed-varied. Drawn in the
    # planner (A005); defaults to round_robin so every existing genre is
    # byte-identical.
    lead_strategy:          str = LEAD_STRATEGY_DEFAULT
    # True only when the brief EXPLICITLY pinned `archetype` (the lab Family
    # control / an operator brief), False when `archetype` was seed-drawn from
    # the model's `archetype_bias` (#0101). The kopfmotiv archetype steer fires
    # ONLY on a pin (A005): corpus pieces never pin, so the engraved corpus is
    # byte-identical and no golden regen is needed; only pinned lab outputs
    # change, and those are ear-gated. Defaults False so every existing brief
    # and construction site is unaffected.
    archetype_pinned:       bool = False
    # Continuous flow (law D017): when True the piece inserts NO interior
    # cadences -- it modulates through passing modulations and closes only with
    # the final PAC (the Telemann fantaisie, a ground, a circle tour). Read from
    # the genre YAML `continuous_flow:` and honoured in the shared plan_spine ->
    # plan_cadences path (base + figuration/imitative). Defaults False so every
    # existing genre keeps its budgeted interior cadences (byte-identical).
    continuous_flow:        bool = False
    # Final-cadence family profile (cadence_redesign.md sec 6.2, the second cadence
    # knob beside continuous_flow, D016): which region of the final family this genre
    # draws its close from -- "authentic" (the default: an authentic octave/tenth
    # close, the ~91% corpus majority), "plain" (a dance, no 3-bar flourish), "grand"
    # (a prelude/ritornello leans grand), or an "attacca_half"/"attacca_phrygian"
    # profile that OPTS INTO a half/Phrygian final for a movement continuing attacca.
    # Read from the genre YAML `final_family:`; defaults so every genre stays authentic.
    final_family:           str = "authentic"
    # Da-capo ternary (ABA', grammar S9.7): when True the sectional model hand-builds a
    # home | excursion | home key journey at ~0.4/0.6, so two toccata frames flank a
    # shorter contrasting middle and the running texture RETURNS home for the reprise
    # (the Telemann fantaisie's dominant whole-piece form). Read from the genre YAML
    # `da_capo:`. Defaults False (the default sectional block-contrast is unchanged).
    da_capo:                bool = False
    # ENGRAVED metre (notation ONLY): when set, the score re-bars the whole-note compose bar onto
    # this finer metre -- a solo moto perpetuo reads as 2/4, not the cut-time 2/2 the seed drew --
    # while the audio, .note, .mid and checker keep the COMPOSE `metre`. It must evenly subdivide
    # the compose bar (build_score_source asserts the integer ratio). Read from the genre YAML
    # `engrave_metre:`. None (default) = engrave in the compose metre, so every genre is unchanged.
    engrave_metre:          tuple[int, int] | None = None
    # SOLO engraving (notation ONLY): when True the score puts EVERY voice on one treble staff (a
    # solo melodic instrument, not a keyboard grand staff) -- voice 0 the line, the sparse companion
    # / cadence voice sharing the staff with opposed stems. The audio and the 2-voice compose stream
    # are untouched. Read from the genre YAML `engrave_solo:`. Defaults False (grand-staff/one-per-
    # voice as before), so every existing genre is byte-identical.
    engrave_solo:           bool = False
    # The bass idiom (figuration/fortspinnung only): "pedal_leap" is the Rameau
    # clavecin carrier-swap-tied pedal+leap bass -- when the HIGH voice carries the
    # low voice HOLDS a pedal, and when the LOW voice carries (swap) it rides a
    # WIDE-LEAP arpeggio instead of the stepwise head. Read from the genre YAML
    # `bass_idiom:`. Defaults "none" so every existing genre is byte-identical;
    # inert for every non-fortspinnung model.
    bass_idiom:             str = "none"
    # Drone-bass opt-in (periodic gait only, the Rameau musette): when True the
    # gait bass becomes a re-struck tonic PEDAL -- the local key's root on every
    # strong beat, held bar to bar -- in place of the fresh per-beat chord tone.
    # Read from the genre YAML `bass_drone:` and carried onto each periodic
    # FigurationSpec. Defaults False so every existing genre is byte-identical;
    # inert for every non-periodic model.
    bass_drone:             bool = False
    # Confirm key-area arrivals with an ELIDED harmonic pivot (imitative model only, the
    # interior-cadence confirmation design): when True the imitative model turns on
    # `plan_harmonic_grid(pivot_seams=...)`, so each interior key SEAM is voiced as the
    # incoming key's applied dominant carried by the running figure -- the arrival is
    # announced (a leading tone into the new tonic) with no cadence stamp and no rhythm
    # change (D017 elided, axes.md S7). Read from the genre YAML `confirm_key_seams:`.
    # Defaults False so every existing genre is byte-identical; inert for non-imitative
    # models (which pass their own seam flags).
    confirm_key_seams:      bool = False

    # --- Device-schedule model (operator 2026-07-14) -------------------------------
    # The SLICE selecting the mined device grammar.yaml
    # (data/grammars/device_schedule/<slice>.yaml): `preludes` (125 movements) or
    # `inventions` (15). It named one of five prelude TYPES -- fortspinnung / imitative /
    # solo_moto_perpetuo / cadential_miniature / figural -- until 2026-08-03; those were the
    # deleted five-way classifier's buckets, carried no slice or corpus stamp, and their member
    # ids addressed the retired bach.db. "" = inert (every non-schedule model ignores it).
    # Read from the genre YAML `schedule_type:`.
    schedule_type:          str = ""
    # The register-hull SLICE whose mined frame this genre's register authority draws from
    # (data/mined/<slice>/register_frame.yaml): `preludes` or `inventions`. DISTINCT from
    # schedule_type -- the prelude walks the `motion_preludes` cell grammar but draws its register
    # frame from the all-92 `preludes` hull. "" = the genre has no register authority (the driver's
    # register step returns None); the canon takes the degenerate exempt path off its `canon:` lock,
    # not off a slice (register_authority_specs.md S4.7/S4.8). Read from the genre YAML
    # `register_slice:` (M010: membership is data, never a genre name in code -- finding #0339).
    register_slice:         str = ""
    # The longest run of ONE root the body's harmonic walk admits (harmonic_grammar._forbidden_next).
    # Defaults 2 -- Bach's own tail, keeping first-class prolongation -- so every genre that does not
    # set it is byte-identical. The prelude sets 1 (operator 2026-08-16): its spun figure re-seats to
    # the chord root and resets its rotation each bar, so a repeated root renders as a literally
    # identical bar that no develop mode can vary; forbidding two identical adjacent roots makes the
    # harmony move every bar and the surface move with it. Read from the genre YAML `body_max_root_run:`.
    body_max_root_run:      int = 2
    # WHERE the piece's invariant cell comes from -- `subject_generator` (the 2026-07-13 law's
    # kopfmotiv search) or `mined` (the slice's own cell vocabulary,
    # data/grammars/device_schedule/<schedule_type>_cells.yaml). The 2026-08-04 rescope made
    # this a genre PROPERTY rather than one global answer: a prelude cell is a FIGURE and is
    # drawn from the slice's mined vocabulary, but an imitative genre's cell is a SUBJECT and
    # the law still binds it to the generator. Defaults to the generator, so a genre opts IN
    # and one that says nothing is unchanged. Read from the genre YAML `cell_source:`.
    cell_source:            str = "subject_generator"
    # WHAT KIND of cell the generator is asked for -- the invocation contract selector
    # (prelude_subject_spine.md). `subject` is the fugal HEAD contract: the kopfmotiv-zone
    # rhythm geometry and the enumeration's memorability heuristics, including the mandatory
    # characteristic leap. `figure` is the motion-prelude contract: the statement must divide
    # the composing bar (so tiling states it whole, exactly as `_fits_metre` requires of a
    # mined cell) and no leap is REQUIRED -- BWV 863's mined motion-prelude figure spans no
    # interval wider than a third, so a required leap is contradicted by the slice.
    #
    # It is a separate field from `cell_source` because the two device_schedule genres BOTH
    # draw from the generator and need different contracts: the invention's cell is a subject,
    # the prelude's is a figure. Defaults to `subject`, so every existing genre -- the
    # invention included -- is byte-identical. Read from the genre YAML `cell_kind:`.
    cell_kind:              str = "subject"
    # R override for the length knob (repeatability in [0,1)); None = the grammar's default R.
    # Read from `schedule_r:` (or --schedule-r).
    schedule_r:             float | None = None
    # lambda in [0,1] (the fidelity dial): 1.0 = full type variety; <1 leans toward the
    # schedule_mold piece's form. Read from `schedule_lambda:`.
    schedule_lambda:        float = 1.0
    # The mold piece_id for lambda<1 ("in the mold of BWV X"); None = pure type variety.
    # Read from `schedule_mold:`.
    schedule_mold:          int | None = None
    # The requested piece length in bars for a device_schedule genre (from --bars). When set, the
    # device walk is LENGTH-TARGETED -- it draws mined devices until their spans fill this many bars
    # and the piece is exactly this long, so the SEED varies the content (which devices/cells) and the
    # REQUEST fixes the length (any seed -> ~this many bars). None = length is EMERGENT from R (the
    # per-seed spun-tour length). Stamped from the driver's requested total_bars (finding 0163 follow-on).
    schedule_bars:          int | None = None

    # --- Recipe-driven realizer (recipe_driven_realizer.md, 2026-07-16) --------------
    # The figuration engine (the "one big knob", D016): "legacy" (the budget-compute figure
    # renderers) or "vm" (the mined-grammar realizer, src/realizer/). The VM lands DARK and is
    # flipped per genre only after that genre's round-trip passes; a genre's surface is produced
    # ENTIRELY by one engine (A002 migration invariant). Read from the genre YAML `realizer:` /
    # the --realizer CLI override. Defaults "legacy" so every existing genre is unchanged; inert
    # for every non-device_schedule model (only its render_body branches on it).
    realizer:               str = "legacy"
    # The declared LOAN of another slice's mined figures (#0292, T5). Set ONLY by
    # `--borrow-mine <slice>`; the genre loader never reads it, because a borrow is a
    # development act, not a genre property -- `borrow_mine:` in data/genres/ would make it
    # permanent by accident, which is the defect it exists to expose, with extra steps.
    # Empty means no loan. When set, it is recorded in the .trace and the piece header so a
    # borrowed piece is identifiable FROM ITS OWN OUTPUT.
    borrow_mine:            str = ""
    # The genre's figuration GRAIN (the subdivision the mined currency is conditioned onto,
    # condition_currency S6.4): 16 = the corpus dominant (a 16th-note prelude). A brief/genre knob
    # (D016), NOT a corpus read. Read from the genre YAML `base_subdivision:`. Inert unless
    # realizer=="vm"; defaults 16.
    base_subdivision:       int = 16

    # --- Surface algebra (surface_algebra.md S7.3) -----------------------------------
    # The surface DECLARATION (a SurfaceRecipe: one primitive from each of the five families) when the
    # genre YAML carries a `surface:` block. When set, a periodic body span renders through the ONE
    # recipe-driven render_surface instead of the bespoke render_arioso/render_gait (strangler-fig,
    # ear-gated). Read from the genre YAML `surface:` via surface_recipe_from_block. Defaults None so
    # every existing genre keeps its bespoke render_body (byte-identical).
    surface:                "SurfaceRecipe | None" = None

    # --- Canon (finding #0136) -------------------------------------------------------
    # The dux/comes LOCK (a CanonLock: the fixed distance and interval the derived voice
    # is minted by) when the genre YAML carries a `canon:` block. Read and validated
    # against the genre's `ground:` by canon.canon_lock.lock_from_block. Only the canon
    # Form reads it; defaults None, so every other genre is untouched.
    canon:                  "CanonLock | None" = None
    # The general canon SPEC (docs/Tier3_Design/canon_engine.md), resolved beside the
    # CanonLock through the staged migration (design section 11): the shipped v1 block is
    # TRANSLATED to it, a v2 block or preset parsed into it. Carried unused until the
    # general engine consumes it (Stage 2); defaults None, so every non-canon genre is
    # untouched and the v1 CanonLock path stays byte-identical.
    canon_spec:             "CanonSpec | None" = None
    # A PINNED DCP subject: the `stem` of one committed library row (e.g.
    # "prize_C_4_250"). When set, `DcpSubjectSource` returns exactly that subject
    # instead of the seed-indexed draw -- the sanctioned way to compose a NAMED
    # prize (the `--subject` CLI flag), not a model-override hack. It must exist in
    # the frame the brief resolves to, or the source throws. None = the normal
    # seed-indexed draw, so every existing brief is unaffected.
    subject_stem:           str | None = None
    # The INTRICACY of the counterpoint this movement draws (settled 2026-08-19): an
    # ORDERED rung over the DCP subject library's invertibility profile, so "sometimes"
    # the movement is a tour-de-force and otherwise it is not. `ordinary` (default) draws
    # from any legal subject; `rich` requires double counterpoint at the tenth AND twelfth
    # (the valuable, voice-generating invertibilities); `tour_de_force` requires that AND a
    # viable stretto (the prize); `grail` requires that AND a viable MIRROR stretto (the full
    # four-capability grail -- the duetto genre draws it, bicinium_genre.md S1.4). The OCTAVE
    # is a measured capability, never a rung requirement. Read from the genre YAML `intricacy:`
    # or the `--intricacy` CLI flag and consumed by DcpSubjectSource, which filters the
    # seed-indexed draw to the chosen stratum. Default `ordinary`, so intricacy is OPT-IN and
    # every existing brief is unaffected. Inert when a `subject_stem` pin names one exact row.
    intricacy:              str = INTRICACY_DEFAULT

    # --- The duetto/bicinium device schedule (bicinium_genre.md S1.2-1.3) -------------
    # The DISPLAY genre's identity: it EXHIBITS a grail subject's certified double-counterpoint
    # capabilities as an ordered build. These three knobs are OFF by default everywhere else, so
    # every non-duetto genre plans identically (additive proof S1.5). Read from the genre YAML's
    # nested `duetto:` block; each guards a device branch in the entry/episode planners.
    #
    # `deploy_exchange`: the certified double-counterpoint interval NUMBERS (8/10/12) whose voice
    # EXCHANGE the piece stages, in build order (octave, then tenth, then twelfth). Empty = no
    # scheduled exchange (the invention's generic ambitus swap is untouched).
    deploy_exchange:        tuple[int, ...] = ()
    # `deploy_mirror_stretto`: stage the mirror-stretto (subject vs its own melodic inversion) at
    # the climax when the pair certifies one (pair.inversion_stretto_offsets). False = never.
    deploy_mirror_stretto:  bool = False
    # `pseudo_third_voice`: swell to a near-three-voice texture over the 10th-exchange span by
    # doubling one line in parallel 3rds/10ths (the 10th-invertibility's own gift, Fux). False = off.
    pseudo_third_voice:     bool = False
    # `implied_polyphony`: write a development episode's running voice as a two-band compound melody
    # (a chord-tone axis alternating with a chord tone a fifth away -- Bach's signature "one line
    # implies several", D5) so the two real voices imply a third (Device E, S3.3b). False = off.
    implied_polyphony:      bool = False
    # A TRANSIENT draw offset (operator ruling 2026-08-31), like the driver's `schedule_bars`
    # replace: the SUBSTITUTE-ON-REFUSE loop advances it 0,1,2,... so `DcpSubjectSource` draws
    # `pool[(seed + draw_offset) % len]` -- the NEXT pool subject -- when the woven realizer honestly
    # refuses the current one (no gate-clean assembly). The plan is FORM (pair-invariant), reused
    # across the substitution; only the drawn MATERIAL advances. 0 (the default) is the byte-identical
    # first draw; a `subject_stem` pin ignores it (a pin bypasses the pool index entirely).
    draw_offset:            int = 0
