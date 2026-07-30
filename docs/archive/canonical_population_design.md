> **SUPERSEDED — archived 2026-07-28. Do not build from this document.**
>
> Two population designs were written in parallel on 2026-07-28. This one was merged to
> `master` @98a7e6f as design-only; the other, `docs/Tier3_Design/canonical_corpus_population.md`,
> was implemented — loader, phases 1–6, certify green over 1,884 sources — and is the live
> companion to `canonical_corpus_spec.md`. The operator reconciled them the same day.
>
> **The operator rulings D1–D11 survive**: they are restated, with what each one binds in
> the built pipeline, in the live document's §7a — including the one deviation the operator
> accepted (D10: durations are written and flagged rather than withheld). Read them there,
> not here.
>
> Kept for provenance: this is where the measured source sweep (M1–M22) and the D1–D11
> dialogue were first written down. Nothing in it is authoritative any more, and its
> section numbers are cited by nothing that still runs.

---

# Canonical Corpus — Population Design (phases 1–6)

*Companion to `canonical_corpus_spec.md` (revised 2026-07-28, merged @29057ab), which
fully specifies phase 0 (loader) and phase 7 (certify) and owns the schema. This
document designs the six phases between them — `work_identify`, `movement_segment`,
`voice_separate`, `quantise`, `encoding_quality`, `canonical_select` — over the spec's
§8 table. Design only; nothing here is built.*

*Ground truth throughout is the source MIDI at `E:\Music\midi\Bach`, measured in full
on 2026-07-28 (seven-agent sweep, every number below from that run unless marked
inherited). `bach.db` was not opened — it is retired read-only provenance.*

---

## 0. Ground truth — measured 2026-07-28

### 0.1 Predictions vs measurements (way_of_working)

Predictions were stated before the sweep ran. Outcome:

| prediction | measured | verdict |
|---|---|---|
| ≥94% of files carry a BWV token; ~100 don't | 1,793/1,892 = 94.8%; 99 without | held |
| a terse `bwvNNNN_NN` family exists beside the verbose one | 732 terse / 1,061 verbose-or-titled | held |
| markers at tick>0 rare, <10% of files | 69 files (3.7%); ~35 heading-like | held |
| genuinely multi-movement files: tens, not hundreds | ~30 containers + combos identified | held |
| most files carry exactly one time-signature event | 1,478/1,892 (78%) | held |
| same-tick metre conflicts far rarer than tempo's 40% | 24 files vs 752 | held |
| gate shortfall a small per-file constant | true for 1,308 files; **19.3% have no stable constant** | partly overturned |
| catalogue movement rows land in 248–271 | **271 exactly; the spec's 248 matches nothing** | spec figure wrong — §13 |

### 0.2 The facts that shape the design

Numbered for citation from the phase sections. **M** = measured this sweep.

- **M1** The folder is flat: 1,892 `.mid` files, no subdirectories, nothing else.
- **M2** BWV tokens: 1,793 files carry ≥1. The corpus glues `BWV` to the title with an
  underscore in 650 files (`..._BWV662.mid`), so a `\b`-anchored regex sees only 1,143
  — the token boundary must be *letters-only lookaround*, never `\b`.
- **M3** Naming families: terse `bwvNNNN[x][_MM]` 732 (544 with `_MM`, 125 whole-file,
  48 `bwvNNNx` where the **letter is a movement index** — English Suites 806–811 —
  11 `bwvNNNNx_MM` + 4 `bwvNNNNx` where the **letter is a catalogue variant**);
  verbose `Work, BWVrange - No.N in K, BWVnnn` 217; verbose one-token 628;
  `Title_BWVnnn` 216; no-BWV 99 (50 Anh/App, 13 CPE `Wq`/`H.`, 4 WF `F.`, 27
  digits-without-catalogue — of which 12 J.C. `bach-jc_*`, 11 J.C. `Op./CW`,
  1 Beethoven ringer, and **3 unclassified** — plus 5 with no number at all).
  The expected unidentified population before D1 is therefore **9 files**
  (5 no-number + 1 Beethoven + 3 unclassified digits), a class definition, not a
  closed roster — the gated report carries the exact count.
- **M4** Real range tokens are always written hyphen-tight (`BWV772-786`). A
  space-tolerant range regex misfires on 483 files where ` - N.` after the BWV is the
  movement separator.
- **M5** The rightmost-BWV rule is broken by cross-reference parentheticals:
  `Suite for Lute in G_BWV995 (arr. of Cello Suite, BWV1011).mid` → rightmost 1011,
  wrong. Stripping `(...)` spans **first** fixes the parenthetical class while
  preserving the range+specific case (`...BWV772-786 - No.10 in G, BWV781` → 781).
  It does not reduce every multi-token file to one token — `Canzona in D_BWV588 -
  Canzona in D- BWV588b (Manualiter version)` keeps 588 and 588b outside the parens
  and is resolved by rightmost-after-strip (588b); that shape is its own fixture.
  The post-strip token count was not exhaustively verified over all 40 two-specific
  files; the rule's fixtures, not this bullet, carry the claim.
- **M6** Movement tokens appear on 1,579 files (83.5%): ` - N.Title` 724, trailing
  `_NN` 555, `Variation N` 31, sub-movement ` - Na.` 48, terse movement letters 52.
  ` - No.N` (42 files) is the **work index within a set, never a movement ordinal**
  (`8 Keyboard Fugues_F.31 - No.8 in F-`).
- **M7** A movement token does **not** guarantee single-movement content: the BWV565
  `- 1.Toccata` file holds the entire work (3,784 notes / 155.8 wholes vs the
  whole-work container's 4,143 / 142.6; only 660 notes in the first 30 wholes).
- **M8** Silence gaps are weak boundary evidence. Only 25 files have any internal
  silence ≥ 2 wholes; confirmed containers join movements attacca: the Goldberg
  container (46 movements) has **zero** gaps ≥ 1 whole; the complete Sinfonias file
  (15 works) has zero ≥ 2 wholes; BWV565's container has **no gap at the real seam and
  false gaps (fermata rests) inside the toccata**.
- **M9** Movement labels arrive on four meta channels: `marker` (WTC1 book `prae N`/
  `fuga N`; Goldberg `Variatio N`; Sinfonias `n°N … BWV 788` — the marker text carries
  the **work id**), `cue_marker` (BWV995: Allemande/Courante/…), `lyrics` (BWV1007:
  Allemande@44w … Gigue@272w), and once `text` (`Largo`, Magnificat in C). Only ~35
  files carry heading-like tick>0 evidence at all.
- **M10** Marker labels are human-typed and defective: WTC1 has prelude 6 mislabelled
  `prae 5` (a duplicate), no `prae 24`, case flips (`FUGA2`), inconsistent spacing.
  One pathological file (Brandenburg 1, mvt 4) carries 20,483 markers (`Menuetto`
  repeated ~20,469×) — 97% of all marker events in the corpus.
- **M11** Mid-file time-signature changes: 294 files, of which only 189 are
  substantive; 105 change only to/from partial-bar pickup signatures (1/4, 1/16,
  15/16, 5/8 — upbeat and repeat-bar encodings inside a single movement). Substantive
  interior changes also occur **within** one movement (BWV1067 Ouverture's slow-fast-
  slow 3/4 sections; Goldberg Var 16's own 3/8 midpoint). A TS-change-equals-boundary
  rule shreds single movements.
- **M12** 43 files carry **zero** time-signature events (including the Italian
  Concerto container, which also has zero key signatures and zero text: its two 2.4–
  2.7-whole gaps are the *only* evidence for its three movements — and movement 1
  exists nowhere else in the corpus). 383 files carry zero key signatures. Every
  parsed file has ≥1 `set_tempo` (the 0-tempo bucket is empty).
- **M13** Same-tick conflicting time signatures: 24 files, **all at tick 0** — either
  different tracks disagreeing, or (Goldberg fmt0/ppq1440 family) two contradictory
  values in the *same* track at tick 0 (Var 27: 4/4 and 6/8). Same-tick conflicting
  `set_tempo`: 752 files = 39.81% — the spec's figure confirmed exactly.
- **M14** Headers: 15 distinct ppq values (480 in 865 files; oddballs 16 and 16,384);
  formats 118×0 / 1,774×1 / 0×2; **zero SMPTE files**; zero ntrks mismatches; 13 files
  with 1–90 bytes of trailing junk after the last MTrk (harmless to mido). The
  37-chunk sequencer template covers 669 files (35.4% — modal, not a majority);
  corpus-wide 76.1% of chunks are meta-only (the spec's 92% was a template-file
  sample).
- **M15** 3 files fail mido outright (2× key-signature mode byte 255, 1× truncation:
  `English Suite No.4 in F_BWV809.mid`) and 5 more parse only with `clip=True`
  (a data byte >127) — including the only **fmt0/ppq1440-family** encodings of
  Goldberg Var 6 and standalone Var 25 (terse siblings `bwv0988_06`/`_25` and the
  whole-work container also carry those movements; the strict line loses encodings,
  not movements).
- **M16** Gate shortfall (modal `IOI − gate` per file): 610 files at exactly 0,
  610 at 1/192 whole, 88 at 1/480, 581 at ~82 other values, 26 with a *negative* mode
  (modal legato). Modal share median 0.81, but 365 files (19.3%) have the mode
  covering <50% of pairs — a per-source constant is a good model for the 0/192/480
  populations (mean share 0.80–0.88) and meaningless for the tail.
- **M17** The retired requantisation spec's final-note premise ("gate fills to the end,
  1.0000 at p05–p95") is **refuted on the sources**: gate/(span to end of track) has
  p05 = 0.018; only 51.3% of stream-final notes sit exactly at 1.0, 19.2% below 0.5 —
  tracks are routinely padded with silence before `end_of_track`. (The old figure was
  measured on the already-filtered clean corpus.)
- **M18** Within-(track,channel) staggered overlap (a different pitch sounding across
  another note's onset, same stream): per-file share median 1.2%, but p75 = 12.6% and
  **521 files (27.6%) exceed 10%**; sustained keyboard/organ textures run 92–99.9%.
  A stream is frequently not a line. Same-onset chord share is separate (median 1.7%).
- **M19** Zero-duration notes (13,671), orphan note-offs (18,295) and re-onset
  truncations (17,984) are one phenomenon, co-located file-for-file (304 of 310
  zero-dur files also have orphans): same-tick `note_off`-after-`note_on` ordering at
  repeated-note boundaries. Genuine hanging notes: 14 in 8 files by the
  gate-census definition; a second agent counted 88 dangling note_ons in 26 files
  under a different per-file accounting — the two definitions were not reconciled,
  so the design treats "hanging is rare" as order-of-tens, not a pinned constant
  (the hanging ⇒ doubt rule of §5.2 is unaffected either way).
- **M20** Catalogue (`bach_catalogue.md`): body = 1,901 rows = 1,379 work / 271
  movement / 251 section; the file's own header (1,917/267 sections) counts each
  table's header line as a row. 26 distinct BWV-key shapes. Lowercase letter suffix =
  variant on *work* rows (`846a`); UPPERCASE Roman suffix = oratorio/mass *part* on
  section rows (`248I`) — same shape, different semantics. `II 147` is an Anh
  musical-clock ordinal, not BWV 147. BWV 541, 706, 897 and 145 have **no work row**
  (movement rows only; 6+ corpus files key to them). Zero file BWVs are absent from
  the catalogue. None of the nine split-target works (825, 1007, 1067, 846, 147,
  1080, 971, 988, 1046) has usable per-movement rows — 846/1 and 988/1 are
  Anna-Magdalena cross-references, not movement listings.
- **M21** Duplicate structure is heterogeneous: same movement in both families
  (BWV806 ×2 complete), same work at several granularities (BWV846 at four: split
  P/F files, combined P&F file with a 1.12w seam gap, the 48-movement book container,
  plus a *byte-identical* pair of BWV846a files under two filename spellings), and
  paired dances inside one movement file (`4.Bourree 1 and 2`). BWV825's container is
  under-segmented by every channel at once (3 gaps → 4 segments for 6–7 movements, no
  markers, no KS): Allemande, Sarabande and Menuet II exist **only** inside
  multi-movement files.
- **M22** Filename hygiene: 38 files carry mojibake (`š` for `Ü`), 105 are non-ASCII,
  the AMN prefix exists in 4 spellings, `BWV App.` appears as a variant of
  `BWV Anh.`, and minor keys are written as a trailing dash (`in F-`).

### 0.3 The five design consequences

1. **The filename is the primary boundary authority** — but its usable coverage is
   the ordinal-bearing shapes §1.1 actually consumes (` - N.Title`, `_NN`,
   `Variation N`, ` - Na.`, movement letters: ~1,410 files, ~74.5%), not M6's 83.5%
   any-token aggregate, which includes tempo words and ` - No.N` work indices the
   grammar refuses. Markers cover ~2%. And it is fallible (M7), so every filename
   claim gets a corroboration check and a gated disagreement report, never blind
   trust.
2. **Gaps and metre changes corroborate; they never authorise** (M8, M11). The schema
   already enforces this: `boundary_authority` has no `gap` value.
3. **Label-bearing meta events must be read from all four channels** (M9), matched
   fuzzily with a completeness check (M10), through a grammar that is data (A003).
4. **Duration recovery cannot assume a stream is a line** (M18). Rather than invent a
   second threshold, polyphony-within-stream feeds the existing 2% doubt budget: a
   note whose duration cannot be read from its IOI is *doubtful*, and encodings
   dominated by such notes fail the budget and get no durations.
5. **The final-note rule is restated with doubt semantics** (M17): the raw gate is the
   only evidence, it is checked against the file's own articulation constant, and an
   unverifiable final is doubtful — never silently trusted.

---

## 1. Shared machinery

Modules shared by phases 1–2 (and 6), under `src/corpus/tools/canonical/identify/`.
Everything here is pure (A008): filename/catalogue in, claims out; no DB access.

### 1.1 Token grammar (`tokens.py`)

Declarative, ordered, and measured (M2–M6). All matching is case-insensitive except
where stated.

1. **Strip parenthetical spans first** (M5). Tokens inside `(...)` are cross-references
   and attributions, never the file's own identity. Reject fixture: the BWV995 file
   must identify as 995, not 1011.
2. **Range token**: `BWV(\d+)-(\d+)` hyphen-tight only (M4). Denotes collection
   context, never the work.
3. **Specific token**: `BWV[ .]?(\d{1,4})([a-z]|[A-Z])?` with letters-only lookaround
   (M2; `_BWV662` must match, `II 147`-style Anh ordinals must not — the catalogue
   side, §1.2, is where `II 147` arises). The **rightmost** specific token after
   paren-stripping is the work claim.
4. **Anh token**: `BWV[ ]?(Anh|App)\.?[ ]?(\d+)` (M3, M22 — `App.` is a measured
   spelling of `Anh.`). Anh has its own **range shape with a truncated second
   number**: the AMN prefix `BWV Anh.113-32` means Anh 113–1**32** (the second
   number completes from the first's prefix) and is collection context; the
   **rightmost** specific Anh token is the piece (`... - 2.Menuet in G, BWV
   Anh.114` → Anh 114). Fixtures both ways.
5. **Foreign catalogues**: `Wq\.?\s?\d+`, `H\.\s?\d+`, `F\.\s?\d+`, `bach-jc`,
   J.C. `Op./CW` shapes (M3). These identify a non-BWV catalogue, not junk. When a
   file carries both a `Wq` and an `H.` token (`18 Probestücke_Wq.63 ... No.6 in F,
   H.75 - 1.Allegro`), the `H.` token wins: Wq numbers the *set*, H the *piece* —
   a data rule with its own fixture.
6. **Terse family**: `^bwv(\d{3,4})([a-z])?(?:_(\d{2}))?\.mid$`. Disambiguation is the
   measured zero-padding convention (M3): a **3-digit** number + letter is a movement
   letter (`bwv806a` = English Suite 1, movement 1); a **4-digit** number + letter is
   a catalogue variant (`bwv0818a_01` = BWV 818a, movement 1). Reject fixtures both
   ways. This convention is corpus-observed, not universal — it lives in the grammar
   data with its own confidence, not in code.
7. **Movement tokens** (verbose family): ` - (\d+)([a-z])?\.` (M6). ` - No.N` is
   explicitly **not** a movement token (M6). `Variation N`, `Aria`, `Aria da capo` are
   movement *labels* resolved through the movement map (§1.3). Title words
   (`Prelude`, `Fugue`, `Allemande`…) are labels, not ordinals.
8. **Multi-token enumerations**: a basename listing k movement tokens separated by
   `;` (` - 1.Praeludium; 6.Gigue`) claims k movements with the listed ordinals
   (gaps legal — here 1 and 6).

### 1.2 Catalogue reader (`catalogue.py`)

Parses `docs/Tier6_Reference/bach_catalogue.md` body rows (never its Coverage header —
M20, §13). Key-shape grammar per M20's 26 shapes; the ones the join consumes:

| shape | semantics | tWork mapping |
|---|---|---|
| `846` (plain int, work) | work | catalog_number `846`, variant `''` |
| `4.2` (dotted, work) | versioned work | catalog_number `4`, variant `.2` |
| `846a` lowercase on work row | variant work | catalog_number `846a`, variant `''` |
| `248I` UPPERCASE on section row | oratorio/mass part | **never a variant** — section, not joined to tWork |
| `2/6` (slash, movement) | movement of work 2 | movement metadata for work 2 |
| `28/2a`, `872a/1`, `30.2/6` | combined shapes | parsed, reported; not load-bearing in v1 |
| multi-token, ranges, `deest`, `—` | oddballs | parsed defensively, reported, skipped |

Hazards, each with a reject fixture: `II 147` must not join to BWV 147 (M20);
`248I` must not be read as variant `I` of 248; a BWV whose catalogue presence is
movement-rows-only (541, 706, 897, 145) must still yield a work (§2.3).

### 1.3 Movement maps (`data/movement_maps.yaml`) — A003

Label→catalogue-position translations that are stable community knowledge, as data:

- **Variation works** (M6): `Aria` → 1, `Variation N` / `Variatio N` / terse `_MM`
  → N+1, `Aria da capo` → 32 for BWV988 (the map pins the full enumeration: Aria,
  30 variations, Aria da capo; likewise BWV989: Aria + 10). The +1 shift is
  **map-driven only** — it fires because the work has a map entry (988, 989),
  never because a `_00` sibling happens to exist in the corpus: a set-inferred
  shift would renumber every ordinal the day a `_00` file lands or leaves, exactly
  the identity instability inv 4 forbids. `bwv0525_01` (no map entry) keeps
  ordinal 1. Fixture: a `_MM` file of an unmapped work is never shifted, with or
  without a `_00` sibling present.
- **Prelude & Fugue pairs**: `Prelude|Praeludium|Toccata|Fantasia|Passacaglia` → 1,
  `Fugue|Fuga` → 2, for two-movement works identified as P&F/T&F/F&F by title.
- **Terse movement letters**: `a`..`j` → 1..10 for the 806–811 shape (M3).
- **Marker grammars** (M9): `n°(\d+) .* BWV ?(\d+)` (work id in the marker),
  `prae ?(\d+)` / `fuga ?(\d+)` (WTC pairing: work = 845+N, ordinal 1/2),
  `Variatio (\d+)`, `CONTRAPUNCTUS (\d+)`, dance-title words for suite containers
  (marker, cue_marker **and lyrics** channels — M9).

Every map entry names the works it applies to. An unmapped label is an unresolved
label — reported, never guessed. Every data file under `data/` (movement maps,
marker grammars, confidence table, pins, selection rules) carries a `version:`
field, and each phase's `tDerivation.version` incorporates the versions of the
data files it consumed — a grammar edit is a new derivation, detectable as
staleness (inv 5), never a silent re-meaning.

### 1.4 Effective metre reading (`quantise/metre.py`) — binding statement

The spec (§7) stores every time-signature event keyed `(track, seq)` and leaves the
effective reading to the population design. Statement, falsifiable:

> The **effective time signature at tick T of source S** is the `(num, den)` of the
> row r ∈ tTimeSignature(S) maximising the triple `(at_tick, track_number, seq)`
> under the constraint `r.at_tick ≤ T`, where `track_number` is the row's chunk index
> (`tTrack.number`). If no such row exists, there is **no effective metre at T** —
> bar/beat are NULL there, never defaulted (M12: 43 files have no metre at all).

This is MIDI last-in-file-order-wins semantics made total: within one chunk, later
`seq` wins; across chunks at the same tick, the later chunk wins (format-1 chunk
order is the file order — M13's tick-0 conflicts resolve to the highest
`(track_number, seq)`). Two conforming implementations must agree on every fixture:
same-tick same-track conflict (**synthetic** — modelled on Goldberg Var 27's 4/4
and 6/8 at tick 0, whose real file-order was not captured by the sweep and must
not be asserted), same-tick cross-track conflict, and the no-metre file (bar stays
NULL, the 4/4 default of the old loader being S0's named defect).

The **metre segmentation** of a source is the sequence of effective values over
[0, source end). Bar arithmetic, stated inline (not by pointer to retired code):
**each segment begins a new bar at its `at_tick`** (a mid-bar signature change
closes the previous bar short — the MIDI convention, and what the measured pickup
encodings M11 mean); within a segment, bars advance every `num·(4/den)·ppq` ticks;
bars exist **only where a segment governs** — ticks before the first
time-signature event have bar/beat NULL. An encoding's local bar 1 is the bar
containing the first governed tick ≥ `tick_lo` (`bar := global − that bar + 1`);
`beat` is 1-based position within the bar in denominator units. Pickup-signature
flicker (M11) is *content*, not noise: bars follow whatever the file declares, and
`metre_reliable` (§6) records the doubt.

### 1.5 Notated-value recognition (`quantise/rational.py`)

Ported from the retired `bach_clean/rational.py` (the D1 recognition core survives
the fork's retirement): stdlib-only, policy numbers passed as arguments, pure
`value → Fraction | None`. Grids: coarse 3840 = 2⁸·3·5, fine 23040 = 2⁹·3²·5,
admitted residual denominators {1, 3, 5}. On the new corpus the input is an exact
rational already — `onset_tick / (4·ppq)` — so recognition is denominator
classification, not float rescue. Consequence, stated by the divisibility
arithmetic (corrected after review — the first draft's "121 files" was wrong):
at any ppq dividing 960 every tick lies on the coarse grid, which covers 1,478
files (16/48/96/120/192/240/480/960). The ppq values **not** dividing 960 are 256,
360, 384, 600, 1024, 1440, 16384 (~412 files): at 360, 384 and 1440 every tick
still lies on the fine grid (4·ppq divides 23040), so those discriminate
coarse-vs-fine only; ticks can miss **both** grids — `flagged` reachable — only at
256, 600, 1024 and 16384 (111 files). A low-ppq file *carries* no off-grid
information, and its `grid_class` says what the encoding presents, not what the
performance was. Fixture: a ppq-384 odd-tick onset classifies `fine`, not `coarse`
and not `flagged`.

### 1.6 Confidence as data (`data/confidence.yaml`) — A003

`boundary_confidence` and `tVoice.confidence` values come from a named table, not
inline literals. Founding values (§12 D8 — arbitrary-but-declared, operator-tunable):

| path | confidence |
|---|---|
| operator pin | 1.00 |
| filename single-token, corroboration clean | 0.90 |
| terse `_MM` / movement letter, corroboration clean | 0.90 |
| filename multi-token enumeration, cuts unambiguous | 0.85 |
| marker/cue/lyric enumeration, labels complete + consistent, work id in label | 0.85 |
| marker/cue/lyric enumeration, labels complete + consistent | 0.80 |
| P&F compound title, unique seam | 0.80 |
| catalogue-single presumption | 0.70 |
| any path with a corroboration contradiction | value − 0.30, floored at 0.10, and reported |

---

## 2. Phase 1 — `work_identify`

**Writes** `tWork` (nothing else). **Reads** `tSource.path` + the catalogue.
Identification itself — source → set of work claims — is a pure function in
`identify/` that phase 2 re-invokes; it is *recomputed, not stored* (it is cheap,
deterministic, and A007-single-homed; persisting a per-source verdict would need a
schema table the spec does not have).

### 2.1 Rules (ordered, declarative)

1. Parse the basename per §1.1. The rightmost specific token after paren-stripping is
   the **work claim** (M5). Letter suffix per the terse/verbose conventions (M3).
2. A range token with no specific token (2 files: the complete Sinfonias, the WTC I
   book) claims the **work set** of the range — a multi-work container. No single
   tWork is minted for the range; phase 2's marker path assigns segments to member
   works, and each member work is minted on demand.
3. No BWV token: try Anh, then foreign catalogues (M3). `BWV Anh` items mint
   `catalog='BWV Anh'`; CPE `Wq`/`H.`, WF `F.`, J.C. shapes mint their own catalog
   values (**D1, ruled 2026-07-28**) — "JSB-only" is a query over `catalog`, never
   a load-time kill. Nothing is deleted and the count is reported.
4. Catalogue join, on the claim's integer + letter:
   - exactly one work row → `tWork` from it (`catalog_row` = its line).
   - multiple variant rows (`147.1`/`147.2`, `1080.1`/`1080.2`) and no discriminator
     in the filename → mint the **family-level work**: `catalog_number` = the
     integer, `variant = ''`, `catalog_row` NULL. Title: the version-qualifier-
     stripped stem **only if it is identical across all the variant rows**, else
     `''` — a first-row pick would be the first-wins pattern the spec names as a
     defect (§4a). The ambiguity is reported (§9), never resolved by default (D2,
     §12). `catalog_row IS NULL` is not overloaded: a family-level BWV work has
     `catalog = 'BWV'`, a foreign work has its own catalog value — the `catalog`
     column disambiguates the two NULL populations.
   - movement-rows-only BWVs — the **measured population is 541, 706, 897** (M20;
     the 6 corpus files) → mint tWork from the movement rows: title from the
     **lowest-numbered movement row** (stated, deterministic), `catalog_row` =
     that line. Reported. BWV 145 also lacks a work row but its shapes
     (`145/1–5`, `145/a`) are §1.2 oddballs and **no corpus file keys to it** —
     if one ever appears it lands in the oddball report, not this mint path.
   - no catalogue row at all: **measured impossible for BWV integers** (M20: zero
     absent), so reaching this branch for a BWV claim is an assertion failure, not a
     fallback. Foreign-catalogue claims mint works without a `catalog_row`.
5. A source with no claim at all (5 files with no number, the Beethoven ringer —
   which carries no BWV and identifies to nothing) is **unidentified: legal,
   reported** (spec inv 2). No work is invented.

`tWork` rows are minted only for works with ≥1 identifying source — the DB describes
the corpus, not the catalogue; catalogue-coverage gaps are a report, not rows.

### 2.2 Reject fixtures (E007)

- BWV995/1011 cross-reference → 995 (M5); BWV588/588b two-tokens-outside-parens →
  588b by rightmost-after-strip (M5).
- `...BWV772-786 - No.10 in G, BWV781` → 781, not 772, not 786.
- A range-only file (`3_Part Inventions ... BWV787-801.mid`) → the work **set**,
  no tWork minted for the range itself.
- `bwv806a` → work 806 (movement letter), `bwv0818a_01` → work 818a (variant) (M3).
- `BWV App.121` parsed as Anh 121 (M22); `BWV Anh.113-32` prefix read as the range
  Anh 113–132, the rightmost specific Anh token winning.
- A `Wq` + `H.` file → identified by the `H.` token.
- A variant-ambiguous integer (147) → family-level tWork, `variant ''`, ambiguity
  in the report.
- `II 147` catalogue row joined to nothing (M20).
- ` - No.8` not parsed as a movement ordinal (M6).
- A BWV-integer claim absent from the catalogue → loud failure (M20 says it cannot
  happen; if it ever does, the catalogue changed and the build must say so).
- Unidentified source present → phase completes, count non-zero in the report
  (the gated-report accept fixture).

---

## 3. Phase 2 — `movement_segment`

**Writes** `tMovement` and `tEncoding` windows (`voices` stays NULL; `tracks`,
`notes` counted per window; quality columns stay NULL for phase 5). **Reads**
tSource/tTrack/tNote/tEvent (+ tTimeSignature and tKeySignature for corroboration
only), the §1 grammar, and `data/operator_pins.yaml`.

This phase carries the project's risk (M7–M12, M21). Its stance: **an encoding
window exists only where an authority names it. Corroborating signals (gaps, metre
changes, note clustering) place and check edges; they never create movements.**
`boundary_authority` ∈ {filename, midi_marker, catalogue, operator} — the schema
itself has no `gap` value, and this design adds none.

### 3.1 The evidence model

Per source, three independent layers are computed (pure, in
`movement_segment/evidence.py`):

- **Claims** — from the filename (§1.1 rules 6–8) and from label events: a label is
  an event of `tEvent` kind `marker`, `cue`, `lyric` or `text` whose text **matches
  a §1.3 marker-grammar pattern** — grammar match is the whole definition; there is
  no separate "heading-like" judgement. Labels at any tick are enumeration members
  (the Goldberg `Aria` sits at tick 0 — excluding tick-0 labels would unname every
  container's first movement); tick>0 is a *census* filter (M9), not a membership
  rule. A claim = (work, ordinal or label, evidence tick or none).
- **Corroboration** — internal silences ≥ 1 whole (merged over all sounding tracks),
  substantive effective-metre changes (§1.4 reading; pickup flicker per M11 excluded
  by rule: a change to or from a `num/den` shorter than one beat-group that reverts
  within one bar), key-signature changes (tKeySignature — BWV1007's Menuet II seam
  is KS-marked).
- **Contradiction** — signals that a window claimed single is not (≥2 corroboration
  events **deep** inside it — deep = at least `D_EDGE` wholes from both window
  edges, founding value 4, data per D8), or that enumerated cuts cannot be placed.

### 3.2 Rules (ordered; first match per source)

1. **Operator pins** (`operator_pins.yaml`: source path → list of {tick, work,
   ordinal, title}) — authority `operator`, confidence 1.0, immune to recomputation.
   This is the designed exit for the authority-less containers (M12: BWV971 is
   unreachable any other way).
2. **Filename single-token** (` - N.Title`, terse `_MM`, movement letter): one
   movement, ordinal per §1.3 maps, window = the whole file span. Authority
   `filename`. Corroboration check: if the window contains ≥2 uncorroborated deep
   contradiction signals *or* its **span in wholes** is a >2× outlier against
   sibling encodings of the same (work, ordinal), confidence drops per §1.6 and the
   file enters the disagreement report (M7's BWV565 `1.Toccata` case lands here —
   flagged, not force-split, not laundered).
3. **Filename multi-token enumeration** (k tokens): k movements with the listed
   ordinals. The k−1 cuts are placed by, in order: label events matching the tokens;
   else exactly k−1 internal silences ≥ 1 whole (M8's threshold; the measured combo
   files cut at 1.1–1.5w); else exactly k−1 substantive metre changes. A silence cut
   sits at the **first note-on strictly after the gap** (the next movement's first
   onset); a label or metre cut at the event's tick. If no layer yields exactly k−1
   unambiguous positions, the source goes to **residue** — reported, zero encodings,
   operator pin invited (never force windows over noise).
4. **Label-enumerated containers**: ≥2 grammar-matched labels (§3.1). Consistency
   check per M10: labels must resolve to an enumeration in which each (work,
   ordinal) appears exactly once; a duplicate or unresolvable label voids only the
   segments it touches (those go to residue), not the file. **Missing labels**: when
   the enumeration's expected membership is known (a range claim or a §1.3 map fixes
   the member list — WTC I = 24 prae/fuga pairs, BWV988 = 32), a gap in the resolved
   enumeration marks the segments adjacent to it suspect (reduced confidence +
   report): WTC1's absent `prae 24` means the `fuga 23`→`fuga 24` span holds two
   movements, and the design reports it rather than silently mis-windowing. With no
   expected membership, a missing label is undetectable here — stated honestly; the
   §7.2 span-disagreement report is the backstop. Work id comes from the label where
   the grammar carries it (`n°N … BWV 788`), else from the container's work claim
   (WTC range → 845+N pairing), else the segment is residue. Windows: [label tick,
   next label tick); the span before the first label belongs to the enumeration's
   expected preceding member if the map implies one, else it is residue. A label
   tick that does not coincide within `E_RADIUS` wholes (founding 0.5, data per D8)
   with a texture boundary of the merged note stream (a last-release / first-onset
   articulation) is a **suspect edge** — reported, never moved (M10: labels are
   human-typed). Authority `midi_marker` (the value covers all four label channels;
   the channel is recorded in the report).
5. **Catalogue-single presumption**: no movement token, no labels, no contradiction
   signals (≤1 corroboration event), **and no movement-type or compound-title
   block**. The blocks read *both* the filename and the catalogue work-row title:
   a compound title (`X and Y` over the movement-type word list — Toccata and
   Fugue, Prelude and Fugue, Prelude and Partita…) means k title-word movements
   (rule 3 with the title map) or residue — the terse `bwv0565.mid`, whose
   *filename* carries no words, is still blocked by its catalogue title. A
   movement-type word **absent from the work's own title** (`Suite in G_-
   Sarabande.mid`: Sarabande against a work titled Suite) means the file is a
   movement of a larger work with unresolved ordinal → residue, never ordinal 1.
   Only when nothing blocks: one movement, ordinal 1, window = file span,
   authority `catalogue`, confidence 0.70, and the presumption count lands in the
   report — BWV565's container, with no seam gap (M8), correctly lands in residue
   rather than being forced or mislabelled single.
6. Anything left is **residue**: source loaded, work known, zero encodings, reported
   (spec inv 2 keeps this legal; the report is gated so it cannot be silently empty
   when residue exists).

### 3.3 Movement identity and merging

Encodings from different sources land on one `tMovement` per (work, ordinal)
(UNIQUE). The stored `boundary_authority`/`boundary_confidence` are the strongest
supporting claim's (strength order: operator > filename > midi_marker > catalogue;
ties by confidence, then by **lexicographic byte order of source path** — pinned).
`title`: the strongest claim's label text, else the catalogue movement row's title
**when that (work, ordinal) key names exactly one row** — 62 movement keys are
measured non-unique (alternative chorale settings, `25/6` ×3), and for those the
title is `''` with the slot in the report, not a first-row pick — else `''`.

Sub-movement letters (` - 7b.`, 48 files — M6): **residue in v1**, reported with
their parsed (N, letter), per ruling D3 (§12; a `tMovement.sub` column is the
sanctioned later path) — the schema's INTEGER ordinal cannot carry `7a`/`7b`
without an encoding convention, and inventing one silently is exactly the
laundering the spec forbids. Paired dances in one file
(`4.Bourree 1 and 2`) are one movement: ordinal N, the pair being the movement's
internal form (M21). An `Na` token with **no `Nb` anywhere in the corpus** (BWV825
`5a.Menuet`, whose Menuet II lives only inside the under-segmented container) still
takes ordinal N, but the encoding is a **partial pair** — a named report line, so a
half-movement canonical is enumerable and pinnable rather than silently presented
as the whole movement.

### 3.4 Reject fixtures (E007)

- The old splitter's off-by-one, pinned: a two-movement fixture must produce
  ordinals 1 **and 2** — the second movement labelled 2, not 1 (the `::mvt1` defect).
- Multi-movement work, whole file, no tokens/labels/compound title → **zero
  encodings** + non-zero residue report (the BWV825-container shape).
- Compound-title file with no unique seam → zero encodings (BWV565 container).
- `- 1.Praeludium; 6.Gigue` with one 1.5w gap → two windows, ordinals 1 and 6
  (gaps-legal fixture).
- Marker set with a duplicate label → only the touched segments residue; the rest
  land (WTC1 `prae 5` duplicate shape).
- A single marker at tick 0 only → single movement, not a split; a tick-0
  grammar-matched label in a multi-label container → enumeration member (the
  Goldberg `Aria`), first window named, not dropped.
- A known-membership container with one label missing → adjacent segments suspect
  + reported (the `prae 24` shape); a label tick off every texture boundary →
  suspect-edge report line.
- The 20,483-duplicate-marker file (M10) → claims computed, phase completes, the
  duplicates collapse to one unresolvable label class — never an OOM or a void.
- Pickup TS flicker (1/16→4/4→15/16) inside a token-named movement → no
  contradiction signal fired (M11).
- A movement-type word against a mismatched work title (`Suite in G_- Sarabande`)
  → residue, never ordinal 1; the same word matching the work title
  (`Toccata in C_BWV911`) → rule 5 presumption stands.
- Two sources of one movement → one tMovement row, two tEncodings (inv 6 ground).
- A `- 1.Toccata` file whose span matches the whole work → encoding created,
  confidence dropped, disagreement report non-empty (M7 — flagged, not fixed).

---

## 4. Phase 3 — `voice_separate`

The admitted unsolved problem (spec §15). The corpus is valid without it (§4), no
later phase reads its output (phase 4 works on (track,channel) streams; phase 6's
`most_voices` rule skips NULLs), so it lands last without blocking anything. What is
designed now is the **interface, the confidence semantics, and one honest minimal
method** — not the real separator.

**Writes** `tVoice`, `tNote.voice`, `tEncoding.voices`. **Reads** notes within each
encoding window.

### 4.1 Interface

- `tVoice.separation` names the method (`track_mono` is the founding one; future
  methods — hand-compass split, HMM stream separation — are new names, new
  derivation versions, never silent replacements).
- `tVoice.confidence` ∈ [0,1] with a **stated unit**: the share of the line's notes
  whose assignment is unambiguous under the method. Not a vibe.
- `tNote.voice` stays NULL wherever no method claims the note (spec §4: forcing a
  value is how S/A/T/B became unfalsifiable).
- `tEncoding.voices` = COUNT of its tVoice rows once the phase has run; **0 is a
  named state** (ran, nothing separable) distinct from NULL (not run) — #0203's
  lesson applied in advance.

### 4.2 Founding method: `track_mono`

Per sounding (track, channel) stream within the window (junk-marked notes excluded):
compute the staggered-overlap share s (M18's measure — notes overlapping a
different pitch of the same stream, same-onset chords excluded; chords are one
gesture, not polyphony, per the voice ontology). If s ≤ `V_MONO_MAX` (founding value
0.05, §12 D8), the stream is one line: mint tVoice, confidence = 1 − s, assign its
notes. Else no voice rows for that stream (its notes stay NULL). `idx` orders
surviving lines by descending mean sounding pitch, ties by (track number, channel) —
register order for determinism, asserting nothing (spec §4a).

Measured expectation (M18 histogram, corrected after review): **~64.5%** of files
sit at s ≤ 0.05 (608 + 300 + 310 of 1,889; the earlier ~72% figure was the ≤0.10
bucket, a different threshold) — and the histogram is per-file while the threshold
is per-stream, so 64.5% is a proxy bound, not an equality. Organ and
sustained-keyboard textures correctly yield partial or zero separation instead of a
fictitious count. The actuator-compass lever the spec names (§4) belongs to the real
separator, later.

### 4.3 Reject fixtures

- Interleaved two-line single-channel fixture (s ≈ 0.5) → zero tVoice rows, notes
  NULL, `voices = 0`.
- Clean mono stream + chord tones → one tVoice, confidence 1.0 (chords do not
  disqualify).
- Two channels on one chunk → two candidate streams, never merged.
- A voice claiming a note outside its encoding window → certify inv 8's fixture,
  built here.
- Re-run under a new version with the old rows present → old rows replaced under a
  new derivation, `voice_stamp` updated, staleness decidable (inv 5).

---

## 5. Phase 4 — `quantise`

**Writes** per note: `rawOffset`, `Offset`, `Duration`, `bar`, `beat`,
`durationDoubt`, stamped `quantise_stamp`. **Reads** given columns + phase 2 windows.
Never reads `tNote.voice` (phase 3 independence). Carries the requantise project's
surviving method, restated for ticks, windows and streams.

### 5.1 Offsets — classification, not repair

`rawOffset = onset_tick / (4·ppq)` — pure arithmetic, always written. Per encoding,
every non-junk onset is classified through §1.5: all on the coarse grid →
`grid_class = 'coarse'`; the remainder all on the fine grid → `'fine'`; else
`'flagged'`. For coarse/fine encodings `Offset := rawOffset` **exactly** — on tick
data there is nothing to snap (§1.5), and no snapping exists in this design. For
flagged encodings `Offset` stays NULL (named state: judged unquantisable), and
nothing downstream invents a grid for them. There is no threshold: the predicate is
whole-encoding, every-note-or-flagged, exactly as the retired D3 ruled for offsets.

### 5.2 Durations — the IOI method on streams, with one budget

Inherited (retired D7/D8/D9) and restated. The recovery line is the **(track,
channel) stream restricted to the encoding window**, junk notes excluded.

**All arithmetic is exact.** Ticks are integers and notated values are rationals;
every comparison below is exact integer/rational arithmetic — there is no ε in
this design (the retired code's float epsilons die with the float axis). The one
tolerance that exists is named: `LEGATO_MAX` ticks (founding value 0, data per
D8) for the overlap boundary.

**δ and its validity — computed in phase 4, single-homed.** δ = the source's
articulation constant: modal (IOI − gate) in ticks over consecutive
strictly-later-onset pairs of all the source's streams, junk excluded (modal ties
break to the smallest non-negative value, then smallest absolute value — pinned).
One pure module in `quantise/` computes (δ, validity); phase 5 stores the **same
value** as `gate_constant` (§6) — never a second computation (A007), so inv 6's
agreement gate guards one home. δ is **valid** iff the mode is a non-negative
unit-fraction-of-a-whole shortfall covering ≥ 0.5 of the pairs (exactly the
population §6 stores as 0 / d; M16: 1,308 files). Otherwise δ is **irregular**
(§6's −1: share < 0.5, negative mode, non-unit-fraction — at least 365 files),
and the review's sharpest confirmed defect is closed here: **an irregular-δ
source's gate-consulting branches are always doubtful.** Concretely: irregular ⇒
δ := 0 for arithmetic, and every rest/F1/F2 recovery is `durationDoubt = 1`
regardless of how well the leftover notates — a constant the design itself calls
meaningless may never mint confidence. Fixture: an irregular-δ source must never
produce a doubt-0 rest-branch duration. (The budget then honestly rejects most
such encodings; a Partita-No.5-shaped source cannot sail under it on laundered
fills, because with δ = 0 its wide gates land in rest, doubtful.)

Branches per note, on `slack = IOI − gate` (integer ticks); the table is total
and disjoint:

| branch | condition | Duration | doubt |
|---|---|---|---|
| fill | `0 ≤ slack ≤ δ` | IOI | 0 — measured, not inferred |
| deep overlap | `slack < −LEGATO_MAX` (M18: stream is not a line here) | IOI (capped) | **1 — its IOI is not its duration** |
| legato | `−LEGATO_MAX ≤ slack < 0` | IOI | 0 (founding LEGATO_MAX = 0 makes this branch empty; raising it is a D8 call) |
| rest | `slack > δ` | nearest notated to `gate + δ`, capped at IOI | 0 iff the leftover notates as a rest **and δ is valid** |
| F1 / F2 | final notes, §5.3 | §5.3 | §5.3 |

`Duration ≤ IOI` holds by construction. The deep-overlap row is design consequence
4: polyphony-within-stream is not a new threshold, it is doubt — and the existing
**2% budget** then decides the whole encoding: doubtful share ≤ 2% → all Durations
written, doubtful notes marked `durationDoubt = 1`; above 2% → **no** Duration
written for the encoding (Duration all NULL), and the measured doubt count lands in
`tEncoding.duration_doubt`. The per-note **verdicts are still written** in the
blocked case — `durationDoubt` 0/1 records the judgement that was made, Duration
NULL records that the value was withheld — so note-level NULL keeps exactly one
meaning, *not judged* (flagged grid / phase not run), and the #0203
two-meanings-NULL pattern does not return; a fixture proves the three states
(judged+written, judged+withheld, not judged) are distinguishable. **Measured
scale, stated plainly:** the M18 histogram implies at least ~671 files (35.5%,
every file above 5% staggered overlap) and plausibly ~half of all encodings will
be refused durations under this budget — sustained-texture repertoire (WTC I C
major prelude at 0.998 overlap) is refused *honestly* rather than given fabricated
IOI durations. Whole-encoding refusal at that scale is **ruled** (D10,
2026-07-28); the per-stream re-scope was considered and not taken. Whole-encoding
semantics, no mixed state, exactly the retired D9 with the M18 population folded
in. Flagged-grid encodings skip duration recovery entirely (nothing to measure
IOIs on that can be trusted): Duration and `durationDoubt` NULL, and
`duration_doubt` NULL records "not measured". Junk notes are outside the streams:
their Duration and `durationDoubt` stay NULL; they receive `rawOffset`/`Offset`/
`bar`/`beat` like any note (marking is not filtering — spec §11's property test),
but are excluded from every judgement: grid classification, δ, the F1/F2 anchors,
and both budget numerator and denominator.

A `release_doubt = 'overlap_truncated'` note whose truncating re-onset **is** its
stream's next onset has gate = IOI by construction and lands in fill with the
correct repeated-note duration — not doubtful. When a different-pitch onset
intervenes (polyphonic stream), its gate exceeds its IOI and it lands in deep
overlap, doubtful — the claim is per-case, not universal, and both fixtures exist.
A `release_doubt = 'hanging'` note's gate is loader-synthesized:
**hanging ⇒ doubt, always**, in every branch (M19: order-of-tens of notes
corpus-wide; the rule costs nothing and closes the synthesized-evidence hole).

### 5.3 The final-note rule — closing spec §15

A **final note** is one with no strictly-later onset in its stream *within the
encoding window*. (Windows make this per-movement: a container's interior movements
have their own finals — the file-end padding phenomenon (M17) touches only the
last window.)

- **F1 — closing sonority**: onset equals the encoding's last non-junk onset (over
  all its streams). `Duration :=` nearest notated value to the **raw gate**
  (`release_tick − onset_tick`), no δ added. Doubtful unless δ is valid and
  `|value − gate| ≤ max(δ, 1 tick)` (exact rational comparison). Rationale
  re-founded on source measurement: the
  retired "gate fills to the end at p05–p95" is refuted (M17 — 51.3% exactly 1.0,
  19.2% < 0.5), so the gate is *evidence to be checked*, not truth: a final whose
  gate sits within the file's own articulation constant of a notated value is
  confident; every other final is doubtful. Expected doubt cost: a handful of notes
  per encoding, absorbed by the budget — the honest price of unwitnessed releases.
- **F2 — early dropout**: the stream ends before the encoding's last non-junk
  onset. Rest rule: nearest notated to `gate + δ`, capped at
  `(max non-junk release_tick within the window) − onset`. Doubt per the rest rule
  (hence always doubtful when δ is irregular).
- **Cross-check (falsifiable)**: all F1 notes of one encoding must recover to
  releases within one smallest-recovered-unit of a common instant; a violator is
  re-marked doubtful. Fixture: a final chord with one deviant gate → that note
  doubtful, the rest confident.

### 5.4 bar / beat

From the §1.4 effective-metre segmentation and its inline bar arithmetic (each
segment starts a new bar at its `at_tick`; bars only where a segment governs).
The encoding's local bar 1 is the bar containing the first governed tick ≥
`tick_lo`; notes before it, and every note of a window with no governing metre at
all (M12), get bar/beat NULL — the 4/4 default is S0's named sin and does not
return. Anacrusis and pickup-flicker bars are as-declared (M11): the corpus
records what the file says; `metre_reliable` carries the doubt.

### 5.5 Reject fixtures (E007)

- A 3/8 file → bars from 3/8, never 4/4; a no-TS file → bar/beat NULL (M12).
- Same-tick TS conflict → the §1.4 winner, pinned both ways (same-track and
  cross-track fixtures).
- The 11/192-gate sixteenth (M16 / #requantise): fill branch recovers 1/16 via IOI.
- A dotted-eighth + sixteenth-rest gate → rest branch recovers 3/16, leftover 1/16
  notates.
- Deep-overlap fixture (organ texture) → doubt marked, budget blown at >2%,
  encoding's Durations all NULL, doubt count recorded.
- Legato re-struck pitch (`overlap_truncated`, truncator = next onset) → fill,
  duration = IOI, no doubt; the same mark with an intervening different-pitch
  onset → deep overlap, doubt 1.
- An irregular-δ source (share < 0.5 / negative / non-unit mode) → every
  rest/F1/F2 recovery doubtful; never a doubt-0 rest duration.
- Hanging final → doubtful always.
- F1 deviant-gate chord fixture (§5.3).
- Flagged-grid encoding → Offset and Duration all NULL, rawOffset written; an
  encoding with zero non-junk notes → grid_class NULL, nothing classified.
- Budget-edge fixtures: 2% exactly → written; one note over → Duration NULL but
  durationDoubt verdicts written — the three note-states (judged+written,
  judged+withheld, not judged) provably distinguishable.
- Determinism: re-run reproduces byte-identical derived columns (§ spec 11's
  property test — wipe derived columns, re-run, same values; spec inv 10 gates
  re-*loading* only, so the phase-level guarantee lives in the property test, not
  in a certify invariant that does not exist).

---

## 6. Phase 5 — `encoding_quality`

**Writes** the tEncoding quality vector + `quality_stamp`, and `tEncoding.is_junk` /
`junk_notes` (from load marks). Every column gets a definition with a unit; a column
without one cannot be ranked on and would be `timing_exactness` again (S6's lesson).

| column | definition | unit | NULL means |
|---|---|---|---|
| `notes` | notes in window (phase 2 wrote it; phase 5 re-verifies) | count | — (NOT NULL) |
| `junk_notes` | notes with `junk_reason` ≠ NULL in window | count | not measured |
| `is_junk` | `junk_notes / notes > 0.02` (`JUNK_MAX`); release_doubt never counts (S5) | boolean | — (NOT NULL, default 0) |
| `onsets_displaced` | notes whose exact rational onset is off the encoding's accepted grid — 0 by construction for coarse/fine, the off-grid count for flagged | count | not measured |
| `onset_dispersion` | stddev of each onset's distance to the nearest coarse-grid point. **Caveat, stated for the ranking rule:** identically 0 wherever 4·ppq divides 3840 (§1.5 — 78% of files), so this column detects baked-in rubato only where the ppq out-resolves the grids; it is *not* a corpus-wide rubato detector, and no selection key may pretend it is (the spec's "distance to the recovered grid" wording degenerates under §5.1's no-snapping model — this is the well-defined residue of it, drift flagged here) | whole notes | not measured |
| `duration_doubt` | notes the §5.2 recovery judged doubtful (measured even when the budget then blocked writing) | count | not measured (flagged grid) |
| `grid_class` | §5.1; NULL also covers an encoding with zero non-junk notes | {coarse, fine, flagged} | not measured |
| `gate_constant` | **the (δ, validity) phase 4 computed and used** (§5.2 — one home, stored here, never recomputed), encoded: 0 = no shortfall; d > 0 = shortfall 1/d whole (δ_ticks = 4·ppq/d); **−1 = irregular** — modal share < 0.5, negative mode, or non-unit-fraction mode (**at least** 365 files = 19.3% by the share prong alone; stable non-unit modes add more — phase 5's report establishes the exact count; the spec's 0/192/480 roster covers only the two clean populations) | denominator | not measured |
| `tempo_events` | set_tempo rows governing the window (rows with at_tick in window, +1 if a predecessor governs tick_lo) | count | not measured |
| `metre_reliable` | 1 iff every tick of the window has an effective metre **and** no same-tick conflicting TS rows govern any part of it (M13) | boolean | not measured |
| `nonbinary_durations` | recovered Durations that are dotted (reduced numerator 3 or 7 over a binary denominator) or tuplet (reduced denominator with residue 3 or 5) — **report only, never ranked** (spec §6) | count | durations not recovered |

Per-source agreement of `gate_constant` across encodings is inv 6's gate; this
phase stores the (δ, validity) phase 4 computed — one home (A007) — and stamps the
same value on every encoding, so the gate can only fail if a later pass diverges —
which is exactly what it is for; certify additionally recomputes δ from given
columns against the stored value, with a tampered-value reject fixture.

Reject fixtures: an is_junk disagreeing with its ratio; a release_doubt note counted
as junk (S10.9's fixture, built here); a gate_constant differing across one source's
encodings; a measured-irregular source whose gate_constant is anything but −1 (D6's
point, executable); a metre_reliable = 1 fixture over a tick-0 conflict (must be 0);
a nonbinary count that would change under a note-count-preserving repeat (guards the
report-only rule); dispersion unit fixture (a known 1-tick-off onset at ppq 1024 →
1/4096 whole).

---

## 7. Phase 6 — `canonical_select`

**Writes** `is_canonical`, `canonical_reason`, `canonical_stamp`. Executes
`selection_rules.yaml` (A001/A003: the table is data; the executor hard-codes no
rule). §14 is enforced structurally: no rule may read `notes`, any duration sum, or
`nonbinary_durations`; ratio-normalised shares (denominator `notes`) are legal —
the ban's substance is that written-out repeats must not read as richer, and a share
is length-invariant. That interpretation is stated here once and tested.

### 7.1 Founding `selection_rules.yaml`

```yaml
version: 1
reasons: [operator, only_encoding, quantise_quality, most_voices, named_source, path_order]
rules:
  - filter: exclude_junk          # junk encodings drop while a non-junk sibling exists (inv 3)
  - choose: operator              # pins from operator_pins.yaml; immune to recomputation
  - choose: only_encoding         # one candidate left
  - choose: quantise_quality      # ordered lexicographic key, best first; a NULL
      key:                        #   component is skipped for that comparison
        - grid_class: {coarse: 0, fine: 0, flagged: 1}   # non-flagged strictly first; coarse/fine are content, not quality
        - metre_reliable: desc
        - duration_doubt_share: asc      # duration_doubt / notes — share, not count (§14 reading)
        - gate_constant_irregular: asc   # 0 for gate_constant >= 0, 1 for -1 — a valid articulation model beats none
        - onset_dispersion: asc
  - choose: most_voices           # voices desc; rule skips unless both non-NULL
  - choose: named_source          # a per-movement filename token beats a container/range-only source
  - choose: path_order            # (source path, tick_lo) ascending — the deterministic terminus
```

The winning rule's name is the stored `canonical_reason` (inv 3 checks it against
the yaml's `reasons` roster — the roster extends the spec's S6 list with
`path_order`; §12 D5). Movements whose every encoding is junk get **no** canonical
(inv 3 requires one only where a non-junk encoding exists); the count is reported.
The spec's tempo-map quality signal (`tempo_events` read with `onset_dispersion`)
is **deliberately absent from the founding key**: the first draft ranked on a
three-class `tempo_map` whose classifier was one-third defined — the
`timing_exactness` pattern §6 forbids — and §6's dispersion caveat makes the pair
rubato-blind at low ppq anyway. It returns to the table only as data, with a full
falsifiable predicate, if a future revision designs one.

### 7.2 Staleness

First run writes. Re-runs are **report-only by default**: every movement whose
would-be winner differs from the stored canonical is listed (with both quality
vectors); nothing is swapped. An explicit `--apply` rewrites non-pinned selections
under a fresh `canonical_stamp`; `operator` pins are never touched by either mode
(spec §6). The M21 duplicate-disagreement report rides along here: movements whose
encodings disagree in span per bar-count by >2× are listed — the BWV565-toccata
class of mislabel surfaces at selection time, where both encodings are finally side
by side.

### 7.3 Reject fixtures

- Junk canonical beside a clean sibling → gate fires (inv 3's fixture, built here).
- Two canonicals / NULL reason on a constraint-stripped DB (spec §11's battery).
- A rule keying on `notes` in the yaml → the loader of the rule table refuses it
  (the §14 guard is executable, with a fixture that must be rejected).
- A re-run after a quality change → drift report non-empty, stored winner unchanged
  (report-gated accept fixture); `--apply` swaps it; an operator pin survives both.
- `path_order` determinism: byte-identical duplicate sources (M21's BWV846a pair) →
  exactly one canonical, chosen by path, stable across re-runs.

---

## 8. Packages, dependencies, ordering

Phase modules are packages (M008; the spec's §8 names entry points, not single
files):

```
src/corpus/tools/canonical/
  identify/            tokens.py  catalogue.py  claims.py          (§1.1–1.2, pure)
  data/                movement_maps.yaml  confidence.yaml
                       operator_pins.yaml  selection_rules.yaml
  work_identify/       driver.py                                    (phase 1)
  movement_segment/    evidence.py  labels.py  plan.py  windows.py  driver.py
  voice_separate/      track_mono.py  driver.py                     (phase 3)
  quantise/            rational.py  metre.py  offsets.py  durations.py  driver.py
  encoding_quality/    vector.py  driver.py                         (phase 5)
  canonical_select/    rules.py  report.py  driver.py               (phase 6)
```

Dependency order: **1 → 2 → {4 → 5} → 6**, with **3 free-floating after 2** (nothing
reads its output except 6's skippable `most_voices` rule — phase 3 lands last
without blocking, as required). Each phase mints its `tDerivation` row (version
incorporating its data files' versions, §1.3) and stamps its writes
(`tNote.quantise_stamp`, `tMovement.derivation`, `quality_stamp`,
`canonical_stamp`). One stamp gap is structural: **tEncoding's phase-2 columns
(`tick_lo`/`tick_hi`/`tracks`/`notes`) have no stamp column** in the spec schema —
a third schema pinch, ruled (D11, 2026-07-28): **no `segment_stamp` column** —
phase 2 rewrites *all* of a source's windows atomically under one derivation,
gated by certify, and window staleness is carried by `tMovement.derivation` plus
that atomicity rule. Re-running a phase under an
unchanged version must be byte-identical (spec §11's property test — inv 10 gates
re-loading only), and every derived column's NULL state is named in its phase's
section above (#0203's rule applied throughout).

Tests live in `tests/corpus/` (pytest, `check_` / `Check*` per pytest.ini), the
fixture batteries of §§2–7 written as synthetic in-test MIDI + tiny synthetic DBs,
run once at the end of the build session (E008 discipline).

## 9. Gated reports

Every "legal and reported" state above lands in one per-build report
(`canonical_select/report.py` aggregates; certify inv 2 re-derives the counts
independently). Sections, each with an accept fixture proving it shows non-zero when
non-zero: unidentified sources (§2.1.5), variant-ambiguous works (§2.1.4),
movement-rows-only works, catalogue oddball rows touched by a join, residue sources
with their parsed evidence (§3.2.6 — the actionable half is a ready-to-edit
`operator_pins.yaml` stanza per residue source), sub-movement files held out
(§3.3), partial-pair encodings (§3.3), label defects, suspect edges and
missing-label suspects (§3.2.4), presumed-single encodings (§3.2.5), duplicated
catalogue movement keys hit by a title lookup (§3.3), duration-refusal counts with
their doubt shares (§5.2 / D10), encoding disagreements (§7.2), all-junk movements
(§7.1), selection drift (§7.2), unassigned-note counts per source (spec inv 2).

## 10. What this design does NOT do

No gap-authorised movements. No 4/4 or any other default. No snapping. No voice
forced onto any note. No regeneration of any frozen artefact (#0201/#0204 — the
freeze holds until phases 1–7 land and certify is green). No writes to `bach.db`
(never opened). No schema changes — everything above fits the spec's §7 tables; the
three places the schema pinches (sub-movement letters D3, the gate_constant −1
sentinel D6, the unstamped tEncoding window columns D11) were surfaced as decisions
and are now ruled (§12), not worked around silently.

---

## 11. Phase-0 interactions surfaced by measurement

Not this design's to decide, recorded so nobody rediscovers them:

- **8 files do not load under the spec's strict contract** (M15): 3 hard failures
  (two mode-255 key signatures, one truncated file — the only complete BWV809
  source), 5 needing a byte-range clamp (including the fmt0/ppq1440-family
  encodings of Goldberg Var 6 and standalone Var 25; the movements survive in
  sibling encodings). **Ruled (D4, §12): loud failure stands** — the 8 files fail
  the load loudly and appear in the report; no clamp-read path exists.
- The measured event extremes phase 0 must survive: 20,483 markers in one file
  (M10), 3,075 set_tempo in another, ppq 16 and 16,384 (M14), 13 files with
  trailing junk after the final MTrk.
- Zero SMPTE files (M14) — the loader's SMPTE rejection clause stays as armour, its
  fixture synthetic.

## 12. Operator decisions — RULED 2026-07-28

*All eleven presented; operator: "approve recommendations" (2026-07-28). Where a
decision carried an explicit recommendation, that option is the ruling; where the
design stated a default, the default stands. Recorded per item:*

- **D1 — Foreign-composer sources. RULED: identify under their own catalogues**
  (`Wq`, `F`, `H`; Anh under `BWV Anh`) so "JSB-only" is a query, mirroring the
  S4 lesson. 40+ files (M3). The Beethoven ringer identifies to nothing either
  way and is reported.
- **D2 — Variant-ambiguous works. RULED: family-level tWork stands** (`variant
  ''`, `catalog_row` NULL, §2.1.4) — the honest representation; picking a version
  would be defaulting.
- **D3 — Sub-movement letters** (48 files: `7a.`/`7b.` cantata and Mass parts).
  **RULED: (C) residue in v1; (B) — a `sub` column on tMovement, a spec change —
  is the sanctioned path when the vocal repertoire matters.** Option A
  (composite-ordinal encoding) is rejected: it bends the catalogue-position
  ordinal ruling.
- **D4 — The 8 unloadable/clamp files** (§11). **RULED: the strict line stands** —
  loud failure, spec-conformant, no clamp-read path. The cost is encodings, not
  movements: the fmt0/ppq1440 Goldberg Var 6/25 encodings die, but terse siblings
  and the whole-work container still carry those movements (M15) — plus the only
  complete BWV809 source, which the residue report names.
- **D5 — Selection-reason roster. RULED: `path_order` joins the reason roster**
  (deterministic terminus; `exclude_junk` is a filter, not a reason). The spec's
  S6 list is corrected in the same commit.
- **D6 — `gate_constant = −1`. RULED: the sentinel stands** for the irregular
  population (≥19.3%, §6); NULL stays "not measured". The spec's 0/192/480
  comment is widened in the same commit.
- **D7 — Selection staleness UX. RULED: confirmed** — re-runs report-only,
  `--apply` explicit (§7.2), pins untouchable by both.
- **D8 — Founding constants. RULED: blessed as declared** — confidence table
  values (§1.6), `V_MONO_MAX = 0.05` (§4.2), the ≥1-whole corroboration-gap
  threshold (§3.1), `D_EDGE = 4` wholes (§3.1), `E_RADIUS = 0.5` wholes (§3.2.4),
  `LEGATO_MAX = 0` ticks (§5.2), the 2× disagreement trigger (§3.2.2). All data,
  operator-revisable without re-ruling the design.
- **D9 — Operator pins. RULED: mechanism sanctioned** — the residue report emits
  ready-to-edit `operator_pins.yaml` stanzas (BWV971, the BWV825 container, …);
  the operator fills ticks when wanted or leaves a source parked. No pin values
  are ruled here.
- **D10 — The duration-refusal scale. RULED: whole-encoding refusal at the
  measured scale stands** (≥~35% of encodings, §5.2) — no per-stream budget; the
  retired D9's no-mixed-state semantics survive intact. Refusal is honest;
  fabricated IOI durations for sustained textures are not.
- **D11 — The unstamped tEncoding window columns. RULED: no schema change** —
  phase 2 rewrites all of a source's windows atomically under one derivation, and
  certify gates that every encoding of a movement was written under
  `tMovement.derivation`'s pass (§8). `segment_stamp` is not added.

## 13. Findings raised by this measurement pass

- The spec's §9 caveat "only 248 rows are `movement` rows" is contradicted: the
  count is **271**, and no natural slice of the catalogue produces 248 (measured
  candidates: 260, 258, 251, 204, 192). Filed as a finding; the spec figure should
  be corrected to 271 in the same commit that lands this design.
- `bach_catalogue.md`'s own Coverage header over-counts sections by exactly 16 — it
  counted each of the 16 tables' header lines as a section row (267 claimed, 251
  real; total 1,917 claimed, 1,901 real). Filed as a finding against the reference
  doc (its provenance note, not its rows — the rows are sound).
- The spec's §8 phase table omits `rawOffset` from every phase's write set, while
  §3/§7 define it as derived (`onset_tick / (ppq·4)`). This design assigns it to
  phase 4 (§5.1) and the spec's phase-4 row is corrected in the same commit —
  table drift, not a behavioural change.

*Post-review note (2026-07-28).* The doc was adversarially reviewed (7 lenses, 90
raw findings, per-finding refutation where the budget allowed); every confirmed or
self-verified defect is fixed in place above — the δ-validity rule (§5.2), the
withdrawn `tempo_map` key (§7.1), the tick-0 label membership rule (§3.1), the
exact-arithmetic branch table (§5.2), map-driven ordinal shifts (§1.3), and the
corrected measured figures (§0.2, §1.5, §4.2).
