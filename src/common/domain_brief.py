# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The resolved-brief aggregate dataclass (see common.domain facade)."""

from dataclasses import dataclass
from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from common.constants import (
    DEFAULT_TEMPO_BPM,
    GROUND_DEGREES,
    HUMANISATION_DEFAULT_INTENSITY,
    INTRICACY_DEFAULT,
    LEAD_STRATEGY_DEFAULT,
    SUBJECT_LIBRARY_DEFAULT,
    SUBJECT_RHYTHM_DEFAULT,
)
from common.domain_canon import CanonLock, CanonSpec
from common.domain_brief_gestures import BriefGestures
from common.domain_surface import SurfaceRecipe
from common.domain_woven_idioms import WovenIdioms

@dataclass(frozen=True)
class ResolvedBrief(BriefGestures):
    genre:                  str
    affect:                 str
    mode:                   str              # "major" | "minor"
    home_key:               str
    subject_key_path:       list[str]        # concrete key strings
    answer_key_path:        list[str] | None # None unless subject_modulates
    archetype:              str
    metre:                  tuple[int, int]
    voice_count:            int              # the PART count: every part the scoring carries
    # The THEMATIC count: the parts that carry the subject (the formation's `eligible`, brief_voice_count.
    # thematic_voices_of) -- what the imitative Form plans. Equal to voice_count on every shipped formation (the one
    # with accompanying parts, trio_continuo's 2 of 4, was deleted 2026-10-07). Recorded, never commanded
    # (brief_keys.RECORDED_KEYS).
    thematic_voices:        int
    subject_length_bars:    int              # fixed subject length in bars
    inversion_distances:    list[int]
    stretto:                str              # "none" | "optional" | "required"
    opening_degree:         int              # 1 or 5
    harmonic_rhythm:        str              # "bar" | "half_bar" | "beat"
    scope:                  str              # "short" | "medium" | "extended"
    opening_octave:         int
    subject_modulates:      bool
    answer_interval:        int              # 5 (5th) or 8 (octave)
    exordium:               str              # recipe name, e.g. "standard_exposition"
    seed:                   int
    rhythmic_archetype:     str              # from affect
    # Humanisation expressive intensity in [0, 1], owned by the genre
    # (performance is otherwise out of scope; humanisation is the
    # exception). The single knob the operator twiddles per genre; it
    # scales the whole performance layer at render time.
    humanisation_intensity: float = HUMANISATION_DEFAULT_INTENSITY
    # Playback tempo (quarter-note BPM), owned by the genre like the
    # humanisation knob: a dance carries its characteristic speed. The CLI
    # may override it; absent both, DEFAULT_TEMPO_BPM applies. Derived in the
    # planner from tempo_term x metre x the PLANNER's own prevailing density
    # (finding #0065) when the genre/CLI declare no explicit tempo. That density
    # is `planner.tempo._counted_density`, counted off the genre grain
    # (base_subdivision) and the metre; it was never the affect's retired
    # `notes_per_bar` (#0440), which reached no planner.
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
    # (docs/Tier1_Normative/definitions.md, Form), one of composition_model.MODELS.
    # "imitative" is the subject/answer machine; the prelude is "device_schedule"
    # (the "figuration" Form it once used was excised at T10). Many genres share one
    # model. Defaults to "imitative" so every existing genre and construction site
    # is unaffected.
    composition_model:      str = "imitative"
    # A now-INERT figure-family label: the figuration Form that dispatched on it (Probe 2,
    # the #0070 idiom lock) was excised at T10 and nothing reads it; device_schedule stamps
    # the real family on each FigurationSpec (brief_resolver_genre._resolve_figure_family).
    figure_family:          str = "arpeggio"
    # The two-voice CONTRACT of a device-schedule piece (common.constants_two_voice_contract;
    # prelude_break_plan.md B1, operator decision 1: a genre PRESET, never a drawn rate). The
    # `prelude` names the swap dialogue, the praeludium the fixed leaping bass. Read by
    # the device ISA alone; inert on every other Form.
    contract:               str = CONTRACT_SWAP_DIALOGUE
    # The genre's TEXTURE PRESET (prelude_voices.md S4.3; `texture:`, resolved by
    # brief_resolver_texture): one file under data/grammars/device_schedule/textures/. Required on a
    # spun-path Form (device_schedule, prelude_arch) at any voice count, refused on every other ("").
    texture:                str = ""
    # The Occasion vector (genre_taxonomy.md S3): the piece's title / rhetorical
    # function (prelude, minuet, fugue, ...). Resolved from `genre`/`--occasion`
    # via the legality matrix; informational on the brief (the occasion's
    # legal-form gate has already fired in the resolver). Defaults to the genre
    # name so every pre-taxonomy construction site is unaffected.
    occasion:               str = ""
    # The Idiom vector (genre_taxonomy.md S3): the surface manner. Seed-drawn or
    # pinned from the (occasion, Form) legal set. No Form dispatches its render on it
    # (the figuration Form that did was excised at T10): it sets the `continuous_flow`
    # default and prints in the score header. None on a Form that admits no idiom
    # (device_schedule, prelude_arch, the assembly container). Defaults to broken_chord, the
    # historical figuration surface, so an un-migrated brief is byte-identical.
    idiom:                  str | None = "broken_chord"
    # The recurring ground: substrate degrees, one per bar (written for the variation Form,
    # genre_taxonomy.md Phase 3, excised since). Read from the genre YAML `ground:` field;
    # defaults to GROUND_DEGREES. The canon Forms read it -- its length is the canon distance
    # (canon_model, canon_engine_model, canon_draw); every other Form ignores it.
    ground_degrees:         tuple[int, ...] = GROUND_DEGREES
    # The consort (render_mix spec section 2): a named data/consorts/<name>.yaml
    # that names a formation, binds an instrument to each part AND carries the render mix
    # (profile / mix / pan / send / balance). The loader splits it: the FormationBinding
    # drives the Scoring (scoring_from_formation), while the mix half drives the
    # post-engraving render. None = no consort: the genre composes on the default binding
    # (data/formations/_defaults.yaml).
    consort:               str | None = None
    # Optional human TITLE (NAME) for the piece -- the clean name it carries in place of the
    # genre id in the engraved "<name> in <Key>"; e.g. "Goldberg_Aria" for a genre whose
    # registry id is not the piece's human title.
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
    # (a prelude leans grand), or an "attacca_half"/"attacca_phrygian"
    # profile that OPTS INTO a half/Phrygian final for a movement continuing attacca.
    # Read from the genre YAML `final_family:`; defaults so every genre stays authentic.
    final_family:           str = "authentic"
    # ENGRAVED metre (notation ONLY): when set, the score re-bars the whole-note compose bar onto
    # this finer metre -- a solo moto perpetuo reads as 2/4, not the cut-time 2/2 the seed drew --
    # while the audio, .note, .mid and checker keep the COMPOSE `metre`. It must evenly subdivide
    # the compose bar (build_score_source asserts the integer ratio). Read from the genre YAML
    # `engrave_metre:`. None (default) = engrave in the compose metre, so every genre is unchanged.
    engrave_metre:          tuple[int, int] | None = None
    # SOLO engraving (notation ONLY): when True the score puts EVERY voice on ONE staff (a solo
    # melodic instrument, not a keyboard grand staff), its clef read off the part's own register
    # (output/staff_clef.py: treble for a violin, bass for a cello) -- voice 0 the line, the sparse
    # companion / cadence voice sharing the staff with opposed stems. The audio and the compose stream
    # are untouched. Read from the genre YAML `engrave_solo:`. Defaults False (grand-staff/one-per-
    # voice as before), so every existing genre is byte-identical.
    engrave_solo:           bool = False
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
    # Carry the interior cadence on the running surface instead of stamping it (#0490, operator
    # ruling 2026-09-19 by ear: "the motor should THIN, not HALT"). When True the interior draw
    # takes `comma_corrente` -- the comma's bass clausula note for note, so the declared harmonic
    # rhythm is unchanged (#0393), with the SOPRANO running four notes into the arrival instead of
    # both voices halting on the same two long notes. Read from the genre YAML
    # `carry_interior_cadence:`. Defaults False, so every genre without it is byte-identical; it
    # does nothing on its own in a genre that takes no interior cadence at all (`continuous_flow`).
    carry_interior_cadence: bool = False
    # Draw each diatonic grid slot's chord QUALITY from the mined table (imitative model only; #0384,
    # planner_authority.md S11.7e): when True the imitative model passes `plan_harmonic_grid(quality=...)`,
    # as the prelude always does. Read from the genre YAML `draw_chord_quality:`. Defaults False, and no
    # shipped genre sets it until its ear A/B is heard (operator ruling 2026-09-15), so every genre is
    # byte-identical.
    draw_chord_quality:     bool = False
    # Woven EPISODES draw their sequence step (2026-10-03, `planner.episode_sequence_draw`): the slice of
    # data/mined/nvoice/episode_sequences each episode's step is drawn from, no two adjacent alike, the weave's march
    # following the planned roots. Read from the genre YAML `episode_sequences:`. "": no draw, byte-identical.
    episode_sequences:      str = ""
    # The woven IDIOMS (`common.domain_woven_idioms`): the episode population the FRAGEN episodes follow
    # (`episode_idiom:`, the walking-bass switch) and the restatement slice the middle statements are varied by
    # (`restatement_variation:`, toccata_implement.md S4a, V). Read flat from the genre or suite YAML, written flat to
    # the `.brief`. Empty: the march, every statement plain -- byte-identical.
    woven_idioms:           WovenIdioms = WovenIdioms()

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
    # The promoted DEVICE GRAMMAR an imitative genre's development walks
    # (data/grammars/device_schedule/<slice>.yaml): the walk cuts the development into a ground
    # block and its panels, and the ground's trade cells draw their links from the same slice's
    # mined entry spacing (fingerprints W1). "" = the genre declares none, which the imitative
    # model REFUSES at plan time (L021: no default slice). DISTINCT from `schedule_type`, which is
    # the device-schedule Form's own slice -- the composing-metre draw and the mined gate key on
    # THAT, never on this one, so naming the invention's grammar here cannot route its metre
    # through the inventions cell pool.
    device_grammar:         str = ""
    # The corpus SLICE whose mined interior-cadence table (data/mined/<slice>/interior_cadence.yaml)
    # grades each interior key seam (fingerprints W3, planner.seam_grade_draw): its own slice where
    # that slice's evidence suffices, otherwise the `inventions` table as a DECLARED PROXY (charter
    # S5.1 item 8; "suffices" = no single work holds more than half the cleaned rows, enforced by the
    # loader). Read from the genre YAML `cadence_vocabulary:` through `brief_slice.slice_name`, which
    # refuses a path. "" alongside `confirm_key_seams` is REFUSED at the draw (L021: no default slice).
    cadence_vocabulary:     str = ""
    # The slice a Form plans from, named by the genre YAML's `plan_models:` (M010: membership is
    # DATA, never a genre name in code): a solo line's rule files, `data/grammars/<slice>/` (the passage engine's
    # `frame.yaml` and `passages.yaml`); the sectional Form's mined witness rows, `data/mined/<slice>/t1.yaml`
    # (docs/Tier3_Design/toccata.md S6d); the periodic Form's measured binary plan, `data/mined/<slice>/
    # binary_plan.yaml` (planner.binary_plan, scarlatti_genre.md S4 G1) -- "" (every dance) keeps the dominant at
    # the midpoint. The key keeps its name from the weave's model files, which left
    # with the weave (cello_prelude_passage.md S5.5).
    plan_models:            str = ""
    # Which LINE ENGINE plans and draws a solo line (`composition_model.solo_line_engines`: registry
    # dispatch, A001), named by the genre YAML's `line_engine:` -- `passage` is both preludes'. "" = the
    # genre declares none, which the solo line REFUSES at dispatch, naming the legal set (L021: no
    # default engine). Read by nothing off the solo line.
    line_engine:            str = ""
    # The corpus slice whose promoted WALK grammar (`data/grammars/<slice>/walk_free.yaml`: the free
    # moves and holds, and the applied-dominant shares) a solo line's harmonic walk follows, named by
    # the genre YAML's `walk_grammar:`. Its own key because a family can walk on another family's
    # grammar while its plan is its own (`docs/Tier3_Design/violin_prelude.md` S11.7; both preludes walk the
    # shared `bowed_prelude`, cello_prelude_passage.md S5.3). "" = none, which the passage engine REFUSES
    # (L021: no default slice).
    walk_grammar:           str = ""
    # The longest run of ONE root the body's harmonic walk admits (harmonic_grammar_sampler.
    # _violates_tail). Defaults 2 -- Bach's own tail, keeping first-class prolongation -- so every genre
    # that does not set it is byte-identical. The prelude sets 1 (operator 2026-08-16): its spun figure
    # re-seats to the chord root and resets its rotation each bar, so a repeated root renders as a
    # literally identical bar that no develop mode can vary; forbidding two identical adjacent roots
    # makes the harmony move every bar and the surface move with it. Since #0527 the law binds the roots
    # that SOUND: pitch-class root sets across key seams, and the bars later passes fix (the final prep,
    # the seam pivots, the gather's arc) stated to the walk as fixed roots -- only the gather's authored
    # held V7 is exempt. Read from the genre YAML `body_max_root_run:`.
    body_max_root_run:      int = 2
    # The genre's AUTHORED body range in bars, [lo, hi] (genre YAML `body_bars_range:`), drawn by seed on
    # the imitative Form's length route (formal_planner._genre_length_bounds) -- None: the genre takes its
    # mined length or its Form's default. A length nobody mined is genre DATA, never a code table (M010).
    body_bars_range:        tuple[int, int] | None = None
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
    # the composing bar and repeat on its beats (exactly as `device_schedule_cell_metre.
    # cell_fits_metre` requires of a mined cell) and no leap is REQUIRED -- BWV 863's mined motion-prelude figure spans no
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
    # WHICH subject library `subject_stem` is pinned FROM (operator ruling 2026-09-19). `committed`
    # (the default) is the swept DCP library every genre draws; `imported` is the pin-only tree of
    # subjects read from the operator's own `.mid` (tools/dcp_subject_import.py). A NAME from
    # common.constants.SUBJECT_LIBRARIES, never a path: subject_dcp_frame.library_root looks the
    # root up, so no brief text becomes a path component. Default `committed`, so every existing
    # brief resolves the same library it always did.
    subject_library:        str = SUBJECT_LIBRARY_DEFAULT
    # A GIVEN TUNE read from its source at compose time (partite_genre.md S13): the NAME of a `.mid` in the
    # imported library's `_sources/` (subject_import_tune.tune_path checks it is a word, never a path), whose own key
    # signature names its key. Only the cantus variation Form reads it; it takes a tune OR a `subject_stem` pin,
    # never both. None, so every existing brief is unaffected.
    tune:                   str | None = None
    # The INTRICACY of the counterpoint this movement draws (settled 2026-08-19): an
    # ORDERED rung over the DCP subject library's invertibility profile, so "sometimes"
    # the movement is a tour-de-force and otherwise it is not. `ordinary` (default) draws
    # from any legal subject; `rich` requires double counterpoint at the tenth AND twelfth
    # (the valuable, voice-generating invertibilities); `tour_de_force` requires that AND a
    # viable stretto (the prize); `grail` requires that AND a viable MIRROR stretto (the full
    # four-capability grail -- the duetto genre draws it, duetto_genre.md S1.4). The OCTAVE
    # is a measured capability, never a rung requirement. Read from the genre YAML `intricacy:`
    # or the `--intricacy` CLI flag and consumed by DcpSubjectSource, which filters the
    # seed-indexed draw to the chosen stratum. Default `ordinary`, so intricacy is OPT-IN and
    # every existing brief is unaffected. Inert when a `subject_stem` pin names one exact row.
    intricacy:              str = INTRICACY_DEFAULT
    # WHICH mined rhythm table the product-A subject COMPOSER draws from (canon_breathing_solution.md
    # Stage A1): `inventions` (the default -- the invention/sinfonia grammar the composer was built
    # on, a crotchet ceiling and no rests) or `canon` (the canon rhythm mine, where a canonic voice
    # holds at least a minim and rests 4-20% of the time). Read from the genre YAML
    # `subject_rhythm_source:` and consumed by `DcpSubjectSource.generate_subject`, which builds the
    # `RhythmSource` the composer draws its window, breath and close arrival from. Default
    # `inventions`, so every existing genre composes what it always did.
    subject_rhythm_source:  str = SUBJECT_RHYTHM_DEFAULT
    # Whether the drawn countersubject was chosen for DOUBLE-COUNTERPOINT capability or for its LINE
    # (operator ruling 2026-09-15, sg_engaging_subjects_solution.md 4.6). `true` (the default) draws
    # the invertible library frame, where the intricacy rungs live; `false` draws its `_line` frame,
    # whose countersubject is chosen for its line -- still octave-invertible, because the imitative
    # exposition sounds it above the answer. No line frame is built yet (its countersubject is to be
    # constructed), so every shipped genre sets true. Read from the genre YAML `invertible:` and consumed
    # by DcpSubjectSource; `false` admits only the `solo` and `ordinary` rungs.
    invertible:             bool = True

    # --- The device schedule (duetto_genre.md S1.2-1.3) -----------------------------
    # The DISPLAY genre's identity: it EXHIBITS a grail subject's certified double-counterpoint
    # capabilities as an ordered build. Read from the genre YAML's nested `duetto:` block -- a
    # SCHEMA key read for every genre (M010), not a genre pick; each knob guards a device branch in
    # the entry/episode planners. OFF by default, so a genre declaring no block plans identically
    # (additive proof S1.5). Declared by the duetto (all four) and, since the operator's 2026-09-22
    # ruling reversing 2026-08-16 (#0496 axis 1), by the INVENTION (`deploy_exchange: [8]` and
    # `deploy_mirror_stretto: true`).
    #
    # `deploy_exchange`: the certified double-counterpoint interval NUMBERS (8/10/12) whose voice
    # EXCHANGE the piece stages, in build order (octave, then tenth, then twelfth). Empty = no
    # scheduled exchange, and the genre keeps the generic ambitus-chosen swap on its panels.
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
    # replace: a woven piece's plan walk (`driver_weave.plannable`) advances it 0,1,2,... so `DcpSubjectSource` draws
    # `pool[(seed + draw_offset) % len]` -- the NEXT pool subject -- when the planner refuses the current one or its
    # certificate does not cover its plan; each subject is planned on its own (his R17). 0 (the default) is the byte-identical
    # first draw; a `subject_stem` pin ignores it (a pin bypasses the pool index entirely).
    draw_offset:            int = 0

    @property
    def draws_register_frame(self) -> bool:
        """Whether the planner draws this piece a REGISTER FRAME (formal_planner.plan, S1.0 C8): exactly when
        the genre declares a `register_slice:` and is no canon, whose by-construction band is its own
        (register_authority_specs.md S4.7). The rule's one statement: the planner that draws the frame, the
        register step that scripts it and the engraver that homes staves on it all ask here (S1.0 C21)."""
        return bool(self.register_slice) and self.canon is None
