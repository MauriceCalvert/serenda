# Gesture Extraction — build design

Working design for the `src/corpus/` prototype. Derived from
`docs/Tier3_Design/gesture_extraction.md` (the cold-start spec). This file
records the concrete build decisions, the reuse plan, and the gaps the
chosen approach does not yet close. It is the workspace design, not a
re-statement of the spec — read the spec for full rationale.

> **Superseded for output shape (2026-06-21).** This file describes the
> milestone-1 build: Bach-only mining (imitative filter), one
> `mined_head_gestures.yaml`. The miner is now **per-composer** — every
> composer is mined uniformly (no genre filter) and scored against the pool of
> the rest, emitting one `out/<composer>_head_gestures.yaml` apiece, each with
> full habitat provenance (mode/key spread, chromatic fraction, all
> occurrences). The current design is
> `docs/Tier3_Design/composer_gesture_steering.md`; the references below to a
> single Bach file and to imitative-only slicing are historical.

> **LIVE vocabulary built + wired (2026-06-29).** The miner now produces the
> live serenda head vocabulary: `src/corpus/vocab/{bach,handel,telemann,shared}_gestures.yaml`
> — the best-50 4-6-note heads per composer, deduped (key + opening pitches +
> a small note-count tolerance, to collapse the same work under two filenames),
> dropped of no-variety runs, with full provenance (count, mode/key habitat,
> occurrences). Contours recurring in 2+ composers are partitioned into
> `shared_gestures.yaml`. Scarlatti was tried and **rejected** as a rhythm source
> (performance MIDI: ~1% on a clean grid vs Bach's ~26%); it is shapes-only.
> The hand-authored `head_gestures.yaml` / `tail_cells.yaml` / `kadenz_formulas.yaml`
> are RETIRED. The melody core opened phrases from this pool, selecting composers via
> `common.constants.MELODY_HEAD_COMPOSERS` (diatonic reduction; chromatic heads skipped).
> **That core was deleted at T1** (vm_implementation.md D3), so the pool currently has no
> consumer in the composing path; `MELODY_HEAD_COMPOSERS` survives and the mined files stand.
> Cadence/tail mining is deferred (it needs phrase-end extraction, not openings).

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

4. **Distinctiveness denominator: now Baroque (was the limitation).** The
   dedicated corpus has only two Baroque composers (Bach, Scarlatti); the rest
   are Classical/Romantic, so "distinctive vs baseline" meant "distinctive vs a
   later era" — surfacing generic *Baroque* traits, not *Bachian* ones. Fixed by
   lifting Bach's contemporaries out of `all.db` (`tools/build_baroque.py`:
   Handel, Vivaldi, Telemann, Purcell, Pachelbel, Corelli, Rameau → full
   per-composer DBs) and making the baseline **Baroque-only** (with Scarlatti). Effect
   on real data: chromatic figures `(10,1)`-family rise to the top while generic
   stepwise runs `(10,10)` sink (12/58) — Bach's chromaticism is what separates
   him from his peers, not stepwise motion they all share. Still not normalised
   for corpus size (Bach has more pieces than Telemann); raw + per-1k both shown.

   *Key inference:* `all.db` carries `inferpitch` for only ~38% of these pieces,
   so the loader falls back to the project's cadence-weighted
   `InferKeySignature` (`src/common/keysignature.py`) over the opening window when a stored key is
   absent — tonal Baroque states its home key at the opening, so this recovers
   nearly all pieces (Handel 506/508 keyed). Stored `inferpitch` is still
   preferred where present.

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
- **Key (load-bearing):** prefer inferred `tMeta.inferpitch`/`infermode`,
  **never** notated `keypitch`/`keymode`; when absent (most all.db-derived
  pieces) fall back to the cadence-weighted `InferKeySignature` over the
  opening. MIDI→degree = `midiNote − tonic (mod 12)` → degree + accidental.
- **Baseline (Baroque only):** `scarlatti.db` + Bach's contemporaries lifted
  from `all.db` (`handel, vivaldi, telemann, purcell, pachelbel, corelli,
  rameau`). Post-Baroque composers are deliberately excluded — comparing Bach
  to a later era surfaces generic Baroque traits, not Bachian ones.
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
| Target schema | `data/subject_src/corpus/{head_gestures,tail_cells,kadenz_formulas}.yaml` | current |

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
- **Rhythm: split discovery/emission (RESOLVED).** Rhythm does two jobs that
  want different grids, so we split them:
  - *Discovery* (frequency + distinctiveness signature): pitch contour +
    **coarse power-of-2** rhythm (`quantise_duration`), over the **full corpus**
    — robust on performance MIDI (powers of 2 are the well-posed grid for noisy
    input) and counts every composer (recovers Scarlatti's 1048 from 15).
  - *Emission* (the rhythm the operator hears): the modal **fine 1/32** rhythm
    from the **notated** occurrences of that contour (`on_grid` = exact on 1/32
    ⇒ notated AND triplet-free), so dotted (3/16, 3/8) stays faithful. Coarse
    fallback only when a contour has no notated exemplar (`rhythm_source` flags
    which). Hard-learned lesson honoured: triplets are never on the fine grid,
    so they are never force-snapped into a wrong binary value.
  - NB `Piece.notes()` uses `quantise_duration`, so it coarsens dotted rhythms
    corpus-wide — a latent barok-loader issue, out of scope but worth a finding.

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
