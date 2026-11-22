# Sérenda lab — knob UI over the composition pipeline

This lab serves calibration and YAML editing. Use the [Composer UI](../../docs/Tier4_Specs/composer_ui.md) to compose, play, and publish a piece from a brief.

```
python tools/lab/serve.py            # http://127.0.0.1:8765/
```

Stdlib only (plus the project's existing yaml/mido, and `ruamel.yaml`
for the YAML editor's comment-preserving commit path). Tested with the
repo's Python 3.14.

## How it works

- The UI is generated from `manifest.yaml`: curated knobs (label,
  range, description) render by default; "show all" expands to every
  remaining numeric leaf of the group's YAML file, auto-scanned with
  heuristic ranges. New knobs added to a scanned file (e.g. by the
  HarmonicGrid work) appear automatically.
- **The live tree is never written.** Each compose copies `src/`,
  `tools/`, and `data/` into `output/lab/_shadow/` (gitignored),
  patches the overrides into the shadow YAML copies, and runs
  `shadow_runner.py` there as a subprocess. Every loader derives its
  data path from its own file location, so the shadow `src/` reads
  the shadow `data/` with zero changes to production code.
- Each run is persisted to `output/lab/run-NNNN/` with `run.json`
  (brief + overrides + scores + faults), the `.note`/`.mid`/`.trace`
  outputs, and the compose log. Runs are reproducible: same brief +
  overrides + seed → byte-identical output.
- Playback renders the `.note` file in the browser (piano roll +
  playhead). The instrument dropdown offers GM keyboard soundfonts
  (harpsichord, pianos, organs, clavinet, celesta) streamed via
  soundfont-player from jsdelivr/gleitz CDN; "basic synth (offline)"
  is the no-network fallback. This is playback timbre only — the
  composition itself is always written for harpsichord (the driver
  hardcodes the harpsichord instrument profile). "system player ↗"
  opens the `.mid` in the default Windows player.
- **Consort** (the toolbar control left of Genre) picks the consort
  that plays the voices. "default" leaves the genre's own scoring in
  place (keyboard, or the consort the genre declares — e.g. sinfonia's
  wind trio); picking another consort adds `brief.consort`, which the
  brief resolver turns into the per-voice `forces` binding, so the lines
  are compass-clamped to those instruments exactly as a `forces:`
  genre's are (the engraved `.note` changes accordingly — this is not a
  playback-only timbre switch). Only consorts whose voice count matches
  the genre are offered (scanned live from `data/consorts/`); two-voice
  genres are keyboard-only, and a genre that already pins `forces:`
  cannot also take an consort, so the control greys out there.
- A/B: pin a run as A, select another, toggle playback between them
  at the same position; "diff vs A" lists the knob and brief
  differences.
- Presets are saved to `tools/lab/presets/*.yaml` (brief +
  overrides). Promoting a calibrated preset into `data/` defaults is
  a manual, reviewed step — by design.

## HQ render soundfont (optional)

Playback works out of the box with the browser synth. For higher-quality
server-side rendering the lab shells out to a portable FluidSynth and a
SoundFont (`.sf2`) under `fluidsynth/` — both gitignored, so a fresh
clone has neither and simply uses the browser synth until you add them.

`setup_soundfonts.py` installs a free, redistributable bank (verified
against a pinned SHA-256, installed atomically):

```
python tools/lab/setup_soundfonts.py                 # Harpsichord_Zell (default, ~420 MB)
python tools/lab/setup_soundfonts.py --source GeneralUser_GS   # ~28 MB
python tools/lab/setup_soundfonts.py --source FluidR3_GM       # ~144 MB
```

The default is **Harpsichord_Zell** — the pipeline composes for
harpsichord, so it is the timbre HQ render reaches for first
(`SF2_PREFERRED_DEFAULT` in `lab_core.py`). It is large; `GeneralUser_GS`
is the light general-purpose alternative. The script installs the
soundfont only; the FluidSynth binary itself is not fetched. Point
`$SERENDA_FLUIDSYNTH_DIR` at an existing folder to use a soundfont you
already have, or pass `--dir`.

## Subjects tab

Audition subject pairs without composing full pieces. "generate"
runs the raw generator for N consecutive seeds in one shadow as a
single batch — the seeds' solves are spread across cores
(`subject_runner`'s `ProcessPoolExecutor`), so the strip fills when
the whole batch finishes rather than card-by-card — with the current
knob overrides applied, including the
"subject · *" groups (kopfmotiv / line / pair scoring) and the
countersubject group, which between them edit `data/rules/sg_tunables.yaml`
and `data/rules/cs_weights.yaml` (the calibration values migrated out
of `sg_constants.py`). Each
candidate card shows the pair-scorer breakdown (hover the score), the
driver's piece-clean pair-gate verdict, and plays the canonical
statement alignment (subject above CS) through the instrument
dropdown.

A gate-clean candidate is exactly the pair a full compose with the
same brief/seed/knobs would use, so "compose piece" simply replays
those inputs through the normal pipeline. Saved subjects live in
`tools/lab/subjects/*.subject.yaml` with full provenance (brief,
seed, overrides, pair payload + sha256, scores, audition notes);
"verify" regenerates from the stored inputs and hash-compares,
warning loudly if generator/data changes mean the subject no longer
reproduces.

## YAML editor tab

Browse and edit **any** config `*.yaml` in the repo — the live `data/`
tree, the `docs/Tier6_Reference` reference set, and the lab's own
`manifest.yaml`/presets/subjects (`output/`, `.git`, caches and other
generated trees are excluded; one predicate gates listing and writing,
so the editable set equals the writable set). The file tree comes from
`/api/yaml/files`; picking a file builds a typed widget form straight
from its structure — numbers get a slider + spinbox, booleans a toggle,
strings a text box, lists an add/remove/reorder editor, nested maps
collapsible sections. No per-file manifest: the widget is inferred from
the value in front of you.

Two fates for an edit, chosen by the **shadow / commit** toggle:

- **shadow · source untouched** (blue) — "preview compose" applies the
  edit to a throwaway shadow copy and composes the current brief there,
  exactly like the knob path; the result lands in the runs list and
  plays. The real file is never written.
- **commit to source** (red) — "show diff" renders the exact unified
  diff the write would apply (nothing is written); "write to file" is
  enabled only once a non-empty diff is shown. A **value** edit is
  patched surgically into the original bytes, so every comment, column
  alignment, flow-collection spacing and explicit `null` survives
  byte-for-byte; a **structural** edit (add / remove / reorder a list
  item, add / remove a key, edit a block scalar) is reconciled through a
  `ruamel.yaml` round-trip tree that preserves the comments on surviving
  nodes (list-element comments move with their element). Both paths
  re-parse the bytes-to-be-written and abort if they do not decode to
  exactly the edited model; the write is atomic and sha-guarded against a
  concurrent change — so a bug aborts rather than corrupting tracked
  source. v1 does not reorder or rename map keys (edit the file directly
  for that), and it writes well-formed, not semantically validated, YAML
  — use the shadow preview to validate an edit against the pipeline.

`yaml_editor.py` is the lab's one `ruamel.yaml` user; `serve.py` and
`lab_core.py` stay stdlib-faithful (`serve.py`'s `/api/yaml/commit` is
the lab's one deliberate writer of tracked source).

## Files

- `serve.py` — stdlib HTTP server + JSON API
- `lab_core.py` — manifest build, YAML scan, shadow build, run records,
  subject audition/library
- `yaml_editor.py` — the YAML editor backend: editable-scope predicate,
  structure-inferred widget model, surgical value patch + ruamel
  structural reconcile, proof-gated diff/commit, shadow preview
- `shadow_runner.py` — subprocess entry; composes inside the shadow
- `subject_runner.py` — subprocess entry; generates/scores/gates
  subject candidates inside the shadow
- `setup_soundfonts.py` — install a free soundfont for HQ render
- `manifest.yaml` — curated knob declarations (groups, ranges, docs)
- `static/index.html` — the single-page UI (pieces + subjects + yaml tabs)
- `subjects/` — saved subject library (provenance + hashed pair)

Tests: `python -m pytest tools/lab/lab_core_test.py tools/lab/yaml_editor_test.py`.

## Scope notes

- Only YAML-backed knobs are twiddleable. Hardcoded Python constants
  (sg_constants objective weights etc.) need migrating to data files
  first — tracked as a post-v1.2 work item.
- `rewards.yaml`, `soft_constraints.yaml`, and `hard_constraints.yaml`
  under `data/` are NOT read by the current pipeline (POC legacy) and
  are deliberately absent from the manifest.
