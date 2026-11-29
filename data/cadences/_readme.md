# cadences

The **cadence family grammar** (design of record: `docs/Tier3_Design/cadence_redesign.md`).
The FINAL close is a corpus-weighted FAMILY drawn by a seeded variant; every INTERIOR joint is a
light gesture (D017). Three data files decide, on three orthogonal data-driven axes, how every
cadence is chosen and realised:

```
structure -> slot              (cadence_planner.assign_slot, by tension/role)
slot / genre / mode / texture  -> the family draw   (cadence_select.draw_final / draw_interior)
weight + clausula + metre      -> template          (the renderer stamps the chosen shape)
```

`final_family.yaml` and `weight.yaml` hold the decision tables; `templates.yaml` holds the
clausula shapes. The planner (`src/planner/cadence_planner.py`) owns the seed and where each
cadence sits (A005: RNG in the planner). `src/cadence/` loads, decides, and renders:
`cadence_grammar.py` parses the two tables into frozen models (defensively — assume the YAML is
faulty), `cadence_select.py` runs the pure family draw, and `cadence_template.py` /
`cadence_renderer.py` stamp the chosen shape into absolute-time Notes. A template's BASS
durations are also its cadence's harmonic rhythm: the harmonic grid starts each cadence harmony
where the bass moves to a new degree, and the renderer refuses a grid split anywhere else
(#0393), so retiming a template's bass retimes its grid with it. The minor Picardy third
is raised ONCE: on the driver path by the harmonic grid's major tonic slot, without a grid by
the renderer's pre-grid rule (#0387). The enumeration names, file paths and thresholds are code constants in
`src/common/constants_cadence.py` — only the tables are data (A003).

Realisation **weight** (`comma < light < full < grand`) grades the GESTURE breadth, replacing the
old 1–5 strength scalar: interior joints draw `comma`/`light` (a one-bar breath), the final a
`full` 2-bar close or the `grand` 3-bar flourish. Only the final is a full stop.

## `final_family.yaml`

The FINAL close as a family (`cadence_grammar.load_final_family`):

- **`soprano_menu`** — the approach clausulae keyed by the degree they LAND on. `land_1` = the
  PERFECT closes (soprano→1, the OCTAVE final): `neighbour` (1‑7‑1, the commonest Bach close),
  `turn` (`cadenza_finale`), `descent` (`cadenza_piana`, major-only), `grand` (`cadenza_grande`,
  the 3-bar flourish, major-only). `land_3` = the IMPERFECT close (soprano→3, the TENTH final):
  `tenth` (`final_tenth`, soprano 1‑7‑1‑3 over the neighbour's 4‑5‑1 bass — the leading tone
  resolves to the tonic before the third arrives, #0402) and `ninth` (`final_ninth`, the 9‑8).
  Each entry carries `modes` (mode gate), `suspension` (whether a drawn suspension applies) and `weight`.
  The loader REJECTS a family whose `land_1` menu lacks the `neighbour` close (§7.8).
- **`bass_menu`** — the bass-clausula axis (D004), separate from the soprano. Currently the one
  self-prepared `4‑5‑1`; the 2‑5‑1 / arpeggiated closes are the next extension.
- **`voicing_weights`** — the 2-voice final sonority draw (§4.5): `octave` (soprano 1) vs `tenth`
  (soprano 3). Governs which landing, then the clausula is drawn among the closes that land there.
- **`picardy_major_pct`** — of the minor finals that sound a third (the tenth closes), the % that
  raise it to a major (Picardy) third (§4.4). Ear-tunable per genre.
- **`profiles`** — the `final_family` knob (D016): which region of the family a genre draws from.
  `authentic` (the default, every genre unless it opts out), `plain` (a dance, no flourish),
  `grand` (a prelude leans grand), `attacca_half` / `attacca_phrygian` (opt into a
  half/Phrygian final for a movement continuing attacca; Phrygian is minor-gated). Each names the
  allowed `functions` (with draw weights) and `grand_pct` (how often the flourish is drawn).

## `weight.yaml`

The realisation weight table (`cadence_grammar.load_weight_model`):

- **`order`** — the four weights, lightest to heaviest.
- **`gesture`** — per weight: `max_bars` and whether a suspension / trill / hemiola may attach and
  whether the tonic lands full-bar on the downbeat.
- **`by_slot`** — the weights each structural slot may draw. `final` draws `full`/`grand`; every
  INTERIOR slot lists only `comma`/`light`. The loader REJECTS an interior slot that offers a
  full/grand weight — the mechanical half of the D017 cap (§6.3).

## `templates.yaml`

One entry per clausula, keyed by **schema name** then by **metre** (the structural soprano+bass
line; `load_cadence_template` validates it defensively — degrees `1..7`, durations in
`VALID_DURATIONS`/`CADENCE_BROADENING_DURATIONS` summing to `bar_length(metre) * bars`). The
renderer voices octaves and enharmonic spelling; the final closes land the tonic full-bar on the
resolution downbeat (in the bass: `final_tenth`'s soprano splits that bar into the resolving
tonic and the third).

**Live templates.** The family draws: `final_neighbour` (1‑7‑1), `final_tenth` (1‑7‑1‑3, the
tenth close, #0402), `final_ninth` (the 9‑8 tenth close),
`cadenza_finale` (turn), `cadenza_piana` (descent), `cadenza_grande` (flourish), `comma` (the
interior/medial light close), `half_cadence`, `phrygian_cadence`. `cadenza_composta` is the IAC
default (`CADENCE_TEMPLATE_FOR_TYPE`). Reference/legacy shapes not drawn by the family:
`cadenza_doppia`, `cadenza_semplice`, `cadenza_trillata`.

## `bach_finals.json` (the RETRIEVED close vocabulary)

For a RUNNING / continuous-flow piece the final is not a stamped clausula but a **real Bach final**
drawn from this vocabulary (operator ruling 2026-08-21; `src/cadence/cadence_retrieval.py`,
`docs/Tier3_Design/unified_close.md`). Built once from `canonical.db` by
`tools/research/extract_bach_finals.py` (main checkout only) — compose never touches the DB. One entry per
`is_final` cadence's closing two-bar window, storing:

**The window is the movement's last two bars, cut ON THE BARLINE** (operator ruling 2026-09-21,
#0425), off the corpus's own bar grid (`analysis.io.canonical_grid`: `tMovement.origin_tick` plus
the metre RELATION, the one reader that already treats a numerator-1 signature as an anacrusis
marker rather than a metre). It used to be cut back from the last sounding note's END, which is a
barline only where the music happens to stop on one — 584 of the 1102 candidate movements opened
off one, so Bach's downbeat sounded off ours at the window's phase. **A movement whose window no single bar
length governs is refused BY NAME and counted out** (#0525; the extractor prints the list), and the
`metre` an entry carries is the WINDOW's, never the movement's head signature — BWV 212.4 and 212.6
close in 4/4 under a 3/4 head, and storing the head is what made 212.4 the only 3-voice major close
the vocabulary offered in 3/4.

- scalar descriptors of the outer frame (`mode`, `metre`, `tonic_pc`, `subdivision`, `distinctness`,
  `hi_range`, `final_pc_hi/lo`, `bars`, `voice_count`, `bwv`), measured on the verticals and the
  two-voice outer strata. `subdivision` is the window's MEDIAN note and is descriptive only (how far
  the close broadens): no draw gates on it;
- **`body_currency`** — the currency (`common.currency` classes: `8th`, `16th`, `16th_triplet`,
  `32nd`) of the movement body this final closes, every note starting before the window (`null`
  when nothing precedes it). A running piece draws only a final written after a body in its own
  currency, and only if the lines it would STAMP still run at least that fast -- judged at the draw
  on the drawn lines, not stored (`cadence/finals_surface.py`). So Bach's broadened arrival is kept,
  and a chorale's, a held chord's or a quarter-note close is not;
- **`verticals`** — per attack `[onset, span, [sounding midi, top→bottom]]`, the readable projection
  of the window (no draw reads it: a sample cannot say which note or voice sounds it, #0352/#0394);
- **`voices`** — the true per-actuator voice lines (each note `[onset, dur, midi]`), register-sorted
  top→bottom; the source of every draw. Which walk reads them is the close's LINE-SOURCE ROW
  (`line_sources.yaml`, below): a **two-voice** close is the landing frame, reading its two landing
  voices (`finals_geometry.landing_voice_lines`, #0394); a **three-or-more-voice** close is the actuator
  voices, reduced to the piece's voice count by register (`cadence_retrieval_voices._reduce_to_n_voices`).

**A two-line close is not always a cadence.** The landing voices keep the top and bottom of the final
sonority and drop the rest; where the cadence lived in the dropped voices (a chorale prelude's inner
voices, BWV 604; an organ tonic pedal, BWV 531/535/536/541) the pair states no V-I. A Form that must close
on one (`CompositionModel.final_frame_authentic`, the imitative Form, operator ruling 2026-09-29) walks
past such a frame at the draw (`src/cadence/finals_clausula.py`; 30 of the 179 two-line finals), and past a
pair that never sounds the leading tone (its dominant a bare fifth, heard modal: BWV 1002's frame, 2026-10-06;
all 19 of Bach's two-voice inventions and duetti sound it), and past a pair whose bass is not on the tonic
when the top arrives (BWV 839: its bass rests on the final downbeat and the frame held it over). The file is
unchanged: this is a property of the pair a piece draws, not of the stored window.

The pitches are absolute MIDI beside the source tonic, so a consumer re-keys by a pitch-class delta
and seats each voice into its own instrument's register (`cadence_gesture_render`: line k, top line first,
sounds in the k-th part of the piece's CLOSE ORDER, `src/common/close_order.py`, the foundation last). Rebuild:
`python tools/research/extract_bach_finals.py --db <canonical.db> --out data/cadences/bach_finals.json`.

Which (mode, metre, voice count) requests have any final is measured by
`cadence.final_coverage.final_drawable`, through the same line-source row as the draw, and the brief
resolver offers a piece only the metres it admits.

## `bach_finals_rebarred.json` (the compound closes in their sibling metres)

His ruling (a1), 2026-10-02: the eighth-note compound metres serve one another -- a 12/8 bar is two 6/8
bars, a 6/8 bar two 3/8 bars. So each 3/8, 6/8 and 12/8 movement's close is cut AGAIN as two bars of
each SIBLING metre (`tools/research/bach_finals_window.rebarred_windows`): ending on the barline its native window
closes on, inside the one metre segment that governs it (a cut reaching back past a metre change is
refused). It is the same musical length as a native close of the target metre -- the last 12/8 bar is a
two-bar 6/8 close -- never the native window relabelled, which would double or halve its span and break
the two-bar window every draw assumes. 9/8 is outside the family (three beats). Every gate a native
passes, the cut passes too; each entry carries `rebarred_from`, its movement's own window metre. A cut
must also still CLOSE as Bach closes in the target metre (`tools/research/bach_finals_rebar_gate.py`): every cut
ends on the source's last barline, so its arrival moves to another beat, and a short cut can lose the
dominant. So its bass must arrive on the tonic where at least two NATIVE closes of the target metre arrive
(3/8 on 0 or 1/4 of the last bar, 6/8 on 0 or 3/8, 12/8 on 0, 3/4 or 9/8) after a dominant bass. 89
closes (138 before that gate).

**Where a draw reads them** (his ruling (a1), narrowed 2026-10-02 night after Bob refused re-barred closes that
DISPLACED good natives -- praeludium G/3 and prelude Bb/15): only where the request's walk over the NATIVES admits
fewer than `CADENCE_NATIVE_VARIETY_MIN` (2) finals seatable for its key and compass, i.e. where the natives cannot
vary the close across seeds (`cadence.cadence_line_walks.widens`; B_006's minor 6/8 holds one, BWV 997). There the
walk reads the natives and the cuts as one widened vocabulary (`cadence_retrieval._library`); everywhere else it reads
the natives exactly as before. The brief's metre filter (`final_coverage`) reads the widened vocabulary, so a slice
whose only closes are cuts is drawable -- a minor three-voice 6/8 prelude, for one (none is native). The cuts are
mined beside the natives, not into them, so re-mining them never re-rolls a native draw. Rebuild:
`python tools/research/extract_bach_finals_rebarred.py --db <canonical.db> --out data/cadences/bach_finals_rebarred.json`.

## `line_sources.yaml`

The close's line-source rows (`docs/Tier3_Design/prelude_voices.md` §4.9, S1.0 C15), keyed by line
count -- `{2: landing_frame, 3: actuator_voices, 4: actuator_voices}` -- each row carrying only the
flags a consumer reads: the seat convention (`shared`: one whole-octave shift for the gesture;
`per_line`: each line in its own compass) and the body-floor walk (the landing frame only, #0417).
`cadence/cadence_line_sources.py` loads and gates it (exact keys, no duplicate key, counts a run from
2, flags in their enums), and `cadence/cadence_line_walks.py` binds each row id to its walk (split out at
S1.0 C16); the draw, `final_drawable`, the floor walk, the seat, the render and the finals census read
the row instead of a `voice_count == 2` branch. A line count the file gives
no row for is refused by name. Under the currency surface filter (2026-09-17) the minor-4/4 three-voice request draws from
seven finals; under the former median ceiling it had ONE (BWV 578; finding #0347, `unified_close.md`
§3.5).

## `policy.yaml` (LEGACY)

The pre-redesign strength-keyed policy. **Superseded** by the family grammar above; retained only
because `cadence.cadence_policy.assign_slot` (the structure→slot map) is still imported through
the policy facade. Its selection tables (`by_position` / `realisation` / `tells`) are no longer
consulted by the planner. Deleting `policy.yaml` + `cadence_policy*.py` — after moving
`assign_slot` into `cadence_select` — is a noted follow-up (A007).
