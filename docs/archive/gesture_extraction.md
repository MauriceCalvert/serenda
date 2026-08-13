> **ARCHIVED 2026-08-13** — Deferred design note; the gesture-vocabulary mining direction stalled under the VM/realizer move. Kept for history; not current direction.

# Gesture Extraction — mining Bach's distinctive figures into the gesture vocabulary

**Status:** design note, deferred (behind the findings queue). This is a
*prototype-from-cold* spec: it assumes no prior conversation, only this
file plus the codebase. It tells a fresh session exactly what to build,
what to reuse, and what the open decisions are.

**One-line goal.** Mine the short melodic-rhythmic figures Bach *reuses*
and that are *distinctive to him vs other composers*, and emit them as
candidate entries for serenda's hand-authored gesture vocabulary
(`data/subject_src/corpus/{head_gestures,tail_cells,kadenz_formulas}.yaml`).
The corpus **proposes** figures; the operator's ear **disposes**.

---

## 0. Why this is the right corpus use (read first)

Maurice spent ~2 years proving that *learning musical structure* from a
corpus fails (see the `corpus-learning-postmortem` memory and
`Design/whyGPTFailsAtMusic.md`). serenda's answer is explicit structure +
a **figure-driven** surface: *"Baroque melody is figure-driven, not rule-
driven. Rules filter; figures generate. Style is the distribution of
figures, not their legality"* (`subject_gestures.md`).

This task does **not** relitigate that. It does **not** learn structure,
does **not** produce a statistical sampler, and does **not** add a learned
objective to the solver. It produces **data** — a ranked list of figures —
that a human curates into the existing generate-side vocabulary. That is
the one corpus use consistent with the whole architecture, and it aims
straight at the live problem: the OD-2 audition judged generated subjects
"equally bland (and quite poor)"; the cure is a richer, *real-Bach* figure
vocabulary, not more weights.

**Hard line (do not cross):** the output is YAML figure candidates for
human review. Nothing in this task writes a runtime model the solver
samples from.

---

## 1. What the goal requires that naive mining does not

State these before coding (the project's design discipline):

1. **Distinctiveness, not just frequency.** "He reuses his favourites" =
   frequent *within* Bach. "I recognise it's Bach" = rare *outside* Bach.
   Plain frequency surfaces scales and arpeggios — ubiquitous, not
   Bachian. The signal is the **intersection**: frequent in Bach AND
   over-represented vs a baseline of other composers. This is the one
   genuinely new component (§4); everything else already exists (§3).

2. **Role-awareness.** A favourite gesture is not position-free — Bach's
   openings ≠ his cadences. The three target files map to the three
   subject zones, so mining is **three role-scoped passes** (§5), not one
   flat n-gram sweep.

3. **Rhythm coupling.** A gesture is shape *bound to* rhythm. The miner
   must keep duration with each pattern and emit the `interval_types +
   rhythm` pairing the vocabulary uses (§6). A pitch-only model reproduces
   the "rhythm and contour meet by accident" bug serenda was built to fix.

4. **Character stays human.** Mining yields shapes + frequencies, never
   "lament" vs "martial" or the affect allow-list. Those tags remain hand-
   authored. The corpus proposes; the operator labels.

5. **"Favourite" ≠ "good head".** A frequent figure may be a connective
   cliché. The miner expands and grounds the vocabulary; the subjects-tab
   audition stays the final filter.

6. **The operator cannot read staff notation.** Acceptance is **by ear and
   by provenance**, never by visual inspection of a degree sequence. Two
   consequences the design must honour: (a) every emitted candidate
   carries a *listenable* pointer — the source piece + bar range — so the
   operator can hear the real Bach instance the figure was mined from; and
   (b) final judgement is always a rendered audition (a candidate
   instantiated into a subject and played), never "does this tuple look
   Bachian?". The statistical provenance (frequency, distinctiveness, which
   BWV) is what lets a non-reader *trust* a candidate enough to bother
   auditioning it.

---

## 2. The data

**Corpus:** `D:\projects\Barok\barok\db\bach.db` (SQLite, 1,883 pieces,
3.83M notes). Schema in `D:\projects\Barok\barok\db\barok.sql`:
`tNote(midiNote, Offset, Duration, bar, beat, rawOffset, rawDuration)` →
`tTrack(piece, number=voice)` → `tPiece(composer, sourceFile)`;
`tMeta(piece, type, value)`; `tTimeSignature`.

**Key gotcha (load-bearing):** use the *inferred* key, `tMeta.inferpitch`
/ `infermode`, NOT the notated `keypitch`/`keymode` (often a wrong MIDI
signature). `tMeta.badkey` flags signature-vs-inference mismatch on ~1,013
pieces; the inference is the trustworthy field (e.g. BWV781, notated
C-major signature, correctly inferred G major). MIDI→scale-degree is then
`midiNote − tonic (mod 12)` → diatonic degree + accidental.

**Baseline for distinctiveness (already present, same folder):**
`haydn.db`, `mozart.db`, `scarlatti.db`, `liszt.db`, and `all.db`
(all composers). These supply the "vs everyone else" denominator.

**Open the DB read-only** in prototypes: `file:bach.db?mode=ro`. sqlite3
CLI at `/c/program files/sqlite/sqlite3`.

---

## 3. The pipeline already exists — reuse map

Almost the whole pipeline is built and proven. **Current stack** =
`barok/source/*` (live). **Archived** = `BarokV4/source/diatonic/*`
(production-quality but in an old version; lifting it into the current
stack, adapting to the current `Note`/`Piece`, is part of the work).

| Stage | Reuse (verified entry point) | Stack |
|---|---|---|
| DB access | `barok/source/datalayer/db.py` — `open_database(platform, db_name)` → `DatabaseManager`; `.select(query, params)` → `list[dict]` | current |
| Piece + key | `barok/source/datalayer/piece.py` — `class Piece(BaseModel)`; `.notes()` (l.254); key via `_get_meta("inferpitch"/"infermode")` (l.212); `.melody()` (l.226) | current |
| Note model | `barok/source/datalayer/note.py` — `Note(midiNote, Offset, Duration, bar, beat, …)`, `.Semitones` = interval from previous | current |
| Polyphony→melody | `barok/source/utility/melody.py` — `class Melody` + `MelodyILPConfig` (CP-SAT skyline) | current |
| Junk filter | `barok/source/utility/motif.py` — `is_motif(notes) -> bool` (3–9 notes, non-monotonic, ≥2 durations) | current |
| Per-field stats | `barok/source/utility/statistic.py` — streaming mean/var/entropy, transform auto-detect | current |
| MIDI→scale-degree | `BarokV4/source/diatonic/core/key.py` — `class Key`; `pitch_to_scale_degree(pitch) -> (degree, accidental)` (l.38) | archived (lift) |
| Key segmentation | `BarokV4/source/diatonic/analysis/segmentation.py` — `class KeySegment` | archived (lift) |
| Pattern discovery | `BarokV4/source/diatonic/analysis/siatec.py` — `class SIATEC(min_length=4, max_length=32, min_occurrences=2)`; `.analyze(notes, piece_id, segment_id) -> List[DiscoveredPattern]` (maximal repeated interval+duration patterns) | archived (lift) |
| Hierarchy (optional) | `BarokV4/source/diatonic/analysis/sequitur.py` — grammar over SIATEC patterns | archived (lift) |
| Orchestrator | `BarokV4/source/diatonic/analysis/extractor.py` — `PatternExtractor.extract_from_piece(piece, segments)` | archived (lift) |
| Vocabulary + rank | `BarokV4/source/diatonic/analysis/vocabulary.py` — `class PatternVocabulary`; `VocabularyPattern(signature, frequency, num_pieces)`; `build_from_extractions(...)`; `_merge_by_signature` (SHA-signature dedup); ranks `freq × num_pieces × log(avg_dur) × stepwise_bonus`, `min_stepwise_proportion=0.3` | archived (lift) |
| Corpus loader | `BarokV4/source/diatonic/data/corpus.py` — `class Corpus`; `.load(sql, min_notes, limit, melody_only=True)` (caches DiatonicPiece) | archived (lift) |
| Target vocab schema | `data/subject_src/corpus/head_gestures.yaml` (24 gestures, 6 archetypes); `tail_cells.yaml`; `kadenz_formulas.yaml`; richer `andante/.../diminutions.yaml` (~1,100 figures); `Figure` dataclass in `andante/builder/figuration/types.py` | current |

**Representation is already solved.** `diatonic_design.md` argues why the
discovery alphabet must be **diatonic scale-degree intervals**, not
chromatic (same figure in different keys is the *same* pattern only in
degree space). Do not reinvent chromatic n-grams — that is a documented
dead end. SIATEC already runs on degree intervals + duration.

---

## 4. The ONE new component — cross-composer distinctiveness

`vocabulary.py` ranks intra-Bach frequency. It has **no** notion of "rare
in other composers." That term is the whole new build.

**Method.** For a figure signature `g` (a degree-interval + quantised-
rhythm tuple — reuse `vocabulary.py`'s signature hash so Bach and baseline
share one keyspace):

```
freq_Bach(g)      = occurrences of g per 1k figures mined from bach.db
freq_baseline(g)  = occurrences of g per 1k figures mined from the
                    pooled baseline (haydn+mozart+scarlatti+liszt, or all.db
                    minus Bach)

distinctiveness(g) = log( (freq_Bach(g) + α) / (freq_baseline(g) + α) )
```

(log-odds with smoothing α; equivalently a TF-IDF where "document" =
composer.) Rank by `frequency_in_Bach × max(0, distinctiveness)` so a
figure must be **both** reused by Bach **and** over-represented vs others.
`utility/statistic.py` does the per-composer counting; the baseline pass
is just the same SIATEC→vocabulary pipeline pointed at the other DBs.

**Slot it in** as an optional post-rank stage: build the Bach vocabulary
and the baseline frequency table independently, then re-score. Do **not**
entangle it inside `_merge_by_signature`. New module, e.g.
`distinctiveness.py`, consuming two `PatternVocabulary` outputs.

**Falsifiable check (required — validators must be falsifiable):** the
scorer must rank a known Bach-characteristic head (e.g. the chromatic
lamento descent, or a known WTC subject head) **above** a plain ascending
diatonic scale of the same length. If a generic scale outranks a
characteristic figure, the distinctiveness term is mis-weighted. Ship this
as a fixture.

---

## 5. Role-scoped extraction (three passes)

| Target file | Zone | What to mine | Slice |
|---|---|---|---|
| `head_gestures.yaml` | kopfmotiv | subject **openings** | voice-1 notes before voice-2's first onset (subject statement) |
| `tail_cells.yaml` | fortspinnung | continuation cells | skyline melody, interior windows |
| `kadenz_formulas.yaml` | kadenz | cadence approaches | melody windows ending at detected cadence points |

**Subject extraction (for heads — do this first, it is the cleanest and
hits the live problem).** In an invention/fugue the subject is the first
voice up to the entry of the second voice. Detect: pick the track that
starts first; take its notes with `Offset <` (first onset of the next
track to enter). That monophonic run is the subject statement — no skyline
ILP needed. Filter the corpus to imitative works first (Inventions
BWV772–786, Sinfonias BWV787–801, fugue movements via `sourceFile LIKE
'%Fugue%'`/WTC) where this slice is meaningful.

**Skyline (for tail/episode).** Use `utility/melody.py`'s CP-SAT skyline
to get one line from full polyphony, then window it.

**Intra-subject zones** (kopf vs fortspinnung boundary *within* one
subject) are unlabelled and the hardest part — defer. The first prototype
only needs the *opening* slice, not the kopf/fortspinnung split.

---

## 6. The pattern → gesture bridge

A mined pattern is `(signed degree intervals, durations)`. A
`head_gestures.yaml` entry is `(interval_types, rhythm, archetype,
character, metre_filter)`. The bridge abstracts intervals → interval-types
per the schema header in `head_gestures.yaml`:

```
hold = 0
step = ±1            (sign = gesture direction)
skip = +2            (in gesture direction)
leap = +3..+5        (in gesture direction)
back = −1 or −2      (contrary to gesture direction; gap-fill)
```

Algorithm: pick the gesture's dominant direction (sign of net
displacement), then map each interval to its type relative to that
direction. Emit `interval_types`, the `rhythm` (the pattern's quantised
durations as fraction strings), and a guessed `archetype` (scalar if all
step; triadic if skips/leaps dominate; chromatic if accidentals present;
rhythmic if pitch range is narrow and rhythm carries identity). Leave
`character`, `metre_filter`, affect ownership **blank for the operator**.

Emit candidates as a YAML side-file (e.g.
`workflow/mined_head_gestures.yaml`) with provenance per entry: source
BWV(s), Bach frequency, baseline frequency, distinctiveness score, example
piece+bar. The operator diffs it against the live `head_gestures.yaml` and
promotes by hand. **Never auto-write the live vocabulary.**

---

## 7. Prototype-from-cold walkthrough (minimal first milestone)

Goal of milestone 1: a ranked, distinctiveness-scored list of **head
gesture** candidates mined from Bach's 2-part Inventions + fugues, that
the operator can eyeball against `head_gestures.yaml`. No solver
integration.

1. **Load + subject-slice.** With `datalayer`, query Bach imitative pieces
   (`tPiece` filter on `sourceFile`); for each, take the first-voice-
   before-second-entry slice (§5). Get `inferpitch`/`infermode` per piece.
2. **To scale-degree.** Lift `Key.pitch_to_scale_degree` (BarokV4) or
   reimplement the mod-12 arithmetic against the current `Note`. Produce
   degree-interval + duration sequences.
3. **Discover.** Run `SIATEC` (min_length≈3 for heads — note the archived
   default is 4; heads are short, so lower it) over the subject slices.
   Optionally `is_motif`-filter.
4. **Vocabulary (Bach).** `PatternVocabulary.build_from_extractions` →
   per-signature frequency + num_pieces.
5. **Vocabulary (baseline).** Same steps 1–4 over `haydn/mozart/
   scarlatti.db` (full melody or their subjects); pooled signature
   frequencies.
6. **Distinctiveness (the new code, §4).** Re-score Bach signatures by
   log-odds vs baseline; sort.
7. **Bridge + emit (§6).** Top-N → `workflow/mined_head_gestures.yaml`
   with provenance.
8. **Audition, not eyeball (§1.6).** The operator cannot read the tuples.
   So: (a) the automated falsifiable fixture (§4) must hold (lamento >
   plain scale) — that is the machine check; (b) for each top-N candidate,
   emit its source BWV + bar range so the operator can play the real Bach
   passage; (c) the real verdict is milestone 2 — instantiate candidates
   into subjects and let the operator listen. Never ask "does this look
   Bach?"

Milestone 2 (only if 1 convinces): tail_cells via skyline; wire a few
operator-promoted gestures into `head_gestures.yaml` and run the existing
gesture audition (`tools/gesture_sweep.py`, subjects tab).

---

## 8. Open design decisions (resolve at prototype time)

- **Discovery alphabet:** signed diatonic degree intervals (recommended,
  matches `tail_cells.yaml`) vs the abstract interval-types
  (step/skip/leap/back) directly. Intervals are finer (mine first, abstract
  later); interval-types collapse more but lose the gap-fill distinction.
- **Equivalence relation:** exact degree-interval+rhythm match (strict;
  may shatter one figure into many) vs rhythm-augmentation-invariant vs
  contour-only. `vocabulary.py` is exact-signature today. The right
  loosening is the load-bearing unknown — prototype strict first, inspect
  what fragments, then loosen.
- **Baseline composition:** pooled non-Bach vs each composer separately
  (per-composer lets you see "Bach not Handel" specifically). `all.db`
  minus Bach is the cheap pooled option.
- **Thresholds:** min_occurrences, min_pieces (≥3 in `vocabulary.py`),
  min/max length per role (heads short, tails medium), smoothing α.
- **Rhythm quantisation:** the corpus is already quantised to whole-note
  fractions (`Note.Duration`); confirm the grid matches the vocabulary's
  fraction strings ("1/8", "3/16", …).

---

## 9. Acceptance / validation

- **Not** bit-identity (this produces vocabulary, generate-side — no
  runtime behaviour changes until the operator promotes a gesture).
- **Falsifiable fixture (§4):** characteristic figure outranks generic
  scale. Required.
- **Operator audition (NOT visual — §1.6):** play the source BWV passage
  each top candidate was mined from, and (milestone 2+) render candidates
  into subjects and listen. The operator cannot judge a degree tuple by
  sight.
- **Ultimate test (milestone 2+):** subjects built from operator-promoted
  mined gestures beat the current ones in a subjects-tab audition. Judged
  by ear (Bob), not by diff.

---

## 10. What NOT to do

- No learned objective in the CP-SAT solver; no autoregressive generation;
  no structure/form learning. All proven dead ends (`corpus-learning-
  postmortem`). This task outputs **data for the generate side only**.
- No chromatic discovery alphabet (`diatonic_design.md`: it fails to
  generalise across keys).
- No auto-writing of the live vocabulary files. Mined → side-file →
  human promotion.

---

## 11. Path appendix (all verified 2026-06-20)

- `barok/source/datalayer/{db,piece,note,meta,track}.py`
- `barok/source/utility/{melody,motif,statistic}.py`
- `barok/source/andante/motifs/{loadpiece,extract_melodies,melodic_features,figurae}.py`
- `BarokV4/source/diatonic/analysis/{siatec,sequitur,extractor,vocabulary,segmentation}.py`
- `BarokV4/source/diatonic/core/key.py` (`Key.pitch_to_scale_degree`)
- `BarokV4/source/diatonic/data/corpus.py`
- `Design/diatonic_design.md`, `Design/whyGPTFailsAtMusic.md` (rationale)
- Target vocab: `data/subject_src/corpus/{head_gestures,tail_cells,kadenz_formulas}.yaml`

See also the `figure-mining-machinery-inventory`, `bach-corpus-available`,
and `corpus-learning-postmortem` memories.
