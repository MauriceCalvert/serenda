# Sérenda project guide

Sérenda composes Baroque music from a brief, a seed, and reusable musical material. The brief selects a **genre**, the genre binds a **Form** and an **Idiom**, and the Form owns the piece's construction. A compose produces a deterministic score and a trace. A separate performance path voices that score through instruments and renders audio.

This guide maps the integrated source at local `master` commit `5be2fe999` (2026-11-21). It covers the main paths through `docs`, `data`, `corpus`, and `src`. Use linked authorities and production consumers for details. Branch auditions and research records can describe work ahead of or outside the integrated engine.

## First success

On Windows, use the checkout's own environment. In the main checkout, run `.\setup.cmd` if needed. The worktree helper provisions an environment for each external worktree. From that checkout:

```powershell
.venv\Scripts\python.exe tools\compose.py --genre toccata --list-variants
.venv\Scripts\python.exe tools\compose.py --genre toccata --home-key Dm --seed 1002 --ornament plain --out output\orientation
```

Plain compose writes the score, performance MIDI, a resolved brief, and a trace. Use `--render` for a local FLAC with the selected consort and its room. Audio rendering requires the configured REAPER and instrument assets. For engraving, publishing, output names, and prerequisites, see the [runbook](../workflow/runbook.md).

## Where decisions live

| Question | Start here |
| --- | --- |
| What do terms, encodings, and genre classifications mean? | [Vocabulary](Tier1_Normative/vocabulary.md), [definitions](Tier1_Normative/definitions.md), [grammar](Tier1_Normative/grammar.md), and [axes](Tier1_Normative/axes.md). |
| How would the experimental tree composer work? | [Tree composer design](Tier3_Design/tree_composer.md) specifies the YAML grammar, operator vocabulary, binding and realization. |
| Which decisions cause which musical effects? | [Ontology](Tier1_Normative/ontology.md). Rhetorical, tonal, schematic, metric, thematic, and textural layers operate simultaneously. They are ordered by cause rather than nested as containers. |
| What must the music or implementation satisfy? | [Laws](Tier1_Normative/laws.md) and [playability architecture](Tier2_Architecture/playability.md). A voice or part is a line bound to an actuator. A body is the performer and can play multiple parts. |
| Which architectural direction is current? | [Planner authority](Tier3_Design/planner_authority.md), its [measurements](Tier3_Design/planner_authority_measurements.md) and [rejected approaches](Tier3_Design/planner_authority_rejected.md), then [plan and execute](Tier3_Design/plan_execute.md). |
| Where are design, specification, and usage recorded? | Tier 2 describes architecture, Tier 3 owns active designs and campaign history, Tier 4 describes subsystem contracts, Tier 5 contains practical guides, and Tier 6 records sources, including the [bibliography](Tier6_Reference/bibliography.md). Consult a document's status and corrections before following a dated plan. |
| Which code actually runs? | Follow the [Form registry](../src/composition_model/__init__.py), the effective genre preset, and the selector or loader for the exact stage. The older [pipeline map](Tier2_Architecture/compose_pipeline.md) has useful corrections and historical text. |

## From a brief to a rendered piece

| Stage | Responsibility and first source to read |
| --- | --- |
| 1. Resolve | [Compose CLI](../tools/compose.py) directs a brief or a seed batch to a single piece, assembly, or publishing path. [Brief resolution](../src/brief/brief_resolver.py) overlays preset, variant, and operator inputs, validates the genre point and freezes `ResolvedBrief`. [Scoring resolution](../src/driver_resolve.py) binds the formation and consort to the piece's parts and actuators. |
| 2. Choose material | [Driver](../src/driver.py) asks the Form for its material. [SubjectSource](../src/subject_source.py) wires `DcpSubjectSource` as the default. The normal path selects and reconstructs a committed subject pair by frame and seed, or honours a pin. A solo subject-only route can construct material on demand. Other Forms can supply a cell, a given tune, or no subject pair. |
| 3. Plan the piece | [Formal planner](../src/planner/formal_planner.py) combines the brief, material, scoring and Form hooks. The spine determines body length, key journey and cadences. Span building assigns harmonic and textural ownership and plans material, lead and timing. The [harmonic planner](../src/planner/harmonic_planner.py) turns coverage and ownership into the functional grid, with opted-in secondary, pivot, quality or harmonic-clock passes. Score annotations and the trace report these decisions. |
| 4. Execute | The Form's render hook takes the planned spans. Entries, episodes, figuration, and cadences can use different paths. Some Forms precompute note lines at plan time and carry them in the plan. [Sectional dispatch](../src/composition_model/sectional.py), [woven realisation](../src/weave/), and the [recipe realizer](../src/realizer/_readme.md) illustrate these alternatives. Planning owns seeded choices. Execution is deterministic, with bounded local choice where the design authorizes it. |
| 5. Check the score | [Driver stages](../src/driver_pipeline.py) collect the sounded piece, check it and score it. The driver applies eligible breath and written ornament changes before its final surface gate. [Checker](../src/checker/_readme.md) reports falsifiable faults classified by severity. [Scorer](../src/scorer/_readme.md) reports musical measurements as a dashboard. A green checker result and a musical judgement answer different questions. |
| 6. Write and perform | [Output driver](../src/driver_outputs.py) sends the score to notation, score MIDI, and the readable `.note` surface. [Humanisation](../src/humanisation/_readme.md) transforms a copy into performance MIDI with the patch's dialect and instrument profile. The sanctioned performance randomness sits after the deterministic score boundary. [Publisher](../src/publisher/_readme.md) handles instrument binding, temperament, REAPER rendering, the room, final level, and publication. |

### Form routes

The [registry](../src/composition_model/__init__.py), [model interface](../src/composition_model/base.py), and [genre presets](../data/genres/) are the live dispatch. Files in the preset directory can still be shelved at the operator CLI. Suites and partitas route through [assembly](../src/assembly/_readme.md) above the individual Forms.

| Form | Examples and construction |
| --- | --- |
| `imitative` | Invention, duetto, sinfonia, fugue4, organ trio and trio sonata. Places subject and answer entries, episodes and cadences across a key itinerary. The [woven predicate](../src/composition_model/woven.py) depends on the certified multi-line pair and the brief. Read the [block planner](../src/composition_model/imitative.py) alongside the weave when moving work between these callers. |
| `device_schedule` and `prelude_arch` | Preludes and praeludium use grammar-driven device spans. The arch has a phase plan for launching, spinning, gathering, pedal and close. Both share the VM realisation path. The [schedule grammar](../data/grammars/device_schedule/_readme.md) defines existing devices and figure primitives. |
| `sectional` | Capriccio. Owns contrasting sweep, struck-support, arioso or chordal spans according to variant. Read the [sectional model](../src/composition_model/sectional.py) and the [capriccio development record](Tier3_Design/toccata/_readme.md). |
| `manual_pedal` | Organ toccata. The [model](../src/composition_model/manual_pedal.py) owns the manual/feet plan and uses sectional rendering. It has its own opening arrival rules and body plan. |
| `solo_line` | Solo violin and cello preludes. The Form delegates to the passage engine for a frame, harmonic walk and re-fitted figures. The [violin](../data/grammars/violin_prelude/_readme.md) and [cello](../data/grammars/cello_prelude/_readme.md) passage grammars are instrument-specific and the [bowed-prelude walk](../data/grammars/bowed_prelude/_readme.md) is shared. |
| `periodic` | Metric gait and phrase organisation, including the Scarlatti-derived essercizio. The [surface algebra](../src/surface/_readme.md) factors rhythm, deployment, accompaniment, register, voicing, and grips. |
| `canon` and `canon_engine` | The strict canon derives the follower from one generator at fixed pitch and time offsets. The general engine also supports accompanied variants, as declared in [canon presets](../data/canon/presets/_readme.md) and the [canon genre](../data/genres/canon.yaml). |
| `cantus_variation` | Partite. The imported tune persists through variation rows. The [model](../src/composition_model/cantus_variation.py) chooses settings, harmonisation, placements and accompanying lines. |

## Data the composition reads

Start with the [data index](../data/_readme.md) and inspect a file's loader before changing a musical choice. Different data classes have different ownership.

- **Selection and form.** [Genre presets](../data/genres/_readme.md), the [taxonomy](../data/taxonomy/_readme.md), and [affects](../data/rhetoric/affects/_readme.md) select musical constraints and defaults. The [grammar tree](../data/grammars/_readme.md) holds authored and promoted plan-time material, including the organ handoff YAML. Shared length and close distributions live beside the form grammars.
- **Subjects.** The [committed subject library](../data/counterpoint/subjects/_readme.md) contains frame-specific manifests and pinned rows. The [imported library](../data/counterpoint/imported/_readme.md) takes operator-authored tunes through certification. [Counterpoint](../src/counterpoint/_readme.md) owns subject composition and the solver's legal set. The offline solve/promotion workflow is distinct from normal subject selection inside compose. [Legality design](Tier3_Design/counterpoint_solver_legal_set.md)
- **Harmony and surface.** [Harmony data](../data/harmony/_readme.md) names scale-degree functions. [Cadence data](../data/cadences/_readme.md) separates placement, family, weight, and realisation. [Exordia](../data/exordia/_readme.md) and [treatments](../data/treatments/_readme.md) describe entry deployment and transformation. [Figuration tables](../data/figuration/_readme.md) provide melodic diminutions keyed by the interval they bridge and a separate bass vocabulary. [Episode data](../data/episode/_readme.md) supplies rhythm transforms and solver configuration.
- **Topologies and sound.** [Formations](../data/formations/_readme.md) bind parts to bodies. [Instruments](../data/instruments/_readme.md) define the actuators, compasses and physical limits. [Consorts](../data/consorts/_readme.md) bind scored voices to real instruments and the render mix. Register placement also uses [seat targets](../data/seat_targets/_readme.md). [Humanisation](../data/humanisation/_readme.md) and [tuning](../data/tuning/_readme.md) govern performance and calibration.
- **Measured evidence and live readers.** [Mined data](../data/mined/_readme.md) stores slice outputs and provenance. The [cross-slice tables](../data/mined/_corpus/_readme.md) include chord quality, peer rhythm, subject material, length and close evidence. Some artefacts are analysis-only, some are deliberately promoted into `data/grammars`, and some have production consumers directly under `data/mined`. Find the caller before regenerating or using an artefact.
- **Infrastructure.** [Rules](../data/rules/_readme.md) distinguishes loaded solver/tuning configuration from reference catalogues. [Selection](../data/selection/_readme.md) defines reproducible populations and their admissibility. [Anti-copy](../data/anticopy/_readme.md) is measurement-side source material. [Lawcheck data](../data/lawcheck/_readme.md) configures repository checks.

## Corpus and evidence

The [canonical entity model](Tier3_Design/canonical_entity_model.md) owns Bach's schema. The preferred movement in a source file is the unit of analysis. The foreign-key chain is:

```text
tNote → tActuator → tMovement → tFile → tWork → tCatalog → tComposer
```

- **Bach.** Read `corpus/canonical.db` on the main checkout. The preferred movement header is `vMovement`, with `vNoteStrict` for a strict note surface. Join notes via actuators to movements, order by onset tick, and use movement-relative offsets and bars. Actuator ordinals record MIDI order. They do not identify register or recovered polyphonic voices. An inter-onset duration is distinct from the MIDI release gate. The canonical schema has no `vPiece` surface. [Reader](../src/analysis/io/canonical_reader.py)
- **Scarlatti.** `corpus/scarlatti.db` uses the canonical schema. The DCML sonata subset carries expert labels in its transcribed Tier 2. Consult the [DCML programme](Tier3_Design/dcml/dcml_programme.md) before transporting conclusions across the two populations.
- **Legacy and sources.** The legacy composer databases retain `vPiece` and their own track schema. `bach.db` is retired provenance. The committed [Bach MIDI sources](../corpus/sources/bach/_readme.md) cover BWV 1001–1012. The main checkout's generated [samples](../corpus/samples/README.md) and [subject extracts](../corpus/subjects/_readme.md) are for opening/gesture work, not a corpus substitute for structural and harmonic studies.
- **Build and analysis.** The [canonical pipeline](../src/corpus/tools/canonical/_readme.md) owns canonical writes, runs through the derivation phases, and ends with certification. The [analysis harness](../src/analysis/_readme.md) reads the corpus, checks derivation provenance, and produces documented slice artefacts. See the [corpus tools map](../src/corpus/_readme.md) and the runbook before rebuilding.

## Reusing material and mechanisms

| Need | Existing path and integration boundary |
| --- | --- |
| A model to return, invert, answer, fragment, or sequence | Start with the DCP subject and its zones or a named cell vocabulary. Search the genre's material source and [entry renderer](../src/entry/_readme.md). The [paired-ideas](../src/paired_ideas/_readme.md) path develops subject and countersubject material in the capriccio fugue. Subject-specific legality does not certify every later seating or simultaneous texture. |
| One figure and one harmonic model moving through a sequence | [Sequence progression](../src/planner/sequence_progression.py) draws a step constrained by span drift from a slice's mined histogram. It builds one unit's harmonic roots, then applies the existing transposition offset to successive units. [Progression planning](../src/planner/progression_planner.py) places that operation in episodes. The integrated routine's API assumes half-bar root slots. A bar-rate consumer would need an explicit generalisation of that clock. |
| Travelling motion with the lead passed between voices | [Device schedule](../src/device_schedule/_readme.md) already walks blocks for trade, imitation, sequence, pedal, modulation, and close. Owner turns and companion behaviour are part of its plan. The existing texture contracts define whether a carrier can migrate or the bass must remain fixed. Reuse the ownership and motion rules where they fit the ensemble. |
| Stepwise runner over changing support | [Support plan](../src/planner/support_plan.py) seats strikes and sets a pulse. [Inner-support adapter](../src/realizer/realize_support_inner.py) builds `BeatRequest` from the grid, compass, and support lines. [Supported runner](../src/realizer/support_beats_search.py) chooses chord-tone heads and commits stepwise segments, pricing warnings and enforcing hard constraints. The integrated adapter assumes the sectional lead above the support and acquires its hand-span model through [section roles](../src/common/section_parts.py). Generalising it for independent organ manuals and pedal requires preserving the original constraints for its existing callers. |
| Recognisable passagework through chord changes | The bowed-prelude passage engine separates a passage's figure from its chord-rank re-fit. The device-schedule recipe library has scale, broken chord, hold, oscillation and suspension primitives. The diminution tables build a passage between specified anchors. Choose the path that matches the material's identity and voice-leading; a whole solo-line engine has different contracts from a multi-part instrument. |
| Harmonic travel without a full stop | Use the key itinerary, harmonic grid and [existing seam passes](../src/planner/harmonic_planner_seam.py). Device and imitative paths can carry a pivot into the new key. Cadential planning supplies a light interior joint and stronger final close. Inspect `authored` bars, which bypass relevant automatic harmonic overrides. |
| A genuinely broader section | The capriccio's arioso and chordal material offer contrasts in chord attacks, inner-part motion, register and rhythmic density. See the [study map](Tier3_Design/toccata/_readme.md) and [realizer map](../src/realizer/_readme.md). Organ suitability still depends on independent manual/pedal roles and playability. |

### Organ toccata checkpoint

The integrated `toccata` preset resolves to `manual_pedal`, four scored parts, and the organ toccata consort. The [opening contract](Tier3_Design/organ_toccata_pilot.md) links each opening variant to permitted handoffs. [YAML](../data/grammars/organ_opening_handoffs.yaml) names continuations, reserved roots, voice ownership and permitted carry or release. The [handoff loader](../src/composition_model/manual_handoff_rules.py) validates the contract. [Handoff operations](../src/composition_model/manual_handoff.py) emit the retained techniques, and [body planning](../src/composition_model/manual_pedal_plan.py) seats them in the sectional chordal plan.

At this baseline the contract owns the opening-to-body seam. Broadening the rest of the music means designing a trajectory of several connected spans, not adding more isolated openings. Read the organ corpus studies [BWV 538/540/565](Tier3_Design/toccata/study_2026-10-08/R5_organ_538_540_565.md) and [BWV 564/566](Tier3_Design/toccata/study_2026-10-08/R6_organ_564_566.md) alongside the reusable sequence, support, and harmony paths above. The standalone organ toccata, the organ trio, and the sectional manualiter capriccio select different Form routes.

## Working on the project

1. Set the musical goal and locate its cause in the ontology. Read the current design, its adverse measurements and the actual loaders before choosing a code change.
2. Use an external worktree off local `master` for changes. Follow [Git SOP](../workflow/git_sop.md), the checkout-local interpreter rule, and the standing operator instructions for approvals and integration.
3. Read the corpus or existing measurements as appropriate and make a written prediction. Trace the shared planner and executor before adding a parallel implementation. Put musical choices in validated data at their owning layer.
4. Confirm through the normal entry point with the appropriate gate for the task. The [way of working](../workflow/way_of_working.md) specifies limited confirmation composes and how to handle a surprise. The [runbook](../workflow/runbook.md) and [workflow index](../workflow/README.md) cover checks, auditions, logs and findings. Current operator instructions can set a different gate for an experiment.
5. Inspect the `.brief`, `.trace`, and score together when diagnosing a piece. The brief answers which inputs resolved, the trace answers which decisions were taken, the score shows what they produced, and aural review answers what the result sounds like.
