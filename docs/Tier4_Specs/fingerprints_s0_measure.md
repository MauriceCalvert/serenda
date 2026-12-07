# Spec: fingerprints S0 — the measurements (Step 0 of `algorithmic_fingerprints.md`)

**Status: BUILT, session S1** (`b5c6baace`, 2026-09-19). The seven tools, their cores and the four
regenerated slices are in the tree; the numbers are in
`docs/Tier3_Design/algorithmic_fingerprints.md` §3 and what they refuted is in its §9. Re-mined on
the 2026-09-21 corpus by #0523 (`924f55268`, `f6e59269d`); PROVISIONAL until the last rebuild and
the S1 re-run (charter §5.1 item 10). The common contract (gates, matrix, conventions) is
`docs/Tier4_Specs/algorithmic_fingerprints_specs.md` and governs this file.

### What the build corrected in this spec

Each was found ON THE NUMBERS or by re-measuring the code, and is recorded here so it is not
re-proposed (the specs' §1 rule). The campaign doc's §9 carries the same list with its evidence.

| This spec said | Built as | Why |
|---|---|---|
| preludes phase 2: 97 selected, 96 barrable (§2.2) | **102 / 102** | the cello-suite split put BWV 1007–1012 into the slice; nothing was dropped [2026-09-22: 96 again since #0523 (`924f55268`) excluded solo strings at the slice descriptor] |
| every tool-written file in a regenerated folder is re-run so the folder carries one stamp (§2.3) | `break_grammar.yaml`, `prelude_journey.yaml`, `register_frame.yaml` and `prelude_interior_cadence.yaml` LEFT on 2026-08-03 | `tools/research/mine_cello_prelude_arc.py` pins the first three as its KEYBOARD reference; re-mining them would put the six cello preludes inside their own comparator. Visibly stale beats silently contaminated. Owed: an operator ruling on the slice [2026-09-22: RULED 2026-09-21, #0523: solo strings are excluded; `break_grammar.yaml` and `prelude_journey.yaml` re-mined in `924f55268`. `register_frame.yaml` HARD-STOPPED there, as did `inventions/register_frame.yaml` and `sinfonias/weave_grammar.yaml`, which S1 also left on 2026-08-03; all three are ruled regenerated (charter §5.1 item 9), not yet done] [2026-12: both `register_frame.yaml` files now carry the 2026-10-08 corpus stamp; `sinfonias/weave_grammar.yaml` is still on 2026-08-03] |
| `prelude_interior_cadence.yaml` is deleted and its consumers updated (§4.4) | the file KEPT as a frozen record, its TOOL deleted, its one runtime reader annotated | same reason; repointing it is the ruling, not a rename [2026-09-22: the ruling is made (#0523); the file is still on 2026-08-03 and `_KEYBOARD_CADENCE` in `tools/research/mine_cello_prelude_arc.py` still reads it: the repoint is not done] |
| T1 measures the duetti and sinfonias by the onset method (§4.1) | a SECOND instrument added: the corpus's head-to-answer distance, with an `overlaps_head` guard | the onset method measures 3 of 4 duetti and 0 of 15 sinfonias. The two agree exactly on all six inventions the first can measure |
| a work T1 skipped is measured with the `head` row's span (§4.2) | that fallback REMOVED; the theme distance is used, else the work is refused by name | `interpret_theme.HEAD` is five intervals, so a head row is six notes by construction and never a subject length |
| `in_sequence` reads a T5 run at `min_bars=2` (§4.2, §4.4 pass 4) | the DETECT floor, `min_bars=3` | at floor 2 the flag saturates — all twelve of BWV 772's exact entries sit inside a two-bar run |
| the second entry series is named `contour` (§4.2) | named **`all`** | it holds the exact rows too; calling it `contour` would be a lie in the data |
| `SubjectSpan` carries a `work` field (§4.1) | it does not | the core is not given one; the tool keys by work |
| a metre change is refused by assertion (§4) | a REFUSAL TOKEN (`movement_voices.METRE_REFUSALS`) the tool counts | the spec asks for "refused AND counted, naming the work"; an assertion ends the run instead |
| `mined_report` has four functions (§3.2) | five: `render_flow` added, and `render_scalar` refuses the three characters it cannot escape | a container needs one spelling, not one per call site |
| `beat_grid` has three functions (§3.3) | four: `polyphony_at` added, and `BeatCensus` gains `polyphonic_beats` | an actuator can double-stop (2,809 such onsets in the prelude slice); a census must report how often it chose a note |
| the shared modules are the two of §3.1–3.2 plus the cores of §3.3 | plus `analysis/io/movement_voices.py` and `analysis/form/sample_spread.py` | four tools would otherwise repeat the same three DB reads, and three the same quantile (A007) |
| `detect_seq_runs` imports the primitives from `detect_seq` (§4.5) | the primitives MOVED to `detect_seq_runs`; `detect_seq` re-exports `DEGREE_SEMI` and delegates | the other direction is an import cycle. Equivalence verified over all 117 decorated pieces of two slices: DETECT's output is unchanged |
| `detect_devices._body` (§4.5, implicitly) | made public as `body_bars` | the tool must walk the same bars, and a second definition of "the body" makes a mined span and a detected one incomparable |
| `_SCHEDULE_RNG_SALT` is imported from `device_schedule_geometry` (§4.7) | renamed **`SCHEDULE_RNG_SALT`** | a tool importing another module's private name is the smell the rename removes |
| `theory/metre.py` is at 80 statements (§3.3) | 82, grandfathered [2026-09-23: 93 today, measured with `check_m008._statement_lines`; still grandfathered] | untouched either way |
| T7 reports "panels per walk" (§4.7) | two counts: `panels_per_walk` and `sequence_panels_per_walk` | the charter's "about two panels" is about the multi-bar sequence class; the all-device count includes the per-bar points `D.imitate` and `D.solo` |
| `held_bass_steps` are diatonic steps (§4.6) | SIGNED SEMITONES | a diatonic step needs the local key, which the core is not given and must not guess |
| T6 measures the head share of an episode (§4.6) | `head` is reported and is ZERO BY CONSTRUCTION | the corpus defines an episode as the absence of the head; the informative column is `tail` |

**Responsibility:** Regenerate the stale mined slices on the current corpus, mine the duetti and
the sinfonias, and write the measurement tools that give W1–W7 their populations — every number
per piece, keyed by catalogue number, in bars by the movement's own metre, with the corpus stamp.
No `src/` engine code changes; no compose; no render.

**Design:** `docs/Tier3_Design/algorithmic_fingerprints.md` §3 (the facts in hand, the eleven
items) and §10 (the S1 row). Its §3 is the deliverable this session rewrites with the numbers.

**Prerequisite — the corpus is frozen.** Every artefact below carries `canonical.db`'s stamp
(`tDerivation` rows, today `load/quantise/select/pin/decorate @2.0.0@2026-09-17T15:23:02`,
`interpret 3.0.0`). A later corpus rebuild (the cello-suite split's open items — master's #0474 and
the `s/prelude-voices` branch's `staged-mined-slices-address-pre-cello-split-movement-ids` — can
cause one) invalidates all of it: `analysis.io.mined_slice.slice_movements` refuses a staged
`provenance.json` whose stamp differs from the live DB. The operator declares the DB frozen
before this session; if it is rebuilt afterwards, this whole session is re-run — it is one command
chain (§2.4) plus the tools, all re-runnable.

**Runs from the MAIN checkout only** (`corpus/` is gitignored; `tools\analyse.cmd` sets
`PYTHONUTF8=1` and uses the checkout's own `.venv\Scripts\python.exe`). Code is written in the
session's worktree, then run from the main checkout after the worktree's branch is fast-forwarded
onto `master` and `maurice` rebased — or the tools are run with `SERENDA_CORPUS` pointing at the
main checkout's `corpus\` directory from the worktree (`analysis.io.selection.default_corpus`
honours it). The second is the ordinary route: the artefacts are committed on the branch.

---

## 1 · Scope

### 1.1 In scope

- Regeneration of `data/mined/inventions/` and `data/mined/preludes/` on the frozen corpus, and
  the new slices `data/mined/duetti/` and `data/mined/sinfonias/` (the latter beside its existing
  `weave_grammar.yaml`, which is re-run too).
- Two shared infrastructure modules the new tools use (§3).
- Seven measurement tools with pure cores (§4): subject length (T1), entry spacing and stations
  (T2), beat verticals (T3), interior cadences with hygiene and stations (T4 — a generalisation of
  `tools/mine_prelude_cadence.py`), sequence spans below the detector floor (T5), episode material
  (T6), panels per walk (T7).
- The numbers written into `algorithmic_fingerprints.md` §3, with population and confidence.

### 1.2 Out of scope, deliberately

- Item 9 of the plan (the 2-bar frames' stretto gates) is specified in `fingerprints_w7_subjects.md`
  §2–§3 and run at W7's start: it needs §2's `src/subject_generator` per-gate tally, which this
  session's no-`src` contract excludes.
- Item 11 (the F♯1 cause in duetto G/1) needs a compose and the register trace; it is W5's first
  step (`fingerprints_w5_register.md` §2).
- Item 10 (the tension bands per affect curve) is arithmetic over `data/rhetoric/tension_curves.yaml`
  and needs no tool: for each curve, the positions where the piecewise-linear value ≥ 0.75; recorded
  in §3 of the campaign doc as a table (`arch` 0.5625–0.825; `episodic` 0.719–0.792; `calm` never;
  `cumulative` 0.745–1.0; `dramatic` 0.21–0.5 — re-derived on the piecewise-linear points of
  `tension_curves.yaml` with `>=`). W2 stops reading the curve, so this is the record.
- Promotion of any grammar into `data/grammars/device_schedule/` (ruling 5: after the operator has
  seen the numbers). `tests/analysis/mining_phases_test.py` asserts `data/grammars/` is byte-identical
  after a mine; that stays true here.
- `motion_preludes/` and `canon2v/` stay on the 2026-08-03 stamp (no consumer of this campaign
  reads them); the readme records that.
- The nvoice staging idiom of `s/prelude-voices` (`tools/research/nvoice_provenance.py`, triple addressing)
  is not on `master` and is not copied (A007): this session uses the master template idiom
  (`slice_movements` + `stamp_of`), §3.

---

## 2 · Phase A — regeneration (one command chain, main checkout, PowerShell)

### 2.1 The engine never deletes

`analysis_engine.run_engine` does `os.makedirs(out_dir, exist_ok=True)` and `_write_each` writes
`<dir>/<id><suffix>` per current id. After the 2026-09-17 rebuild the ids moved (mined 1348 is now
BWV 578; BWV 772 is 1385), so the old per-id files would survive beside the new ones and phase 11's
`load_decorated(out_dir/decorated)` would read both. **Delete the per-id directories first.** The
readme's "re-running a slice overwrites its folder" is false at file level and is corrected in the
same commit (§8).

### 2.2 The chain

```
Remove-Item -Recurse -Force data\mined\inventions\piece, data\mined\inventions\form, data\mined\inventions\tier2, data\mined\inventions\payload, data\mined\inventions\decorated
Remove-Item -Recurse -Force data\mined\preludes\piece, data\mined\preludes\form, data\mined\preludes\tier2, data\mined\preludes\payload, data\mined\preludes\decorated
.\tools\analyse.cmd --genre invention --name inventions
.\tools\analyse.cmd --genre prelude --max-actuators 4 --name preludes
.\tools\analyse.cmd --genre duet --name duetti
.\tools\analyse.cmd --catalog BWV --numbers 787,788,789,790,791,792,793,794,795,796,797,798,799,800,801 --genre sinfonia --name sinfonias
```

The slice arguments reproduce the committed `run.json` slices exactly (`inventions`: genre
`invention`, `max_actuators 0`; `preludes`: genre `prelude`, `max_actuators 4`). The sinfonias need
the catalogue numbers: `--genre sinfonia` alone selects 17 movements including BWV 156.1 (unbarred,
dropped by phase 2) and BWV 826.1 (the Partita 2 Sinfonia). The `duet` genre selects exactly the four
preferred movements (ids 1415, 1416, 40, 1418). Corpus genre labels on the command line are the
catalogue's namespace, legal under M010; a literal genre in a tool is not.

Expected populations (the phase-2 report; a different count is a stop): inventions 15 selected, 15
barrable; preludes 97 selected, 96 barrable; duetti 4; sinfonias 15.

### 2.3 The standalone files in a regenerated slice folder

Every tool-written file in a regenerated folder is re-run so the folder carries one stamp:

| slice | file | command |
|---|---|---|
| inventions | `invention_journey.yaml` | `.venv\Scripts\python.exe tools\research\mine_invention_journey.py --db corpus\canonical.db --slice inventions` |
| inventions | `register_frame.yaml` | `tools\research\mine_register_frame.py` per its own usage line |
| inventions | `subject_length.yaml` | **T1 (§4.1)** — there is no tool today; T1 replaces the tool-less file |
| inventions, duetti, sinfonias | `interior_cadence.yaml` (new) | **T4 (§4.4)** over each slice — W3 reads `cleaned.by_station` for every genre that names the slice; an explicit deliverable of this session |
| preludes | `prelude_journey.yaml` | `.venv\Scripts\python.exe tools\research\mine_prelude_journey.py --db corpus\canonical.db --slice preludes` |
| preludes | `interior_cadence.yaml` (was `prelude_interior_cadence.yaml`) | **T4 (§4.4)** |
| preludes | `break_grammar.yaml`, `register_frame.yaml` if present | their tools' usage lines |
| sinfonias | `weave_grammar.yaml` | `tools\research\mine_sinfonia_weave.py` per its usage line |

A file whose tool no longer exists is deleted and named in the log. `subject_length.yaml`'s old
header names an untracked output script as its source; T1's file replaces it.

### 2.4 Verification of Phase A

- `provenance.json` in each of the four folders carries the live stamp (read with
  `analysis.io.corpus_provenance.from_json`; compare to `stamp_of(conn, "canonical.db")`).
- `git status --short data/grammars` is empty.
- `data/mined/inventions/grammars/inventions.yaml` `members[].piece_id` now carry the new ids; its
  `span_bars` are re-measured (predict: unchanged within the audit's ranges — a change is recorded, not
  a stop, since the population is the same 15 movements).
- The tier2 listings still cap at 12 entries (`_ENTRIES_SHOWN`); T2 reads `tTheme`, never tier2.

---

## 3 · Shared infrastructure (new modules, both ≤ 80 statements)

### 3.1 `src/analysis/io/tool_args.py`

The four mining templates each hand-roll `_flag(argv, name)` (`mine_prelude_cadence.py`,
`mine_prelude_journey.py`, `mine_invention_journey.py`, `mine_prelude_break.py`). One home (A007):

```python
def required_flag(argv: list[str], name: str, *, usage: str) -> str
    """The value after `name`; asserts the flag is present and followed by a value, naming the flag
    and the usage in the message (L021)."""
def optional_flag(argv: list[str], name: str, *, default: str, usage: str) -> str
    """`default` when the flag is absent; a flag that is present still needs a value."""
def flag_present(argv: list[str], name: str) -> bool
```

`tools/mine_prelude_cadence.py` (becomes T4), `tools/research/mine_prelude_journey.py`,
`tools/research/mine_invention_journey.py` and `tools/research/mine_prelude_break.py` switch to it in the same commit
(one line each). No `argparse`. The helper lives under `src/` on the `analysis.io.selection.add_slice_args`
precedent; `check_a010` rejects only a `__main__` guard under `src/`, so this is legal — but each of
the four tools' docstrings says "A010: argv is parsed by hand out here, outside `src/`", which becomes
false: those four sentences are rewritten in the same commit (§8) to "argv is read out here through
`analysis.io.tool_args`; no `__main__` guard under `src/` (check_a010)".

### 3.2 `src/analysis/io/mined_report.py`

The hand-rolled YAML head every mined artefact starts with (S10.2: never `yaml.dump`):

```python
def render_head(*, rel_path: str, purpose: list[str], regenerate: str, stamp: CorpusStamp,
                population: dict[str, object], caveats: list[str]) -> str
    """'# <rel_path>' (REPO-RELATIVE, never the writing checkout's absolute path), the purpose lines,
    '# Regenerable: <command>', then `corpus:` (schema, db_label, derivations) and `population:`
    (insertion order), then `caveats:` as a YAML list. Every value is rendered by `render_scalar`."""
def render_scalar(value: object) -> str
    """ints, floats (repr), Fractions as quoted 'n/d', strings quoted when they contain ': ' or
    start with a non-letter, bools, None → null. Refuses any other type, naming it."""
def render_mapping(mapping: dict[str, object], *, indent: int) -> str
def render_rows(rows: list[list[object]], *, indent: int) -> str
    """A YAML flow-sequence per row: `  - [1, IAC, 4, "i"]`."""
```

`cadence_mine_report._render_head` (which embeds the absolute path of the writing checkout) is
replaced by `render_head` in T4. The journey emitters are touched in this same commit (§3.1) and
their artefacts regenerated (§2.3), so their heads are replaced too: `mine_invention_journey._render`
and `journey_mine_report._render_head` (both embed `mined_dir(...)`, an absolute path — the committed
files show `D:/projects/Barok/...`), and `break_grammar_report.py`'s head (same idiom, regenerated by
§2.3). After this commit no committed artefact carries a writing checkout's absolute path.
Must-reject fixtures: an absolute `rel_path` is refused; a value of an unsupported type is refused.

### 3.3 Shared pure cores used by more than one tool

- `src/analysis/form/journey_stations.py` — the station of a bar on a movement's key-area path,
  from `tKeyArea` rows (`bar_lo, bar_hi, key`) and the home key:

```python
STATIONS: tuple[str, ...] = ("exposition", "middle", "far_point", "return")   # closed set
@dataclass(frozen=True)
class Area:
    bar_lo: int; bar_hi: int; pc: int; mode: str; distance: int   # distance = fifths from home
def areas_from_rows(*, rows: list[tuple[int, int, str]]) -> tuple[Area, ...]
    """rows = EVERY tKeyArea row of the movement ordered by bar_lo (never a method='detected'
    subset: the `method` column is not read). The home is the FIRST row's key -- `anchor_home`
    relabels the opening area to the catalogue key in both its branches, so the first row carries
    the home whatever its method (the `_HOME` idiom of mine_prelude_cadence / mine_invention_journey).
    Parses each key with journey_mine.parse_key; distance via theory.fifths.fifths_distance_pc
    (below). Refuses overlapping or unsorted areas, naming the rows."""
def station_at(*, areas: tuple[Area, ...], bar: int) -> str
    """exposition: before the first area whose pc differs from home; return: inside the LAST area
    whose pc == home (only if it is not also the first); far_point: inside the area with the greatest
    distance (ties: the LATER area, as climax_block ties); middle: otherwise. A bar outside every
    area is refused."""
def far_point_area(*, areas: tuple[Area, ...]) -> Area
```

- `src/theory/fifths.py` (new, small): `fifths_distance_pc(*, pc: int, home_pc: int) -> int` — the
  arithmetic of `climax_placement.fifths_distance` on pitch classes, moved to `theory/` (infra:
  `analysis` already imports `theory.*` and `common.*`; nothing under `src/analysis` imports
  `planner.*` today, and the layering the tree states — analysis upstream of the planner — must not
  gain that edge, which `check_a009` would not catch). `planner.climax_placement.fifths_distance`
  becomes a two-line wrapper calling it with `tonic_midi_class` (byte-neutral for every caller);
  `journey_stations` imports `theory.fifths`. `theory/metre.py` is past the cap [2026-09-23: 93
  statements, grandfathered — not "at 80"], hence the new module. This
  is the ONE fifths-distance arithmetic in the tree (A007).

- `src/analysis/form/beat_grid.py`:

```python
def beat_grid(*, metre: tuple[int, int], end: Fraction) -> tuple[Fraction, ...]
    """theory.metre_beats.beat_onsets_in_range(start=Fraction(0), end=end, metre=metre)."""
def sounding_at(*, rows: list[tuple[Fraction, Fraction, int]], t: Fraction) -> int | None
    """rows = (offset, duration, midi) of ONE voice sorted by offset; the midi sounding at t under
    offset <= t < offset + duration (the `bass_at` convention); None when nothing sounds."""
def as_fraction(value: float) -> Fraction
    """frac = Fraction(value).limit_denominator(GRID_FINE) (GRID_FINE imported from
    corpus.tools.canonical.canonical_constants -- analysis may import corpus); then
    assert float(frac) == value, naming the offset: the stored float was produced from an exact
    Fraction(tick, 4*ppq), so a fine-grid value round-trips bit-exactly and an off-grid one is
    REFUSED (the tool wraps the refusal with the work and movement). Never a silent snap: the corpus
    layer's own rule ("no epsilon and no snapping", quantise_grid.py) and D008/L021. No second grid
    constant exists (A007)."""
```

Beat units the metre module gives: 3/8 → eighth; 4/4, 3/4, 2/4 → quarter; 2/2 → half; 9/8, 12/8 →
dotted quarter; 9/16 → dotted eighth (`is_compound_metre`: den in (8, 16), num % 3 == 0, num > 3).
`theory/metre.py` is at 80 statements and is not touched; `metre_beats.py` (12) is the home for any
beat helper the cores need. [2026-09-23, W4: `theory/metre.py` is 93 statements, grandfathered, and
still untouched. Its `beat_length` is the one beat authority (#0476); `metre_beats` now imports it
instead of restating the compound grouping, and gained `is_beat_onset`, which W4's checker walk,
subject law and solver term read.]

---

## 4 · The measurement tools

Every tool: `tools/research/mine_<name>.py`, argv via `tool_args` (`--db` and `--slice` REQUIRED; a tool
never names a genre or a slice, M010), selection by the staged slice
(`slice_movements(conn=, db=, slice_name=)` → `{movement_id: "BWV n"}`) after
`require_current_interpret(conn, db)`, movement metre from `tMovement.time_num/time_den` with an
assertion that `tMovementMetre` holds no row for the movement (a metre change is refused and
counted, naming the work), output `data/mined/<slice>/<name>.yaml` via `mined_report`, exit code 0.
Every tool asserts that each `"BWV n"` key maps to exactly one selected movement (the four slices are
single-movement works; a multi-movement work is refused by name, not silently keyed twice). A pure
core under `src/analysis/<pkg>/` holds every algorithm; the tool holds only I/O. Each core ships
must-reject fixtures (E007). Each module ≤ 80 statements, each function ≤ 30 (M008) — no opt-out
marker. New `src/analysis` modules are named in their package `_readme.md`
(`tests/analysis/readme_drift_test.py`).

Notes are read with `analysis.io.canonical_reader.load_movement(conn, movement_id)` → `Piece` whose
`Row` is `(offset: float, midi: int, duration: float, track: str, bar: int, beat: float, pitch: str)`
with `track` the actuator id, junk excluded, offsets in whole notes from the movement start; `Duration`
is the stored inter-onset interval (rest-shortened, gate-truncated under `durationDoubt = 1`), so
"sounding at t" is `offset <= t < offset + duration`. Whole-note offsets become `Fraction` through
`beat_grid.as_fraction`.

### 4.1 T1 — subject length (`tools/research/mine_subject_length.py`, core `src/analysis/form/subject_span.py`)

**Feeds:** item 8; T2's pile threshold; `brief_resolver_subject_length` (the `bars:` map).

**Method** (the P1 voice-B-entry census, now a committed tool): voice A = the actuator whose first
note sounds first (tie: the lower `tActuator.ordinal`); voice B = the next actuator to start;
`L = onset(B) − onset(A)` whole notes is the subject length. Skipped and COUNTED, naming the work:
`L` shorter than one beat of the metre; voice A silent for more than half of `[tB, tB + L)`; fewer
than 3 attacks of voice A in that window (the countersubject window the P1 census kept). A movement
whose voice B never enters is skipped and counted.

```python
@dataclass(frozen=True)
class SubjectSpan:
    work: str; whole_notes: Fraction; bars_own_metre: Fraction; frame_bars_4_4: int
def subject_span(*, voices: dict[str, list[tuple[Fraction, Fraction, int]]], metre: tuple[int, int],
                 ordinal_of: dict[str, int]) -> SubjectSpan | str
    """SubjectSpan, or the skip reason (a closed set: SKIP_REASONS = ('one_voice', 'short',
    'a_silent', 'thin_cs')). frame_bars_4_4 = ceil(whole_notes / 1) -- the invention frame's
    4/4 bar, the convention the existing bars: map uses; bars_own_metre = whole_notes / bar_length."""
```

**Output** `data/mined/<slice>/subject_length.yaml`:

```yaml
# data/mined/inventions/subject_length.yaml
# Subject length per movement: voice B's entry after voice A ... (purpose lines)
# Regenerable: .venv\Scripts\python.exe tools\research\mine_subject_length.py --db corpus\canonical.db --slice inventions
corpus: {schema: canonical, db_label: canonical.db, derivations: [...]}
population: {slice: inventions, works_in_slice: 15, measured: 6, skipped: 9}
caveats: [...]
skipped: [["BWV 776", "one_voice"], ...]
subjects_whole_notes: {"BWV 772": "1/2", "BWV 773": "2", ...}
subjects_bars_own_metre: {"BWV 772": "1/2", ...}
bars: {1: 4, 2: 2}          # frame_bars_4_4 counts -- the map brief_resolver_subject_length reads
```

`brief_resolver_subject_length.mined_bar_shares` reads only `bars:` (a mapping of positive ints);
verify by test that it accepts the new file (the loader is unchanged). Prediction: inventions
`bars: {1: 4, 2: 2}` from the same six works (a different set is a stop); duetti: four rows or
counted skips (BWV 802 opens solo, the answer row sits at 4.5 whole notes = bar 7 of 3/4 — the
`tTheme` answer offset is the cross-check T1's test asserts against on a fixture); sinfonias: a
three-voice work measures voice B the same way (the third voice is ignored).

**Must-reject:** a single-voice input; unsorted rows; a metre with `num <= 1`.

### 4.2 T2 — entry spacing and stations (`tools/research/mine_entry_spacing.py`, cores `src/analysis/form/entry_population.py`, `entry_spacing.py`)

**Feeds:** items 2 and 7's companion (the distribution W1's five-seed test is held to), W2's pile
placement law.

**Population.** `tTheme` rows of the movement with `role IN ('head', 'answer', 'subject',
'ritornello')`, split by confidence class:

| class | rows |
|---|---|
| `exact` | `head` (0.9), `answer` (0.5 by construction — the FIRST restatement in another actuator, an entry whatever its match), `subject` at 0.85, `ritornello` (0.5 — an EXACT interval match by construction: `interpret_theme_verify.returns` promotes only `quality == "exact"` entries, and `RETURN_CONF = 0.5` encodes the structural claim, not the match) |
| `contour` | `subject` at 0.5 only |

The `exact` flag is therefore derived from (role, confidence): `head`, `answer`, `ritornello` →
exact; `subject` → `confidence == 0.85`.

`countersubject` (0.3) and `episode` (0.4) rows are not entries. Two rows with the same `off_lo`
on different actuators are ONE entry (the same-offset two-voice artefact, e.g. BWV 785's parallel
thirds); counted as `merged_same_offset`. The population class a slice's draw uses is a RULING
recorded in the artefact (`population_ruling: exact | exact+contour`) from the tool flag
`--population exact|all` (default `exact`), after the hand-check (§4.2.1). Both series are always
written.

```python
POPULATION_ROLES: frozenset[str] = interpret_theme.ENTRY_ROLES | {"head"}   # one home for the role vocabulary (corpus.tools.canonical.interpret_theme.ENTRY_ROLES = {subject, answer, ritornello}); never a second ENTRY_ROLES
@dataclass(frozen=True)
class Entry:
    off_lo: Fraction; actuator: int | None; role: str; exact: bool; in_sequence: bool
def entries_from_rows(*, rows: list[tuple[float, int | None, str, float]],
                      runs: tuple[tuple[int, int, int], ...], bar_length: Fraction) -> tuple[Entry, ...]
    """(off_lo, actuator, role, confidence) -> sorted, same-offset rows merged (the earlier actuator
    kept), a role outside POPULATION_ROLES refused, a confidence outside {0.5, 0.85, 0.9} refused;
    `exact` per the table above; `in_sequence` = the entry's bar lies inside a T5 run at min_bars=2
    (reported per work, never excluded -- the exact/contour ruling stays §4.2.1's)."""
def gaps_in_bars(*, entries: tuple[Entry, ...], bar_length: Fraction, exact_only: bool) -> tuple[Fraction, ...]
def classify(*, gaps_whole_notes: tuple[Fraction, ...], subject_whole_notes: Fraction) -> tuple[str, ...]
    """'pile' if gap <= subject length; 'stretch' if gap >= 2 x subject length; 'link' otherwise."""
def histogram(*, gaps_bars: tuple[Fraction, ...]) -> dict[str, int]
    """Fixed bins in bars: '0-0.5', '0.5-1', '1-2', '2-3', '3-5', '5-8', '8+'. Bins are the report's
    grid, not a decision."""
def piles(*, entries: tuple[Entry, ...], subject_whole_notes: Fraction) -> tuple[tuple[int, Fraction, Fraction], ...]
    """Maximal runs of >= 2 entries whose successive gaps are all <= subject length:
    (size, first_off_lo, last_off_lo)."""
```

Per pile and per stretch the tool records the station (`journey_stations.station_at` at the pile's
first bar, over EVERY `tKeyArea` row of the movement, the home being the first row's key — §3.3) and,
for a pile, its size. The subject length per work comes from T1's `subjects_whole_notes` (a work T1
skipped is measured with the head span `off_hi − off_lo` of its `head` row and flagged
`subject_source: head`).

**Output** `data/mined/<slice>/entry_spacing.yaml`:

```yaml
population: {slice: inventions, works: 15, population_ruling: exact, merged_same_offset: 12}
per_work:
  "BWV 772":
    metre: [4, 4]
    subject_whole_notes: "1/2"
    subject_source: mined            # mined | head
    exact:   {n_entries: 8,  gaps_bars: ["1/2", "1/2", ...], histogram: {...}, classes: [pile, pile, link, ...]}
    contour: {n_entries: 21, gaps_bars: [...], histogram: {...}, classes: [...]}
    piles:   [[4, "0", "3/2", far_point], ...]          # size, first_off_lo, last_off_lo, station
    stretches: [["5", middle], ...]                      # gap_bars, station of the gap's start
    links_in_ground: ["1", "2", "3/2"]                   # gaps classed 'link' -- the trade-link population
pooled:
  exact:   {histogram: {...}, per_work_p10_p50_p90_median_gap: [...], per_work_bin_shares: {"0-0.5": [p10, p50, p90], "0.5-1": [...], ...}, pile_sizes: {2: 5, 3: 2, 4: 3}, pile_stations: {far_point: 6, return: 3, middle: 2, exposition: 0}}
  contour: {...}
```

`per_work_bin_shares` (nearest-rank p10/p50/p90, the `median_low` discipline, over each work's OWN
bin shares) is the envelope W1's five-seed distribution test reads
(`fingerprints_w1_form.md` §8); `per_work.<work>.links_in_ground` is the link population W1 blends.
[2026-09-23: neither is read any more. S2 (2026-09-19) replaced `links_in_ground` with the positive
`gap - subject` series of `per_work.<work>.<ruled>.gaps_bars`, and W1's layout settle expressed it
in subject lengths. The layout settle also retired the bin envelope for the ruler
(`planner.development_ruler`), which reads the same `gaps_bars` over each work's own subject.
`fingerprints_w1_form.md` §4.3 and §8.]

Fractions are written as quoted `n/d` strings (`render_scalar`); a loader reading them uses
`Fraction(text)`.

#### 4.2.1 The hand-check protocol (data, not code)

Before `--population` is chosen for a slice: read BWV 779 (125 contour rows in 34 bars) and BWV 803's
four blocks (identical gap strings in both voices) against the score-in-text (`decorated/` or a
`build_samples --full` dump) and decide whether contour rows are entries there. The verdict is
recorded in `algorithmic_fingerprints.md` §3 and as the `population_ruling` value; the tool never
infers it. Prediction: `exact` for every slice (the contour rows of 776/778/779/780/784 are head
restatements inside running figuration; the blocks of 803 are a sequential invertible passage).

**Must-reject:** a row with role `episode`; a confidence of 0.7; an unsorted entry tuple passed to
`gaps_in_bars`; a pile call with a non-positive subject length.

### 4.3 T3 — beat verticals (`tools/research/mine_beat_verticals.py`, core `src/analysis/harmony/beat_verticals.py`)

**Feeds:** item 3 — W4's ceiling, per piece.

**Population.** Movements with exactly two actuators (a different count is skipped and counted:
preludes are 2–4 actuators; the slice's two-actuator subset is the population and the artefact
says so). Voices = the two actuators; the beat grid per §3.3.

```python
@dataclass(frozen=True)
class BeatVertical:
    t: Fraction; hi: int | None; lo: int | None
    polyphonic: bool                            # either voice sounded more than one note here
    @property
    def open(self) -> bool                      # a voice is silent
    @property
    def interval_class(self) -> int | None      # (hi - lo) % 12, None when a voice is open
@dataclass(frozen=True)
class BeatCensus:
    beats: int; open_beats: int; polyphonic_beats: int; octave_beats: int; fifth_beats: int
    downbeats: int; downbeat_octaves: int
    consecutive_pairs: int              # successive grid pairs with BOTH beats non-open -- the share's denominator
    consecutive_octaves: dict[str, int] # keyed by checker MOTIONS: held, oblique, similar, contrary
def verticals(*, upper: list[tuple[Fraction, Fraction, int]], lower: list[tuple[Fraction, Fraction, int]],
              grid: tuple[Fraction, ...]) -> tuple[BeatVertical, ...]
def census(*, verts: tuple[BeatVertical, ...], downbeats: frozenset[Fraction]) -> BeatCensus
    """A consecutive-octave pair = two successive NON-open beats both of interval class 0.
    'held' when neither voice changed pitch; else 'oblique' when exactly one changed, 'similar' when
    both moved the same way, 'contrary' otherwise. Downbeats = the bar-line beats of the grid."""
```

AS BUILT the motion is classified by the checker's `piece_checker_beat_octaves.motion_name`, the
rule's one home (W4), and `shares(census_row)` computes the three shares below.

The upper voice is the actuator with the higher mean midi (the `deco_context` convention).

**Output** `data/mined/<slice>/beat_verticals.yaml`: per work the census counts and the shares
(`octave_share = octave_beats / (beats − open_beats)`, `consecutive_octave_share = sum of the three
moving classes / consecutive_pairs` — a work with 0 pairs reports the share as `null` and is named,
never divided; `downbeat_octave_share`), the metre and beat unit; pooled
per-work p10/p50/p90 of each share (nearest-rank, the `median_low` discipline). This is W4's ceiling:
the per-piece distribution, never one mean.

**Must-reject:** a third voice; an unsorted voice; a grid that does not start at 0.

### 4.4 T4 — interior cadences with hygiene and stations (`tools/research/mine_interior_cadence.py`, cores `src/analysis/harmony/cadence_mine.py` (existing), `cadence_hygiene.py` (new), `journey_stations.py` (§3.3))

**Feeds:** item 4 — W3's grade table per genre.

`tools/mine_prelude_cadence.py` is generalised into `tools/research/mine_interior_cadence.py` (the old file
deleted; it already took `--slice`). The output name has ONE home: `_OUT_NAME =
"interior_cadence.yaml"` stays in `src/analysis/harmony/cadence_mine_report.py` (33/80, new under
M008 — an EDITED module of this session): its per-work block key `"preludes:"` becomes the
slice-neutral `per_work:`, its prose ("one prelude", "every mined prelude", "of the Bach prelude
slice") loses the genre word, and its regenerate line comes from `render_head` so the deleted tool is
named nowhere (a tool's output never names a slice: M010). The preludes' old
`prelude_interior_cadence.yaml` is deleted and its consumers updated — two documents AND one runtime
reader, `tools/research/mine_cello_prelude_arc.py` (`_KEYBOARD_CADENCE` re-pointed; its `_yaml_blocks` asserts
exactly one TOP-LEVEL `per_piece_count:` / `type_distribution:` / `confirmed_area:` line, so the raw
series keeps those three blocks top-level — `raw:` nests only the per-work rows — and the `source:`
string it writes and `data/mined/cello_preludes/arc.yaml:428` are updated; §8). The raw read is
unchanged (`tCadence` rows with `is_final = 0` and confidence ≥ `_CONFIDENCE_FLOOR = 0.5`, the home
from the first `tKeyArea` row). New: a hygiene pass and a station pass, both reported BESIDE the raw
aggregate, never instead of it. T4 runs over `preludes`, `inventions`, `duetti` and `sinfonias` (§2.3).

```python
# cadence_hygiene.py
@dataclass(frozen=True)
class Hygiene:
    kept: tuple[tuple[int, str, int, str], ...]
    dropped_duplicate: int; dropped_spacing: int; dropped_near_entry: int; dropped_in_sequence: int
MIN_SPACING_BARS: int = 2   # a report grid: two rows within it are one cadence; not a decision
def clean(*, rows: list[tuple[int, str, int, str]], entry_bars: frozenset[int],
          runs: tuple[tuple[int, int, int], ...]) -> Hygiene
    """rows = (bar, type, strength, home_token) as movement_cadences returns. Four passes, in order,
    each counted: (1) identical (bar, type) -> one row; (2) two rows fewer than MIN_SPACING_BARS bars
    apart -> keep the stronger, tie the earlier; (3) a row whose bar lies within one bar of a detected
    entry (T2's exact population) is DROPPED from the cleaned series -- a sequential restatement read
    as an arrival -- and counted; (4) a row whose bar lies inside a T5 run at min_bars=2 (`runs` =
    (first_bar, length, step)) is dropped and counted -- the campaign's item 4 ("inside a detected
    sequence")."""
```

Station per kept cadence via `journey_stations.station_at`. The aggregate is computed twice
(`cadence_mine.aggregate` over raw and over cleaned) and the artefact carries both plus
`by_station` counts per type. The arrest and elided detector arms are indistinguishable in `tCadence`
(no arm field; `interior_arrivals` drops an elided arrival only where an arrest sits at the same
onset); the artefact's caveat says so.

**Output** `data/mined/<slice>/interior_cadence.yaml`: the existing top-level blocks
(`population`, `per_piece_count`, `type_distribution`, `confirmed_area` — kept TOP-LEVEL for the
`_yaml_blocks` reader above) and the per-work rows under `raw: {per_work: ...}`, then `cleaned:` with
the same layout plus `hygiene: {dropped_duplicate, dropped_spacing, dropped_near_entry, dropped_in_sequence}` and
`by_station: {far_point: {IAC: n, HC: n, ...}, return: {...}, ...}`. The BWV 846/846a duplication
(every half bar) is what pass (1)+(2) remove; the prediction is that the preludes' cleaned interior
count falls well below 338 and the median stays 1.

**Must-reject** (in addition to `cadence_mine`'s existing two): a row with an unknown type reaching
`clean`; a negative bar; `entry_bars` containing 0.

### 4.5 T5 — sequence spans below the detector floor (`tools/research/mine_sequence_spans.py`, core `src/analysis/device/detect_seq_runs.py`)

**Feeds:** item 5.

`detect_seq.sequence_devices(piece, body)` keeps only runs of `>= SEQ_MIN_BARS = 3` adjacent bars
with a constant folded diatonic root step. The floor becomes a parameter in an additive pure sibling;
the detector delegates with its constant (byte-neutral output):

```python
# detect_seq_runs.py
def sequence_runs(piece: DecoratedPiece, body: list[int], *, min_bars: int) -> dict[str, list[tuple[int, int, int]]]
    """{'D.sequence.down': [(first_bar, length, step), ...], 'D.sequence.up': [...]}: maximal runs
    of at least `min_bars` bars with one constant folded step; `step` is that folded diatonic step
    in [-3, 3] minus {0} -- the value detect_seq._pair_step / _norm already compute and today discard
    (reused, not copied). min_bars < 2 is refused."""
```

`detect_seq.sequence_devices` delegates to `sequence_runs(..., min_bars=SEQ_MIN_BARS)` and expands
each run into the flat bar list it returns today (`list(range(first, first + length))` per device):
its return type `dict[str, list[int]]` and `detect_devices` are untouched (the `S:1,3-5` string is made
downstream by `format_voice_bars`); byte-neutrality is testable against `detect_test._SEQ`. The tool
reads a slice's regenerated `decorated/` files through the loader phase 11 uses and reports, per work
and pooled, at `min_bars=2` and at `3`: the run-length distribution AND, per direction, a `steps:
{step: count}` histogram — the per-bar step W6's `D.sequence` interval draw reads
(`fingerprints_w6_episodes.md` §3; its unit is PER BAR, W6 converts to per statement).

**Output** `data/mined/<slice>/sequence_spans.yaml` (`per_work.<work>.runs_2` / `runs_3` as
`[first_bar, length, step]` rows; `pooled.<min_bars>.<direction>.{lengths, steps}`). **Must-reject:** `min_bars=1`; the existing
`tests/analysis/detect_test.py` `_SEQ` fixture extended with a 2-bar sequence the `min_bars=3` call
must NOT report and the `min_bars=2` call MUST.

### 4.6 T6 — episode material (`tools/research/mine_episode_material.py`, core `src/analysis/form/episode_material.py`)

**Feeds:** item 6 — W6's alphabet and the follower-transform reading.

**Population.** `tTheme` rows with `role = 'episode'` (`off_lo, off_hi`, whole notes) per movement,
over the two-actuator slices (inventions, duetti). Material to match, from T1's window: the SUBJECT =
voice A's notes in `[tA, tA + L)`; its HEAD = the first 6 notes (interpret_theme's `HEAD = 5`
intervals); its TAIL = the remaining subject notes; the COUNTERSUBJECT = voice A's notes in
`[tB, tB + L)`. Matching is by directed interval sequence, exact, over a sliding window (the
`interpret_theme` `exact` criterion), per voice within the episode.

```python
MATERIAL: tuple[str, ...] = ("head", "tail", "countersubject", "free")
@dataclass(frozen=True)
class EpisodeRead:
    off_lo: Fraction; off_hi: Fraction; bars: Fraction
    upper: str; lower: str                     # a MATERIAL token each: the first that matches, else 'free'
    in_sequence: bool                          # any bar of the episode inside a T5 run (min_bars=2)
    mirrored_bars: int; bars_counted: int      # bars whose two voices carry the same duration multiset
    held_beats: int; beats_counted: int        # beats where one voice holds >= half a bar while the other attacks
    held: bool                                 # held_beats > 0 -- the per-episode flag W6's placement rate reads
    held_bass_steps: tuple[int, ...]           # at each held beat, the LOWER voice's diatonic step to its next attack (W6's chain direction)
def read_episode(*, span: tuple[Fraction, Fraction], voices: ..., material: dict[str, tuple[int, ...]],
                 runs: tuple[tuple[int, int, int], ...], metre: tuple[int, int]) -> EpisodeRead
    """`runs` carries T5's 3-tuples; only first_bar and length are read here."""
```

**Output** `data/mined/<slice>/episode_material.yaml`: per work the episode reads; pooled the
material shares per voice, the in-sequence share, the mirrored-bar share (the follower-transform
question: the code keeps follower schedules mirrored "deliberately, operator ruling 2026-09-15"), the
held-beat share, the held-EPISODE share (`held` episodes / episodes — the per-piece rate W6's release
placement draws against) and the pooled `held_bass_steps` histogram (the direction of the bass under a
held voice — W6's chain progression reads it). Definitions are explicit above so the reader knows
what "free" means: no exact window match of any of the three.

**Must-reject:** an episode span with `off_hi <= off_lo`; a material dict missing a key of
`MATERIAL[:-1]`; a metre with `num <= 1`.

### 4.7 T7 — panels per walk (`tools/research/mine_walk_panels.py`, no new core)

**Feeds:** item 7 — W1's prediction of panels per piece.

A property of the PROMOTED grammar and the walk, not of the corpus: for `--slice <s>` the tool loads
`data/grammars/device_schedule/<s>.yaml` through `grammar_for(schedule_type=s)` (its home is
`src/device_schedule/device_schedule_grammars.py`; `composition_model.device_schedule_geometry`
re-exports it, and the tool imports it from there), takes `--target-bars N` (one or more, e.g.
`30 40 45 50`) and `--seeds A-B`, and for each seed runs
`walk_schedule(grammar, rng=random.Random(seed + SCHEDULE_RNG_SALT), target_bars=N, bars_of=lambda d: grammar.bars_of(d, base=recipes().span_bars(d)))`
— the salt imported from `composition_model.device_schedule_geometry` so `--seeds` name COMPOSE seeds (the same stream
`plan_devices` draws), without `forbid_start` and without the gather pass. It reports per target: the
device path distribution, panels per walk (devices other than `D.trade` and `D.close`), panel spans,
and the ground residual `N − Σ panel spans`. The grammar's `meta.corpus` stamp is the artefact's
stamp, read straight from the YAML (`yaml.safe_load(GRAMMARS_DIR / f"{s}.yaml")["meta"]["corpus"]`,
validated through `analysis.io.corpus_provenance.from_json`): `ScheduleGrammar` carries no `meta`.

**Output** `data/mined/<slice>/walk_panels.yaml`. Prediction (from the bigrams): one ground block and
1–3 panels per walk at 40–50 bars; a walk that reaches `D.close` before the target is what the length
walk does, and the count is reported, not tuned.

---

## 5 · The numbers, where they go

`algorithmic_fingerprints.md` §3 is rewritten from the artefacts: every bullet cites its file, its
population, and the confidence class of the rows it used. The stale whole-note figures are gone.
Item 10's table is added. The hand-check verdicts (§4.2.1) are recorded. The W1 prediction (its
§4 "Prediction") is re-derived from T7 and T2 in the same edit.

---

## 6 · Predictions, written before the run (a surprise is a stop)

- Inventions: T2 `exact` per-work gap lists reproduce the histogram already read this campaign
  (plateau 0.5–3 bars, right tail); BWV 773 shows its ~2-bar period; 776/778/779/780/784 have ≤ 8
  exact entries each.
- Duetti: T2 `exact` gives BWV 802 its two piles (18–21, 46–49) at stations `far_point` and
  `return`, or `middle` — the station is the measurement, not the prediction; BWV 803's blocks are
  contour rows and vanish from `exact`.
- T4 cleaned preludes: interior count well under 338; median 1; the PAC share stays a minority.
- T3: the inventions' per-piece octave-beat share is not zero and the consecutive-octave share is
  small but non-zero (Bach commits them); a piece at 0 for every measure is a stop (an open-beat
  handling error is the likeliest cause).
- T7: 1–3 panels per walk at 40–50 bars.

Anything outside these is re-measured or re-read; a detector artefact is recorded in the artefact's
`caveats:`; nothing is tuned.

---

## 7 · Gate (E009: at the end, targeted)

```
.venv\Scripts\python.exe -m pytest tests\cadence_mine_test.py tests\analysis\detect_test.py tests\analysis\mined_slice_test.py tests\analysis\readme_drift_test.py tests\analysis\mining_phases_test.py tests\metre_strong_beat_test.py tests\<new core tests> -q
.venv\Scripts\python.exe workflow\tools\lawcheck\lawcheck_run.py --new-only <every changed .py>
.venv\Scripts\python.exe workflow\tools\validate.py
```

Then `check_m008` measured DIRECTLY on every new or edited module (the count and the cap, in the
log entry); `git status --short data/grammars` empty; each slice's `provenance.json` stamp equals
the live DB's. New test files: `tests/analysis/tool_args_test.py`, `mined_report_test.py`,
`journey_stations_test.py`, `beat_grid_test.py`, `subject_span_test.py`, `entry_spacing_test.py`,
`beat_verticals_test.py`, `cadence_hygiene_test.py`, `detect_seq_runs_test.py`,
`episode_material_test.py` — `check_*` functions, every core with its must-rejects, hand-built rows,
no DB (the `analysis_slice_fixture.MovementSpec` in-memory schema for the two tools whose cores
need a note read).

Log: `.venv\Scripts\python.exe workflow\tools\log.py "S0 measurements: ..."` (body on stdin). Then
ask before committing.

---

## 8 · Doc drift (same commit)

- `data/mined/_readme.md`: the tools table (add T1–T7 beside `mine_prelude_journey/cadence/break`,
  and the previously omitted `mine_invention_journey.py`, `mine_register_frame.py`); the sentence
  "Re-running a slice overwrites its folder; there is no partial update" (false at file level —
  state the per-id cleanup); the stamp paragraph (four slices on 2026-09-17; `motion_preludes`,
  `canon2v` on 2026-08-03); the decorated row (voice labels `S`/`A` for two voices; `RHY` is the
  stored IOI).
- `src/analysis/harmony/_readme.md`, `src/analysis/form/_readme.md`, `src/analysis/device/_readme.md`,
  `src/analysis/io/_readme.md`: the new modules.
- `docs/Tier3_Design/interior_cadence_confirmation.md` §5 (the file rename, the cleaned counts, the
  hygiene) and §8; `docs/Tier3_Design/harmonic_journey_spine.md` lines on `prelude_journey.yaml`;
  `docs/Tier3_Design/planner_authority_measurements.md` population sizes stated against 2026-08-03.
- `tools/research/mine_cello_prelude_arc.py` (`_KEYBOARD_CADENCE` → `interior_cadence.yaml`; the `source:`
  string it writes) and `data/mined/cello_preludes/arc.yaml:428` (the recorded source path).
- The four mining templates' A010 docstring sentence (§3.1); `src/analysis/harmony/cadence_mine_report.py`
  prose (§4.4).
- `docs/Tier4_Specs/brief_resolver.md` (subject_length provenance: the tool), `docs/Tier1_Normative/grammar.md`
  `subject_length_source` comment if the format gains keys (it gains `corpus:`; the loader reads
  `bars:` only).
- `docs/Tier3_Design/sg_engaging_subjects_solution.md` (the 4:2 count, restated after regeneration).
- `src/analysis/docs/detect_pass.md` (the floor and the `min_bars` sibling).
- `data/mined/inventions/subject_length.yaml` header (the tool replaces the output-script reference).
- `docs/Tier3_Design/algorithmic_fingerprints.md` §3 (the deliverable) and §10 S1 row.

---

## 9 · Hard stops

- A stamp mismatch anywhere (`slice_movements` refuses) — regenerate, never patch a stamp.
- A phase-2 population other than §2.2's.
- Any number outside §6 — re-measure or re-read; a detector artefact is a caveat, never a tune.
- A module over 80 statements or a function over 30 — split by technique, never opt out.
- A tool that needs a genre name — it takes the slice; the genre is the catalogue's word on the
  `analyse.cmd` line only.
