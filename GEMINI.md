# GEMINI.md - Bravi Project Context

## Project Overview
**Bravi** is a high-intelligence system for generating **Beautiful Baroque Imitative Music** (specifically fugues and inventions). It follows a "declare-then-fill" philosophy: the system first plans the formal structure and musical constraints (Specification Layer), then uses deterministic algorithms to realize those plans into notes (Realization Layer).

### Core Philosophy
- **Declare-then-fill:** Planning is separate from realization.
- **Diatonic Integrity:** Internal logic operates on diatonic degrees (1-7) and pitch levels (relative offsets), avoiding MIDI/semitones until the very last stage.
- **Rules as Data:** Musical rules and costs are stored in YAML files (`data/`).
- **No Randomness:** Realization must be deterministic. Variety comes from the Planner, not the Solver.

## Documentation Structure (Tiers)
Documentation is organized hierarchically. Each tier constrains the one below:
1. **Tier 1 (Normative):** `laws.md` and `definitions.md`. Absolute mandates.
2. **Tier 2 (Architecture):** System-wide design and interaction models.
3. **Tier 3 (Design):** Genre-specific rules (Fugue, Invention).
4. **Tier 4 (Specs):** Detailed module specifications.
5. **Tier 5 (Guides):** Musical background and research findings.
6. **Tier 6 (Reference):** External sources and raw data.

## Building and Running
### Dependencies
- Python 3.10+
- `PyYAML`
- `pytest`

### Key Commands
- **Test:** `pytest` (Note: Custom config in `pytest.ini` looks for `check_` functions and `Check*` classes).
- **Run Pipeline:** Currently evaluated by running `POC/chain_poc.py` or specific renderer scripts (refer to `CLAUDE.md` for current pipeline status).

## Development Conventions (Mandatory Laws)
All development **MUST** adhere to `docs/Tier1_Normative/laws.md`. Key highlights:
- **No `if` for error raising:** Use `assert <condition>, "Clear fix message"` for all validation.
- **No if-chains:** Use declarative rules and costs.
- **Frozen Dataclasses:** All domain objects must be `@dataclass(frozen=True)`.
- **Early Returns:** Avoid nested `if` blocks.
- **Type Hinting:** Required for all function signatures and variables.
- **No MIDI in Solvers:** Computation must be in diatonic degrees/pitch levels. MIDI is for renderers only.
- **Constants:** Shared constants live in `src/subject_generator/constants.py` (or as specified in Tier 4).

## Key Components
- **Subject Generator (`src/subject_generator/`):** Uses CP-SAT/exhaustive search to generate contrapuntal subjects.
- **Planner (`src/planner/`):** Generates the `FormalPlan` (Regions -> Sections -> Specs).
- **Episode Solver (`src/episode/episode_solver.py`):** Second-order Viterbi pathfinder for varied episode voices.
- **Rhythm Transform (`src/episode/rhythm_transform.py`):** Subdivides or augments "skeleton" rhythms.

## Usage
- **Research:** Always read the corresponding `.md` spec in `docs/Tier4_Specs/` before touching any `.py` file in `src/`.
- **Validation:** When fixing bugs, reproduce with a `check_` test case first.
- **Evaluation:** Use the "Bob" (musical ear) and "Chaz" (architectural diagnosis) personas for final evaluation of musical output.
