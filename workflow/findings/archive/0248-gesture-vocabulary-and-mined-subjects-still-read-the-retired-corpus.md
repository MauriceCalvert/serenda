---
id: 0248
slug: gesture-vocabulary-and-mined-subjects-still-read-the-retired-corpus
severity: medium
disposition: implemented
scope: src/corpus/pipeline/notesload.py, tools/corpus/run_extract_vocab.py, samples, data/gesture_grammar, src/subject_mining
rules: [A007]
blocked_by: []
---

# The `.note` samples, the gesture vocabulary and the mined subjects are still derived from the retired `bach.db`

Split out of [#0201](0201-mined-artefacts-derived-from-unrepaired-bach-db.md), which is now
closed. That finding's four steps are all done -- the `--db` plumbing, the corpus-provenance
stamp, the membership gate, and (via [#0204](0204-device-schedule-grammars-stale-metre.md)) the
device-schedule regeneration. **One producer chain was never in scope for any of them**, and
keeping #0201 open for it would have hidden the fact that everything else had landed.

## What is still frozen

| artefact | producer | reads |
|---|---|---|
| `samples/**` (3,766 `.note` files under `samples/bach`) | `build_samples.py` | a composer `.db` |
| gesture vocabulary | `tools/corpus/run_extract_vocab.py` | `samples/*.note`, i.e. the samples above |
| `data/gesture_grammar/bach.yaml` | the gesture mine | the same route |
| mined subjects | `src/subject_mining/source.py` | the same route |

All of them descend from `bach.db` -- retired, read-only, and holding the 217,713 displaced
onsets the requantisation proved wrong. CLAUDE.md states the freeze outright: the mined Bach
artefacts and the `samples/` `.note` files stay frozen until regenerated.

## Why it is a separate finding and not a tail

It is a DIFFERENT producer chain with a different shape. The device-schedule route reads the
corpus DB directly, so #0204's regeneration was one analyser run plus one extractor run against
`canonical.db`. This route goes through the `.note` SAMPLES -- an intermediate, committed,
3,766-file artefact that `samples/README.md` documents as the gesture-analysis surface.
Regenerating it is an artefact churn of a wholly different size, and the vocabulary it feeds
drives the HEAD GESTURES composition opens with.

## What it needs

1. Decide whether `canonical.db` is addressable as a "composer" for `build_samples.py`, or
   whether that tool takes the `--db` treatment the other producers got (#0201 step 3 gave it
   `--db`; what it lacks is a canonical-schema reader).
2. Regenerate the samples, then the vocabulary, then the mined subjects, in that order -- each
   reads the previous.
3. Stamp them, as `discovery_io` now stamps a discovery, so a stale sample set fails at a gate
   rather than resolving to different music (the S13 hazard #0204 measured).

## Ear-gated, and say so

The gesture vocabulary decides the head motif every piece opens with. Regenerating it replaces
the opening material of everything the engine composes, which is the operator's call and not a
mechanical refresh -- the same boundary #0204's regeneration sits on, one step earlier in the
chain.

## Provenance

Filed 2026-08-01 closing out #0201, whose remaining scope this is.

## OPERATOR RULING 2026-08-01 -- regenerate to SCRATCH, A/B before committing

Approved, with a gate. Build the new samples, then the gesture vocabulary, then the mined
subjects, to a SCRATCH path -- not over the committed artefacts. Then compose the same few
pieces against both vocabularies and present the openings side by side for the ear.

Only after that do the regenerated artefacts replace the committed ones, and when they do they
carry a corpus-provenance stamp (as `discovery_io` now stamps a discovery) so a stale set fails
at the gate rather than resolving to different music.

Step 1 of this finding still stands as the first task: `build_samples.py` has `--db` but needs a
canonical-schema reader before it can read `canonical.db` at all.

## Step-1 scoping — findings-remainder 2026-08-25 (the reader is a header-mapping DESIGN task, not mechanical)

Read `build_samples.py` against `canonical.db`'s schema. The `--db` plumbing is there; the reader
gap is concrete and carries design decisions, so it belongs in this finding's own ear-in-the-loop
session rather than a tail-of-session build:

- **`_load_meta`** reads `SELECT ... FROM vPiece` — and `canonical.db` has **no `vPiece`** (the name
  is deliberately poisoned). The canonical surface is `vMovement` (movements, not pieces). A reader
  must key on `vMovement.ID` and map its columns to the `.note` header the sampler emits.
- **`_load_notes`** joins `tNote JOIN tTrack` — canonical separates parts by **`tActuator`**, not
  `tTrack` (and selects by CHANNEL count per CLAUDE.md, not track). So the notes query re-keys to
  `tNote -> tActuator -> tMovement`.
- **The header `META_FIELDS` are the real work** — `(Notes, Polyphony, InferPitch, InferMode,
  TimeNum, TimeDen, Tempo, Tracks, NumInstruments, Instruments)`. `vMovement` supplies `notes`,
  `time_num`, `time_den`, `actuators`, `key`/`key_sig`, but:
  - **`Tempo` was dropped entire from canonical** (CLAUDE.md) — the header field has no source and
    needs a ruled default or omission (and `notesload._parse_note` must accept it).
  - `Polyphony` / `InferPitch` / `InferMode` are legacy *inference* fields with no canonical column;
    the canonical equivalents (mode from `tKeyArea`/catalogue, polyphony from actuator/channel
    count) must be chosen so the downstream gesture read (`notesload`, `run_extract_vocab`) still
    parses.
  - `Instruments` is a RELATION in canonical (`tActuatorInstrument`, absent = none), not a column.

So step 1 is "define the canonical→`.note`-header mapping (with the dropped-`Tempo` and
legacy-inference decisions), add a canonical reader path to `build_samples.py`", then the ear-gated
regen-to-scratch + A/B (operator ruling above). Confirmed the defect is live; kept OPEN for that
session.

## Progress — 2026-08-25 (`s/samples-canonical-reader`): step 1 landed; two premise shifts

**Step 1 done — the canonical reader.** `src/corpus/tools/sample_read_canonical.py` supplies the two
shapes `build_samples` consumes (a per-movement header map + a per-movement note-tuple list) from the
canonical schema; `build_composer` dispatches on `is_canonical(conn)` (vMovement present), the legacy
vPiece/tTrack path untouched (additive). The step-1 scoping above was PESSIMISTIC: `vMovement` already
exposes `sourceFile`, `notes`, `time_num/den`, `key`, `actuators`, so only the key needed real work.
Mapping decisions taken: InferPitch/InferMode ← `vMovement.key`, ASCII-folding the Unicode accidental
and withholding a modal/ambiguous key ("C Dorian", "A major / G major") as "missing"; Tempo/Polyphony
"missing" (dropped / legacy); Instruments ← the `tActuatorInstrument` id list. **Note surface decision:**
NOT `vNoteStrict` — it NULLs `Duration` on the ~20% duration-doubt notes (the `.note` has no null to
emit) and does not drop junk (it only flags it). The reader reads the base surface `tNote → tActuator`,
restricted to PREFERRED movements (join vMovement) with junk (`tNoteJunk`) excluded and the raw
always-present `tNote.Duration` — the faithful match to legacy. Tests in
`tests/corpus/sample_read_canonical_test.py`; legacy `build_samples_test` still green.

**Regen + A/B done, operator-approved (2026-08-25).** Regenerated to scratch: 1221 sample openings
(92 metre-less movements withheld) and 972 subjects (249 skipped — no usable key/metre, chiefly the
withheld/modal keys). A/B'd the subject openings (BWV 772/773/846) old (bach.db) vs new (canonical);
operator cleared the fidelity.

**Premise shift 1 — the vocab arm's ear-gate is OVERTAKEN.** The finding's "the gesture vocabulary
decides the head motif every piece opens with" no longer holds: the head-gesture vocabulary and its
kopfmotiv search were RETIRED (`theory/gestures.py` is now a `GestureSeed` façade — "retired with the
kopfmotiv engine, Phase 4"). So `run_extract_vocab`'s vocab no longer feeds composition, and the
"compose against both vocabularies" A/B is moot. The subject-opening A/B above is the meaningful check.

**Premise shift 2 — the swap owes a provenance STAMP that does not exist.** The 2026-08-01 ruling ties
the artefact replacement to a corpus-provenance stamp (step 3: "so a stale sample set fails at a gate").
No such stamp mechanism exists for a `.note` sample SET yet; building it (a manifest keyed to the
`canonical.db` derivation stamp) is a design task. So the committed `corpus/samples/bach` +
`corpus/subjects/bach` (gitignored, main-checkout) are NOT yet replaced — held on the stamp decision.

**Swap done — 2026-08-25 (operator: "hygiene: merge and swap").** Established that the `.note`
samples/subjects are NO LONGER a live compose input: nothing in `src/` reads `corpus/subjects/`
(build_subjects only writes it; its `.mid` is listen-only), and `corpus/samples/` is read only by
`load_openings`, whose sole caller is the retired-kopfmotiv `run_extract_vocab`. The live engine mines
its grammar from `canonical.db` (Tier-2) directly. So the samples/subjects are a legacy gesture/analysis
surface, and the original "poisons every downstream mine" stakes are collapsed. The main-checkout
(gitignored) `corpus/samples/bach` (1883 → 1221) and `corpus/subjects/bach` (1679 → 972) were replaced
with the canonical-derived, ear-approved sets. The count drop is canonical's movement-based dedup.

**Provenance-stamp WAIVED** (operator, as hygiene): the 2026-08-01 ruling tied the swap to a stamp so a
stale set fails at a gate, but with no live consumer a stale set poisons nothing, so the stamp mechanism
is over-engineering here and was skipped. The vocab arm is dropped (consumer retired). The defect — the
samples/subjects derived from the retired `bach.db` — is fixed: they are canonical-derived and swapped in.

## Resolution

`build_samples` gained a canonical-schema reader (`sample_read_canonical`) and bach's `.note` samples +
subjects were regenerated from `canonical.db` and swapped into the main checkout, retiring the last
`bach.db`-derived artefacts. The gesture-vocabulary arm is void (kopfmotiv retired, Phase 4); the
provenance-stamp was waived as the surface is no longer a live compose input.
