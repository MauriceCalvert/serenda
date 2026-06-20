# Gesture Extraction — build design

Working design for the `gestures/` prototype. Derived from
`docs/Tier3_Design/gesture_extraction.md` (the cold-start spec). This file
records the concrete build decisions, the reuse plan, and the gaps the
chosen approach does not yet close. It is the workspace design, not a
re-statement of the spec — read the spec for full rationale.

---

## Goal (one line)

Mine the short melodic-rhythmic figures Bach **reuses** and that are
**distinctive to him** vs other composers, and emit them as candidate
YAML entries for serenda's hand-authored gesture vocabulary. Corpus
**proposes**; the operator's ear **disposes**.

**Hard line (do not cross):** output is YAML figure candidates for human
review in a side-file. Nothing here writes a runtime model the solver
samples from, and nothing auto-writes the live vocabulary.

---

## What the goal requires that this build does NOT yet address

Stated up front per project discipline. These are the known gaps of the
milestone-1 approach, not reasons to stop:

1. **Intra-subject zone split (kopf vs fortspinnung).** The vocabulary has
   three role files, but milestone 1 mines only the *opening slice* of a
   subject. The kopf/fortspinnung boundary *within* one subject is
   unlabelled and is deferred. `tail_cells` and `kadenz_formulas` are not
   produced in milestone 1.

2. **Audition, not eyeball.** The operator cannot read a degree tuple
   (`operator-cannot-read-music`). A ranked list of tuples is not an
   acceptance artefact. This build emits the *provenance pointer*
   (source BWV + bar range) so the operator can hear the real passage, but
   the real verdict — instantiating candidates into subjects and listening
   — is milestone 2 and is out of scope here.

3. **Equivalence relation.** We reuse `DiatonicPattern.signature()` =
   (exact degree-intervals, GCD-normalised durations), so the rhythm side is
   already *augmentation-invariant* (1/8-1/8-1/4 == 1/4-1/4-1/2), while the
   pitch side is exact. The pitch may still shatter one perceptual figure
   into near-variants; a contour loosening is left open (see §Open).

4. **Distinctiveness denominator quality.** Log-odds vs a pooled baseline
   assumes the baseline corpora are clean and comparable in size/quantise.
   Milestone 1 does not normalise for corpus-size or per-composer voicing
   differences beyond the per-1k-figures rate; this is a known coarseness.

5. **Metric anchor is shifted (verified).** The extractor rebased every
   piece so its first note is at Offset 0 / bar 1 / beat 1 (1882/1883 pieces
   have first-note beat = 1.0), and `Piece.notes()` re-applies the shift; the
   true upbeat survives only in `rawOffset`. Head *shape* is unaffected
   (intervals + relative durations are shift-invariant), but: (a) `beat` is
   useless for metre, so `metre_filter` cannot be auto-derived; (b) emitted
   `bars` are first-note-relative, not edition bars (fine for heads — play
   from the start). **Milestone-2 caveat:** interior tail/kadenz provenance
   will have bar numbers systematically off by the anacrusis; recovering true
   metre there needs `rawOffset` + time signature, not the shifted `bar`.

---

## Build shape (milestone 1)

Ranked, distinctiveness-scored **head-gesture** candidates mined from
Bach's 2-part Inventions + fugue subjects, emitted to a side-file with
provenance. No solver integration, no live-vocab writes.

```
load + subject-slice  →  to scale-degree  →  SIATEC discover
   →  PatternVocabulary (Bach)  ┐
   →  PatternVocabulary (base)  ┘→  distinctiveness re-score (NEW)
   →  pattern→gesture bridge  →  mined_head_gestures.yaml (+ provenance)
```

The only genuinely new component is **cross-composer distinctiveness**
(§Distinctiveness). Everything else is reuse/lift.

---

## Data

- **Corpus:** `D:\projects\Barok\barok\db\bach.db` (1,883 pieces, 3.83M
  notes). Schema `barok.sql`: `tNote(midiNote, Offset, Duration, bar,
  beat, …)` → `tTrack(piece, number=voice)` → `tPiece(composer,
  sourceFile)`; `tMeta(piece, type, value)`.
- **Key (load-bearing):** use inferred key `tMeta.inferpitch` /
  `infermode`, **never** notated `keypitch`/`keymode`. `tMeta.badkey`
  flags mismatches (~1,013 pieces). MIDI→degree = `midiNote − tonic (mod
  12)` → diatonic degree + accidental.
- **Baseline:** `haydn.db`, `mozart.db`, `scarlatti.db` (pooled non-Bach),
  or `all.db` minus Bach. Same folder.
- **Open read-only:** `file:bach.db?mode=ro`.

---

## Reuse / lift map

Current stack = `barok/source/*` (live). Archived = `BarokV4/source/
diatonic/*` (lift into current stack, adapt to current `Note`/`Piece`).

| Stage | Entry point | Stack |
|---|---|---|
| DB access | `barok/source/datalayer/db.py` `open_database` → `.select` | current |
| Piece + key | `barok/source/datalayer/piece.py` `Piece`, `.notes()`, `_get_meta("inferpitch")` | current |
| Note model | `barok/source/datalayer/note.py` `.Semitones` | current |
| Junk filter | `barok/source/utility/motif.py` `is_motif` | current |
| Per-field stats | `barok/source/utility/statistic.py` | current |
| MIDI→degree | `BarokV4/.../core/key.py` `Key.pitch_to_scale_degree` | lift |
| Discovery | `BarokV4/.../analysis/siatec.py` `SIATEC(min_length, max_length, min_occurrences)` | lift |
| Vocab + rank | `BarokV4/.../analysis/vocabulary.py` `PatternVocabulary`, signature hash | lift |
| Corpus loader | `BarokV4/.../data/corpus.py` `Corpus.load` | lift |
| Target schema | `data/subject_gestures/{head_gestures,tail_cells,kadenz_formulas}.yaml` | current |

**Representation is settled:** signed **diatonic degree intervals +
duration**, not chromatic (`diatonic_design.md` — chromatic fails to
generalise across keys; documented dead end). SIATEC already runs on
degree intervals + duration.

---

## Subject slice (heads — do first)

In an invention/fugue the subject = the first voice up to the entry of the
second voice. Detect: pick the track that starts first; take its notes with
`Offset <` (first onset of the next track to enter). That monophonic run is
the subject statement — no skyline ILP needed. Filter to imitative works
first (Inventions BWV772–786, Sinfonias BWV787–801, fugues via
`sourceFile LIKE '%Fugue%'` / WTC).

---

## Distinctiveness — the one new component

`vocabulary.py` ranks intra-Bach frequency only. New term:

```
freq_Bach(g)      = occurrences of g per 1k figures mined from bach.db
freq_baseline(g)  = occurrences of g per 1k figures from pooled non-Bach

distinctiveness(g) = log( (freq_Bach(g) + α) / (freq_baseline(g) + α) )
final_rank(g)      = frequency_in_Bach × max(0, distinctiveness(g))
```

Log-odds with smoothing α (≡ TF-IDF, "document" = composer). A figure must
be **both** reused by Bach **and** over-represented vs others. Reuse
`vocabulary.py`'s signature hash so Bach and baseline share one keyspace.

**Slotting:** optional post-rank stage. Build Bach vocab and baseline
frequency table independently, then re-score. Do **not** entangle inside
`_merge_by_signature`. New module `distinctiveness.py` consuming two
`PatternVocabulary` outputs.

**Falsifiable fixture (required):** the scorer must rank a known
Bach-characteristic head (chromatic lamento descent, or a known WTC
subject head) **above** a plain ascending diatonic scale of equal length.
If a generic scale outranks it, the term is mis-weighted. Ship as a
fixture that the checker must reject when broken.

---

## Pattern → gesture bridge

A mined pattern is `(signed degree intervals, durations)`. A head entry is
`(interval_types, rhythm, archetype, character, metre_filter)`. Abstract
intervals → interval-types relative to the gesture's dominant direction
(sign of net displacement):

```
hold = 0
step = ±1            (sign = gesture direction)
skip = +2            (in gesture direction)
leap = +3..+5        (in gesture direction)
back = −1 or −2      (contrary; gap-fill)
```

Emit `interval_types`, `rhythm` (quantised durations as fraction strings),
guessed `archetype` (scalar / triadic / chromatic / rhythmic). Leave
`character`, `metre_filter`, affect ownership **blank for the operator**.

**Emit** to `workflow/mined_head_gestures.yaml` (side-file) with per-entry
provenance: source BWV(s), Bach frequency, baseline frequency,
distinctiveness, example piece + bar range. Operator diffs against the live
file and promotes by hand. **Never auto-write the live vocabulary.**

---

## Acceptance

- **Not** bit-identity (generate-side; no runtime change until promotion).
- **Falsifiable fixture:** characteristic figure outranks generic scale.
  Required — the one machine check.
- **Operator audition (NOT visual):** each top candidate carries its source
  BWV + bar range so the operator can play the real passage; milestone 2+
  renders candidates into subjects to listen. Judged by ear (Bob), never by
  diff or tuple inspection.

---

## Open decisions (resolve at prototype time)

- **Equivalence relation:** exact signature (strict — prototype this first,
  inspect what fragments, then loosen) vs augmentation-invariant vs contour.
  The right loosening is the load-bearing unknown.
- **Baseline composition:** pooled non-Bach vs per-composer (per-composer
  reveals "Bach not Handel" specifically). `all.db` minus Bach = cheap pool.
- **Thresholds:** `min_occurrences`, `min_pieces` (≥3 today), min/max length
  per role (heads short → `min_length≈3`, below archived default 4), α.
- **Rhythm grid (RESOLVED):** heads are read on the **1/32 grid** — binary +
  dotted (3/16, 3/8, 7/16), but **NOT triplets**. Hard-learned lesson: dotted
  already makes quantising hard and triplets make it impossible (they sit on no
  binary grid; a mixed grid is ill-posed). So triplets are never force-snapped
  — a head containing one fails the grid test and is dropped. 32 divides 96, so
  values stay exact through `signature()`. We do **not** use the shared
  `quantise_duration` (powers-of-2 only — it mangles dotted into the wrong
  power of 2; NB `Piece.notes()` therefore coarsens dotted rhythms corpus-wide,
  a latent barok-loader issue, out of scope but worth a finding). This is
  reading, not quantising: clean durations are already exact.
- **Sheet-music vs human-played (RESOLVED):** a notated head's durations are
  exact on the grid; a performance sits off it (piece 21: 0.2474). The earlier
  "almost all human" reading was an artefact of testing against the coarse
  power-of-2 grid (a real 7/16 looked "off"). The fix folds both filters into
  one head-scoped test: **all head durations exact on 1/32 ⇒ notated AND
  triplet-free**. `clean_only=True` (default) keeps only those; toggle off to
  snap performance heads (the risky quantisation the coarse grid exists for).

---

## What NOT to do

- No learned objective in CP-SAT; no autoregressive generation; no
  structure/form learning (`corpus-learning-postmortem` — proven dead ends).
- No chromatic discovery alphabet (`diatonic_design.md`).
- No auto-writing of live vocabulary. Mined → side-file → human promotion.

---

## Source

`docs/Tier3_Design/gesture_extraction.md` (full rationale, path appendix
verified 2026-06-20). Related memories: `figure-mining-machinery-inventory`,
`bach-corpus-available`, `corpus-learning-postmortem`,
`strasheela-applicability-recon`.
