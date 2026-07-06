# Dance idiom model — composable dances by parameterisation

*Design, opened 2026-06-24. Source: `src/common/dance_readme.md` (the
generation-side companion to the tempo table) and the v1.7 canonical
`Form × Texture × Forces × Idiom` decomposition (`v1_7_plan.md`). This
document is the complete, code-ready specification for making the 17
baroque dances composable from a small set of parameters rather than 17
hand-written genres or 17 bespoke composition models. The embedded
findings (§11) are the falsifiable work items the build must close.*

> **Reconciliation with [genre_taxonomy.md](genre_taxonomy.md) (2026-07-06).**
> That plan makes each **dance member an Occasion** (grouped under `dance`), over
> the periodic **Form** — the dance *name* (sarabande, gavotte, …) is now an
> occasion, resolved through the legality matrix, not a free-standing genre. This
> does **not** retire this overlay: the dance's *metric-rhythmic profile* (the
> beat-2 accent, the half-bar upbeat, the hemiola) stays exactly the **overlay
> mechanism** specified below. The occasion supplies the identity + defaults; the
> overlay supplies the characteristic gait. The Phase-3 dance occasions ship as
> periodic-gait presets **without** the overlay wired yet (the overlay build,
> findings §11 / F0083–F0086, is tracked debt); they compose the periodic gait in
> the dance's metre and tempo meanwhile.

---

## 0. Governing principle — the brief is sovereign

**Every brief is realisable. The operator is assumed competent; the
engine composes what it is told and never refuses, reconciles, or
second-guesses a musical combination.** If the operator asks for an
*allemande, Klage, C major, 180 bpm*, the engine composes exactly that:
the allemande supplies the metric-rhythmic idiom, Klage the
interval/contour character, a forced `home_key: C` overrides Klage's
native minor (`brief_resolver.py:244-247` already does this), 180 is a
number. No combination is illegal at the policy layer.

This principle is normative for the whole dance subsystem and it has two
sharp consequences that run through this document:

1. **No compatibility tables, no axis reconciliation, no "error on
   disjoint".** Overlay precedence (`§3`) decides every contested value
   monotonically; the engine composes the result. A "gigue" on the
   periodic model yields a periodic gigue — that is what was asked for.
2. **A parameter that is silently inert is a defect, not a no-op.** If
   the operator selects a *sarabande* and the beat-2 weight never
   sounds, the engine returned a minuet — it did **not** compose the
   brief. So every dance-identity field must demonstrably bite, with a
   falsifiable validator that rejects output lacking it (CLAUDE.md: "a
   validator that has never failed proves nothing"). This is why §11/F0084
   exists.

The only constraints the engine still enforces are the **physical and
Tier-1** ones — instrument compass (#0074), playability (#0075), A005
determinism up to the engraving boundary. Those are not refusals of the
brief; they are how the brief is realised on a real instrument.

---

## 1. Where a dance sits on the axes

A dance is **not** a `composition_model` and **not**, in general, its own
self-contained genre. On the v1.7 decomposition `GENRE = Form × Texture ×
Forces × Idiom`, a dance is a **metric-rhythmic idiom fragment**:

```
dance  =  ( metre , upbeat , rhythmic fingerprint , felt-beat tempo )
```

— exactly the three columns the dance readme isolates as the identity
"tempo can't touch", plus the tempo reference that binds back to metre.
These are orthogonal to Form (which spine grammar), to Forces (which
timbre), and to Texture (how many voices). That orthogonality is the
parameterisation win: *minuet on harpsichord* and *minuet for recorder
trio* share one dance descriptor and differ only in `forces` /
`voice_count`, axes v1.7 already owns.

A dance therefore **binds to** an existing Form model; it does not add
one:

| dance family | binds `composition_model` | why |
|---|---|---|
| courtly / rhythmic-surface dances (sarabande, minuet, gavotte, bourrée, allemande, courante, …) | `periodic` | binary-form tune-over-bass gait |
| ground dances (chaconne, passacaglia, folia) | `variation` | fixed recurring substrate + varied surface |
| fugal dances (gigue, and any dance the operator chooses to fugue) | `imitative` | the "fugal" tell is *Form*, never rhythm — see §6 |

The model binding lives in the genre file, never in the dance descriptor.
The dance descriptor knows nothing about subjects, grounds, or episodes.

---

## 2. File layer and overlay precedence

New directory **`data/dances/<name>.dance.yaml`** — one small reusable
record per dance idiom, carrying only the four identity facets. The genre
file gains a single `dance:` key and *sheds* the fields the dance now
owns (`metre`, `tempo`, `anacrusis`):

```yaml
# data/genres/sarabande.genre.yaml — a thin instantiation
name:               sarabande
dance:              sarabande          # ← overlay reference
composition_model:  periodic
voice_count:        2
default_affect:     Klage
instrument_profile: { name: harpsichord, max_leap: 12, requires_rest: false }
```

`brief_resolver.resolve` gains **one step before** its current overlay
loop (`brief_resolver.py:56-57`): if the genre dict carries `dance`, load
`data/dances/<dance>.dance.yaml` as the *base* layer, overlay the genre
dict on it, then overlay the brief. Precedence, lowest → highest:

```
dance descriptor   ⊂   genre file   ⊂   brief
```

This is the identical monotonic-overlay mechanic the resolver already
uses for the brief (`merged[key] = value`), extended by one layer
underneath — not a new mechanism. A brief can still pin `tempo:`,
`metre:`, or any `rhythm_profile.*` leaf and win; a genre can override a
dance default; the dance supplies the identity. **No reconciliation
logic** — last writer wins (§0).

Defensive loading (CLAUDE.md): the dance file is external data and must be
validated as hard as the genre file — missing file → `FileNotFoundError`
naming the path; malformed `metre` → the existing metre validator
(`brief_resolver.py:60-69`); unknown `rhythm_profile` key → assert listing
the legal keys.

---

## 3. The dance descriptor schema

```yaml
# data/dances/sarabande.dance.yaml
name:         sarabande
metre:        [3, 4]
beat_unit:    "1/4"          # the FELT beat — drives tempo conversion (§5)
beat_tempo:   60             # beats-per-minute of the FELT beat, not the crotchet
upbeat_beats: 0              # anacrusis, counted in beat_unit (§4)

rhythm_profile:
  subdivision:  mixed        # even | dotted | mixed  → biases the partition ranking
  density:      [3, 5]       # notes-per-bar band (narrows the affect's notes_per_bar)
  accent:       [2]          # 1-based beats carrying stress beyond the metric default
  cadence_beat: 1            # beat the phrase resolves on (1 = strong close)
```

```yaml
# data/dances/gigue.dance.yaml — compound; the "fugal" tell is FORM, not here
name:         gigue
metre:        [6, 8]
beat_unit:    "3/8"          # compound: beats on the dotted crotchet
beat_tempo:   120
upbeat_beats: 1
rhythm_profile:
  subdivision:  dotted
  density:      [4, 6]
  accent:       []           # default metric accents
  cadence_beat: 1
```

```yaml
# data/dances/passacaglia.dance.yaml — structural (ground)
name:         passacaglia
metre:        [3, 4]
beat_unit:    "1/4"
beat_tempo:   76
upbeat_beats: 0
ground_type:  bass           # bass | harmonic   (chaconne = harmonic) — §6
rhythm_profile:
  subdivision:  mixed
  density:      [2, 6]       # wide: the terraced build animates across cycles
  accent:       [2]
  cadence_beat: 1
```

### Field reference

| field | readme column | consumed by | seam |
|---|---|---|---|
| `metre` | `\time` | already first-class everywhere | none |
| `beat_unit` + `beat_tempo` | metre→tempo bridge | nothing today (`tempo` is raw crotchet BPM) | §5 |
| `upbeat_beats` | `\partial` | `anacrusis` (Fraction) | §4 / F0083 |
| `rhythm_profile.subdivision` | "running" vs "dotted figures" | gait cell ranking (`gait_renderer.py`) | §7.1 |
| `rhythm_profile.density` | "near-continuous semiquavers" vs sparse | `GAIT_MOTIF_COUNT_RANGE`; affect `notes_per_bar` | §7.1 |
| `rhythm_profile.accent` | "beat-2 stress" / displaced accent | nothing — `is_strong_beat_onset` hardcodes 1&3 | §7.2 / F0084 |
| `rhythm_profile.cadence_beat` | "cadence on beat 3" (polonaise) | nothing — cadence engine places by formula | §7.2 |
| `ground_type` | chaconne vs passacaglia | variation model fixes harmony only | §6 |

### Determinism of the surface (D005, the load-bearing constraint)

`rhythm_profile` is **generative bias, never a literal cell list.** D005
("compute patterns from budget, don't predefine variants") and the #0073
ruling ("COMPUTE rhythm, don't predefine") forbid shipping
`["8.", "16", "8"]` as data. The gait renderer already *computes* cells
from the partition engine (`enumerate_rhythm_patterns`) and *ranks* them
(`gait_renderer.py:129`). `subdivision` / `density` / `accent` **re-weight
that existing ranking and resize the count band** — they never supply
cells. Translating the readme's literal-cell table into ranking bias is
the single place the law could be violated, and the build must honour it
or the dance subsystem is illegal.

---

## 4. The upbeat — a live blocker, not just unwired (F0083)

`brief_resolver.py:317-322` asserts `anacrusis <= beat_unit`. The
readme's **gavotte is a half-bar upbeat** (`\partial 2`), and the readme
names the upbeat *the discriminator* between gavotte (half-bar) and
bourrée (one beat). The current assertion **rejects** any anacrusis longer
than one beat — so a gavotte cannot even be expressed. This violates §0
(a legal brief is refused).

Fix at source:

- Relax the assertion to `0 <= anacrusis < bar_length(metre)`. (An
  anacrusis ≥ a full bar is still a placement error and stays asserted.)
- Derive `anacrusis = upbeat_beats × Fraction(1, metre[1])` from the
  dance descriptor's `upbeat_beats`. `anacrusis` remains a valid direct
  brief override (escape hatch).

Worse, and the substantive half of F0083: `anacrusis` today touches
**subject-bearing lines only** (`entry_renderer.py`, `exordium_section.py`,
`imitative.py:209/283`). The **gait renderer ignores it entirely** — so a
gavotte/bourrée built on the periodic model emits *no upbeat*, losing the
exact feature the readme calls unmistakable. The gait phrase must begin on
the anacrusis: the first phrase bar is shortened by `anacrusis` and the
melody enters on the upbeat, the bass entering on the following downbeat.
This is mandatory for any anacrustic dance, not optional polish.

---

## 5. Tempo — the metre↔tempo interlock (the readme's central gotcha)

`exordium_writer.py:490` and `subject_writer.py:406` both emit
`set_tempo = 60_000_000 // tempo_bpm` — microseconds per **crotchet**. So
`tempo` is *always* crotchet BPM. For a compound or alla-breve dance the
genre author must mentally pre-convert "dotted-crotchet = 120" into
crotchet BPM — exactly the trap the readme warns of (siciliano, gigue,
forlane, loure beat on the dotted quarter; bourrée, rigaudon, cut-time
gavotte beat on the half).

Let the dance state the **felt** beat and derive the crotchet value once,
in the resolver:

```
tempo_bpm (crotchet)  =  round( beat_tempo × ( beat_unit ÷ Fraction(1,4) ) )
```

- gigue: `beat_tempo 120 × (3/8 ÷ 1/4) = 120 × 3/2 = 180` crotchet BPM.
- cut-time bourrée: `beat_tempo 80 × (1/2 ÷ 1/4) = 160`.
- sarabande: `beat_tempo 60 × (1/4 ÷ 1/4) = 60` (unchanged).

`tempo` stays a valid direct override (brief pin / non-dance genres keep
their flat `tempo:`). This keeps one source of truth and makes the dance
records read the way a musician thinks. The emission path
(`set_tempo`) is unchanged — it still receives a crotchet BPM.

---

## 6. The two structural distinctions

### 6.1 Chaconne vs passacaglia — one `ground_type` knob

The variation model fixes a harmonic ground (`GROUND_DEGREES`,
`variation.py:49`). A passacaglia's identity is a fixed **bass line** (a
melodic ground); a chaconne's is a fixed **chord progression**. Today both
render identically. Add `ground_type: harmonic | bass` (read by the
variation model, defaulting to `harmonic` so the existing chaconne is
byte-identical):

- `harmonic` — the recurring substrate is the degree progression; the
  bass is realised freshly each cycle within those degrees (today's
  behaviour).
- `bass` — the substrate is a pinned bass contour (a fixed pitch line);
  the upper voices vary over a literally repeating bass.

### 6.2 The gigue's fugal nature is not a dance property

The "fugal" tell of a gigue is **Form**: voices entering in imitation.
The dance descriptor never says "fugal"; the *genre* binds
`composition_model: imitative` and the imitative entry grammar produces
the fugal entries. Per §0 there is **no compatibility table** forcing
`dance: gigue` to use `imitative` — an operator may write a gigue on the
periodic model and get a periodic gigue. The coupling is the genre
author's responsibility, by design.

---

## 7. Engine seams to change

All file:line anchors are against the current tree.

### 7.1 Resolver overlay + rhythm_profile carriage

- `brief/brief_resolver.py` — the new dance-base overlay step (§2); the
  `upbeat_beats → anacrusis` derivation (§4); the `beat_tempo/beat_unit →
  tempo_bpm` derivation (§5); validation of the `rhythm_profile` block
  against a closed key set.
- `common/domain.py:ResolvedBrief` — new typed fields: `rhythm_profile`
  (a small frozen dataclass: `subdivision: str`, `density:
  tuple[int,int]`, `accent: tuple[int,...]`, `cadence_beat: int`),
  `ground_type: str`. Non-dance genres get inert, schema-valid defaults
  (`subdivision="mixed"`, `density` = the affect band, `accent=()`,
  `cadence_beat=1`, `ground_type="harmonic"`) so the shared brief stays
  fully typed and **byte-identical** when no dance is present (F0086).
- `figuration/gait_renderer.py` — `subdivision` re-weights the
  `_statement_candidates` / `_cadence_candidates` sort key
  (`gait_renderer.py:129,150`): score each computed pattern by its dotted
  vs even character and add that to the existing asymmetry key. `density`
  replaces the `GAIT_MOTIF_COUNT_RANGE` constant feeding
  `enumerate_rhythm_patterns` (`gait_renderer.py:122,144`); it narrows the
  affect's `notes_per_bar` (dance wins, brief overrides — §0 precedence).

### 7.2 The metre accent seam (F0084)

`subject_generator/metre.py:is_strong_beat_onset` (lines 27-35) is purely
positional: `int(beat_pos) % 2 == 0` → beats 1 and 3, regardless of dance.
The sarabande's beat-2 weight and the polonaise's beat-3 cadence are
*overrides* of that default accent map, not derivable from metre.

Thread an optional **accent map** from the resolved brief into the metre
helpers and the gait's strong-beat logic:

- `is_strong_beat_onset(onset, metre, accent=None)` — when `accent` is
  given, the strong set is the metric default *unioned with* the
  `accent` beats (so the sarabande's beat 2 becomes strong/attacked-and-
  held). Default `None` = today's behaviour exactly (byte-identical).
- The gait currently demands a fresh chord tone on **every** strong beat
  (so the bass consonance/parallel guarantee holds). For an accented dance
  the cell ranking must additionally *prefer a long (held) note landing on
  the accent beat* — the sarabande's "beat 2 held" is a long-note-on-2
  cell, not merely an attack on 2. This is the deepest change and is the
  one most likely to need its own iteration; it is the substance of F0084.
- `cadence_beat` feeds the gait cadence cell selection
  (`gait_renderer.py:188`) and the cadence planner's arrival placement: a
  polonaise's phrase resolves on beat 3 (weak ending) rather than the
  default strong close.

### 7.3 Variation `ground_type`

`composition_model/variation.py` — read `brief.ground_type`; `harmonic`
is today's `_ground_spans` over `GROUND_DEGREES`; `bass` pins a fixed bass
contour the upper voices vary over. Default `harmonic` keeps the chaconne
byte-identical.

---

## 8. Lab surface

### 8.1 Genre dropdown — group the dance family by `optgroup`

The genre `<select>` is populated flat from `state.meta.genres`
(`index.html:1242`, `lab_core.meta()` `lab_core.py:961`). Seventeen-plus
dances flat would swamp `invention / fugue / prelude / sinfonia`.

**Group them with a native `<optgroup label="Dance">`, keyed off the
`dance:` field.** Three constraints:

1. **"Dance" is never a selectable genre value.** There is no
   `dance.genre.yaml`; a brief with `genre: "dance"` would
   `FileNotFoundError` in the resolver. `<optgroup>`'s label is a
   non-selectable header — the selectable values stay the individual
   dance stems. Reject any design where "Dance" is an `<option value>`.
2. **`optgroup`, not a custom two-step drill-down.** A bespoke
   reveal-the-sublist widget replaces the native select and breaks all
   three sites that read/write `$("genre").value` unchanged — brief build
   (`index.html:300`), persist (`index.html:1096`), restore
   (`index.html:1149`). `optgroup` leaves `.value` semantics identical, so
   persistence and seed-restore keep working with no change. The
   drill-down buys nothing the grouping does not.
3. **Grouping is data-driven, not a hardcoded list of names.** A genre
   belongs to the Dance group **iff its YAML carries a `dance:` key**.
   That signal is exact: it pulls existing `chaconne` and `minuet` into
   the group and correctly leaves `sinfonia` (a 3-voice imitative texture,
   not a dance) out. Add a dance genre tomorrow → it appears
   automatically, no UI edit.

Changes:

- `lab_core.meta()` (`lab_core.py:959-983`) — stop returning `genres` as a
  flat `list[str]`; return each genre tagged with its family. Family =
  `"Dance"` when the genre file carries `dance:`, else ungrouped (top
  level). E.g. `genres: [{name, family|null}]`, or a parallel
  `genre_families: {name: family}` map.
- `index.html:fillSelect` / `init` (`index.html:1242`) — emit one
  `<optgroup>` per family, ungrouped genres as bare `<option>`s above. The
  default selection (`"invention"`) is unchanged.

> Count caveat: the steady state is **not fixed at 17**. One dance idiom
> can have several genre instantiations (minuet-harpsichord vs
> minuet-recorder-trio = two thin genre files sharing one
> `data/dances/minuet.dance.yaml`). The optgroup absorbs N entries; don't
> bake the literal 17 anywhere — the group is "whatever carries `dance:`".

### 8.2 The dance-knob manifest group — the part that makes the menu useful

Grouping the dropdown is cosmetic on its own. With the overlay,
`metre / tempo / upbeat / rhythm_profile` have **left** the genre file for
`data/dances/<name>.dance.yaml`, so the lab's existing `genre` knob group
(`manifest.yaml:387-390`, `file: data/genres/{genre}.genre.yaml`) now
reads a 5-line stub — selecting a dance would expose *nothing to tune*.

Add a **new manifest group for the dance descriptor**:

```yaml
- id: dance
  title: "dance · {dance}"
  file: data/dances/{dance}.dance.yaml
  note: "The dance's metric-rhythmic identity: metre, felt-beat tempo, upbeat, and the rhythmic fingerprint. These reshape every piece of this dance at once."
  curated:
    - { key: beat_tempo, label: felt-beat tempo, min: 30, max: 200, step: 2 }
    - { key: upbeat_beats, label: upbeat (beats), min: 0, max: 3, step: 1 }
    - { key: rhythm_profile.density, ... }   # band knobs
    # accent / subdivision are enums → chip/segmented controls, not sliders
```

`build_manifest`'s path templating substitutes `{genre}`/`{affect}` from
the brief today (`manifest.yaml:7`); it must additionally resolve
**`{dance}`** from the *selected genre's* `dance:` field. When the genre
carries no `dance:`, the group is **omitted** — reuse the `optional: true`
mechanism #0082 added (a manifest group/knob absent for some genres must
not abort the manifest). MANUAL.md gains the hover-help paragraphs for the
new knobs (the single source of truth, #0068 — never a `desc:` here).

---

## 9. Determinism and acceptance

- **A005 / engraving boundary.** All dance surface is computed in the
  planner/renderer from the grid + the descriptor; no render-time RNG. The
  `.note` stays byte-reproducible.
- **Byte-identity at defaults (F0086).** The overlay, the new
  `ResolvedBrief` fields, the accent-`None` path, and `ground_type:
  harmonic` must all be **inert when no dance is present**: the existing
  2-voice corpus (invention, fugue_2, full) and the existing prelude /
  minuet / chaconne / sinfonia must hash **identically** through the new
  code. This is the v1.7 acceptance bar restated for this subsystem and is
  a hard gate before any dance ships.
- **Per-dance acceptance.** Each dance auditions in the lab (operator, by
  ear — memory: operator judges taste, Bob judges correctness) before its
  defaults move. Bob confirms correctness (no parallels, compass, cadence
  legality); the operator rules whether it *sounds like the dance*.

---

## 10. Implementation order

1. **Infra, inert.** Dance directory + overlay step + `ResolvedBrief`
   fields + `beat_tempo`/`upbeat_beats` derivation, all defaulting to
   byte-identity. Land F0086 (the hash-identity test) first as the guard.
2. **F0083 — the upbeat.** Relax the anacrusis assertion; wire anacrusis
   into the gait phrase. Ship a gavotte (half-bar) and a bourrée
   (one-beat) that are distinguishable on the upbeat alone.
3. **rhythm_profile bias.** `subdivision` + `density` into the gait
   ranking/count. Ship an allemande (running) vs a sarabande (sparse) that
   differ in surface density.
4. **F0084 — the accent seam.** The metre accent map + the held-note-on-
   accent cell preference + `cadence_beat`. Ship the sarabande's audible
   beat-2 weight with the validator that rejects its absence.
5. **F0085 — compound-metre spike.** Validate the gait/partition machinery
   in 6/8, 6/4, cut time before shipping any compound dance (gigue,
   siciliano, forlane, loure, passepied).
6. **`ground_type`.** Passacaglia (`bass`) alongside the chaconne
   (`harmonic`).
7. **Lab.** The `optgroup` grouping + the `{dance}` manifest group +
   MANUAL.md help.
8. **The remaining dances** as thin genre + dance descriptor pairs, each
   auditioned.

---

## 11. Findings (embedded)

These are the falsifiable work items. Each is written in the queue's
front-matter form so it can be lifted into `workflow/findings/` verbatim;
IDs are reserved above the current committed maximum (#0082).

### F0083 — anacrusis assertion rejects a multi-beat upbeat, and the gait surface never emits the upbeat at all

```yaml
id: 0083
slug: dance-upbeat-blocked-and-unwired
severity: high
disposition: open
scope: brief, figuration/gait
rules: [D008, A003]
blocked_by: []
```

**Repro.**
1. Author a gavotte genre with `anacrusis: 1/2` (half-bar, 4/4) — or any
   dance with `upbeat_beats: 2`.
2. `brief_resolver.resolve` asserts at line 318: `anacrusis 1/2 exceeds
   one beat (1/4)`. The legal brief is **refused** (violates §0).
3. Separately: build *any* anacrustic dance on the periodic model with a
   legal one-beat anacrusis. The rendered gait phrase begins on the
   downbeat — **no upbeat is emitted**. `anacrusis` is consumed only by
   subject-bearing lines (`entry_renderer.py`, `exordium_section.py`); the
   gait renderer ignores it.

**Fix.** Relax the assertion to `0 <= anacrusis < bar_length`; derive
`anacrusis = upbeat_beats × beat_unit`. Wire the gait phrase to open on
the anacrusis (first bar shortened, melody enters on the upbeat, bass on
the following downbeat).

**Falsifier.** A gavotte (half-bar upbeat) and a bourrée (one-beat upbeat)
whose rendered first attacks differ by exactly the upbeat difference; a
test asserting the gait's first melody onset equals `bar_length −
anacrusis`. A fixture with `anacrusis = bar_length` still asserts.

### F0084 — dance accent (sarabande beat-2 weight, polonaise beat-3 cadence) must audibly bite, with a validator that rejects its absence

```yaml
id: 0084
slug: dance-accent-profile-falsifiable
severity: high
disposition: open
scope: subject_generator/metre, figuration/gait, checker
rules: [D010, D013, A003]
blocked_by: []
```

**Repro.** Author a sarabande (`rhythm_profile.accent: [2]`). With no
accent seam, `is_strong_beat_onset` reports beats 1 & 3 strong; the gait
attacks every strong beat with no held weight on beat 2. The rendered
sarabande is rhythmically a minuet — the operator asked for a sarabande
and did not get one (violates §0's "inert = defect").

**Fix.** Optional accent map threaded into `is_strong_beat_onset` (default
`None` = today, byte-identical); the gait cell ranking prefers a held note
on the accent beat; `cadence_beat` places the phrase arrival.

**Falsifier (mandatory).** A checker `check_dance_accent` that, given a
piece whose brief carries `accent: [2]`, **fails** when no voice holds a
note across beat 2 in the dance's phrase bars. Ship it with a fixture (a
beat-1-2-3 even-attack sarabande) it rejects. A validator that cannot
reject the minuet-shaped sarabande proves nothing.

### F0085 — compound-metre gait/partition machinery is unproven outside simple metre (spike)

```yaml
id: 0085
slug: dance-compound-metre-gait-spike
severity: medium
disposition: open
scope: figuration/gait, theory/rhythm_enumerate
rules: [D005, D008]
blocked_by: []
```

**Repro.** The gait surface (`_strong_beat_offsets`, the arch logic) and
the partition engine's `min_duration`/count bands were written and only
exercised for the 3/4 minuet and 4/4. Their behaviour in 6/8, 6/4, cut
time is untested — and §0 means the operator can ask for a 6/8 gigue and
the engine must produce legal music, not crash or emit garbage.

**Fix / spike.** Drive `enumerate_rhythm_patterns` and `render_gait` at
6/8, 6/4, and 2/2; confirm the dotted-crotchet beat grid, the strong-beat
enumeration, and the cadence cells produce legal, non-empty cell sets.
Record the result; only then build a compound dance.

**Falsifier.** Tests asserting non-empty `_statement_candidates` /
`_cadence_candidates` at each compound metre, and that every candidate
attacks every (compound) strong beat.

### F0086 — the dance overlay must be byte-identical when no dance is present

```yaml
id: 0086
slug: dance-overlay-byte-identity-at-defaults
severity: high
disposition: open
scope: brief, common/domain, composition_model
rules: [A005, A007]
blocked_by: []
```

**Repro / requirement.** Adding the dance overlay, the new
`ResolvedBrief` fields, the accent-`None` path, and `ground_type:
harmonic` must not perturb any existing genre. The 2-voice corpus
(invention, fugue_2, full) and the existing prelude / minuet / chaconne /
sinfonia must hash **identically** through the new code.

**Falsifier.** A cross-run hash test over the existing genres, captured
before the overlay lands and asserted equal after — the guard that ships
*first* (step 1 of §10). Any divergence is a regression, not a feature.

---

## 12. What the goal still requires that this design does not settle

Honest residue, per the project's design rule:

- **`density` ↔ affect `notes_per_bar` mechanics.** §0 removes the policy
  question (no reconciliation; precedence decides), but the *mechanical*
  merge point is unspecified: `notes_per_bar` is loaded in the resolver's
  affect step from a separate file, so the dance's `density` must be
  merged in at a defined moment and override the affect default unless the
  brief pins it. A wiring decision, not a musical one — settle it in code.
- **Accent + bass-consonance interaction.** The gait's parallel/consonance
  guarantee rests on a fresh chord tone on every strong beat. A *held*
  note on the accent beat (sarabande) changes which verticals the bass
  must clear. F0084's cell-preference change must be proven not to
  reintroduce the parallels the strong-beat attack rule was protecting
  against (D013 at the common offsets, not just attacks).
- **`ground_type: bass` realisation depth.** Pinning a literal bass
  contour is specified in intent only; the contour's source (computed from
  the ground degrees? authored?) must respect D005 (computed, not a
  predefined pitch table) — likely a deterministic descent computed from
  the ground harmony, not a literal bass list in YAML.
```
