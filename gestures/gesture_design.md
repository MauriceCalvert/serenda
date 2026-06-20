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

3. **Equivalence relation.** Strict exact degree-interval+rhythm signatures
   may shatter one perceptual figure into many near-variants. Milestone 1
   ships strict-only; the right loosening (rhythm-augmentation-invariant /
   contour) is the load-bearing unknown and is left open (see §Open).

4. **Distinctiveness denominator quality.** Log-odds vs a pooled baseline
   assumes the baseline corpora are clean and comparable in size/quantise.
   Milestone 1 does not normalise for corpus-size or per-composer voicing
   differences beyond the per-1k-figures rate; this is a known coarseness.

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
- **Rhythm grid:** confirm `Note.Duration` whole-note fractions match the
  vocabulary's fraction strings (`"1/8"`, `"3/16"`, …).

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
