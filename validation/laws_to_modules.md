# Laws-to-Module Mapping — RETIRED 2026-06-29

> **RETIRED.** This hand-maintained law->module table is superseded and no longer
> authoritative. It described the 2026-03 architecture (`renderer.py`, `planner.py`,
> `midi_writer.py`, `output_port.py`, `musicxml_writer.py`, ...) which no longer
> exists; the live tree is the `composition_model` registry + `driver.py` +
> `episode/`/`entry/`/`exordium/`/`figuration/`/`humanisation/`/`mix/`. A static
> ownership table rots (it had — see the dead module columns below).
>
> Per **E007** (laws are enforced by falsifiable checkers), the living replacement is
> the checker suite under `workflow/tools/lawcheck/` plus `docs/Tier1_Normative/laws.md`
> itself. Do not consult or update this file; it is kept only as history.

---

Produced: 2026-03-10
Updated: 2026-03-11 (D001 abandoned; D015 added; L023 removed; L024 revoked; L025 added)
Method: exhaustive trace of every law in `docs/Tier1_Normative/laws.md`
against every spec in `docs/Tier3_Specs/` and the live `src/` tree.

**Status key**
- ✓  Single clear owner
- ~  Shared across multiple modules (intentional, not a gap)
- C  Coding convention — enforced by inspection across all modules; no single owner by design
- ✗  Gap — no owner, or ownership conflict, or invariant undefined

---

## Architecture

| Law  | Description                             | Module(s)                                      | Status |
|------|-----------------------------------------|------------------------------------------------|--------|
| A001 | No if-chains; declarative rules         | All modules                                    | C      |
| A002 | Same engine for all transforms          | `renderer.py` (single dispatch point)          | ✓      |
| A003 | Rules are data (YAML)                   | `episode_renderer.py`, `cadence_renderer.py`; data files | ~  |
| A004 | Repeats are performance, not composition| `renderer.py`, `midi_writer.py`                | ~      |
| A005 | RNG in planner, determinism in executor | `planner.py` (RNG side), `renderer.py` (deterministic side) | ~ |
| A006 | Domain logic independent of infrastructure (ports/adapters) | `output_port.py` (interface), `midi_writer.py`, `note_writer.py`, `musicxml_writer.py` (implementations) | ✓ |

---

## Design

| Law  | Description                              | Module(s)                                                   | Status |
|------|------------------------------------------|-------------------------------------------------------------|--------|
| D001 | *(abandoned — deleted)*                  | —                                                           | ✓      |
| D002 | Constraints propagate upward             | `planner.py`                                                | ✓      |
| D003 | Trace must debug without source          | `tracer.py`                                                 | ✓      |
| D004 | Separate melodic approach from harmonic formula | `entry_planner.py`, `cadence_planner.py`           | ~      |
| D005 | Compute patterns from budget             | `episode_renderer.py`, `entry_renderer.py`                  | ~      |
| D006 | Motifs must be asymmetric                | `subject_library.py`                                        | ✓      |
| D007 | *(reserved — deleted)*                   | —                                                           | ✓      |
| D008 | No downstream fixes                      | All renderers                                               | C      |
| D009 | Generators must use `phrase_index`       | `entry_renderer.py`, `episode_renderer.py`, `cadence_renderer.py`, `pedal_renderer.py` | ~ |
| D010 | Guards detect, generators prevent        | `entry_renderer.py`, `episode_renderer.py`                  | ~      |
| D011 | Voice-agnostic generation                | `entry_renderer.py`, `episode_renderer.py`                  | ~      |
| D012 | Guard scoping (parallel 5ths universal; leading-tone cadence-scoped) | `entry_renderer.py`, `episode_renderer.py`, `cadence_renderer.md` | ~ |
| D013 | Parallel motion checked at common offsets, not attack points | `entry_renderer.py`, `episode_renderer.py` | ~ |
| D014 | "Known Limitation" sections forbidden; issues must be resolved | All specs and design documents | C |
| D015 | Aborting permitted only on programme instability; counterpoint errors are logged and added to the fault list; generation continues | All renderers                  | C      |

---

## Language

| Law  | Description                              | Module(s)                                                   | Status |
|------|------------------------------------------|-------------------------------------------------------------|--------|
| L001 | No try blocks                            | All modules                                                 | C      |
| L002 | No magic numbers                         | All modules                                                 | C      |
| L003 | No hard range constraints; soft hints only | `entry_planner.py` (planning time), `entry_renderer.py` (render time) | ~ |
| L004 | Voice crossing allowed only if intentional | `entry_renderer.py`, `episode_renderer.py`              | ~      |
| L005 | Duration arithmetic via `music_math`     | `music_math.py`                                             | ✓      |
| L006 | Durations must be in `VALID_DURATIONS`   | `music_math.py` (defines constant and assert)               | ✓      |
| L007 | Natural minor for melody; raised 6/7 cadential only | `entry_renderer.py`, `episode_renderer.py`, `cadence_renderer.py` | ~ |
| L008 | Tonal targets = harmonic functions, not scale selection | `key_planner.py`, `cadence_planner.py`        | ~      |
| L009 | Tonal targets = functions not modulations; use `home_key` | `key_planner.py`                              | ✓      |
| L010 | Leading tone in cadential context only   | `cadence_renderer.py`                                       | ✓      |
| L011 | While loops need guards and `max_iterations` | `episode_renderer.py`                                   | ✓      |
| L012 | Quantization forbidden; fix upstream     | `midi_writer.py`                                            | ✓      |
| L013 | MIDI gate time 95%                       | `midi_writer.py`                                            | ✓      |
| L014 | Clone before modify; never mutate parameters | All modules                                             | C      |
| L015 | NamedTuple/dataclass, not bare tuples    | `domain.py`                                                  | ✓      |
| L016 | Logging only, no print                   | All modules                                                 | C      |
| L017 | Single source of truth; inherit not repeat | `domain.py`                                                | ✓      |
| L018 | `__init__.py` must be empty              | Test stub recorded in `workflow/todo.md`                    | ~      |
| L019 | ASCII only                               | All modules                                                 | C      |
| L020 | All arguments passed by keyword          | All modules                                                 | C      |
| L021 | Brief fallback warning when YAML/brief makes something impossible | `episode_renderer.py`, `cadence_renderer.py` | ~ |
| L022 | All dataclasses `frozen=True`            | `domain.py`                                                  | ✓      |
| L024 | *(revoked by L025)*                      | —                                                           | ✓      |
| L025 | Octave must be explicit: every MIDI pitch via `music_math.degree_and_octave_to_midi(degree, octave, key, raise_degree_7)`; no proximity inference, no register-range octave selection, no `place_near` or semantic equivalent | `music_math.py` (defines `degree_and_octave_to_midi`); all planners (assign explicit octave per note at plan time); all renderers (call-site compliance) | ~ |

---

## Scope

| Law  | Description               | Module(s)       | Status |
|------|---------------------------|-----------------|--------|
| S001 | Performance practice out of scope | `midi_writer.py` | ✓ |

---

## Variation

| Law  | Description                             | Module(s)                                                   | Status |
|------|-----------------------------------------|-------------------------------------------------------------|--------|
| V001 | Generators vary via `phrase_index`, `bar_idx`, segment offsets | `entry_renderer.py`, `episode_renderer.py`, `cadence_renderer.py` | ~ |
| V002 | Tremolo max 6 notes                     | `episode_renderer.py`                                       | ✓      |

---

## Constraint Relaxation

| Law  | Description                              | Module(s)                                                   | Status |
|------|------------------------------------------|-------------------------------------------------------------|--------|
| R014 | Relaxation hierarchy; configurable data (YAML), not if-chains | `data/rules/relaxation_order.yaml` (exists), renderers read it | ✓ |
| R015 | Passing dissonances approached and left by step | `entry_renderer.py`, `episode_renderer.py`, `cadence_renderer.py` | ~ |
| R016 | Time-window truncation: renderers must truncate at section boundary | All renderers                                              | ~      |

---

## Anti-patterns

| Law  | Description                              | Module(s)                                                   | Status |
|------|------------------------------------------|-------------------------------------------------------------|--------|
| X001 | No post-realization pitch adjustment     | All renderers                                               | C      |
| X002 | No iterative fix loops                   | All renderers                                               | C      |
| X003 | No global signature tracking at MIDI level | `midi_writer.py`                                          | ✓      |
| X004 | No separate bar-fix and sequence-fix passes | All renderers                                             | C      |
| X005 | Rep counter not reset to 0 each phrase   | `entry_renderer.py`, `episode_renderer.py`                  | ~      |
| X006 | No planning-time MIDI octave resolution  | `planner.py` (FormalPlan carries degrees only; propagated to all sub-planners) | ✓ |

---

## Modularity

| Law  | Description                              | Module(s)                                                   | Status |
|------|------------------------------------------|-------------------------------------------------------------|--------|
| M001 | Bundle 3+ optional params that travel through 2+ layers | All modules                               | C      |
| M002 | Function signatures max 10 params       | All modules                                                 | C      |
| M003 | Pass source object, not extracted fields | All modules                                                 | C      |
| M004 | Frozen dataclasses >15 fields must decompose | `domain.py`                                              | ✓      |
| M005 | Common extraction pattern → method on source | All modules                                             | C      |
| M006 | Filenames unique across entire project   | Test stub recorded in `workflow/todo.md`                    | ~      |
| M007 | YAML data files max 50 lines             | `data/rules/` subdirectory (split complete)                 | ✓      |

---

## Gap Summary

All gaps resolved. No open ✗ entries remain.

L025 is partially ~ (cascade in progress): `entry_renderer.md` has declared
`degrees_to_midi` superseded and documented the required cascade; `episode_renderer.md`
and `cadence_renderer.md` have not yet been updated. This is a known pre-implementation
blocker recorded in `workflow/todo.md`, not a mapping gap.

---

## Notes on resolutions

### 2026-03-10 update

**D003** was previously mis-attributed to `log_setup.py`. `log_setup.py`
configures a runtime error/warning stream; it does not satisfy D003's
requirement that the trace supports pipeline debugging without source
access. D003 is now owned by `tracer.py` (spec: `docs/Tier3_Specs/tracer.md`).
`log_setup.py` remains correct for its own role (L016 support).

**A006** previously listed only `midi_writer.py` as the output
implementation. `note_writer.py` and `musicxml_writer.py` are now
specced and registered as additional `OutputPort` implementations.

**`OutputPort.write` signature** now includes `plan: FormalPlan` so
that non-MIDI writers can access bar_length, genre, and section metadata.
`midi_writer.write_midi` does not accept `plan`; `MidiOutputPort.write`
receives it via the interface but does not forward it.

### 2026-03-11 update

**D001** was previously listed as "Validate, don't fix" — the law was
abandoned before the mapping was first written. Row updated to reflect
its deleted status; no module is needed.

**D015** (Aborting permitted only on programme instability) was present
in `laws.md` but absent from the mapping. Added as a coding convention
(C): all renderers must log counterpoint errors and continue; only
assertion failures and unrecoverable state justify abort.

**L023** (Budget enforcement: `sum(durations) == allocated_bars * bar_duration`)
was present in the mapping but has been removed from `laws.md`. The budget
closure walkthrough established that budget equality is not an invariant in
a model where rests are encoded implicitly by note onsets and durations.
Row removed from the mapping.

**L024** (Octave resolution deferred to render time) has been revoked by
L025. The proximity-based octave selection (`place_near`, prior-note
nearest-octave logic) it mandated is identified in L025 as the root cause
of a class of silent pitch bugs. Row updated to show revoked status; no
active module.

**L025** (Octave must be explicit) is new. Canonical owner is `music_math.py`,
which defines `degree_and_octave_to_midi`. All planners must assign explicit
octaves at plan time; all renderers must call this function with the stored
octave. Compliance is in progress: `entry_renderer.md` has documented the
required cascade; `episode_renderer.md` and `cadence_renderer.md` are not
yet updated. See `workflow/todo.md` pre-implementation blocker.

### Counterpoint checker (roadmap)

The `Fault` type (defined in `tracer.py`) and `trace_faults` method
anticipate a counterpoint checker module that is not yet specced.
This is recorded as a roadmap item in `workflow/todo.md`. Until that
module exists, `trace_faults([])` is called after `validate_render`.
