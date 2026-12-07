# Grammar

## Overview

This document defines the formal structure of data types and
YAML files. Terminal symbols must match definitions.md exactly.

Only types present in the domain modules under `src/common/` and YAML files present in `data/`
are listed here. Aspirational types belong in Tier3_Design.

---

## Domain Types (src/common/)

```
Note            ::= pitch: INT            # concert-pitch MIDI
                    onset: FRACTION        # from piece start (a Ticks, definitions.md §1.1)
                    duration: FRACTION     # > 0 (a Ticks)
                    voice: NAT             # 0-based
                    degree: DEGREE         # 1-based, in the local key
                    local_key: KEY_STRING | NULL   # default NULL
                    ornament: STRING | NULL        # default NULL; a planned ornament sign (D010)
                    grip: BOOL                     # default false; a grip tone (vocabulary.md §5)

Instrument      ::= name: STRING
                    sounding_low: INT
                    sounding_high: INT
                    written_low: INT
                    written_high: INT
                    transposition: INT     # semitones; 0 for non-transposing
                    monophonic: BOOL
                    requires_rest: BOOL             # wind body breathes; default False
                    breath_unit: FRACTION | NULL    # breath span, whole notes; None unless requires_rest
                    # (plus tessitura / gm_program / body / harmonics_fundamental)

# InstrumentProfile RETIRED (2026-07-10): the scalar genre-authored profile is
# gone; breath lives on Instrument / VoiceCapability above (from the instrument
# YAML actuator). The per-instrument PHYSICAL leap ceiling was EXCISED entire
# (operator ruling 2026-08-31): there is no `physical_max_leap` / actuator
# `max_leap` / `physical_leap` fault any more.
#
# IntervalVocabulary RETIRED (operator ruling 2026-09-21, #0440): step_bias /
# max_leap_semitones / ascending_bias / chromaticism /
# min_characteristic_leap_semitones were parsed from the affect, carried on the
# ResolvedBrief and read by no generator. The dataclass, the affect block and the
# brief field are all gone; there is no STYLISTIC leap ceiling either.

Scoring         ::= assignments: { NAT: Instrument }
                    formation: formation | NULL   # the Formation scored from
                                                  # (driver_scoring.scoring_from_formation); NULL
                                                  # only for a hand-built test scoring
                    # preferences RETIRED at the parts core's K12 (nvoice_parts.md S10.6 item
                    # 157): no reader; the engraving tie-break it served reads the formation's
                    # body order since K9a.

SubjectZones    ::= kopfmotiv_end: INT
                    fortspinnung_end: INT
                    kadenz_end: INT
                    codetta_end: INT | NULL

GeneratedSubjectPair ::= subject_degrees: [DEGREE+]
                         subject_durations: [FRACTION+]
                         answer_degrees: [DEGREE+]
                         answer_durations: [FRACTION+]
                         answer_type: "tonal" | "real"
                         cs1_degrees: [DEGREE+]
                         cs1_durations: [FRACTION+]
                         cs2_degrees: [DEGREE+] | NULL
                         cs2_durations: [FRACTION+] | NULL
                         zones: SubjectZones
                         home_key: KEY_STRING
                         metre: (POS_INT, POS_INT)
                         cs1_transform: STRING             # "solo" on a subject-only pair
                         cs2_transform: STRING | NULL
                         cell_catalogue: OBJECT | NULL
                         # (plus pitch levels, alterations, stretto offsets, invertibility and the
                         # source stem: src/common/domain_subject.py, rebuilt from a DCP library row
                         # by subject_dcp_render.pair_from_survivor)

EntrySpec       ::= bar: POS_INT
                    local_key: KEY_STRING
                    lead_voice: NAT                       # the PLANNED lead part
                    treatment: TREATMENT
                    register: { NAT: (INT, INT) }
                    delay: FRACTION | NULL
                    entry_bars: POS_INT                   # bars CLAIMED; never counts `delay` (#0500)
                    octaves: { NAT: [INT+] }
                    key_windows: [(FRACTION, KEY_STRING)*]  # default []; only the exposition's tonal
                                                          # answer (#0436)
                    cause: STRING                         # default ""; ENTRY_CAUSES
                                                          # (common.domain_development)
                    combination: NAT | NULL               # default NULL; the ExhibitionLedger ordinal
                    overhang: FRACTION                    # default 0; whole notes sounded past the
                                                          # claimed bars (#0500)
                    start_offset: FRACTION                # default 0; whole notes into `bar` (#0526)
                    carry: FRACTION                       # default 0; the overhang the leader alone sounds
                    sounding_parts: [NAT, NAT+] | NULL    # default NULL (= lead_voice alone); distinct;
                                                          # a stretto's lead, then the part that
                                                          # answered it, woven (a deployed stretto's,
                                                          # written after the weave) or block (every
                                                          # stretto's and mirror_stretto's lead and
                                                          # companion), read only by the mix (WS and
                                                          # WS2, 2026-09-30, nvoice_parts.md S10.6
                                                          # items 150-151, 164)

EpisodeSpec     ::= start_bar: POS_INT
                    bars: POS_INT
                    from_key: KEY_STRING
                    to_key: KEY_STRING
                    lead_voice: NAT
                    follower_voice: NAT               # != lead_voice: the lead's companion
                    skeleton: PairedSkeleton          # the paired fragment the episode sequences
                    transposition_interval: INT       # signed diatonic steps per repetition
                    repetition_count: POS_INT
                    fragmentation_schedule: [NAT+]    # per repetition: skeleton notes used
                    transform_schedule: [STRING+]     # per repetition: the leader's transform
                    follower_transform_schedule: [STRING+]
                    register: { NAT: (INT, INT) }
                    opening_octave: { NAT: INT }      # the planner's opening octave per voice (L025)
                    start_offset: FRACTION            # default 0; whole notes into start_bar
                    # (plus pl_offset, exchange_at / exchange_interval, pseudo_third_voice,
                    # implied_polyphony, target_pitch_level, harmonic_progression, device,
                    # sequence_step, root_pin, material, laps, returns: src/common/domain_plan.py)

CadenceSpec     ::= bar: POS_INT
                    cadence_type: "PAC" | "HC" | "IAC" | "DC"
                    local_key: KEY_STRING
                    suspension: "4-3" | "7-6" | "9-8" | NULL
                    bars: POS_INT
                    octaves: { NAT: [INT+] }

DramaturgicArc  ::= climax_bar: POS_INT
                    tension_curve: [FLOAT+]
                    register_apex: { NAT: INT }   # per-voice apex, keyed by voice index

FormalPlan      ::= genre: STRING
                    voice_count: POS_INT
                    total_bars: POS_INT
                    body_bars: POS_INT
                    bar_length: FRACTION
                    harmonic_grid: HarmonicGrid
                    entries: [EntrySpec*]                 # empty on a Form that states no subject entry
                    episodes: [EpisodeSpec*]              # empty on every Form that plans none: the
                                                          # spun, periodic, canon and solo_line Forms
                    cadences: [CadenceSpec+]
                    arc: DramaturgicArc
                    coverage_validated: BOOL
                    owner_schedule: OwnerSchedule | NULL  # the spun-path Forms' plan (S1.0 C3); NULL
                                                          # for every Form that plans none
                    register_frame: RegisterFrame | NULL  # drawn before the spans (S1.0 C8); NULL
                                                          # unless ResolvedBrief.draws_register_frame
                                                          # (a register_slice and no canon lock)
                    # (plus figurations, key_areas, close_plan, canon, ground, breath_plan,
                    # break_plan, line, presence_rests and the rest: src/common/domain_form.py)

RegisterFrame   ::= home: { NAT: HomeBand }               # voice -> the band it lives in
                    shape: { NAT: STRING }                # voice -> REGISTER_SHAPE_CLASSES
                    apex: ApexSpan                        # the summit's bar span and pitch per voice
                    opening: { NAT: INT }                 # voice -> semitones from its home at bar 1
                    gather: GatherSpec                    # the pre-close gather target per voice
                    home_shift: HomeShift | NULL          # (the S2 `inner: { NAT: InnerRank }` was
                                                          # deleted at the parts core's K8: from KB3 a
                                                          # middle part is framed by its own artefact row)

OwnerSchedule   ::= turns: [OwnerTurn+]                   # contiguous, maximal (adjacent turns differ
                                                          # in owner or cause), one owner per body bar
OwnerTurn       ::= start: POS_INT  bars: POS_INT
                    owner: NAT                            # a PART index, formation part order (K2)
                    cause: "swap_turn" | "migration" | "solo" | "develop" | "spin" | "pedal" | "phase"
                         | "entry" | "episode" | "swell"  # OWNER_CAUSES (common/constants_texture.py)
                    co_owner: NAT | NULL                  # a co-run turn's second part (none before A3b)
                    mark: { "entry" | "yield" | "echo" }  # the hand-off INTO the turn; only where the
                                                          # owner changes (planned from T1)

ResolvedBrief   ::= genre: STRING
                    variant: STRING?                       # named inline genre settings, if selected
                    ornamentation: 'plain' | 'moderate' | 'ornate'  # defaults to plain
                    playback_tempo_bpm: POS_INT | NULL  # optional per-run playback override
                    affect: STRING
                    mode: "major" | "minor"
                    home_key: KEY_STRING
                    subject_key_path: [KEY_STRING+]
                    answer_key_path: [KEY_STRING+] | NULL
                    archetype: STRING
                    metre: (POS_INT, POS_INT)
                    voice_count: POS_INT
                    subject_length_bars: POS_INT
                    inversion_distances: [INT+]
                    stretto: "none" | "optional" | "required"
                    opening_degree: DEGREE
                    harmonic_rhythm: "bar" | "half_bar" | "beat"
                    scope: "short" | "medium" | "extended"
                    opening_octave: INT
                    subject_modulates: BOOL
                    answer_interval: 5 | 8
                    exordium: STRING
                    seed: INT
                    rhythmic_archetype: STRING
                    contract: "swap_dialogue"             # default "swap_dialogue"
                    texture: STRING                       # the texture_preset stem; "" on a Form
                                                          # whose requires_texture is unset
                    register_slice: STRING                # the mined slice whose register frame
                                                          # the genre draws; "" for none
                    # sequenceability_weight / notes_per_bar / contour /
                    # interval_vocabulary: REMOVED 2026-09-21 (#0440) -- parsed and
                    # carried here, read by no planner, realizer or checker.

SubjectScore    ::= inversion_consonance: FLOAT
                    tonal_answer_compat: FLOAT
                    cell_independence: FLOAT
                    melodic_quality: FLOAT
                    cell_sequenceability: FLOAT
                    overall: FLOAT
                    genre_type: "fugue" | "invention"
                    cs_rhythmic_complementarity: FLOAT
                    cs_melodic_quality: FLOAT
                    pair_sequenceability: FLOAT
                    fragment_yield: FLOAT
                    cs_stretto_compatibility: FLOAT

VoiceEvent      ::= onset: FRACTION
                    end: FRACTION
                    degree: DEGREE
                    midi: INT

IntervalPoint   ::= onset: FRACTION
                    interval_st: INT
                    dir_a: INT
                    dir_b: INT

ParallelFault   ::= onset_from: FRACTION
                    onset_to: FRACTION
                    interval_st: INT
                    treatment: STRING
                    key: KEY_STRING
                    stretto_offset: FRACTION | NULL

```

---

## YAML File Grammars

Only files that exist in `data/` are listed. Terminal symbols are
defined in definitions.md.

### data/genres/*.yaml

```
                    # CLOSED key set (#0380): a top-level key no reader reads is refused at
                    # load. This production lists the core keys; the full legal set, one
                    # group per reader, is src/brief/brief_keys.py (GENRE_FILE_KEYS).
                    # `name:` is RETIRED (#0380, operator 2026-09-15) and refused by name:
                    # the preset file's stem is the genre's identity. `codetta:` is RETIRED
                    # too (#0375) and refused by name: nothing read it after 128812bf.
                    # `lead_strategy:` is a BRIEF key since the parts core's K10 and refused
                    # by name in a genre FILE, naming the fix (`lead: {strategy: ...}`).
genre           ::= form: STRING                          # the retired `composition_model:` is refused
                    default_affect: AFFECT
                    metre: [POS_INT, POS_INT]
                    voice_count: POS_INT                  # EXACTLY ONE of voice_count (fixed: the count is
                    voice_counts: [POS_INT+]              # the genre's identity) and voice_counts (declared,
                                                          # distinct ascending; N = the consort's part count;
                                                          # then texture / register_slice / metre_exclude are
                                                          # each a FORMATION_MAP). A brief never sets
                                                          # voice_counts nor overrides a fixed count (KB3.4)
                    subject_length_bars: POS_INT
                    inversion_distances: [INT+]
                    stretto: "none" | "optional" | "required"
                    opening_degree: DEGREE
                    harmonic_rhythm: "bar" | "half_bar" | "beat"
                    scope: "short" | "medium" | "extended"
                    subject_modulates: BOOL
                    opening_octave: INT
                    answer_interval: 5 | 8
                    exordium: STRING
                    development_journey_major: [ROMAN+]   # optional; read only by canon_engine's
                    development_journey_minor: [ROMAN+]   # `key_plan: journey`
                    archetype_bias: [STRING+]
                    # instrument_profile RETIRED: a genre authors no instrument
                    # profile; physical facts come from the instrument YAML.
                    ground: [DEGREE+]                     # optional harmonic ground, one root per bar
                    consort: STRING                       # optional data/consorts/<stem> binding
                    intricacy: "solo" | "ordinary" | "rich" | "tour_de_force" | "grail"
                                                          # optional; default "ordinary". The rung the
                                                          # DCP subject draw filters to; "solo" composes
                                                          # a product-A subject on demand.
                    subject_length_source: STRING         # optional; a data/mined slice whose
                                                          # subject_length.yaml the seed draws
                                                          # subject_length_bars from (#0468); a
                                                          # brief stating subject_length_bars pins it.
                                                          # That artefact carries a corpus stamp, a
                                                          # population and a second `theme_entry_*`
                                                          # series since 2026-09-18; the loader reads
                                                          # its `bars:` mapping and nothing else
                    device_grammar: STRING                # optional; the promoted device grammar an
                                                          # IMITATIVE genre's development walks
                                                          # (data/grammars/device_schedule/<slice>.yaml).
                                                          # One folder name, never a path: `/`, `\`,
                                                          # `.` and `..` are refused. The ground's
                                                          # trade links are drawn from the same
                                                          # slice's entry_spacing.yaml. DISTINCT from
                                                          # schedule_type, which is the device-schedule
                                                          # Form's own slice and also keys the metre
                                                          # draw. An imitative genre declaring none is
                                                          # REFUSED at plan time (L021)
                    cadence_vocabulary: STRING            # optional; the data/mined slice whose
                                                          # interior_cadence.yaml (its cleaned
                                                          # by_station block) GRADES each interior
                                                          # key seam light | approach | dwell |
                                                          # deceptive, per journey station
                                                          # (fingerprints W3, planner.seam_grade_draw).
                                                          # One folder name, never a path: `/`, `\`,
                                                          # `.` and `..` are refused. The genre's OWN
                                                          # slice where its table suffices -- no single
                                                          # work holds more than half the cleaned rows,
                                                          # a bound the loader enforces -- else
                                                          # `inventions` as a proxy DECLARED here
                                                          # (charter §5.1 item 8). An imitative genre
                                                          # setting confirm_key_seams and declaring
                                                          # none is REFUSED at the draw (L021)
                    contract: "swap_dialogue"
                                                          # optional; default "swap_dialogue". The
                                                          # two-voice contract a spun-path Form holds
                                                          # for the whole piece; the BUILT set of
                                                          # common/constants_two_voice_contract.py
                                                          # ("interlocked_bass_engine" is in its
                                                          # alphabet and refused). Every shipped
                                                          # spun-path genre states it (RQ8)
                    texture: STRING | FORMATION_MAP       # a texture_preset stem under
                                                          # data/grammars/device_schedule/textures/
                                                          # (below). REQUIRED on a spun-path Form
                                                          # (device_schedule, prelude_arch: the Forms
                                                          # that run a tenure law), REFUSED on every
                                                          # other. The preset's voice_count and contract
                                                          # must equal this file's, and its clock.law must
                                                          # be one of the Form's tenure_laws -- all three
                                                          # checked by brief_resolver_texture, the law
                                                          # again by the Form where it plans. One file
                                                          # name, never a path: `/`, `\`, `.` and `..`
                                                          # are refused
                    subject_rhythm_source: "inventions" | "canon"
                                                          # optional; default "inventions". WHICH mined
                                                          # table the product-A composer draws its
                                                          # duration window, seam breath and close
                                                          # arrival from. "canon" reads
                                                          # data/mined/_corpus/canon_rhythm.yaml, so a
                                                          # canon subject may hold a minim and rest.
                    invertible: BOOL                      # optional; default true. false draws the
                                                          # `_line` library frame (a countersubject
                                                          # chosen for its line, octave-invertible;
                                                          # none built yet). Admits intricacy
                                                          # solo|ordinary.
                    canon: canon_block                    # optional: the canon Form's derivation
                    duetto: duetto_block                  # optional: the DEVICE SCHEDULE. The key
                                                          # is a schema name read for EVERY genre,
                                                          # never a genre pick (M010). Declared by
                                                          # duetto.yaml (all four knobs) and by
                                                          # invention.yaml (deploy_exchange: [8],
                                                          # deploy_mirror_stretto: true -- operator
                                                          # ruling 2026-09-22, #0496 axis 1)
                    surface: surface_block                # optional: a surface-algebra recipe
                    lead: lead_block                      # optional: the imitative lead policy's
                                                          # home (nvoice_parts.md S4.1, S10.6 item
                                                          # 119). Legal and validated on EVERY genre,
                                                          # never required or refused by Form; every
                                                          # imitative genre states it. Absent =
                                                          # round_robin. A brief's `lead_strategy`
                                                          # overrides it

                    # The nested blocks are CLOSED too (#0397): each reader refuses a key it does
                    # not read, naming the file, the block, the key and the legal set.
lead_block      ::= strategy: "round_robin" | "woven"     # REQUIRED; exactly this key until T1 adds
                                                          # the law, turns and marks with their readers;
                                                          # read by brief/brief_resolver_lead.py
duetto_block    ::= deploy_exchange: [(8 | 10 | 12)*]     # optional; default []
                    deploy_mirror_stretto: BOOL           # optional; default false
                    pseudo_third_voice: BOOL              # optional; default false
                    implied_polyphony: BOOL               # optional; default false
                                                          # read by brief_resolver._resolve_duetto_schedule

surface_block   ::= register: STRING                      # all six required: one primitive per
                    rhythm: STRING                        # family, read by
                    deployment: STRING                    # surface.surface_recipe (the SurfaceRecipe
                    accompaniment: STRING                 # fields)
                    voicing: STRING
                    grip: "none" | "lockstep"             # G3d (scarlatti_grips/design.md S6.7): the
                                                          # grip family, bound at dispatch
                                                          # (surface.surface_grip.GRIP)
```

### data/grammars/device_schedule/textures/*.yaml

A spun-path genre's TEXTURE PRESET (`prelude_voices.md` S4.3), named by its `texture:` key and read
by `planner.texture_preset_load.load_texture_preset` into `common.domain_texture_preset.TexturePreset`
and `TextureClock`. At N=2 each field REFERENCES the home of its value and restates no number (RQ2,
L017); measured `rows:` arrive with S2's N=3 presets. The values are definitions.md § *Texture
Presets*.

```
                    # CLOSED key set at every level (common.artefact_gates.exact_keys): a missing
                    # key and an extra key are both refused, naming the file and the sets.
texture_preset  ::= schema: "texture_preset"
                    name: STRING                          # == the file stem; `/`, `\`, `.`, `..` refused
                    voice_count: POS_INT                  # >= 2; an int, never a bool; == the genre's
                    contract: "swap_dialogue"             # == the genre's contract
                    clock: clock_block
                    devices: "base_recipes" | "phase_bank"             # the device table's home
                    holders: "realize_companion_draw"     # the pedal holder's weights' home
                    owners: owners_block                  # who leads, by selector (K2)
                    pre_cadence_gather: "held_foundation" | "none"   # the pre-cadence gather idiom
                    figure_carry: "line" | "rotation"   # how fill 1 carries its statements
                                                          # (figure_memory.md S3.0)
                    handoffs: handoffs_block              # the hand-off marks the plan may stamp (figure_memory.md
                                                          # S5; parsed by planner.texture_preset_handoffs)
                    seat_targets: STRING                  # a data/seat_targets/ stem, loaded (and so
                                                          # checked) with the preset (K4)
                    [co_run_causes: [CO_RUN_CAUSE*]]      # OPTIONAL, distinct; absent = none (A3b)
                    provenance: STRING                    # non-empty
CO_RUN_CAUSE    ::= "swell"                               # constants_texture.CO_RUN_CAUSES

handoffs_block  ::= palette: [MARK+]                      # distinct
                    marks: marks_block
MARK            ::= "echo" | "entry" | "yield"            # on a spun preset: echo "report" only; entry and
                                                          # yield refused (planner.texture_preset_handoffs)
marks_block     ::= modes: {MARK: "report" | "hard"}      # one per palette mark (KB3.3); "report" at N=2
                    formations: [STRING+]                 # distinct; a policy with a "hard" mark covers the new
                                                          # formations, an all-"report" one the pre-core ones
                    provenance: STRING                    # non-empty

owners_block    ::= rotation: [SELECTOR, SELECTOR+]       # distinct; the tenure law alternates them
                    pedal: SELECTOR  develop: SELECTOR  spin: SELECTOR  migration: SELECTOR
SELECTOR        ::= "first_in_order" | "foundation"      # over the formation, never a part name

clock_block     ::= law: "period_pair" | "even_split"     # TENURE_LAWS; each Form asserts it runs it
                                                          # (device_schedule period_pair, prelude_arch
                                                          # even_split: assert_tenure_law)
                    population: population_block

                    # EXACTLY ONE of the two: never both, never neither (an empty population is refused).
population_block ::= reference: "device_vocabulary" | "phase_bank"
                                                          # N=2: the home the law reads, and it must be
                                                          # the law's own (LAW_POPULATION_REFERENCE:
                                                          # period_pair -> device_vocabulary,
                                                          # even_split -> phase_bank).
                                                          # No floor_exception beside it
                   | rows: [NUM+]                         # measured values (N=3, S2); numbers, never bools
                     floor_exception: STRING              # optional; REQUIRED when len(rows) <
                                                          # HULL_MIN_POPULATION (16): the ruling's stamp
```

### data/seat_targets/*.yaml

A Form's root-anchor SEAT TARGETS (`nvoice_parts.md` §3.3, the parts core's K4): the concert MIDI each
part's chord root is seated nearest, keyed by owner SELECTOR so one file serves every formation the Form
runs on, and the lift a principal takes above its runner. Named by a texture preset's `seat_targets:` key
(and by the chromatic probe's authored plan; the periodic gait's own file, the periodic Form having no preset,
by `gait.gait_parts.SEAT_TARGETS`, K11); read by `common.seat_targets_load.load_seat_target_table`
into `common.domain_seat_targets.SeatTargetTable`, resolved on the piece's formation
(`SeatTargetTable.on`) and read part by part through `register.span_frame.seat_target`. A seat target is
not a sounding-centre home (register authority §4.1). The files, and what names each, are listed in
`data/seat_targets/_readme.md`; the values are definitions.md § *Texture Presets* (*Seat Targets*).

```
                    # CLOSED key set (common.artefact_gates.exact_keys): a missing key and an extra
                    # key are both refused, naming the file and the set.
seat_targets    ::= schema: "seat_targets"
                    name: STRING                          # == the file stem; `/`, `\`, `.`, `..` refused
                    targets: {SELECTOR: INT}              # one or more, distinct selectors (the owner
                                                          # selectors above); concert MIDI 0..127, an
                                                          # int, never a bool. Two selectors that name one part
                                                          # on a formation must agree, or the file is
                                                          # refused on that formation
                    principal_lift: NAT                   # semitones a principal sits above its target
                                                          # when it is above the runner (the side
                                                          # Formation.partner_side gives, stamped on the
                                                          # texture as runner_above; K5)
                    provenance: STRING                    # non-empty

                    # A part no selector names (an inner part) has no target: seat_target refuses it
                    # until the home windows derive one (T1; nvoice_parts.md S10.6 item 68).
```

### The `canon:` block and data/canon/presets/*.yaml

The optional genre `canon:` block declares a derivation (the canon Form). Read by
`canon.canon_spec.spec_from_block`; a preset is one row under `data/canon/presets/`
(`docs/Tier3_Design/canon_engine.md` sections 10.1-10.2). Two forms:

```
canon_block     ::= distance_bars: POS_INT               # v1: the shipped octave lock,
                    interval_semitones: INT               #     interval a non-zero multiple of 12
                  | preset: STRING                        # v2: data/canon/presets/<stem>.yaml, overlaid
                  | canon_v2                              # v2: inline (a preset may also carry these keys)

canon_v2        ::= generators: [generator+]
                    voices: [voice+]                      # exactly voice_count entries, indices 0..N-1 once each
                    time_structure: time_structure
                    key_plan: "single" | "journey" | "spiral"        # default "single"
                    harmonic_grid: "ground" | "inferred"             # default "inferred"; "ground" needs `ground:`
                    inferred_unit: "beat" | "half_bar" | "bar"      # default "beat"; the window an
                                                          # inferred grid reads the pair's implied
                                                          # harmony at. Inert under "ground".
                    close: "follower_completes" | "appended" | "free_coda" | "perpetual"   # default "appended"
                    coda_bars: POS_INT                    # close: free_coda only; default 0
                    sections: POS_INT                     # default 1; > 1 only for an open time structure
                    exchange: [[INT+]+]                   # one image-voice permutation per section after the first
                    presentation: "plain" | "enigma"      # default "plain"; enigma forbids close: appended
                    solver: { node_budget: POS_INT, w_clash: NUM, w_arch: NUM, w_fidelity: NUM,
                              max_fast_run: NAT }         # max_fast_run is REQUIRED of every v2 canon
                                                          # block and has NO default: 0 means off, and a
                                                          # default that disables is forbidden (L031).
                                                          # Omitting it refuses at parse naming the fix.
                    cell_families: [FAMILY+]              # default ["head","head","tail","cs","seq"];
                                                          # FAMILY is head | tail | cs | seq, and the
                                                          # MULTIPLICITY of a name is its weight. A
                                                          # family with no material in the drawn subject
                                                          # is dropped at build_ctx, not drawn.
                    crossing_exempt: BOOL                 # opt a shared-body structural crossing in (L004, R-4).
                                                          # Two readers: the load refusal, and the checker, which
                                                          # exempts exactly the IMAGE pairs over the body spans
                                                          # (#0356) -- never a `free` voice's pair with an image.
                    phrasing:                             # optional; absent keeps the drawn span schedule.
                      phrase_bars: NAT                    # >= 3; each key station becomes round(bars/N) phrases
                      stable_degrees: [DEGREE+]           # local-key degrees 1-7 a cadence arrival and a
                                                          # phrase entry may sound
                      cadence_hold: FRACTION              # 'a/b' of the bar, strictly inside (0, 1)
                      entry_reach: NAT                    # 0-6: diatonic steps a phrase entry may land
                                                          # from its register target
                      register: { home: INT, away: INT,   # diatonic targets by formal role: first/last
                                  climax: INT }           # station, middle stations, the middle's last phrase
                                                          # (canon_engine.md 11.14). Every key is required.

generator       ::= id: STRING
                    material: "subject" | "cantus"        # default "subject"
                    cantus: STRING                        # data/cantus/<stem>.yaml; required iff material == "cantus"
                                                          # (the data/cantus/ directory is still to be
                                                          # committed)
                    span: "body" | "cycle"                # default "body"

voice           ::= voice: INT                            # 0 = top voice
                    kind: "image" | "free"                # default "image"
                    from: STRING                          # a generator id; required iff kind == "image"
                    time: { delay: FRACTION, scale: FRACTION, reverse: BOOL }    # whole-note units; defaults 0, 1, false
                    pitch: { level: INT, inversion: BOOL, axis: DEGREE }         # diatonic steps; defaults 0, false, 1
                    mode: "tonal" | "real"                # default "tonal"; "real" only at level 0/+-4/+-7k, under
                                                          # inversion, or in a spiral (design section 3.2)
                    rhythm: STRING                        # free voices only: a mined rhythm-family stem

time_structure  ::= { mode: "open" }
                  | { mode: "periodic", cycle_bars: POS_INT, cycles: POS_INT }
                  | { mode: "spiral",   cycle_bars: POS_INT, step_semitones: INT, cycles: POS_INT? }
```

A v1 block is translated to a v2 `CanonSpec` (`canon_spec_v1`), so the shipped genre
keeps resolving. Every clause above refuses at load with a message naming the fix (L021).

### data/rhetoric/affects/*.yaml

```
                    # CLOSED key set at both levels (#0397): an undeclared key is refused at load
                    # (brief_resolver_affect.load_affect_data, the read every affect reader shares),
                    # naming the file, the block, the key and the legal set.
affect          ::= name: STRING                          # read by no production reader (the lab's toolbar)
                    mode: "major" | "minor"
                    key_set: [KEY_STRING+]
                    tempo_term: STRING | NULL              # optional; a word of data/rhetoric/tempo_terms.yaml
                                                          # (common/constants.py); null leaves the
                                                          # score unmarked
                    default_tension_curve: STRING          # read by driver_scoring.resolve_tension_curve
                    rhythmic_archetype: "running" | "dotted" | "suspensive" | "mixed"
                    # archetype_bias_refinement: REMOVED 2026-09-15 (#0375) -- nothing read it.
                    # key_character: REMOVED 2026-09-16 (#0397) -- nothing read it.
                    # interval_vocabulary (and its five sub-keys), contour, notes_per_bar and
                    # sequenceability_weight: REMOVED 2026-09-21 (#0440) -- parsed, validated,
                    # carried onto the brief, and read by no generator. The key set is now
                    # closed at ONE level; there is no nested block.
```

### data/treatments/treatments.yaml

```
treatments      ::= _default: treatment_def
                    { TREATMENT_NAME: treatment_def }+

treatment_def   ::= soprano_source: SOURCE | NULL
                    soprano_transform: TRANSFORM | NULL
                    soprano_transform_params: PARAMS | NULL
                    soprano_derivation: "null" | "imitation"
                    soprano_derivation_params: PARAMS | NULL
                    soprano_delay: FRACTION | 0
                    soprano_direct: BOOL
                    bass_source: SOURCE | NULL
                    bass_transform: TRANSFORM | NULL
                    bass_transform_params: PARAMS | NULL
                    bass_derivation: "null" | "imitation"
                    bass_derivation_params: PARAMS | NULL
                    bass_delay: FRACTION | 0
                    bass_direct: BOOL
                    interdictions: [STRING*]
                    pedal_type: "tonic" | "dominant" | NULL
                    swap_at: FRACTION | NULL
                    schema: STRING | NULL

SOURCE          ::= "subject" | "counter_subject" | "sustained"
                  | "pedal" | "schema" | "accompaniment"

TRANSFORM       ::= "none" | "invert" | "retrograde" | "head"
                  | "tail" | "augment" | "diminish"

PARAMS          ::= { STRING: VALUE }
```

**Arity note (R2.5 review pass, 2026-08-28).** `treatment_def` above hard-codes
exactly two named voices (`soprano_*`/`bass_*`) — the current **two-voice**
pair-preset grammar (matches `data/treatments/treatments.yaml` and the
arity-scoped Voice Expansion table, `definitions.md`). `definitions.md`
§ *Expansion Parameters* states the same fields in the generalised `{voice}_source`
/ `{voice}_transform` form; that generic form is aspirational — the running
mechanism uses the literal `soprano_`/`bass_` keys. Generalising this production to
per-voice-indexed fields is **R5.3 material work** (the N-voice treatment
vocabulary, gated on Gate R1b), not a grammar arity fix. The voice-indexed maps
and `voice_count: POS_INT` / `lead_voice: NAT` productions elsewhere in this file
are already N-tolerant and need no change.

### data/cadences/templates.yaml

```
cadences        ::= { CADENCE_TYPE: cadence_template }+

cadence_template ::= soprano: [DEGREE+]
                     bass: [DEGREE+]
                     durations: [FRACTION_STRING+]
```

Duration values are fraction-of-bar strings (see definitions.md §13).

**Arity note (R2.5 review pass).** `cadence_template` names exactly two voices
(`soprano`/`bass`) — a 2-voice-shaped production. Extending the cadence renderer
to N voices (indexed voices; the middle fills the triad / carries the suspension)
is **R4.5** (`docs/Tier3_Design/nvoice_readiness.md`), which also replaces the live
`assert len(spec.octaves) == 2`. Not changed here. (The `GeneratedSubjectPair`
production carries a subject+CS[+cs2] structure that is likewise pair/triple-shaped;
its N-voice cs2 contract is **R5.3**, per R2.8(a).)

### data/instruments/*.yaml

```
                    # CLOSED key set at every level (#0380): an undeclared key is refused at
                    # load (src/playability/playability_schema_fields.py).
instrument      ::= name: STRING                          # == the file stem
                    label: STRING                         # the instrument in words (Bob's FORMATION line)
                    gm_program: INT                       # 0..127, 0-based GM program; no default
                    actuators: [actuator+]
actuator        ::= name: STRING                          # unique within the file
                    range: [INT, INT]                     # concert MIDI, low < high
                    max_simultaneous: POS_INT
                    tessitura_high: INT                   # optional; range[0] < it <= range[1]
                    tessitura_low: INT                    # optional; range[0] <= it < planning ceiling
                    requires_rest: BOOL                   # optional; default false
                    breath_unit: FRACTION_STRING          # iff requires_rest
                    harmonics_fundamental: POS_INT        # optional; natural brass only
                    reach: reach_block
reach_block     ::= method: "span"  span: POS_INT
                  | method: "monophonic"                  # max_simultaneous must be 1
                  | method: "strings"  strings: {STRING: INT}  max_position: INT
                                       finger_reach: [INT+]  max_gap: POS_INT
                                       combinable: [[STRING, STRING]*]   # optional
```

(The `Instrument` dataclass built from this file -- `sounding_*`, `written_*`, `transposition`,
`monophonic` -- is a DOMAIN object, not file keys; see the Instrument production above.)

### data/formations/*.yaml

The ensemble class, read as players; names NO instrument (M011). Loaded by
`src/common/formation_load.py`, its rules in `src/common/formation_rules.py`
(docs/Tier3_Design/nvoice_parts.md §2.2, §2.4). Read by the scoring from K1 (each part's body and band);
from K5 a body's `order` is also the side a partner sits on within the body (`Formation.partner_side`, the part
order across bodies until T1's home windows; stamped on each span's planned texture) and the seam ledger's order pairs (`Formation.order_pairs()`: adjacent parts in the order).
From K7 an `artefact_row` home names the row of the genre's register-frame artefact (its `rows:`) the frame draw
reads that part on (`planner/register_frame_draw.py`), and the draw's home clearance binds each order pair; a
frame-drawing genre refuses any other home kind (drawn from T1) and a row its artefact lacks (nvoice_parts.md S10.6
items 69-72, 76).
From K6 the `foundation` part carries the root pin, the close floor and the template close's bass, and a close
maps its lines onto the parts in close order (`src/common/close_order.py`: each body's order, the bodies by
their first part, the foundation last); the loader refuses a foundation that is not the LAST part and the last
of its body's `order` (nvoice_parts.md S10.6 item 62).

```
                    # CLOSED key set at every level: a missing key and an undeclared one are both
                    # refused at load, naming the file.
formation       ::= schema: "formation"
                    name: STEM                            # = the file stem
                    why: STRING                           # non-empty
                    parts: [part+]                        # part index = track, never a register rank
                    bodies: {BODY_ID: body}               # every body a part names
                    home_groups: [home_group*]
                    eligible: [PART_NAME+]                # every part (nothing composes a part outside it since the
                                                          # accompany stage's deletion, 2026-10-07)
                    presence: {tacet_causes: [TACET_CAUSE*], silent_bar_share: [FLOAT, FLOAT] | null}
                    fusion_max_bars: POS_INT
                    collision_max_beats: POS_INT
part            ::= name: PART_NAME  body: BODY_ID  function: "line" | "foundation"   # one foundation,
                                                          # the LAST part and last of its body's order (K6)
                    band: "body" | "own"  label: STRING  home: home
home            ::= kind: "artefact_row"  row: STRING    # a row of the genre's register frame (K7)
                  | kind: "mined"  artefact: STRING  half_width: POS_INT
                  | kind: "bound"  position: [FLOAT, FLOAT]  half_width: POS_INT     # compass fractions
                  | kind: "band_centre"  half_width: POS_INT
body            ::= order: [PART_NAME+]                   # exactly its parts, top to bottom (L004);
                                                          # contiguous in part order
                    hand_span: POS_INT | null             # a ruled span; only on a body of 3+ parts
                    staves: "grand" | "one"
                    staff_of: {PART_NAME: 1 | 2}          # empty, or EVERY part of a grand body that is
                                                          # its formation's only body: each part's HOME
                                                          # staff, non-decreasing down `order`, <= 2 per staff
home_group      ::= members: [PART_NAME, PART_NAME+]      # distinct bodies; a part in one group at most
                    max_gap: {kind: "mined", artefact: STRING} | {kind: "bound", semitones: INT >= 0}
TACET_CAUSE     ::= "solo" | "entry" | "breath"           # grows with its stage (nvoice_parts.md §4.5)
```

`data/formations/_defaults.yaml` (`schema: formation_defaults`) is the default binding of a genre
that names no consort: `no_consort: {instrument: STEM, formation: STEM, rows: [{part, actuator, profile}+]}`,
rows in part order (`src/common/formation_binding.py`). A row's `profile` is a `data/humanisation/instruments/`
STEM, the humanise instrument the part is performed as, stated as a consort row states it (the parts core's K9b).

`data/formations/_pair_relations.yaml` (`schema: pair_relations`) is not a formation either: the fusion and collision
DEFINITION thresholds (docs/Tier3_Design/nvoice_parts.md S5.3-S5.4), read by the checker's part kinds and, through the
same loader, by the parts census (`src/common/pair_relations_load.py`; moved out of `data/selection/formations.yaml`'s
`census:` block at the parts core's K9d, values unchanged). The two veto BOUNDS it is judged against are each
formation's (`fusion_max_bars`, `collision_max_beats` above), never this file's. A CLOSED key set, every key required;
a count is an int (a bool refused), a share or a tolerance an int or a float, read as a float:

```
pair_relations  ::= schema: "pair_relations"
                    coincidence_tolerance: FLOAT          # whole notes: two onsets this close are one attack
                    doubling_pc_share: FLOAT              # one pitch class this share of the time: one line doubled
                    proximity_semitones: INT              # >= 0: fusion's proximity, the census's within-octave share
                    fused_coverage_min: FLOAT
                    fused_sync_min: FLOAT
                    fused_semblant_min: FLOAT
                    sustained_fusion_bars: INT            # >= 2; = every formation's fusion_max_bars + 1 (asserted
                                                          # where the checker builds a formation's scope)
                    collision_run_onsets: INT             # >= 2: consecutive unison joint attacks that collide
```

### data/consorts/*.yaml -- the formation binding

The rest of a consort file is `data/consorts/_readme.md`'s; the binding keys, read by
`src/mix/consort_loader.py` into the planner's `FormationBinding`:

```
consort         ::= formation: STEM                       # a data/formations/<stem>
                    voices: [voice+]                      # one row per part
voice           ::= index: INT  part: PART_NAME  instrument: STEM  ...   # row index i binds part i, by name
                    actuator: STRING                      # the hand the part sits on: required iff the
                                                          # instrument declares 2+ actuators; one held hand
                                                          # per `band: own` part
```

### output/exordium/*.subject.yaml

```
subject_yaml    ::= provenance: provenance_block
                    subject: voice_block
                    zones: zones_block
                    octave_answer: answer_block
                    fifth_answer: answer_block
                    cs1: cs_block
                    cs2: cs_block | NULL

provenance_block ::= seed: INT
                     home_key: KEY_STRING
                     mode: "major" | "minor"
                     affect: STRING
                     archetype: STRING
                     metre: [POS_INT, POS_INT]
                     inversion_distances: [INT+]
                     stretto_offset: FRACTION_STRING | NULL

voice_block     ::= degrees: [DEGREE+]
                     durations: [FRACTION_STRING+]
                     pitch_levels: [INT+]

zones_block     ::= kopfmotiv_end: POS_INT
                     fortspinnung_end: POS_INT
                     kadenz_end: POS_INT
                     codetta_end: POS_INT | NULL

answer_block    ::= degrees: [DEGREE+]
                     durations: [FRACTION_STRING+]
                     answer_type: "tonal" | "real" | "octave"

cs_block        ::= degrees: [DEGREE+]
                     durations: [FRACTION_STRING+]
                     pitch_levels: [INT+]
                     transform: STRING
```

### data/rules/counterpoint_rules.yaml

```
rules           ::= hard_constraints: [constraint+]
                    soft_constraints: [constraint+]
                    rewards: [reward+]

constraint      ::= name: STRING
                    description: STRING
                    weight: FLOAT | NULL

reward          ::= name: STRING
                    description: STRING
                    weight: FLOAT
```

### data/lawcheck/r1_units.yaml

The L028 name classifier (laws.md L028). Two independent lookups per identifier — a UNIT and a ROLE — matched against the identifier's LAST dotted segment, lowercased, in **declaration order**; the first match wins; no match means `none` / `plain`. A pattern is a shell-style glob (`fnmatch`), never a regex.

```
registry        ::= schema_version: 1
                    dimensionless: [pattern+]
                    density: [pattern+]
                    tempo: [pattern+]
                    notes: [pattern+]
                    metre: [pattern+]
                    time: [pattern+]
                    index: [pattern+]
                    total: [pattern+]

pattern         ::= STRING          (fnmatch glob, lower-case only)
```

**Span order is load-bearing and is part of the grammar.** The six unit spans are consulted in the order above: `dimensionless` first, so `*_ratio` beats `*_bar`; `density` and `tempo` before `time`, so `notes_per_bar` is not shadowed by `time`'s `*_bar`; `time` LAST because it is the broadest. `dimensionless` resolves to unit `none` while still *consuming* the name, which is what lets L028c1 tell a declared ratio from an unclassified identifier. The two role spans (`index`, `total`) are consulted independently of the unit spans, and a `BinOp` propagates unit and role independently too. All eight spans must be present and non-empty, and no pattern may appear in two unit spans — a name classified twice is the review-gate failing silently. Parsed by `workflow/tools/lawcheck/r1_units.load_unit_registry`.

---

## Structural Constraints

- `FormalPlan.entries` is non-empty on the imitative Form (its exposition states the subject in every part); it is
  EMPTY on the Forms that state no subject entry -- the spun, periodic and canon Forms (`canon/canon_spans.py`,
  `composition_model/canon_model.py`, `canon_engine_model.py`) and the solo_line Form
  (`composition_model/solo_line_passage_engine.py`, `solo_line_walk_grid.py`) -- whose mix leader comes from the
  owner schedule or the figurations' carriers (`render_mix.md` S4.1). (Corrected 2026-09-30 at the parts core's WS:
  it read "must be non-empty". `FormalPlan.episodes` is empty on the same Forms, which plan no episode either; it
  read `[EpisodeSpec+]`.)
- `GeneratedSubjectPair.subject_degrees` and `subject_durations` must have same length
- `GeneratedSubjectPair.cs1_degrees` and `cs1_durations` must have same length
- Duration sums must equal `bars × bar_length`
- `EntrySpec.bar` must be ≥ 1
- `EntrySpec.sounding_parts`, when set, must name two or more distinct parts (asserted where it is
  read, `mix_resolve_timeline._subject_parts`), and is set once, on a `stretto` or `mirror_stretto`
  entry only (guaranteed where it is written, `driver_weave.sounded_strettos` and
  `entry_renderer.rendered_strettos`)
- `CadenceSpec.bar` must be ≥ 1
- All MIDI pitches must be valid concert-pitch MIDI integers per definitions.md §8.
- All degrees must follow the diatonic degree convention in definitions.md §6.

## Referential Constraints

- `ResolvedBrief.genre` must match a file in `data/genres/`
- `ResolvedBrief.affect` must match a file in `data/rhetoric/affects/`
- `ResolvedBrief.texture` must match a file in `data/grammars/device_schedule/textures/` on a Form
  whose `requires_texture` is set, and be `""` on every other
- A texture preset's `seat_targets` must match a file in `data/seat_targets/` (checked when the preset
  loads)
- `EntrySpec.treatment` must be in `TREATMENT_VOCABULARY`
- `CadenceSpec.cadence_type` must be in {"PAC", "HC", "IAC", "DC"}
- All key strings must follow the convention in definitions.md §9

---

```
FORMATION_MAP   ::= { FORMATION_NAME: VALUE+ }                # a genre key written PER FORMATION (KB3.4,
                                                          # brief.brief_formation_keys): projected on the
                                                          # consort's formation at resolve; a formation the
                                                          # map lacks, or a map with no consort, is refused
```

*Last updated: 2026-12-07*

### data/grammars/close_shape.yaml and data/grammars/genre_length.yaml

Two mined, corpus-wide tables read by the planner. Both are regenerable and carry their own provenance header.

- `close_shape.yaml` (`python tools/research/mine_close_shape.py`, then promoted by copying): the length and
  dominant-upper statistics of a piece's close. Re-asserted at load by `close_statistics.assert_close_statistics`;
  a re-mine against a different population is rejected rather than adopted. Re-mining moves the close of every piece.
- `genre_length.yaml` (`python tools/research/mine_genre_length.py`): per-genre piece bar counts from `canonical.db`.
  A genre appears only when at least 16 movements back it; an absent genre draws from the authored `GENRE_BARS_RANGE`.
