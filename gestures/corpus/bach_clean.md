# `bach_clean.db` — schema reference

The cleaned JSB-only corpus: 882 pieces, 2,547 tracks, 1,040,073 notes, one
movement per row. Built by `analysis/build_bach_clean.cmd` (source build →
decoration tiers T1–T6 → `certify_build.py`). Tables and fields are listed
**alphabetically**.

**Conventions.** `offset`/`off_lo`/`off_hi`/`onset`/`span`/`dur` are in **whole
notes**; `bar` is **1-based**; `voice` is `'S'|'A'|'T'|'B'`; pitch classes are
0–11 with 0 = C; `midiNote` is a MIDI number (60 = C4). Derived tables carry
`method` (the algorithm that wrote the row) and `run_date` (ISO date) for
provenance. Order a piece's notes by **`rawOffset`** — `Offset` is quantised.

---

## Tables

### tCadence — detected cadences (3,455)
| field | type | meaning |
|---|---|---|
| `bar` | INT | bar of the cadential arrival |
| `confidence` | REAL | detector confidence (0–1) |
| `id` | INT PK | |
| `is_final` | INT | 1 = the piece's last cadence |
| `key` | TEXT | key the cadence is in, e.g. `G major` |
| `method` | TEXT | `degree-arrival` |
| `onset` | REAL | onset of the arrival |
| `piece` | INT | → `tPiece.ID` |
| `run_date` | TEXT | |
| `strength` | INT | 5 = PAC, 4 = IAC, 3 = deceptive/plagal, 2 = HC/Phrygian, 0 = unknown |
| `type` | TEXT | `PAC`, `IAC`, `HC`, `deceptive`, `plagal`, `Phrygian`, `unknown` |

### tCell — corpus-wide melodic cells, TF-IDF ranked (22,531)
| field | type | meaning |
|---|---|---|
| `df` | INT | document frequency (pieces containing the cell) |
| `id` | INT PK | |
| `idf` | REAL | inverse document frequency |
| `intervals` | TEXT | the cell: signed semitone steps, comma-separated (`4,3,-3`) |
| `label` | TEXT | `distinctive` or `genre-general` |
| `method` | TEXT | `interval-ngram` |
| `n` | INT | cell length in intervals (always 3) |
| `run_date` | TEXT | |
| `tf` | INT | total occurrences across the corpus |

### tCellOccurrence — where each cell occurs (1,032,453)
| field | type | meaning |
|---|---|---|
| `cell` | INT | → `tCell.id` |
| `id` | INT PK | |
| `method` | TEXT | `interval-ngram` |
| `off_hi` | REAL | end of the occurrence |
| `off_lo` | REAL | start of the occurrence |
| `piece` | INT | → `tPiece.ID` |
| `run_date` | TEXT | |
| `voice` | TEXT | |

### tComposer — composer dictionary, inherited from `bach.db` (2,788)
| field | type | meaning |
|---|---|---|
| `Baroque`, `Classical`, `Romantic`, `Modern` | — | period flags |
| `Birth`, `Death` | — | years |
| `FirstNames`, `Surname`, `FullName` | — | name parts |
| `hidden` | INT | 1 = suppressed from listings |
| `ID` | INT PK | `tPiece.composer` → here (118 = J. S. Bach) |
| `Nationality` | — | |

### tDurHist — per-voice duration histogram (19,451)
| field | type | meaning |
|---|---|---|
| `count` | INT | how many notes of that duration |
| `dur` | REAL | duration value (PK part 3) |
| `piece` | INT | PK part 1 |
| `voice` | TEXT | PK part 2 |

### tFigureShape — melodic figure segmentation (259,074)
| field | type | meaning |
|---|---|---|
| `id` | INT PK | |
| `off_hi`, `off_lo` | REAL | figure span |
| `piece` | INT | → `tPiece.ID` |
| `shape` | TEXT | `leap`, `arpeggio`, `walk`, `scale`, `neighbour`, `hold` |
| `voice` | TEXT | |

### tHarmony — chord-by-chord harmonic analysis (467,571)
| field | type | meaning |
|---|---|---|
| `bass_pc` | INT | sounding bass pitch class |
| `confidence` | REAL | |
| `function` | TEXT | `tonic`, `predominant`, `dominant`, `tonicisation`, `other` |
| `id` | INT PK | |
| `inversion` | INT | 0 = root position, 1 = first, … |
| `local_key` | TEXT | key in force, e.g. `D major` |
| `method` | TEXT | `template+keyarea` |
| `onset` | REAL | chord onset |
| `piece` | INT | → `tPiece.ID` |
| `quality` | TEXT | `major`, `minor`, `dom7`, `major7`, `minor7`, `diminished`, `dim7`, `halfdim7`, `augmented` |
| `root_pc` | INT | root pitch class |
| `run_date` | TEXT | |
| `span` | REAL | chord duration |

### tInstrument — instrument dictionary (132)
| field | type | meaning |
|---|---|---|
| `ID` | INT PK | `tTrack.instrument` → here |
| `keyboard` | INT | flag |
| `midiNumber` | INT | General MIDI program |
| `name` | TEXT | |
| `polyphonic` | INT | flag |
| `stringed` | INT | flag |

### tKeyArea — bar-range key regions (17,639)
| field | type | meaning |
|---|---|---|
| `bar_hi`, `bar_lo` | INT | inclusive bar range |
| `confidence` | REAL | |
| `id` | INT PK | |
| `key` | TEXT | e.g. `D major` |
| `method` | TEXT | `anchored` (home key, pinned) or `detected` |
| `mode` | TEXT | `major` or `minor` |
| `piece` | INT | → `tPiece.ID` |
| `run_date` | TEXT | |

### tMeta — piece header, key/value (15,423)
| field | type | meaning |
|---|---|---|
| `ID` | INT PK | |
| `piece` | INT | → `tPiece.ID` (unique with `type`) |
| `type` | TEXT | see below |
| `value` | ANY | |

Types: `authkey`, `badkey`, `bar_unreliable`, `bwv`, `copyright`,
`delete_reason`, `infermode`, `inferpitch`, `keymode`, `keypitch`, `occasion`,
`polybar`, `polyphony`, `tempo`, `text`, `timeden`, `timenum`,
`timing_exactness`, `timing_unreliable`, `transpose`, `transposemode`,
`transposepitch`. Note `inferpitch`/`infermode` are unreliable — use
`keypitch`/`keymode`.

### tMotion — voice-pair motion at each onset (954,864)
| field | type | meaning |
|---|---|---|
| `hidden` | INT | 1 = hidden (direct) perfect |
| `id` | INT PK | |
| `into_perfect` | INT | 1 = arrives on a perfect consonance |
| `motion` | TEXT | `oblique`, `similar`, `contrary` |
| `offset` | REAL | |
| `parallel_perfect` | INT | 1 = parallel fifth/octave |
| `piece` | INT | → `tPiece.ID` |
| `voice_pair` | TEXT | alphabetical pair, e.g. `B-S` |

### tNote — the notes (1,040,073)
| field | type | meaning |
|---|---|---|
| `bar` | INT | 1-based, rebarred against `tTimeSignature` |
| `beat` | REAL | beat within the bar |
| `Duration` | REAL | notated duration (from the IOI, not the MIDI gate) — trustworthy only where `durationDoubt IS NOT NULL` |
| `durationDoubt` | INT | tri-state: `0` = recovered, checks out · `1` = recovered, a guess · **`NULL` = never recovered**, so `Duration` is the unrepaired binary-ladder value (196 pieces, 257,181 notes). Filter on `IS NOT NULL`, **never** on `= 0` — see finding #0203 |
| `ID` | INT PK | |
| `midiNote` | INT | → `tScale.ID` |
| `Offset` | REAL | quantised onset |
| `rawDuration` | REAL | raw MIDI **gate time** — not notation; use `Duration` |
| `rawOffset` | REAL | un-quantised onset — **order by this** |
| `track` | INT | → `tTrack.ID` |
| `voice` | TEXT | |

### tNoteDeco — per-note melodic/metric decoration, 1:1 with `tNote` (1,040,073)
| field | type | meaning |
|---|---|---|
| `beat_strength` | REAL | 1.0 downbeat, 0.75, 0.5, 0.25 |
| `contour` | TEXT | `up`, `down`, `same` |
| `degree` | INT | scale degree 1–7 in the **home** key |
| `inflection` | INT | chromatic alteration of that degree: −1, 0, +1 |
| `leap_or_step` | TEXT | `step` (≤2 st) or `leap` |
| `mel_interval` | INT | signed semitones from the previous note in the voice |
| `note_id` | INT PK | → `tNote.ID` |
| `on_beat` | INT | 1 = on a beat |
| `piece` | INT | → `tPiece.ID` |
| `pitch_class` | INT | 0–11 |
| `voice` | TEXT | |

### tNoteRole — harmonic role of every note, 1:1 with `tNote` (1,040,073)
| field | type | meaning |
|---|---|---|
| `confidence` | REAL | |
| `flagged` | INT | 1 = suspect, needs review |
| `local_degree` | INT | scale degree 1–7 in `local_key` |
| `local_inflection` | INT | chromatic alteration in `local_key`: −1, 0, +1 |
| `local_key` | TEXT | key in force at this note |
| `method` | TEXT | `harmony+deco` |
| `note_id` | INT PK | → `tNote.ID` |
| `piece` | INT | → `tPiece.ID` |
| `role` | TEXT | `chord`, `passing`, `appoggiatura`, `neighbour`, `escape`, `suspension`, `anticipation`, `pedal` |
| `run_date` | TEXT | |

### tPiece — one row per movement (882)
| field | type | meaning |
|---|---|---|
| `composer` | INT | → `tComposer.ID` |
| `file` | TEXT | source filename |
| `ID` | INT PK | |
| `name` | TEXT | canonical title, e.g. `BWV0781 Invention in G Major`; NULL = out of scope |
| `origin` | TEXT | `midi` |
| `path` | TEXT | source directory |
| `sourceFile` | TEXT | full source path (unique with `origin`) |

### tPieceClass — per-piece classification (882)
| field | type | meaning |
|---|---|---|
| `confidence` | REAL | overall |
| `form_conf` | REAL | |
| `form_type` | TEXT | `through_composed`, `binary`, `fugue`, `ritornello` |
| `id` | INT PK | |
| `idiom` | TEXT | `cantabile_melodic`, `mixed`, `running_figuration`, `arpeggiated`, `walking`, `scalar`, `low_data` |
| `idiom_conf` | REAL | |
| `method` | TEXT | `authored-heuristic` |
| `piece` | INT | → `tPiece.ID` |
| `run_date` | TEXT | |
| `texture` | TEXT | `homophonic`, `imitative`, `fortspinnung` |
| `texture_conf` | REAL | |

### tPieceMetric — per-piece size metrics (882)
| field | type | meaning |
|---|---|---|
| `harmonic_density` | REAL | `tSlice` rows per whole note |
| `n_notes` | INT | |
| `note_density` | REAL | notes per whole note (not per bar) |
| `piece` | INT PK | → `tPiece.ID` |
| `span_bars` | INT | length in bars |

### tScale — MIDI-number ↔ name dictionary (128)
| field | type | meaning |
|---|---|---|
| `ID` | INT PK | MIDI number 0–127 |
| `note` | TEXT | letter + accidental, sharp-spelled |
| `octave` | INT | |

### tSection — rhetorical sections (2,639)
| field | type | meaning |
|---|---|---|
| `bar_hi`, `bar_lo` | INT | inclusive bar range |
| `confidence` | REAL | |
| `id` | INT PK | |
| `kind` | TEXT | tonal content: a key name, or `modulating` |
| `method` | TEXT | `degree-arrival` |
| `phase` | TEXT | `exordium`, `body`, `conclusion` |
| `piece` | INT | → `tPiece.ID` |
| `run_date` | TEXT | |

### tSequenceCand — candidate melodic sequences (8,005)
| field | type | meaning |
|---|---|---|
| `id` | INT PK | |
| `off_hi`, `off_lo` | REAL | span of the sequence |
| `period` | REAL | length of one leg |
| `piece` | INT | → `tPiece.ID` |
| `transposition` | INT | signed semitones between legs |
| `voice` | TEXT | |

### tSlice — vertical sonority, one row per sounding onset (678,680)
| field | type | meaning |
|---|---|---|
| `bass_pc` | INT | lowest sounding pitch class |
| `id` | INT PK | |
| `n_sounding` | INT | number of sounding voices |
| `offset` | REAL | |
| `piece` | INT | → `tPiece.ID` |
| `pitchset` | TEXT | distinct sounding pitch classes, sorted, comma-separated (`0,2,4`) |

### tTheme — thematic statements (33,239)
| field | type | meaning |
|---|---|---|
| `confidence` | REAL | |
| `id` | INT PK | |
| `method` | TEXT | `head-restatement` |
| `off_hi`, `off_lo` | REAL | span of this statement |
| `piece` | INT | → `tPiece.ID` |
| `ref_hi`, `ref_lo` | REAL | span of the reference (head) it matches |
| `role` | TEXT | `head` (one per piece), `subject`, `answer` |
| `run_date` | TEXT | |
| `voice` | TEXT | |

### tTimeSignature — MIDI-authoritative metre, one row per change (1,415)
| field | type | meaning |
|---|---|---|
| `denominator` | INT | |
| `id` | INT PK | |
| `numerator` | INT | |
| `onset` | REAL | where the signature takes effect |
| `piece` | INT | → `tPiece.ID` |

### tTrack — the voices of a piece (2,547)
| field | type | meaning |
|---|---|---|
| `ID` | INT PK | |
| `instrument` | INT | → `tInstrument.ID` |
| `name` | TEXT | track name |
| `number` | INT | track index within the piece |
| `piece` | INT | → `tPiece.ID` |

### tVertical — vertical interval per voice pair per onset (1,196,688)
| field | type | meaning |
|---|---|---|
| `consonance` | TEXT | `perfect`, `imperfect`, `dissonant` |
| `id` | INT PK | |
| `interval_class` | INT | 0–6 |
| `offset` | REAL | |
| `piece` | INT | → `tPiece.ID` |
| `semitones` | INT | distance `voice_hi` − `voice_lo`, always ≥ 0 |
| `voice_hi`, `voice_lo` | TEXT | upper / lower voice |

### tVoiceSpan — per-voice range (2,547)
| field | type | meaning |
|---|---|---|
| `ambitus_hi`, `ambitus_lo` | INT | absolute MIDI extremes |
| `piece` | INT | PK part 1 |
| `register` | TEXT | `low`, `middle`, `high` |
| `tessitura_hi`, `tessitura_lo` | INT | inner working range (MIDI), narrower than the ambitus |
| `voice` | TEXT | PK part 2 |

---

## Views

All `v*` views join the base table to `tPiece` and add `name`; the ones with
extra content are noted.

| view | content |
|---|---|
| `vCadence` | `tCadence` + piece name |
| `vCell` | `tCellOccurrence` × `tCell` × `tPiece` — occurrence with its intervals, `df`, `idf`, `label` |
| `vHarmony` | `tHarmony` + piece name |
| `vKeyArea` | `tKeyArea` + piece name |
| `vNote` | notes with instrument, pitch name (`s.note‖s.octave`) and `sourceFile`, ordered by `tNote.ID` |
| `vNoteDeco` | `tNoteDeco` + the note's `midiNote`, `bar`, `beat`, `offset`, `duration` |
| `vNoteRole` | `tNoteRole` + note position, piece name, and home-key `degree` |
| `vPiece` | **the main entry point** — one row per piece with `Tracks`, `Notes`, `NumInstruments`, `Instruments`, and the `tMeta` header flattened into columns (`KeyPitch`, `KeyMode`, `InferPitch`, `InferMode`, `TimeNum`, `TimeDen`, `Tempo`, `BWV`, `Occasion`, `Polyphony`); missing values become `'missing'` / `0` / `'None'` |
| `vPieceClass` | `tPieceClass` + piece name + `occasion` from `tMeta` |
| `vSeams` | gaps ≥ 1 whole note where no note sounds — `piece_id`, `sourcefile`, `silence_offset`, `silence_duration` |
| `vSection` | `tSection` + piece name |
| `vSlice` | `tSlice` without `id` |
| `vTheme` | `tTheme` + piece name |
| `vWork` | per-piece `bwv`, `occasion`, `keypitch`, `keymode`, distinct `voices` count, and `in_scope` (= `name IS NOT NULL`) |

## Indices

`iCellOcc` on `tCellOccurrence(cell)` · `Piece_Meta` UNIQUE on `tMeta(piece, type)` ·
`idx_tNote_track_offset` on `tNote(track, Offset)` · `SourceOrigin` UNIQUE on
`tPiece(sourceFile, origin)` · `idx_tTrack_piece` on `tTrack(piece)`.
