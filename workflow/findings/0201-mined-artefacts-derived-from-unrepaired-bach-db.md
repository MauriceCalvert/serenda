---
id: 0201
slug: mined-artefacts-derived-from-unrepaired-bach-db
severity: medium
disposition: implemented
scope: analysis/device, gestures/tools, src/subject_mining, analysis/worksets
rules: [A007]
blocked_by: []
---

# Every mined artefact is derived from `bach.db`, whose timing the requantise did not repair

## Repro

The requantisation project repaired timing in the corpus derived by the (now retired) cleaning
fork — **the cleaned corpus** below — and deliberately left `bach.db`
untouched (`requantisation_spec.md` §5.5: requantising `bach.db` "would invalidate everything
under `analysis/runs/`, `docs/Tier3_Design/*_analysis/`, and `samples/*.note` — **do not do
that in this project**").

`bach.db` is therefore still the corpus §2.2 measured: **217,713 displaced onsets, 100% of
dotted notes distorted, zero dotted or tuplet durations recoverable**. And every mined artefact
in the tree reads it:

| artefact | producer | reads |
|---|---|---|
| `analysis/runs/<workset>/` | `analysis/run.py --workset` | workset `db:` → `bach.db` |
| device grammar | `analysis/device/device_probe.py:30`, `extract_type_grammars.py:34` | `join(default_corpus(), "bach.db")` — **hardcoded filename** |
| `analysis/device/analyse.py:49` | same | `join(ns.corpus, "bach.db")` — corpus dir configurable, filename not |
| `samples/**` (3,766 files under `samples/bach`) | `gestures/tools/build_samples.py` | `join(corpus, f"{composer}.db")` |
| gesture vocabulary | `gestures/run_extract_vocab.py` | `samples/*.note`, i.e. `bach.db` transitively |
| `data/gesture_grammar/bach.yaml` | `analysis/gesture/gesture_mine.py` | same route |
| mined subjects | `src/subject_mining/source.py` | same route |

So the grammar, the gesture vocabulary, the head gestures and the mined subjects that drive
composition are all learned from timing the project has since proved wrong — and re-running
any of those producers today reproduces the same wrongness, because they read `bach.db`.

## Why it is not a one-line repoint

The cleaned corpus is **not a repaired copy of `bach.db`**. It is a different corpus: 882 pieces
against 1883, filtered to JSB-only, in-period, 2-to-4-voice, one movement per row, with
`p3_segment` adding 5 pieces and `p5_dedup` deleting 64. Measured 2026-07-27 by
`analysis/rebuild_from_clean.py`:

| workset | route | on its own db | on the cleaned corpus |
|---|---|---|---|
| `bach_concerto` | explicit ids | 7 | **0** |
| `bach_prelude` | explicit ids | 54 | 47 |
| `bach_invention` | regex | 14 | 8 |
| `wtc_prelude` | regex | 48 | 41 |

A regex family re-evaluates honestly against whatever pieces exist, so the loss is visible and
the set stays meaningful. An **explicit-id family cannot be moved at all**: its ids are
`bach.db` row ids, and `bach_concerto` selects *nothing* in the clean corpus — concerti are
exactly what the 2-to-4-voice filter removes. Choosing a replacement set is re-curation, a
musical decision, not arithmetic.

There is a further trap the driver had to be taught: the regexes are loose enough that
**`telemann_fantaisie`'s TWV family matches 24 Bach files** in the cleaned corpus. Repointing a
non-Bach workset would not fail loudly; it would quietly analyse the wrong composer.

## Impact

Medium, and it is a *quality ceiling* rather than a break. Nothing is currently wrong that was
not wrong before — but the corpus repair, which is the whole point of the requantisation, does
not yet reach the composer. Mined dotted rhythms and tuplets cannot appear in the grammar
because they do not exist in the corpus the grammar is mined from.

## What already exists

`analysis/rebuild_from_clean.py` (+ `.cmd`) preflights every workset, reports the per-workset
membership delta, emits `clean_<name>.yaml` descriptors for the sets it can honestly move, and
**refuses the rest by name**. Verified end-to-end: it rebuilds `clean_bach_invention` (8 pieces)
and `clean_wtc_prelude` (41), both against the cleaned corpus, matching its own preflight exactly.

That covers the `analysis/runs` route only.

## Fix — what remains, in order of cost

1. **Re-curate the explicit-id worksets** against the cleaned corpus, or decide they stay on
   `bach.db` and are excluded from the clean path. `bach_concerto` needs a new set outright.
   Operator call: it is a choice about which music to study.
2. **Give the device/grammar extractors a `--db`**, as `device_relations_cli.py:67` already has.
   `device_probe.py`, `extract_type_grammars.py` and `analyse.py` hardcode the filename
   `bach.db` against a configurable corpus dir, so today the only way to point them at the clean
   corpus is to disguise it as `bach.db`, which is exactly the kind of identity-shim that caused
   #0200.
3. **`build_samples.py`** composes `<composer>.db`; the clean corpus would need to be addressable
   as a composer, or the tool needs the same `--db` treatment.
4. Only then can the gesture vocabulary, `data/gesture_grammar/bach.yaml` and the mined subjects
   be regenerated from repaired timing.

Do **not** resolve this by requantising `bach.db` in place. Spec §5.5 forbids it for a reason:
it would invalidate every `analysis/runs/` output, all four `docs/Tier3_Design/*_analysis/`
dossier sets (32 tracked files, linked from six live design docs) and every `samples/*.note`
in one move.

## Progress 2026-07-28 -- steps 2 and 3 done, and a correction to the reasoning above

**Steps 2 and 3 are implemented.** `device_probe.py`, `analyse.py`, `extract_type_grammars.py`
and `build_samples.py` all take `--db`; `device_relations_cli.py` keeps the one it had, now
sharing the default. The filename `bach.db` is no longer written in any of them -- it is
`worksets.DEFAULT_DB`, in one place, documented as a default rather than a fact.

**The "explicit ids cannot be moved" reasoning above is wrong, and it matters.** It says an
explicit-id family "cannot be moved at all: its ids are `bach.db` row ids". Measured
2026-07-28 across the whole shared range:

| | |
|---|---|
| ids in both DBs | 877 |
| identical `sourceFile` | **877** |
| different `sourceFile` | **0** |
| ids `p3_segment` added | 1884-1888, past `bach.db`'s max of 1883 |

The cleaned corpus is a copy-then-delete build, so a survivor KEEPS its source row id and the
added pieces cannot collide. An id therefore either means the same piece or is ABSENT -- it
never silently means a different one. Ids are portable; what is not portable is membership.

This makes `--db` sound in the first place, and it downgrades `bach_prelude` (54 -> 47) from
re-curation to a subsetting decision: the 7 lost pieces are nameable, not unidentifiable.
`bach_concerto` (7 -> 0) is unaffected by the correction and remains a genuine musical call.

**The residual risk is absence, and it is now gated.** `corpus_reader.assert_pieces_present`
guards every discovery-to-DB join and names what is missing. Without it the first absent piece
surfaced as `total_bars`' "missing/bad metre", which is a lie -- the metre is fine, the piece
is not in the corpus. Verified against the real corpora:

```
discovery discovery_raw.json: 7 of 54 pieces are not in <target>.db:
1612, 1746, 1777, 1797, 1803, 1804, 1810. These corpora differ in MEMBERSHIP, not in
numbering -- ...
```

**The payoff is visible at the sample layer.** Piece 45 (BWV942) sampled from each corpus:
the cleaned corpus yields `0.1875` (a dotted eighth) where `bach.db` has no such value at all,
having flattened those notes to `0.25`/`0.125`. Repaired timing reaches a `.note` for the
first time.

### 2026-07-28 (later) — steps 1 and 4 are now BLOCKED on the corpus rewrite

`docs/Tier3_Design/canonical_corpus_spec.md` retires the cleaned corpus outright and keeps
`bach.db` read-only for provenance (operator ruling). Both remaining steps assumed one of
those two databases would be the target; neither will be.

Every artefact this finding lists is therefore **frozen**: usable as it stands, not
re-derivable, and regenerated from `canonical.db` as the last step of that project. Do not
re-curate worksets or regenerate mined artefacts against a corpus that is being replaced —
the work would be discarded, and re-deriving from a retired source is exactly the mistake
the spec exists to stop.

Steps 2 and 3 (this commit's `--db` plumbing) are unaffected and remain the reason the
eventual repoint is a flag change rather than an identity shim.

**Steps 1 and 4 remain**, unchanged in substance: re-curating the explicit-id worksets is
still the operator's call, and nothing has been regenerated. Re-deriving the mined artefacts
now also has to reckon with #0204 -- the committed device-schedule grammars turn out to encode
a metre `bach.db` no longer reports, so a regeneration is not merely a re-run.

### 2026-07-28 (spec review) -- the repoint is NOT a flag change; the gate must be re-founded

The paragraph above that calls the eventual repoint "a flag change rather than an identity
shim" holds only inside the fork model it was measured in. `canonical.db` re-keys to
MOVEMENTS (canonical_corpus_spec.md §): fresh ids that overlap the old 1..1888 piece-id
range, and the 877-id portability measured above explicitly does NOT carry over.
`corpus_reader.assert_pieces_present` documents that portability as its safety premise, so
against `canonical.db` it degrades to membership-only -- a stale id-keyed discovery could
pass the gate while meaning different music. Before any repoint, two spec requirements
(S12/S13, added by the review) apply: regenerated artefacts carry a corpus-provenance stamp
the gate checks alongside membership, and `canonical.db` never exposes a view named
`vPiece`, so a stale legacy reader fails loudly on a missing view instead of misjoining.

## Provenance

Raised 2026-07-27 when the operator asked whether the mined artefacts had been rebuilt after the
cleaned-corpus rebuild. They had not, and the answer that they did not *need* to be is only
half true: they are unaffected by that rebuild because they read a different database — which is
itself the problem.

## Re-verified 2026-08-01 -- the CORPUS blocker is gone; the work is now unblocked and scoped

Both remaining steps were parked in 2026-07-28 on "a corpus that is being replaced". It has
landed: `canonical.db` is 31 tables + 13 views, `vMovement` = 1,322 rows, `tDerivation`
populated, and there is no `vPiece` and no `tTrack`, exactly as SPEC section 12 requires. So
the reason for the freeze has expired.

Every pre-collapse path this finding cites now resolves: work-sets are gone (`Slice` in
`src/analysis/io/selection.py`), `worksets.DEFAULT_DB` is `selection.DEFAULT_DB =
"canonical.db"`, and `corpus_reader.assert_pieces_present` is `analysis/io/membership.py`
re-founded on `corpus_provenance.CorpusStamp`. The finding's own §"spec review" requirement --
that regenerated artefacts carry a corpus-provenance stamp the gate checks alongside
membership -- is therefore now buildable rather than hypothetical.

**The scoped next step, and it splits cleanly by ear-gating:**

* **NOT ear-gated, and it is the safety half:** stamp the discovery artefact. Change it from a
  bare list to `{"corpus": <stamp>, "pieces": [...]}`, have the reader accept the bare list as
  the legacy shape and return `None` for the stamp so an unstamped file fails at the GATE
  rather than at a `KeyError`, and pass that stamp as `artefact=` into
  `assert_pieces_present`. This makes the hazard below impossible and changes no note.
* **Ear-gated:** actually regenerating the grammar, gesture vocabulary and mined subjects. That
  replaces what composition currently runs on, and is the operator's call.

Land the first without the second.

### 2026-08-01 -- the SAFETY half is built; the regeneration half remains

The spec-review requirement ("regenerated artefacts carry a corpus-provenance stamp the gate
checks alongside membership") is **implemented**. Disposition stays open: nothing has been
regenerated, which is the ear-gated half and the operator's call.

* `discovery_io.write_discovery` / `read_discovery` -- a discovery is now
  `{"corpus": <stamp>, "pieces": [...]}`. The reader accepts a bare list as the LEGACY shape
  and returns a `None` stamp deliberately, so an unstamped artefact fails at the provenance
  GATE, which names the problem, rather than at a `KeyError`, which does not.
* `analysis_engine` phase 6 emits through it, stamped with `stamp_of(conn, db_label)`.
  Confirmed on a live run: `detected_raw.json` now carries
  `{"schema": "canonical", "db_label": "canonical.db", "derivations": [decorate@2.0.0, load@2.0.0,
  pin@2.0.0, quantise@2.0.0, select@2.0.0]}` beside its 4 pieces, and the engine reaches GREEN.
* `tests/analysis/discovery_stamp_test.py`, 6 checks. The reject fixture is
  `check_an_unstamped_discovery_is_refused_against_canonical`, and it is the entire reason the
  legacy shape returns `None` instead of raising. A second reject covers the subtler case: a
  discovery that IS stamped, but with a DIFFERENT corpus generation -- which is precisely what a
  rebuild produces.

The engine's `FLAGS` entry for `discovery_io` was corrected with it: its WRITE half is now
exercised, its READ half still is not, and the declaration says so rather than claiming the
module is untouched.

**What this does and does not close.** New discoveries can no longer be silently misjoined.
The COMMITTED grammars under `data/grammars/device_schedule/` are still unstamped and still
carry ids in the live corpus's range -- they are frozen artefacts that composition runs on, and
replacing them is the ear-gated step. The gate now exists to refuse them the moment anything
tries to read them against `canonical.db`, which is the honest interim state: loud rather than
silently wrong.

### 2026-08-01 -- the safety half now reaches the PRODUCER, and step 4 has a named blocker

Step 4 was attempted. The regeneration ran end-to-end and was refused on measurement -- see
[#0204](0204-device-schedule-grammars-stale-metre.md) and its blocker
[#0231](0231-detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation.md).

The safety half was extended one step further than the engine's writer, and it landed:

* `extract_type_grammars` now reads through `discovery_io.read_discovery` and passes the stamp
  as `artefact=` to `assert_pieces_present`. Before this the producer could join a stale,
  unstamped discovery to `canonical.db`, every id would resolve, and it would write a WRONG
  grammar OVER the committed files. That is this finding's own "next person to wire it gets
  silently wrong music", at the one producer that writes a committed artefact.
* `device_bars.total_bars` dispatches on schema as `analysis.io.reader.load_any` does: legacy
  keeps its formula, canonical reads `MAX(tNote.bar)` with junk notes excluded and refuses an
  unbarred movement through `barring`'s diagnosis. Without it the producer cannot read canonical
  at all -- `total_bars` was still reading `vPiece`, which canonical deliberately does not expose.

9 new falsifiable checks, each proven red against the un-fixed code -- including the one only
`artefact=` can catch: a discovery stamped by an EARLIER canonical build, where the unstamped
check would pass.

Step 1 (re-curating the explicit-id worksets) is moot: work-sets are gone, replaced by
catalogue-addressed `Slice`. Step 4 stays open behind #0231.

## Resolution (2026-08-01) -- step 4 is DONE; all four steps have landed

The regeneration this finding lists as step 4 has landed -- see
[#0204](0204-device-schedule-grammars-stale-metre.md) for the measurement, the producer
defect it exposed (`analyse.py` wrote an UNSTAMPED discovery, which is why every attempt was
refused by this finding own gate), and the three tests that were pinning the artefact.

Step 1 was already moot: work-sets are gone, replaced by catalogue-addressed `Slice`. Steps 2
and 3 landed in 2026-07-28. So all four steps are now closed, and the safety half this finding
built is what made step 4 provable rather than hopeful: the gate REFUSED the stale-shaped
artefact instead of silently misjoining ids, which is exactly what it was for.

The gesture vocabulary, `data/gesture_grammar/bach.yaml` and the mined subjects are NOT
regenerated here -- they run through `build_samples.py` and the `.note` route, which is a
separate producer chain. They remain frozen, and that is now the only part of this finding
outstanding; it is [[0248]] -- filed rather than left as a tail here, because keeping this finding
open for one producer chain would hide the fact that all four of its steps have landed.
