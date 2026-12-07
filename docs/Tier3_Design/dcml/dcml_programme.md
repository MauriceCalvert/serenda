# DCML programme — expert-annotated scores into the corpus, and a `scarlatti` genre

The DCML work gives the Scarlatti database expert-annotated harmony in the canonical schema. The study below records the transfer into the database and the experiments it supported. Read its stage labels as the state of the October programme. The `scarlatti` genre it names was renamed `essercizio` on 2026-10-11 (`data/genres/essercizio.yaml`, `--genre essercizio`; [scarlatti_genre.md](../scarlatti_genre.md)); the corpus `scarlatti.db` and its slice `scarlatti_binary` keep their names.

Status (2026-10-09): S0-S7 BUILT and on master -- S6 landed entire, `inventions/entry_spacing.yaml` last (after the woven
route condition, `driver_route`, and the weave's hard `unresolved_struck_second`, his ear approving; `data/mined/_readme.md`); S8 G1 BUILT (`scarlatti_genre.md`; R7 decided, A004 kept),
G3 parked behind the dances by his #0372 ruling, G2 after G3. Branch `s/dcml-validate`. Opened 2026-10-08 on the
operator's word: *"i'd like to get the most out of this: fix our canonical.db and mines, clear scarlatti.db -- it's
unuseable and load scarlatti from the 69 dcml"*, then *"delete scarlatti.db and create a new one from an empty copy
of canonical.db"*, *"the idea is to create a sonata genre using scarlatti data"*, *"let's call the genre scarlatti"*,
*"the idea is to load bach suites as well"*.

## 1. The material

The DCML corpus initiative (github.com/DCMLab/dcml_corpora) publishes edited MuseScore scores with every chord, local
key, cadence and phrase boundary labelled by hand under a published standard (2.3.0), each reviewed. Extracted TSVs
(notes, measures, harmonies) sit beside each score. Licence CC BY-NC-SA 4.0: EXTERNAL, never committed, passed by
root (`--dcml`), the way `solo_strings_audit` takes its comparator. Three corpora are on disk under
`d:\downloads\DCML\`:

| corpus | movements | ours today |
|---|---|---|
| `bach_en_fr_suites` | 89 (BWV 806-817) | MIDI, `canonical.db`; 27 English-suite movements carry NO tonal layer (§2.3) |
| `bach_solo` | 68 (BWV 1001-1013; lacks 1004/3-5, 1005/1,3,4, 1006/1-3,7) | committed NBA-repaired MIDI, `corpus/sources/bach/`; the cello's 52 OPEN items were closed at S5 with DCML as the comparator |
| `scarlatti_sonatas` | 69 (from K 1-100; 12,490 labels, 5,560 bars, two staves) | legacy `scarlatti.db`: 553 performance-MIDI sonatas, no metre for 516, no tonal layer, no build in this repo |

## 2. What was measured (2026-10-08)

### 2.1 Our tonal layers against the experts (`tools/corpus/dcml_agreement.cmd`)

Each score measure is placed on our MIDI's axis by its own notes (`dcml_align`); all 89 suite and 68 solo movements
align. Suites, 62 measured movements:

| layer | agreement |
|---|---|
| tHarmony coverage of labelled time | 68% |
| root / root+triad / root+quality / bass (of covered) | 65% / 61% / 42% / 63% |
| root by our confidence 0.5-0.75 / 0.75-1 / =1 | 49% / 66% / 74% — confidence is a usable signal |
| tKeyArea same / fifth-related / relative / parallel / other | 54% / 28% / 7% / 4% / 7% |
| cadences found within half a bar: PAC / HC / IAC / DC / EC | 48% / 9% / 5% / 29% / 0% |

Misses are real, not offset: found cadences sit at distance 0 (133 PACs), misses ≥ 3 bars away. Solo works (66
measured): coverage 47%, root 61%, key 52%, PAC 24% (DCML's 1001-1008 carry no cadence labels).

### 2.2 Causes, read from the code

- **Key areas drift to the dominant**: Krumhansl-Schmuckler over a 5-bar window; ANY change of per-bar argmax opens a
  new area, with no persistence or tonicisation test (`interpret_keyarea.py:58`). `detect_modulate.py:23-26` already
  blamed "tKeyArea's profile window drifting onto the dominant"; 38.4% of areas last one bar.
- **HC/IAC are nearly invisible**: only the arrest arm can yield them, and it needs a bass note on a strong beat
  lasting ≥ 5x the movement's median duration (`interpret_cadence_scan.py:45,118-120`); the interior classify call
  passes the HOME mode, not the local one (`interpret_cadences.py:94`).

### 2.3 The 27 "metre-less" English-suite movements are a build bug, not missing data

Their files open with a numerator-1 pickup marker at tick 0 and state the real signature after it (tick 60-480 at
ppq 240), with short sequencer bars before repeats. `plan_metre` takes the metre in force AT the movement start, finds
none, and withholds the whole movement (metre → bars → keys → harmony → roles → cadences). Corpus-wide 81 movements
have `metre_authority='none'`; the same pattern ("37 of the 45 header-less movements declare theirs after
origin_tick", `planner_authority_measurements.md:452`) is already on record.

### 2.4 Scarlatti's binary form, from the DCML labels

66 of 69 are two-repeat binary; major sonatas close the first half in V (31 of 32); minor in v (13), III (10), or
— to be checked before it is believed — i (13). 62 of 69 first halves close on a PAC; the first half is a median 47%
of the length (17-63%).

## 3. Constraints this design obeys

- **Only `src/corpus/tools/canonical/` writes `canonical.db`**, by the full chain, from the main checkout, certify last
  (CLAUDE.md; runbook §0a). A DCML score therefore enters as a BUILD INPUT, never by a side writer.
- **D021**: no predictive or learned harmonic model. DCML is a BENCHMARK and an AUTHORITY, never training data: our
  inference is corrected by measured rule changes, judged against the experts.
- **Certify as it stands refuses an external authority** (inv 11: `tKeyArea.method` ∈ {detected, anchored}; cadence
  types closed; inv 14: one run_date per table, ≥ 1 beat per span, no adjacent same-root spans). Each is changed by
  name in §4, never bypassed.
- **Additive** (way_of_working): a DCML score is one more FILE of a movement; the MIDI stays, non-preferred.
- **Mines are regenerated, never repointed; every live-read table is a hard stop gated by Bob** (#0523;
  `data/mined/_readme.md` 2026-09-21 ruling). The interpret pass is excluded from the corpus stamp
  (`corpus_provenance.py:101`): nothing will LOOK stale, so §5's map is worked by hand.
- **M009/M010**: `scarlatti` is a genre, so no source module is named for it; the importer is named for what it reads.
- **R10**, extended: study → rules → compose; composing never reads a named Scarlatti sonata.

## 4. Stages

Each stage changes one thing, is measured on a rehearsal build in this worktree (`dcml_agreement` before/after), and
lands only on the operator's approval. Predictions are written before each build.

**S0 — the agreement tool** (built, 24 tests, lawcheck clean). Commit.

**S1 — DCML score as a build source.** *As built:* a score enters as a MIDI FILE, so the build's whole chain stays
one path (A007). `tools/corpus/dcml_to_midi.py` transcribes every row of `tools/corpus/dcml_sources.yaml` into
`d:\downloads\serenda\sources\dcml\<db>\dcml_*.mid` (outside the repository, like the corpora): ppq 1440 (every
DCML position and duration is a whole tick at it — measured), one track and channel per staff, written durations,
each measure placed by DCML's `mc_offset` so the bar grid holds (`dcml_place`; five suite movements need it), and
the annotations as `dcml:` text events. The build reads it as a THIRD root (`--dcml`), a third file family
(`dcml`, the filename prefix), and selection's new first rule after `operator` is `score_source` (R1). The family
neither witnesses nor is witnessed in `segmentation_witness` (its ordinal is the catalogue's). Verified: the
transcription is byte-deterministic and all 158 files parse through the build's own reader with note counts equal
to DCML's onsets (815 same-pitch overlaps between voices of one staff are cut at the later onset and recorded, the
corpus's standing rule). The table maps DCML's files onto the catalogue's movements: 812/4, 814/5 and 817/5 join two
DCML files; 813/5 is omitted (DCML holds Menuet I only).
*Prediction:* 806-817 gain a preferred score file each; the 27 metre-less movements become fully layered; every
other movement's preferred source unchanged.

**S2 — expert labels as the Tier-2 authority where they exist.** The load pass stores a DCML file's annotations as
GIVEN facts in three new relations (`score_annotation_load`): `tScoreMeasure` (each written measure's tick and its
`next` — the repeat map), `tScoreChord` (each chord label: local key, root, bass, DCML type, the label as written)
and `tScoreMark` (each cadence or phrase mark, with its local key). The interpret pass, per movement, TRANSCRIBES them instead of inferring
(`interpret_score_labels`): `tKeyArea` from runs of one local key, `tHarmony` from chord labels (consecutive
identical chords merged), `tCadence` from cadence labels (DC → `deceptive`, PC → `plagal`, EC → a new type
`evaded`, the last one final), all with method `dcml` and confidence 1. `tSection` and `tNoteRole` are still
derived, over the expert layers. Same pass, same run_date (inv 14's snapshot holds). Certify learns `dcml` per rule
(§7 R3): the beat-floor and root-coalescence span checks govern the beat-window identifier and skip `dcml` rows.
Phrase marks are rows of `tScoreMark` (no separate `tPhrase`); the given facts are relations without nullable
columns (`tScoreChord`, `tScoreMark`), the corpus's standing rule for optional facts — a cadence may stand on a
label of its own (`|PAC`, 10 cases), so a mark carries its own local key.
*Found by the first S2 rehearsal (certify inv 14, 6 violations):* the home key was the WORK's for every movement
(`decorate_key.home_key` read `tWork.work_key`), so the English suites' second dances, written in their suite's
parallel or relative key, were anchored to the suite's tonic -- and so, in today's corpus, are 13 preferred
movements whose catalogue record states a key of their own (1001/3 in B-flat under G minor, 1007/6 Menuet II in G
minor under G major, ...). *Fixed at source:* the home key is the movement's own catalogue key where the catalogue
states one (`tMovement.key`, authority `catalogue`), else the work's -- the repoint `decorate_key`'s own docstring
named the condition for; the six second dances gained their movement keys in `bach_catalogue.yaml`, read from the
scores. Certify's anchor and degree-withholding checks read the same `home_key` (A007). decorate 2.1.0.
*Prediction:* agreement on 806-817 reads 100% by construction; every movement without DCML labels byte-identical.

**S3 — the metre fix** (Tier 1, `plan_metre`). *Measured 2026-10-08 on main's corpus:* outside the DCML works, 54
preferred movements carry no metre; 40 state a real signature after the window start; 14 of those state it exactly
AT the notated origin (`music_origin` has skipped an empty anacrusis or count-in bar), and 25 a genuine short pickup
before it. Separately, 4 preferred movements carry a sequencer's default 4/4 as their header while their real metre
starts at the origin (BWV 78/1 3/4, 248/4 3/8, 1060/2 12/8, 661/1 2/4) -- their bar grid is right, their header wrong.
*The rule built:* a movement's metre is the one in force at its NOTATED ORIGIN, not at its window start. It fixes the
14 and the 4. *Deferred, with reason:* the 25 genuine pickups need an origin a pickup BEFORE tick 0, which breaches
`origin_tick >= 0` (schema CHECK and certify inv 11) -- an entity-model invariant changed for cantata, passion and
orchestral-suite movements that no mining slice reads; recorded, not attempted.
*Prediction:* 14 movements gain a metre (and bars, and every tonal layer); 4 headers change; every other movement
byte-identical.

**S4 — inference corrections, judged against DCML.** Key areas: a new area must persist (hysteresis / minimum span)
and a one-bar excursion is a tonicisation, not a modulation. Cadences: classify interior arrivals in the LOCAL mode;
widen the arrest arm for HC/IAC. Each rule change is measured on the suites (development set) and held out on the
solo works and Scarlatti (test set — a different style, so an over-fit shows). The harmony margin remains the
operator's to rule by ear (2026-08-03). *Gate:* no regression on any held-out layer; reported per layer.
*The instrument:* `dcml_agreement --keys inferred` re-reads a movement's key areas through the build's own detector
(`interpret_tonal.inferred_key_areas`), so a rule is judged without a rebuild; the key report splits agreement by the
EXPERTS' home and away (modulated) stretches, and K names read `scarlatti.db`. The split is the gate, not the total:
*"home key throughout" scores 71.9% on the suites and 69.7% on the solo works, above every detector setting*, so a
rule that merely suppresses modulation would climb the total (a minimum span of 6 bars does: total up, away down 13
points). Cadences are measured on BENCH copies of the rehearsal DBs with the expert labels removed and Tier 2
re-interpreted, base vs change.
*As built (interpret 3.2.0):* (1) a detected area is KEPT only if it sounds its key -- the pitch classes its key adds
over the key in force (a minor key counting its raised sixth and seventh) carry at least 3% of the area's duration, or,
where it adds none (a minor key's relative major), the old key's own fall below 3%; otherwise it folds into the key in
force. (2) A non-opening area shorter than 2 bars folds into its predecessor. (3) Interior cadences are classified in
their key area's mode. Our areas per movement were 13.9 (suites) and 22.0 (Scarlatti) against the experts' 3.5 and
3.8; 38-43% lasted one bar.
*Measured (keys, same as the experts, home / away stretches):*

| set | base | fifth-only rule, θ 3% | every move, θ 3% | + 2-bar floor (built) |
|---|---|---|---|---|
| suites (dev) | 52.4 / 66.6 | 54.9 / 69.2 | 58.6 / 70.9 | 59.4 / 71.4 |
| solo works (held out) | 49.3 / 60.7 | 53.6 / 65.3 | 58.6 / 64.0 | 59.1 / 64.1 |
| Scarlatti (held out) | 62.6 / 59.3 | 67.0 / 64.0 | 72.7 / 67.8 | 73.1 / 68.4 |

θ: flat on the suites from 2% to 8%; 5% trades away-stretch for home-stretch agreement, so 3% stands. A 3-bar floor
costs the suites' away stretches 1.0 point and is refused. Chords are untouched (roots do not read keys). Cadences
move slightly up everywhere (suites PAC 161 -> 164, HC 10 -> 11, IAC 12 -> 13, our unmatched 174 -> 158; Scarlatti
unmatched 333 -> 331); the local-mode classification relabels HC/Phrygian only (Scarlatti: Phrygian 1 -> 5) and
moves no agreement count, since DCML files a Phrygian close as an HC.
*Refused at a structural wall: widening the arrest arm for HC/IAC.* On the suites the bass at the experts' cadences
is no longer than any other strong-beat bass note (median 2x the movement median and 1.0-1.3x the previous four, in
both populations); the best duration rule for an HC arrival on degree 5 reaches 12% precision (21 of 169 selected,
recall 21 of 118). Bach's continuous bass does not repose at a half close, so no rhythmic threshold finds one; an HC
is a PHRASE fact, and our inference has no phrase layer. Recorded, not attempted.
*Found on the way, fixed (load 2.4.0):* sources loaded in the sort order of their ABSOLUTE PATHS, so a DCML root
spelled `D:` loaded before an `E:` played roster and one spelled `d:` after it -- the rehearsal and main builds of the
same tree minted different ids for 1,902 movements. Roots now load by rank (committed, played, DCML), the order main
stood on, so every played movement keeps its id.

**S5 — cello sources.** DCML's cello text as the cello COMPARATOR in `solo_strings_audit` / `solo_strings_commit_check`
(its edition is unnamed: a witness, never the authority the NBA is for the violin). Each of the 52 OPEN items gets
DCML's reading and a decision in `solo_strings_commit.yaml`; four checked today: two confirm the favoured reading, two
settle undecided ones (1007/1 bar 24 → C3, bar 26 → B3).
*As built:* `tools/corpus/solo_strings_audit_dcml.py` reads a DCML movement into the violin reader's own
`ComparatorScore`, and `solo_strings_commit_check --dcml` audits every cello row against it. TEXT AGAINST TEXT: DCML's
repeat marks are too unreliable to expand by (1009/5 Bourrée I marks one repeat over the whole movement and none at the
end of A, so `next` plays A B A B against the source's A A B B -- 1,081 disagreeing bars that way, every one from the
first repeat on), and placing measures by the S1 alignment fails where a lone pickup cannot anchor; the committed cello
file is FOLDED, i.e. the notated text, so it is compared with DCML in `mc` order on its own bar grid -- 190 disagreeing
bars before any decision. A cello row's `expect_disagreements` are therefore COMMITTED bars.
*The decisions (all 52 closed):* a reading DCML shares with the older independent sequence repairs the split (two
witnesses, P3): 1007/1 bar 26 A♯3 → B3; 1007/6 bars 3/11 E2 → E♭2 (bar 7's E2 stands: split and older sequence agree);
1007/4 an A2 under the trilled D♯3 (bars 18/26) and G2 on beat 3 (bars 24/32); 1007/5 and 1007/7 a G2 under the trilled
D3+B3 on the beat; 1007/2 a SEMIQUAVER upbeat with the D2 before the repeat's upbeat a dotted quaver (pickup ½ → ¼, the
fold's A section from 1440, B from 50592 -- B's start was 96 ticks of silence before its own upbeat). A reading DCML
shares with the split closes the item (1007/1 bars 12, 20, 24; 1007/2 bars 47 and 36, the latter a trill on E3 whose
upper note is the split's F♯3; 1007/4 bars 21, 4; 1007/6 bar 19; 1011/1 bar 43). Each played-out trill is reduced to
DCML's written notes in its span, on the pitches its stream plays, the written note ending where the next played note
begins, with a `mark` (witness DCML) on pass 1 where DCML prints the ornament -- the operator's ornament ruling, which
had no edition to apply it against: 35 reductions, 15 marks, every one accepted by the commit tool's own refusals (a
written pitch the span does not play, or a played one more than a whole tone from a written one, is refused). Where
no two witnesses agree (1007/2 bar 6) and in every bar no item named, DCML alone reads otherwise and the cello text
stands (R2): 151 bars, the rows' expected disagreements. Some are DCML's notation, not a reading -- 1012/1 bars 19-29
an octave above the MIDI throughout, 1011's scordatura -- and are recorded the same way. `solo_strings_commit_check`:
73/73 with `--dcml`; 17 committed cello files change (manifest regenerated).
*What it moves:* the cello movements' notes in those 17 files (same ids: the committed root loads first). The
`cello_preludes` slice reads 1009/1 (bar 86's trill) and 1010/1 (bars 61, 81) and feeds `bowed_prelude/walk_free` --
S6's ear-gated re-mine, §5.1.

**S6 — rebuild and re-mine.** One main-checkout rebuild carrying S1-S5, certify green, then §5's map in dependency
order, each live artefact a hard stop: compose a few seeds before/after per affected genre (E012: ≤ 4 pieces), diff
`.note`, Bob gates, the operator's ear on delivery. Stale constants (§5.3) re-measured in the same pass.
*As built (2026-10-09):* main's `canonical.db` carries S1-S5, certify GREEN (the worktree's certified build installed
by SQLite backup, CURRENT in main). The re-mine, the pieces and what was held, cause by cause, are recorded in
`data/mined/_readme.md` § *The 2026-10-09 re-mine*: the inventions/sinfonias/duetti/motion_preludes/canon2v
slices and their live tables, the woven and episode tables and the cello chain landed, Bob passing every moved
piece; HELD -- `entry_spacing` (the woven development under S4's station shares: fugue4 seed 2 unplannable, a trio
BLOCKER) alone -- landed last, the same day, once the weave's route and its struck-second gate let every woven
plan plan and Bob's BLOCKER go (his ear approved `woven_struck_gate`). The toccata witnesses landed in the toccata lane (`16b779d00`, toccata_implement.md S4h.1), and
`_corpus/half_bar_clock.yaml` after them, once that lane's support-search fix let toccata Gm/1005 plan. The `preludes` slice family landed after, the same day, once
the register frame's mode split refused a lone-outlier valley (`data/mined/_readme.md`). The Bach finals landed after, the same day: recitatives refused at the extractor and a reduced
close whose voice is silent until its last downbeat refused at the draw (`cadence_retrieval._sounds_through`). §5.1 corrected: `motion_preludes/swell_corun.yaml` is read live (re-mined byte-identical), and
`close_shape.yaml` has no compose-time reader.
**S1b -- decided (2026-10-09): one track per STAFF stays.** The question: a DCML transcription is written one
track per staff, so a suite movement reads as 2 actuators. Measured against the played MIDI's own actuators over the
88 suite files: one track per staff agrees in 67, one track per notated (staff, voice) pair in 16 -- MuseScore's
per-staff voices are engraving layers, not contrapuntal voices (806's Prelude spreads over six), and the played
sources are themselves mostly one track per hand. The staff is the corpus's own keyboard convention; nothing changes in
S1. Of the 85 DCML movements, 56 had 2 actuators in their played file already; 29 change class.
*What the decision released:* the re-mined `preludes` family. Its first landing fell at its own gate -- the re-mined
`preludes/register_frame.yaml` let a lute-low home through (`register_frame_test`, homes near MIDI 60; `solo_tacet`
lost a seat with it). The cause was not the staves: one new movement, BWV 924a (upper home 66.0), sat in the
lute/harpsichord valley, and the frame's mode split then cut off BWV 847's lone high home instead. The split now
needs a population on both sides of its valley (`register_frame_quantile`), and the family landed. The finals extractor
now refuses recitatives (`extract_bach_finals.FINAL_SOURCES_SQL`, test `bach_finals_sources_test.py`): BWV 207/5,
newly metred by S3, was the toccata G/1003 hole. The regenerated finals first gave the C-major four-voice running
closes (fugue4 C/1, toccata C/1002) a sparse close: BWV 207/6's ritornello, reduced by register, hands a voice that
only strikes the closing chord. That is a draw-time gate's to refuse, not the pool's: `_sounds_through` asks every
reduced line to sound before the window's last downbeat, and the finals landed on it (`data/mined/_readme.md`).

**S7 — `scarlatti.db`.** Retire the legacy file (renamed, then deleted once nothing reads it; its MIDI stays on E:).
Build a new `scarlatti.db` with the SAME code and schema as `canonical.db` (the schema DDL, not a file copy — hazard
#0200), composer Scarlatti, catalogue `K`, from the 69 DCML sonatas only, Tier 2 from the expert labels (S2), our
inference runnable beside it for S4's held-out test. Its catalogue is `docs/Tier6_Reference/scarlatti_catalogue.yaml`,
written by `tools/corpus/dcml_catalogue.py` from DCML's metadata (facts only: number, title, key, metre, date). The
build takes a PROFILE -- catalogue, exclusions and roots as parameters, Bach's the default -- so one chain builds both
databases; Scarlatti's has no played and no committed root, only its DCML root.
*As built:* `canonical_profile` (BACH, SCARLATTI: catalogue, exclusions, manifest, identities paths); every entry
point -- input fingerprint, currency plan, full build, certify -- takes it, BACH the default; a root a profile
lacks is '' in `SourceRoots`, and invariant 19 has nothing to hold without one. `K` is Domenico Scarlatti's
catalogue, reached only through a DCML name (`dcml_k096_01.mid`). `tools\corpus\build_scarlatti.cmd`. First
rehearsal: 69 movements, every one metred, harmony and cadences transcribed for all 69 (260 key areas, 809
cadences), non-chord-tone roles derived over the expert harmony (63,979 notes) -- certify GREEN at the first run. Readers: `build_samples` takes the canonical path on its own
(`vMovement`); `subject_geometry.yaml` stays frozen (already irreproducible: 80 of its 121 Scarlatti subjects come
from pieces the current DB does not hold) and says so. ~20 doc sentences describing Scarlatti as legacy MIDI are
rewritten in the same commit (list in the S7 record).

**S8 — the `scarlatti` genre** (its own design doc, `docs/Tier3_Design/scarlatti_genre.md`, after S7). Study first:
form (halves, key scheme, the correspondence of the two halves' endings), cadence architecture, phrase lengths from
`tPhrase`, harmonic rhythm, sequences, texture of the two hands, length. Then the engine gaps, each a ruling:
- **binary form with a real modulation**: the only binary Form (`periodic`) is shelved with the dances, its medial key
  is a 2-bar gesture and always the dominant (no relative-major path);
- **repeats**: A004 forbids rendered repeats until repeat barlines are engraved — Scarlatti's form IS its repeats;
- **keyboard texture**: melody over figuration/chords; the surface algebra is built and dormant, and `todo.md` ties
  its revival to unshelving the dance family.
*Study done (2026-10-08), the design written:* `scarlatti_genre.md` -- 68 of 69 two repeated halves, A 40-54% of
the length; major A closes in V (31/32), minor in v 13, ♭III 10, a half close on V of i 9 (the "i (13)" of §2.4
settled); the end-aligned rhyme strong in 9, absent in 19 (a lower bound, an early sample); phrases of 4/3/2 bars
commonest; HC 250 of 809 cadences. R7 decided 2026-10-09 (`scarlatti_genre.md` §5): A004 kept, the halves
written out once; G1-G3 open, G4 (engraved repeats) after his ear on G1-G3. **G1 built 2026-10-09** (the
measured binary plan on `periodic`; `scarlatti_genre.md` S4 G1 *As built*).

## 5. The re-mine map (from the 2026-10-08 dependency survey)

### 5.1 Live-read, regenerated in S6, each a hard stop

interior_cadence (inventions, sinfonias) · entry_spacing, panel_layout, invention_journey (inventions) ·
prelude_journey, break_grammar (preludes, motion_preludes) · register_frame (preludes, inventions; preludes_3v to be
verified) · spun_cost_rates · `_corpus/chord_quality`, `half_bar_clock` · `data/grammars/close_shape.yaml` (promoted)
· `woven/journey_transitions` · `data/cadences/bach_finals*.json` (already owed since 2026-09-29) ·
`nvoice/episode_sequences`, `episode_idiom` · `toccata/t1, t2, seq` · `cello_preludes/*` → `bowed_prelude/walk_free`
· `data/grammars/device_schedule/preludes.yaml` (key fallback, id 1575).
The `preludes` slice CONTAINS BWV 806-811/1 and `cello_preludes` is BWV 1007-1012/1: S1/S2/S5 move them directly.

### 5.2 Not affected
Notes-, metre- or catalogue-only artefacts (`_corpus/` peer_*, canon_*, countersubject_*, subject_*, tonal_answer,
genre_length, final_sonority; weave_grammar; sequence_spans; swell_corun; nvoice weave_support_4v, parts_census,
part_homes, ...) — but S3's full rebuild re-stamps every id-carrying file (2026-09-29 procedure).

### 5.3 Constants measured from the tonal layers (stale after S3/S4)
`constants_harmonic_grammar` (root motion, circle runs, dominant qualities), `constants_phrase_grammar`
(PHRASE_CLOSES, authentic share), `detect_modulate.MODULATE_MIN_BARS` evidence, `journey_mode_balance`,
`journey_planner` excursion tables, `CORPUS_CADENCE_TYPES` (gains `evaded` in S2).

## 6. Hard stops

The general ones (way_of_working), plus: a certify failure on a rebuild; an S1/S2 prediction of "byte-identical
elsewhere" that fails; an S4 rule that regresses a held-out layer; any live-read table moving where §5 says it
should not.

## 7. Rulings

Ruled by the operator 2026-10-08:

- **R1 — BWV 806-817 prefer the DCML score**; the MIDI stays, non-preferred.
- **R2 — cello: DCML is the COMPARATOR** closing the OPEN items; the committed sources stay the cello's text.
- **R4 — chord vocabulary is EXTENDED** (augmented, minor-major 7, augmented sixths) rather than mapped down; the
  quality readers (`quality_draw`, `quality_invariants`, ...) learn the new members.
- **R6 — DCML-derived STATISTICS may be committed** under `data/mined/`; DCML scores and TSVs stay external.

Following from R1, proceeding unless vetoed:

- **R3 — expert authority in Tier 2**: certify accepts `method = dcml` rows, a cadence type `evaded`, sub-beat spans
  and same-root neighbours that differ in bass (inversion) for that method only.
- **R5 — new relations** `tMovementRepeat` and `tPhrase` in the entity model.

S8's **R7** — lift A004 for genres whose form is repeated halves, with repeat barlines engraved — was decided
2026-10-09 without the lift: A004 kept, G4 built only after his ear (`scarlatti_genre.md` §5).
