# `corpus/samples/` — per-piece `.note` openings for gesture analysis

These are the per-piece openings from the corpus databases. `tools/corpus/build_samples_cli.py` writes each composer's folder in the main checkout. Each opening has a `.note` score for gesture work and a `.mid` for listening. The databases beside them serve whole-piece analysis.

**Downstream:** `tools/corpus/build_subjects_cli.py` extracts the opening SUBJECT + its bass
from these into `corpus/subjects/<composer>/` (see `corpus/subjects/_readme.md`), and
`analyse_subject_geometry.py` measures those into `data/counterpoint/subject_geometry.yaml`.
`tools/corpus/build_subject_geometry.py` runs that whole chain in one command.

**For gesture analysis, read the `.note` — it is a score in text.** The `.mid` alongside is
a lossy 120-BPM re-render with **no key/meter/tempo** (bar structure is unrecoverable
from it without re-inferring); only use it to *listen*, never to analyse.

**These samples are for gesture analysis only.** Any *musical* analysis — harmony, form,
whole-piece structure, feature extraction — is read from the corpus DB, not from here
(operator ruling 2026-07-10; see CLAUDE.md "Musical Analysis"). The `.note` opening is
the head-gesture vocabulary source (`tools/corpus/run_extract_vocab.py`).

## A file = metadata header + note table

```
## sourceFile E:\Music\...\No.1 in D, TWV33 1.mid
## notes 128
## polyphony 2
## inferpitch D
## infermode major
## timenum 3
## timeden 8
## tempo 64
## tracks 2
## numinstruments 1
## instruments Acoustic Grand Piano
offset,midi,duration,track,length,bar,beat,pitch,lyric
0,69,0.0625,53416,,1,1,A4,
0,54,0.125,53417,,1,1,F#3,
0.0625,74,0.0625,53416,,1,1.5,D5,
...
```

### Header — `## key value`, one per line
| key | meaning |
|---|---|
| `sourceFile` | original MIDI path (piece identity) |
| `notes` | note count **in the DB**. For the baroque openings this is the extract depth (≤128); for bach/scarlatti (full pieces) it is the *true* total — but the file still lists only the first ≤128. |
| `polyphony` | max simultaneous notes (voice density) |
| `inferpitch` / `infermode` | **inferred** home key (e.g. `D` / `major`). Inferred from the opening — it can be wrong; audit it against the triad the notes actually spell. |
| `timenum` / `timeden` | time signature (`3`/`8`, `4`/`4`, …). Bar length = `timenum/timeden` **whole notes** (3/8 → 0.375). |
| `tempo` | BPM (integer). `99` is the default filled where the source had none. |
| `tracks` | number of voices/parts (empty tracks were dropped) |
| `numinstruments` / `instruments` | distinct GM instruments; the names are the source's GM program, often arbitrary — do not read character into "Trombone"/"Guitar". |

### Note table — CSV; the header row is the first non-`##` line
| column | meaning / unit |
|---|---|
| `offset` | onset in **whole notes** from the piece start (0 = start; already shifted). 1=whole, 0.5=half, 0.25=quarter, 0.125=8th, 0.0625=16th, 0.03125=32nd. **Exact** in the canonical-schema samples (`bach/`, since 2026-11-15): a fraction in lowest terms (`3`, `1/4`, `1711/480`, from the MIDI ticks). The legacy-schema composers' samples are 6-digit decimals. Parse it with `Fraction(text)`, never `float(text)`: `Fraction` reads both forms. |
| `midi` | MIDI number (60 = C4) |
| `duration` | note length in **whole notes**. It takes the same form as `offset` (exact in the canonical samples). |
| `track` | voice id — **distinct `track` values = separate voices/hands.** Group by `track` to read each line. |
| `length` | unused (empty) |
| `bar` | 1-based bar number |
| `beat` | 1-based beat within the bar, fractional (e.g. `2.5`), in units of the time-signature denominator |
| `pitch` | note name + octave (`C4`, `F#3`) — read a voice's line straight off this column |
| `lyric` | unused (empty) |

Rows are ordered by onset, then top pitch first at a tie.

**Rows sharing a `track` AND an `offset` are ONE hand's chord (a *grip*, vocabulary.md S5), never two voices.**
Its LINE is one of its rows: the upper hand's line is its TOP row, the lower hand's its BOTTOM row (the bass); the
other rows are grip tones struck with it. A composed `.note` (the same `offset`, `midi`, `duration`, `track` columns)
whose chord's line is not its lowest row names that row in a `<stem>.lines` sidecar beside it (CSV
`offset,track,midi`; G3d design S7.1) -- `tools/check_piece_cli.py` reads it, and with no sidecar every chord's
line is its lowest row. A sample here has no sidecar; read a chord by its hand, as above.

## Reading grammar off it
1. **Header first**: key, meter, tempo, `tracks`/`polyphony` → texture and frame.
2. **Split by `track`** → each voice; read `pitch` for the line, `duration` for rhythm.
3. **Same `offset` across tracks** = simultaneity (chord / counterpoint); same `offset` WITHIN a track = that
   hand's grip (above). A pitch that
   **recurs at successive offsets** = a pedal / repeated axis-tone (a Telemann-fantasia
   hallmark; watch it *migrate* between hands = carrier swap).
4. **`bar`/`beat`** give metric position for free — no tick math needed.
5. **Sequence / Fortspinnung**: a short pitch cell repeating transposed over a
   stepwise-moving bass.
6. **Trust the notes over the label**: if `inferpitch` disagrees with the opening triad,
   the notes win.

## Gotchas
- Comment lines start with `##`; everything after the CSV header row is data.
- Times are **whole notes**, not seconds or MIDI ticks.
- Only the first ≤128 notes are here (`build_samples --limit`) — enough for opening/gesture
  grammar, not full form/development.
- **Need the whole piece** (form, development — past the opening)? That is *musical*
  analysis: read the corpus DB directly (`corpus/<composer>.db`), per CLAUDE.md
  "Musical Analysis" — the baroque DBs hold full pieces. `.note` files stay openings for
  gesture work; for a one-off legible full dump you may run
  `build_samples.py --full --piece <id> <composer>` (writes
  `samples_full/<composer>/<id>_<name>.note`), but the DB is the analysis source.
- Regenerate: `PYTHONPATH=. python tools/corpus/build_samples_cli.py --corpus <corpus>
  --samples <this dir>` (run `tools/ensure_vpiece.py` first so every DB has `vPiece`).
  The ≤128 opening depth of the samples here is set by `build_samples --limit`; the
  baroque corpus DBs themselves now hold full pieces (`build_baroque`, like
  bach), so `--full` on-demand extraction works for them too. `scarlatti.db` is canonical-schema
  since 2026-10-08 (69 DCML sonatas, dcml_programme.md S7): `build_samples` reads it through
  `vMovement`, and the `scarlatti/` samples here still come from the retired 1,048-piece MIDI corpus
  until they are regenerated.

*This directory is gitignored except this README; the `.note`/`.mid` are generated, not tracked.*
