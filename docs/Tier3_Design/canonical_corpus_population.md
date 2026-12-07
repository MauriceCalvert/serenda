# Canonical Corpus — Population Design (phases 1–6)

> **SUPERSEDED IN PART BY `canonical_entity_model.md` (ENT).** ENT owns the entity
> model — what the corpus is about, what identifies each thing, and what the loader
> therefore keeps or discards — and **where ENT and this document disagree, ENT
> wins**. In particular `tEncoding`, `tTrack`, `tSource`, `tEvent`, the half-open
> tick window and all tempo are GONE; a movement belongs to its FILE (E2); load,
> identify and segment are ONE pass (E17); and the selection verdict is
> `tMovement.preferred` over the query `(work, ordinal)` (E14/E18). Read this
> document for the reasoning it still owns, never for the schema.

*Companion to `canonical_corpus_spec.md` (the spec; its §8 phase table and §10
invariants govern). This document specifies the population passes the spec left open:
work identification, movement segmentation, quantisation, quality, and selection —
grounded in measurements taken 2026-07-28 over all 1,892 source files in
`E:\Music\midi\Bach`, the full `bach_catalogue.yaml`, and the retired requantisation
pipeline recovered from git history (`d8fe888^`). Every rule below cites the
measurement that grounds it; nothing is invented.*

*Revised the same day after an adversarial review of the implementation (6 dimensions
× independent refutation; 26 findings confirmed of 46). The corrections that changed
this document: the `Partita N` ordinal shift (it was merging two distinct BWV990
movements), the held-note truncation now marked `durationDoubt` (§4d), the
negative-modal-shortfall regime (§4d), `gate_constant` removed from the ranking (§6),
and the file-absolute bar caveat (§4c). Where a finding argued for weakening a spec'd
invariant, the spec won and the tension is recorded in §8a rather than resolved
unilaterally.*

---

## Ownership

This document (**POP**) and `canonical_corpus_spec.md` (**SPEC**) are one design in two parts.
Neither restates the other. On any disagreement the owner below wins and the other
document is corrected in the same commit; a topic with two homes is doc drift, which is a
defect.

| topic | owner |
|---|---|
| the schema — every table, column and constraint | SPEC §7 |
| given vs derived; the tick model | SPEC §3 |
| track/voice ontology | SPEC §4, §4a |
| junk definition and `JUNK_MAX` | SPEC §5 |
| the phase list and execution order | SPEC §8 |
| phase 0 — the loader contract | SPEC §8 |
| phase 7 — invariants and certify | SPEC §10 |
| phase-0 and certify test batteries | SPEC §11 |
| retirement, migration, accepted limitations | SPEC §12–§14 |
| phases 1–6 — method, constants, per-phase reject fixtures | POP §1–§6 |
| quality-vector column *definitions* (formula, domain) | POP §5 |
| the selection *rule table*, reason roster, staleness UX | POP §6 |
| measured ground truth on the source MIDI | POP §0 |
| operator rulings D1–D11 and the D10 deviation | POP §7a |
| certify additions this population requires | POP §7 |

**Citations.** `§n` means a section of *this* document; a section of the other is written
`SPEC §n` / `POP §n`, and an invariant of SPEC §10 is `inv n`. (The former `Sn` form is
retired — it read as a third numbering scheme.)

*(`canonical_population_design.md`, the parallel design merged @98a7e6f, is **superseded**
and archived at `docs/archive/`. Its operator rulings live in POP §7a.)*

---

## 0. Measured ground truth (the facts the rules answer to)

- **1,892 files on disk; 1,884 parse under strict mido; 8 fail** (5 on a data byte
  > 127, 3 on a malformed key_signature meta). `bach.db`'s 1,883 = 1,892 − 8 − 1
  (`BWV106/1`, readable, silently dropped by the old loader — the canonical build
  regains it).
- Two filename families: **bwv-style 732** (`bwv0846_01.mid`), **descriptive 1,160**
  (`…BWV877 - 1.Prelude.mid`). 1,791 files yield a BWV work id; 101 do not.
- The catalogue holds **1,901 data rows** (work 1,379 / movement 271 / section 251;
  the file's own Coverage header over-counts sections by 16, and the SPEC §9's "248
  movement rows" measures 271). Normalising work rows gives **1,342 distinct
  (catalog_number, variant) keys** (26 colliding keys, 37 surplus rows).
- Combined multi-movement files: **94 have split siblings**; markers segment **5** of
  them; silence gaps ≥ 2 quarters exist in 81; **13 have neither** (9 are WTC-II
  combined P&F where the prelude runs attacca into the fugue).
- The old splitter fired 5 times in 877 files (spec SPEC §1.6) because it required BOTH a
  resolvable multi-title occasion list AND ≥ 1-whole-note silences.
- Quantise method (recovered): grids **3840 / 23040**, IOI duration recovery with
  modal-δ gate shortfall, F1/F2 final-note rules, 2% doubt budget. Details in §4.

## 1. Phase 1 — `work_identify.py`: tWork and source→work keys

### 1a. tWork population (catalogue is the sole source — SPEC §9)

One `tWork` row per normalised catalogue **work-row** key:

- `catalog = 'BWV'`; `catalog_number` = the integer plus any letter suffix exactly as
  written (`'846a'`); `variant` = the dotted version (`'.1'`, `'.2'`) or `''`;
  `title`, `work_key` (Key column), `scoring`, `composed` (Date column) from the row;
  `catalog_row` = the markdown line number (the file's only stable row id).
- **26 colliding keys: the first row in catalogue order wins; later rows are surplus
  and REPORTED** — measured: in all 34 multi-row groups carrying DB ids the id lists
  are identical, so nothing in the data can arbitrate, and first-in-order is the one
  deterministic, auditable choice.
- Kind = movement / section rows never create works. Four integer BWVs exist only as
  movement rows (541, 545, 706, 897): their 8 source files stay **unidentified and
  reported** (SPEC §10.2) — synthesising works from movement rows would put invention
  where the catalogue is silent; an operator alias table is the sanctioned future fix.

### 1b. Filename → work key

**bwv-style** `^bwv(\d+)([a-z]?)(?:_(\d\d))?\.mid$` (case-insensitive):

- 4-digit number + letter = **variant letter** (`bwv0818a_03` → work `818a`) — all
  such letters exist as catalogue works.
- 3-digit number + letter = **movement letter, a=1, b=2, …** — measured: the 48 such
  files are exactly the six English Suites (`bwv806a..j` … `bwv811a..h`), the letter
  count matches each suite's descriptive movement count, and the catalogue has no
  `807a..811a` works, so the variant reading is impossible for 5 of the 6. The six
  works are declared in `movement_rules.yaml` (`letter_series`), not inferred per
  file (A003; falsifiable against the declared roster).

**descriptive**, over the stem:

1. Blank parenthesised spans `\([^)]*\)` (kills cross-references: `BWV1054 (based on
   … BWV1042)` → 1054; 8 files corrected vs a naive rule).
2. Remove range spans `BWV\s?\d+[a-z]?-\d+` (collection prefixes `BWV772-786`) and
   `Anh` spans.
3. Work key = the **last** remaining `BWV\s?(\d+)([a-z]?)`.
4. If nothing matched, retry on the unstripped stem (4 files, Anna-Magdalena
   cross-references) with **reduced confidence**, reported.

A letter key with no catalogue work (`957v`, `1074i`) folds to its integer row and is
reported. A key matching only versioned rows (`4` → `4.1`/`4.2`) attaches to the
first row in catalogue order, reported as ambiguous. The measured outcome:
**1,783 identified files / 109 unidentified-and-reported** (50 BWV-Anh, 42
unnumbered, 7 Wq/H, 8 movement-only BWVs, 2 range-only collections).

## 2. Phase 2 — `movement_segment.py`: tMovement + tEncoding windows

> **Note (2026-12-07):** segmentation now runs inside the merged load pass (ENT E17):
> `file_plan.py` plans each file's movements with `segment_plan.py` (marker windows) and
> `source_names.py` (filename ordinals), still driven by `movement_rules.yaml`. The evidence
> class is recorded as `tMovement.ordinal_authority` (`filename`, `track_name`, `midi_marker`,
> `catalogue`, `single`); `boundary_authority`, `boundary_confidence` and the tick windows
> below are the pre-ENT design.

### 2a. Movement evidence, in authority order

The rules live in `src/corpus/tools/canonical/movement_rules.yaml` (A003). Evidence
classes, each with its `boundary_authority` and `boundary_confidence`:

| evidence | authority | conf | measured base |
|---|---|---|---|
| bwv-style `_NN` suffix | filename | 0.95 | 555 files; 171 works, all contiguous |
| descriptive ` - N.Title` final segment, segment carries **no** BWV/Anh of its own | filename | 0.95 | 635 files (the own-BWV exclusion removes 57 collection-position traps; a `N.a; M.b` multi-movement segment removes 7 more) |
| 3-digit letter series (806–811) | filename | 0.9 | 48 files |
| word-ordinal pattern from the pattern table (below) | filename | 0.85 | Goldberg ×35, Art of Fugue ×24, BWV990 ×16 |
| single-movement inference (2c) | catalogue | 0.8 | 578 suffix-less |
| label windows in a combined file (2d) — `marker`/`cue`/`lyric`/`text` | midi_marker | 0.7 | markers alone segmented 5 of 94 combined; the four channels are the 2026-07-28 ruling |

**Ordinal is identity, not sequence** (SPEC §10.4): the filename number IS the ordinal;
gaps are legal (measured: 21 gapped works, 31 not-starting-at-1 — `BWV147` exists
only as movement 10). No renumbering, ever. **The one mapping: a bwv-style series
containing `_00` shifts the whole work's ordinals by +1** (988, 989: `_00` is the
Aria/theme; SPEC §10.4 gates ordinals ≥ 1). Word-ordinal patterns (data, with the same
shift discipline): `Contrapunctus N` → N; `Variation N` → N+1 (988's un-numbered Aria
holds ordinal 1, and the bwv-style `bwv0988_00` series is shifted the same way, so the
two families land together — verified); `Partita N` → N (990's first movement IS
"Partita 1 Sarabande", whose notes match `bwv0990_01`; a +1 here would pair it with
`bwv0990_02` and merge two distinct movements). **Every shift is measured against the
same work's other filename family** — an unverified shift silently fuses movements.
Any file matching none of the classes keeps its work id but claims **no movement**: it is
loaded, and reported as `unsegmented` (sub-lettered Passion/Mass hierarchies
`- 3f.Et resurrexit`, combined `1.Sinfonia; 8.Chorus` files, and word-ordinal texts
outside the table).

`tMovement.title` = the title text of the highest-confidence contributing filename
segment (deterministic tiebreak: lexicographically first source path), else `''`.

### 2b. Windows

An encoding's window is **half-open on ticks**: `tick_lo <= onset_tick < tick_hi`.

- A file that IS one movement (2a filename classes): one encoding, window
  `[0, max_tick + 1)` where `max_tick` = the source's largest stored tick
  (note release / meta / event). The whole file is the movement.
- A marker-segmented combined file (2d): consecutive marker ticks,
  `[marker_i, marker_{i+1})`, last window closes at `max_tick + 1` — or at the source's
  own **terminator** marker where it carries one, which also discards every marker after
  it (§2d, finding 0275).
- A window that would contain zero notes creates **no encoding** (SPEC §10.4: a movement
  exists because notes exist).

`tEncoding.notes` = COUNT of tNote rows in the window (junk included — `junk_notes`
is the junk subset). `tEncoding.tracks` = COUNT(DISTINCT track) over those rows —
sounding tracks; junk chunks have no notes, so they are excluded by construction. There
is no `voices` column to fill (SPEC §4a — the voice surface was excised 2026-07-29);
where a consumer wants a line count, it counts distinct `(track, channel)` streams,
which is a query over given data.

### 2c. Suffix-less files: single-movement vs combined

A suffix-less identified file is a **single-movement encoding (ordinal 1)** only when
nothing says the work is bigger:

- no OTHER source file of the same work carries a movement ordinal (measured: 160
  works have both — those suffix-less files are combined duplicates, not movement 1);
- the catalogue work row does not name a multi-movement genre in its title
  (declared keyword list in `movement_rules.yaml`: Suite, Sonata, Partita, Concerto,
  Mass, Passion, Oratorio, Cantata, Magnificat, Variations… — a suffix-less file of
  such a work is never silently claimed as its movement 1).

Everything else suffix-less is a **combined candidate**: segmented by markers when 2d
holds, otherwise loaded-but-unsegmented and reported. Conservative by design: the
old splitter's failure mode was inventing boundaries; a reported unsegmented source
is honest, a wrong window is laundered data (SPEC §0).

### 2d. Label windows (the only in-file segmentation in v1)

A combined candidate is windowed from its `tEvent` **label** rows iff ALL hold:

- the labels are drawn from the FOUR meta channels the sweep found them on —
  `marker`, `cue`, `lyric`, `text` (operator ruling 2026-07-28; reading `marker`
  alone left 232 combined sources unsegmented). The kinds are data
  (`movement_rules.yaml: label_kinds`), so widening is a YAML edit;
- ≥ 2 labels whose text passes the junk filter (declared regex roster in the same
  file; measured pollution: MIDISCAN adverts ×38, form labels `A`/`B`/`A'`, bare `/`
  — movement labels like `Sinfonia`, `Vivace`, `Duetto…` pass);
- the labels stop at the source's own **terminator** where it carries one (declared regex
  roster, `movement_rules.yaml: marker_terminator`). A marker reading `End` says the
  encoded work ends there, so the labels after it are another work's and the last real
  window closes at its tick. This is NOT a junk pattern: junk is ignored, which would
  merge the `End` window into its predecessor and leave what follows still numbered as
  further movements — which is exactly how BWV 1087's fourteen canons became BWV 988's
  movements 34–47 (finding 0275). Measured: 2 files carry a terminator and both mean it;
  `fine` is deliberately excluded, because BWV 998's da capo Fugue carries one with 1,360
  notes of the same movement after it;
- **≤ `max_label_windows` (96) labels.** The lyric channel carries one event per
  SYLLABLE (2,147 across 8 files); without the cap a cantata would split into
  hundreds of "movements" and the corpus would look richer for it. No Bach work
  approaches 96 (the largest, BWV244, has 68);
- the label count equals the movement count the work's split siblings / catalogue
  movement rows attest, when either exists (count oracle; without an oracle the
  labels are taken as-is — they are the file's own given claim, authority
  `midi_marker`, conf 0.7);
- every resulting window contains notes.

Measured yield in the shipped build: **48 movements across the corpus** claim
`midi_marker` authority. (The survey's "5 of 94 combined files carry markers" counts
files whose split siblings exist; the rule also fires on marker-carrying sources that
have no siblings, which is where most of the 48 come from.) Small either way, but it
is the only honest in-file evidence: silence-gap segmentation (86% coverage, but
fermata false-positives and 13 gap-less attacca files) is **deferred, not adopted** —
gaps suggest, markers state. The 94 combined files all have split siblings, so no
movement's existence depends on gap inference.

**Known imprecision, accepted with its escalation (D014):** the junk filter removes
adverts and form labels, but a marker naming a tempo change *inside* a movement
("Adagio" mid-fugue) is indistinguishable from one naming a movement, so such a file
is split where it should not be. Measured instance: BWV1028 shows 5 movements where
the sonata has 4. The cure is the count oracle — and it only bites when the work's
movement count is unattested. Revisit when a consumer needs marker-segmented works;
until then the affected movements are visible via `boundary_authority =
'midi_marker'` and `boundary_confidence = 0.7`, the lowest in the corpus.

## 3. Phase 3 — `voice_separate.py`: EXCISED

Built to the ruled design 2026-07-28, measured, and **removed the next day** (operator
ruling; the reasoning is SPEC §4a and finding 0209). The phase number stays a gap: it is
cited across SPEC §8, the build modules and certify, and renumbering 4–7 would silently
re-point every citation.

This section previously read "DEFERRED — the hard open problem", with the quantise pass
below using the `(track, channel)` stream as a **line proxy** until separation landed.
Both halves are retired. The separator ran corpus-wide and green (5,298 lines from 6,451
streams, confidence mean 0.9966) and then lost every measurement it was put to: gait's
beat-2 tell fell 4/12 → 1/8 → 0/8 as the reading narrowed to its lines, contour and
surface-rhythm read identically with and without it across all 5,049 streams, and
imitation separated fugues from dances *better* at stream level (84% vs 35%) while losing
35 of 91 dance encodings. `most_voices` had decided 0 of 1,226 selections.

So the **stream is not a proxy — it is the unit.** Nothing downstream re-runs under a new
stamp, because nothing is waiting. The polyphony a stream carries is handled by naming it
(`durationDoubt = 1` on a note whose gate outlasts its IOI), not by separating it away.

## 4. Phase 4 — `canonical_quantise.py`

*(Renamed from the spec table's `quantise.py`: M006 — `src/vendor/barok/utility/
quantise.py` already exists; the spec table is aligned in the same commit.)*

All arithmetic on **ticks and exact Fractions**; floats only at column-write time.
The retired requantisation project's method survives re-anchored (recovered from
`d8fe888^`; its spec's measured rationales carry over).

### 4a. Offsets and the grid

- `rawOffset = onset_tick / (4·ppq)` (exact; the spec's derived definition).
- Grid recognition, coarsest-first, **onsets only**: coarse `G=3840` fits iff
  `onset_tick · 960 % ppq == 0` (since `value·3840 = tick·960/ppq`); fine `G=23040`
  iff `onset_tick · 5760 % ppq == 0`. Integer arithmetic — no epsilon.
- **Never snap**: an onset fits or it does not. `Offset = rawOffset` always (ticks
  are exact; the old build's 713,691 moved onsets were float-noise repairs of the
  old importer's arithmetic, a class that cannot exist over integer ticks).
- Per-encoding `grid_class`: `coarse` iff every onset fits 3840; `fine` iff every
  onset fits 23040 and at least one needed it; `flagged` iff any onset fits neither.
- `onsets_displaced` = the count of onsets fitting **no** grid — the notes a repair
  pass WOULD have to move. *(Erratum recorded: the SPEC §6 gloss "the corpus needed
  217,713 onsets moved" mis-attributes a duration-damage statistic — 217,713 is the
  dotted-note count in raw bach.db; the real requantisation moved 713,691 onsets.)*
- `onset_dispersion` = stdev, in whole notes, of each onset's distance to the
  nearest fine-grid point (SPEC §6's definition, grid made concrete).

### 4b. Durations (IOI method; gate detects rests only)

Quantise is **source-scoped**: every derived tNote column is a pure function of the
source's given rows, so windows never change it (phase 5 aggregates per window
afterwards). Per source, per **(track, channel)** stream, notes grouped into
same-onset chords:

- `δ` (gate shortfall) = the modal `(IOI − gate)` in ticks over consecutive pairs of
  the stream; `0` if no pair. **δ is VALID only when its mode is a non-negative unit
  fraction of a whole note covering ≥ ½ the pairs** (ruling D6). Otherwise the source
  is *irregular*: δ := 0 for arithmetic, and every branch below that consults the gate
  for its VALUE — rest, F1, F2 — is `durationDoubt = 1` regardless of how well the
  leftover notates. The fill branch is exempt: its value is the IOI, which the gate
  never touched.
- For a note with a successor onset in its stream (`ioi = next_onset − onset`,
  `gate = release_tick − onset_tick`, all ticks):
  - **fill**: `ioi − gate <= δ` → `Duration = ioi / (4·ppq)` — measured from onsets,
    never doubtful.
  - **rest**: else `Duration =` the largest notated value `<= ioi` nearest to
    `(gate + δ)`, from the notated table `{2^-k, 3·2^-k, 1/(3·2^k), 2/(3·2^k),
    4/(3·2^k)} ∩ [1/64, 2]` (double dots deliberately absent — the corpus's
    "double-dotted" values were gate artefacts). Doubtful unless the leftover
    `ioi − Duration` is itself 0 or a notated value (a notatable rest validates the
    guess).
- **Final note of its stream (no successor — closes SPEC §15's open item, from the
  recovered F1/F2 rule):**
  - **F1** — the note sounds at the **source's** final onset: `Duration =` nearest
    notated value to the **raw gate, no δ**. The gate is EVIDENCE TO BE CHECKED, not
    truth (M17: the retired "gate fills to the end" premise is refuted — 51.3% of
    finals gate exactly, 19.2% below half; the old percentiles came from the
    already-filtered clean corpus). Confident only when the model is valid **and** the
    value sits within `max(δ, 1 tick)` of the gate; doubtful otherwise, and always
    doubtful for an irregular source.
  - **F2** — the stream ends before the source does: rest rule, capped at
    `source_end_of_sound − onset` (max `onset + gate` over the source's notes).
  In a marker-windowed combined file a movement-final note is stream-interior (its
  successor is the next movement's first onset), so the ordinary rest branch covers
  it — the F rules bind only at the true end of the source.
- `durationDoubt`: NULL = not judged (stream unquantisable), 0 = exact, 1 = doubtful
  (#0203's tri-state, named). The old 2% write-budget is retired as a write gate —
  there is no fallback column to preserve — and survives as the `duration_doubt`
  quality signal (§5).

### 4c. bar / beat (segment-aware rebar; no defaulting, ever)

- The source's **effective time-signature stream**: all its `tTimeSignature` rows
  sorted by `(at_tick, track, seq)`; identical same-tick duplicates collapse; a
  same-tick conflict resolves to the **last in file order** (MIDI semantics, SPEC §7
  comment). The stream must start at or before the encoding's `tick_lo`.
- Segment accumulation (recovered rebar formula, exact fractions):
  `bar = bars_before_segment + floor(rel / bar_len) + 1`;
  `beat = 1 + (rel − bars_in·bar_len) · den` — 1-based, in denominator units
  (measured convention: d(beat)/d(Offset) = den in 98.6% of bars).
  **bar/beat are file-absolute** (anchored at the source's tick 0 — a pure function
  of given rows); a windowed encoding's movement-relative bar is a consumer
  derivation, never a stored rebase (the old `::mvt` rebasing is the SPEC §0 sin).
  **Consequence a consumer will meet: many sources carry a silent lead-in bar**, so
  their file-absolute bar N is the published bar N−1 (measured: BWV846/1's first note
  sits at tick 1920 = exactly one 4/4 bar at ppq 480, BWV772/1 at 2040, BWV1046/1 at
  960; BWV847/1 starts at tick 0 and needs no shift). This is a property of the
  encodings, not of the arithmetic — the offset is visible (`MIN(onset_tick)` per
  encoding) and correctable by any consumer that wants published numbering. Nothing
  in the build "fixes" it, because a fix would be an invention.
- **A source with no time signature at all (measured: 43 files), or whose changes
  fall off bar boundaries (beat would leave [1, 1+num)), writes NO bar/beat** —
  NULL, `metre_reliable = 0` on its encodings. The old `(4,4)` fallback is the SPEC §0
  sin and does not exist here.

### 4d. What the IOI method cannot know, permanently

A stream is one `(track, channel)` pair, which for a keyboard hand is **polyphonic**:
a sustained bass and the quavers moving above it share a stream, so the bass's IOI is
the quaver's, not the bass's value. The IOI remains the only defensible number — the
gate is not notation — but the recovered duration is then a **truncation**, and the
note's own gate says so. Two consequences, both recorded rather than hidden:

- Such a note is marked `durationDoubt = 1` (the gate materially outlasts the IOI —
  more than the articulation constant plus a 1/32). **Measured: 129,440 of 3.86M
  interior notes, 3.35%.** `durationDoubt` means exactly this: a real note whose
  recovered duration is uncertain.
- **There is no cure, and that is the ruling, not a gap.** This bullet used to read
  "the cure is phase 3: once lines are separated, the IOI is taken along the line and
  the held bass keeps its value." Phase 3 was built, and the cure was measured to be
  worse than the disease: a separator that claims only streams which never sustain
  refuses exactly the held notes this paragraph is about, and the sarabande beat-2
  agogic tell — a held note under moving parts — vanished with them (SPEC §4a, finding
  0209). So the truncation is **named, not removed**, and `durationDoubt = 0` is the
  standing recipe for any consumer that needs trustworthy length. The gait measurement
  was its first consumer; that axis was **excised 2026-07-31** (`axes.md` §3a) for
  returning no convincing separation, which changes nothing here — the flag is justified
  by the truncation it names, not by any one reader of it.

A second regime the corpus actually contains: **27 sources have a NEGATIVE modal
shortfall** — gates that outlast their IOIs, i.e. overlapping legato (BWV777's is −60
ticks at ppq 240). There the shortfall model does not hold at all, so the estimator
falls back to the raw gate rather than subtracting a negative constant, which would
shorten every duration in those sources.

## 5. Phase 5 — the quality vector

> **Superseded by the entity model.** The module this section designed,
> `encoding_quality.py`, measured per ENCODING and STORED its vector on `tEncoding` under a
> `quality_stamp`. Its successor is `movement_quality.py`: the vector is measured per
> MOVEMENT and **computed per run, never stored** (E14), so there is no stamp and nothing to
> recount. `encoding_quality.py` was deleted on 2026-07-31 (finding 0222) — it had been
> unimportable since the repoint. The formulas below are kept as the record of what each
> measure MEANS; read `movement_quality.py` for what is computed today.

Per encoding, stamped `quality_stamp`:

| column | formula |
|---|---|
| `junk_notes` | COUNT of the window's notes carrying a `tNoteJunk` row (2026-07-29: junk is a sparse RELATION, no longer a `tNote.junk_reason` column) |
| `is_junk` | `junk_notes / notes > JUNK_MAX` (0.02; SPEC §5) |
| `onsets_displaced` | §4a (off-grid onset count) |
| `duration_doubt` | COUNT(durationDoubt = 1) in window |
| `grid_class` | §4a |
| `gate_constant` | the source's gate REGIME (ruling D6, amended 2026-07-28): NULL nothing measured, **−1 irregular** — a negative modal shortfall (§4d), a non-unit-fraction mode, or a mode covering under half the pairs — 0 no shortfall, else the whole-note denominator of `δ_ticks/(4·ppq)`. Domain widened from the spec's founding `{0, 192, 480}`: a real `1920` class exists. Reporting an irregular source's MAGNITUDE (the earlier reading) would mint a tool fingerprint the source does not have, so the sentinel replaces it. **Not ranked** (§6). Per-source fact, stored per encoding, gated by SPEC §10.6. |
| `tempo_events` | COUNT of the source's tTempo rows with `tick_lo <= at_tick < tick_hi` |
| `onset_dispersion` | §4a |
| `metre_reliable` | §4c |
| `nonbinary_durations` | COUNT of recovered Durations outside `{2^-k}` — report only, never ranked (SPEC §6) |

## 6. Phase 6 — `canonical_select.py` + `selection_rules.yaml`

> **Note (2026-12-07):** the live roster, in rule order, is `operator`, `score_source`,
> `only_file`, `stated_ordinal`, `substantial`, `quantise_quality`, `named_source`,
> `path_order` (`selection_rules.yaml`; `canonical_constants.PREFERENCE_REASONS`). It writes
> `tMovement.preferred` / `preference_reason` over the `(work, ordinal)` set (ENT E14/E18);
> the list below is the July design.

The rule table is data (A003), ordered, first-match-wins per movement; every rule
names the `canonical_reason` it writes. **The roster below is the only one** — SPEC inv 3
checks each stored reason against this yaml, not against a copy in the spec, so adding a
reason is a data edit here and nowhere else. Candidates = the movement's
**non-junk** encodings (junk wins only when every encoding is junk — then none is
canonical and the movement is a derived junk report, SPEC §5).

1. `operator` — a pin in `operator_pins.yaml` (movement key → source path). Written
   by its own pass (`pin`), never recomputed (SPEC §10.5).
2. `only_encoding` — exactly one candidate.
3. `quantise_quality` — lexicographic over **count-neutral** keys (SPEC §14: no rule keys
   on note count or duration; counts enter only as ratios):
   `grid_class` rank (coarse < fine < flagged), `onsets_displaced/notes` asc,
   `duration_doubt/notes` asc, `metre_reliable` desc, `onset_dispersion` asc,
   `tempo_events/notes` desc (expression in the map, not onsets — read with
   dispersion per SPEC §6). A rule decides only if it breaks the tie.
   **`gate_constant` is deliberately absent from the ranking**: it stores a
   *denominator*, so its numeric order is the reverse of its quality order (1/480 is
   a finer shortfall than 1/192), while 0 — "no shortfall" — must outrank every
   non-zero value. One ascending integer key cannot say "0 best, then descending",
   and a key that looks sensible while ordering backwards is worse than no key. It
   stays a diagnostic and the SPEC §10.6 agreement check; the spec's "good = 0" gloss is
   honoured by reporting the column, not by mis-sorting on it.
   *(The former rule 4, `most_voices` — `voices` desc — is **gone** with the voice
   excision, SPEC §4a. It ranked on a count of inferred lines that no pass ever wrote,
   and decided 0 of 1,226 selections. The certain criterion is the actuator count
   `tracks`, rankable as a ratio like any other count key; no rule uses it today, and a
   rule nothing needs is a rule that misleads about how choices were made.)*
4. `named_source` — the descriptive-family source (it carries the human title) over
   the bwv-style one.
5. `path_order` — final deterministic fallback: lower `tSource.ID` (= lexicographic
   path, given the sorted load). Keys on identity, never on content, and writes its
   OWN reason (ruling D5) rather than borrowing `quantise_quality`, which would claim
   quality broke a tie it did not.

`canonical_stamp` records the selection derivation; a re-run under a newer version
REPORTS movements whose winner would change instead of swapping them (SPEC §6);
`--adopt` was the explicit flag that rewrote them under the new stamp.

> **The adoption flag has NO ENTRY POINT today** (finding 0222). It lived on
> `canonical_reselect.py`, which re-ran quality + selection over an EXISTING corpus; that
> tool was deleted on 2026-07-31. `canonical_build.py` also carried a `--adopt`, but it
> builds from scratch over an empty schema — `create_db` refuses an existing target and
> `create_schema` demands an empty DB — so no candidate can carry a previous `preferred`,
> the report-don't-swap branch could never fire, and the flag could never do anything. It is
> removed rather than left standing as a lie about what the operator can choose. The
> mechanism survives inside `select_preferred` and is exercised only by its tests; the D7
> ruling below is therefore **designed and implemented but currently unreachable**, and
> re-running selection over a built corpus needs a new entry point.

## 7. Additions to phase 7 (certify) this design requires

- **The exclusion roster is gated.** `source_exclusions.yaml` names the 8
  strict-unreadable files with reasons (`data_byte_out_of_range` ×5,
  `malformed_key_signature` ×3). Certify diffs the source directory against
  `tSource` ∪ exclusions: a file loaded despite exclusion, or absent from both, is a
  violation; the excluded roster itself is printed (never silent). The spec's SPEC §8.9
  loud-fail governs **unexpected** unreadables: a file not in the roster still fails
  the build. (The 8 were never in bach.db either — nothing is lost vs the old
  corpus; the roster makes the loss visible and reversible.) Since 2026-09-23 the roster
  also names the 74 played copies of BWV 1001-1012 under a third reason,
  `superseded_by_committed`: the committed root `corpus/sources/bach/` owns that music, and
  certify invariant 19 refuses any difference between those entries and the committed
  manifest's `supersedes` list. The reasons are a closed set (`canonical_inputs.EXCLUSION_REASONS`).
- **The identity roster is asserted.** `source_identity.yaml` names the sources whose
  FILENAME states the wrong catalogue work, with a reason each. The load pass applies it to
  the parsed `SourceName` before anything reads a work key, and `assert_roster_real` refuses
  the build if an entry names a file absent from the source directory or a work absent from
  the catalogue — a statement that has silently stopped applying would send the file back to
  the filename's wrong answer with no line anywhere saying so. Every re-pointing is printed
  on the identity channel. It is an AUTHORED roster and never an inference: nothing matches
  a title against the catalogue. One entry today, the BWV 1087 canons (finding 0275).
- **Reports** (legal states, all counts printed, gated non-zero by the SPEC §11 accept
  fixture): unidentified sources, unsegmented sources, unassigned notes (outside
  every window), catalogue ambiguities (versioned/colliding/letter-fold matches),
  surplus catalogue rows, stale stamps, would-change selection winners.
- SPEC inv 10 (determinism) samples deterministically: every tSource with
  `ID % 50 == 1` is re-read and its given columns compared row-for-row.

## 7a. Operator rulings of 2026-07-28 (this design amended to match)

Two population designs were written in parallel (this one and
`canonical_population_design.md`, merged to master @98a7e6f, whose D1–D11 are
operator-ruled). The operator reconciled them the same day, and that design is now
**superseded and archived** (`docs/archive/`) — so this section is the surviving home of
its rulings. **Adopted from the ruled design, and now implemented here:**

- **D1** — foreign sources are identified under their own catalogues (`Wq`, `H`, `F`,
  `BWV Anh`), so "JSB only" is a query over `tWork.catalog`, never a deletion (the SPEC §4
  lesson). §1b is extended: the last foreign token outside parens and TIGHT ranges
  wins; a trailing `No.N` joins the work key only when the filename claims no ordinal
  of its own (without it the twelve W.F. Bach polonaises share one key and merge).
- **D2** — a key whose catalogue rows are all *versions* gets a **family** `tWork`
  (`variant ''`, `catalog_row` NULL, title carried, key/scoring/date NULL). Picking a
  version would be defaulting; §1a's "first row wins" now applies only to true
  collisions.
- **D5** — `path_order` joins the reason roster (§6 rule 6) and the deterministic
  terminus writes it rather than borrowing `quantise_quality`.
- **D6** — `gate_constant` is a regime, not a magnitude: NULL nothing measured, **−1
  irregular**, 0 no shortfall, else the whole-note denominator. A δ is *valid* only
  when its mode is a non-negative unit fraction covering ≥ ½ the pairs; otherwise
  δ := 0 for arithmetic **and every gate-consulting branch (rest, F1, F2) is
  `durationDoubt = 1`** — a constant the model calls meaningless may never mint
  confidence (§4b amended).
- **D11** — certify gates that every `tMovement` carries the segmentation pass's
  stamp, which is what vouches for the windows beneath it. No schema change; no
  `segment_stamp` column (§7 amended).
- **M17** — the F1 premise "the gate fills to the end" is **refuted** on the sources
  (51.3% exactly 1.0, 19.2% below half; the old figure came from the already-filtered
  clean corpus). F1 now treats the gate as evidence to be checked: confident only when
  the model is valid and the nearest notated value sits within max(δ, 1 tick) of the
  gate (§4b amended).
- **Movement labels live on FOUR meta channels** — `marker`, `cue`, `lyric`, `text` —
  not one; §2d's search is widened, the kinds are data (`label_kinds`), and a declared
  cap (`max_label_windows`) refuses the per-syllable lyric channel as a movement list.

**Carried over from the archived design, so no ruling is lost with it.** These five were
ruled against that design's machinery; what binds here is the ruling, not its wording:

- **D3 — sub-movement letters** (48 files: `7a.`/`7b.` cantata and Mass parts). RULED:
  residue in v1; a `sub` column on `tMovement` — a spec change — is the sanctioned path
  when the vocal repertoire matters. Composite-ordinal encoding is rejected: it bends the
  catalogue-position ordinal ruling (SPEC §10.4). Today those files land in the
  unsegmented report.
- **D4 — the unloadable files.** RULED: the strict line stands — loud failure, no
  clamp-read path. Implemented as the gated `source_exclusions.yaml` roster of 8 (§7):
  the cost is encodings, not movements, except the only complete BWV809 source, which the
  roster names.
- **D7 — selection staleness UX.** RULED: re-runs report-only, adoption explicit, pins
  untouchable by either. Implemented as `--adopt` (§6).
- **D8 — founding constants are data, operator-tunable without re-ruling the design.**
  The specific values blessed then belonged to the archived design's modules; the binding
  half is the principle, and this design honours it — thresholds live in
  `canonical_constants.py` and the yaml rule files, never inline at a use site.
- **D9 — operator pins.** RULED: the mechanism is sanctioned; the residue report emits
  ready-to-edit `operator_pins.yaml` stanzas, and the operator fills them or leaves a
  source parked. No pin values were ruled, and none exists today (see §8a for the one
  state a pin may not express).

**Deviation the operator accepted (D10).** The ruled design *withholds* `Duration`
for any encoding whose doubtful share exceeds 2% (~35–50% of encodings). This corpus
**writes the IOI durations and flags them** (`durationDoubt = 1`) instead. The reason
is SPEC §1.1 — *clean is a named selection, not a smaller copy*: refusal deletes the
measurement, and a fork drawn at column level is still a fork. The obligation that
comes with the deviation is visibility, and it is discharged three ways:
`vMovement` exposes `duration_doubt`, `duration_doubt_ratio` and
`duration_over_budget`; certify **names** every over-budget encoding in its report;
and `vMovementStrict` / `vNoteStrict` serve the ruled withholding semantics as a
query. The residual risk is stated plainly: a consumer that ignores the column, the
report and both views gets fabricated durations for sustained textures — which
refusal, and only refusal, would make impossible.

**Each view withholds at its own level (amended 2026-07-29).** `vNoteStrict` first
withheld a note's `Duration` whenever its ENCODING's aggregate doubt exceeded the
budget, which was wrong in both directions at once: it withheld **703,233** durations
the corpus itself stamps `durationDoubt = 0`, and served **8,193** it stamps `1`.
Aggregate and per-note are different questions, and answering the second with the
first made the stamped flag dead weight. `vNoteStrict` now withholds exactly the
flagged notes (444,904, 21.2%) and carries `duration_over_budget` as a column;
`vMovementStrict` still selects whole movements on that flag, because the movement is
the unit there. The doubly-strict reading is therefore a WHERE clause rather than a
third view: `Duration IS NOT NULL AND duration_over_budget = 0` (953,007 notes).

## 8. Spec errata this design corrected (all landed in SPEC)

1. SPEC §8 phase table: `quantise.py` → `canonical_quantise.py` (M006 collision with
   `src/vendor/barok/utility/quantise.py`).
2. SPEC §6 gloss: "217,713 onsets moved" → that number is the raw corpus's dotted-note
   (duration-damage) count; the requantisation build moved 713,691 onsets. The
   column's meaning under integer ticks is the off-grid count (§4a above).
3. `gate_constant` domain: founding values 0/192/480 joined by the measured 1920
   class; the column stores the regime, not a magnitude. SPEC no longer carries a second
   definition of it at all — §5 above is the only one.
4. SPEC §9: "only 248 rows are movement rows" → 271 measured (the caveat's force is
   unchanged: movement rows cover 142 works, none of the ones needing splitting).

*(Erratum 3 is the shape the ownership rule now enforces generally: where SPEC and this
document both described a column, SPEC's copy was removed rather than re-synchronised.)*

## 8a. A tension the operator may want to settle

**An operator pin cannot name a junk encoding.** Spec SPEC §10.3 makes the non-junk gate
unconditional ("the canonical is non-junk whenever the movement has any non-junk
encoding"), while SPEC §6 makes `operator` pins immune to recomputation. The two collide
for one state: "that encoding is noisy, use it anyway" — a judgement an operator might
legitimately want to make, e.g. when the only well-typeset encoding of a movement
happens to carry timpani on channel 9 (the measured percussion caveat, 5 works).

Resolved for now **in favour of the spec, not of convenience**: `canonical_select`
refuses such a pin at the pin site, naming the conflict, rather than producing a build
that dies in certify or quietly weakening the gate. Changing this is a spec change
(SPEC §10.3), so it belongs to the operator, not to the implementation. Escalation: raise
it when a real movement needs it; today no pin exists.

## 9. Deferred (each with its escalation home — D014)

- ~~Phase 3 voice separation~~ — **not deferred: EXCISED** 2026-07-29 (§3 above, SPEC
  §4a, finding 0209). Listed here only so its absence from this roster is not read as an
  oversight. It is not waiting on anything; reopening it needs a measurement showing
  lines beat streams for a named axis, not a queue slot.
- Silence-gap windowing of combined files — revisit when a movement exists ONLY
  inside a gap-only combined file (none does today; the 94 all have split siblings).
- Word-ordinal patterns beyond the three declared — extend `movement_rules.yaml`
  when a work needs it; unresolved files are reported, not lost.
- Operator alias rows for the 4 movement-only BWVs (541/545/706/897) and the
  `957v`/`1074i` letter-folds — operator data, not inference.
- The 8 excluded sources — recoverable by deliberate file repair (a distinct,
  operator-sanctioned act; never a silent `clip=True`).
