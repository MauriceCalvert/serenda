# Vocabulary — Canonical Terms

**Tier 1, Normative. Read at startup.** This file is the single source of truth for
the project's **terms** — what each word means and how a piece decomposes. Where any
other document, YAML file, comment, identifier, or code path uses a term differently,
**this file is correct and the other must be fixed** (doc drift is a defect —
CLAUDE.md).

`definitions.md` remains the source of truth for **numeric / encoding conventions**
(durations, metre, MIDI, octave, spelling) and permitted keyword **values**. This file
governs the **terms**. Where they overlap, this file **supersedes** `definitions.md`
§17 (Piece Decomposition) and its `Forces` table; `definitions.md` now defers to this
file for those terms and keeps only the encoding conventions and the values the code
accepts today (reconciled — finding 0180).

A **[status]** tag marks how far the code realises a term:
**[canonical]** = the settled meaning, used consistently ·
**[target]** = the agreed meaning the unified engine will realise, only partly true today ·
**[fixing]** = a rename/audit in flight (see `rename.md`).

---

## 1 · The composition hierarchy (containment spine)

A piece decomposes along ONE containment spine, measured in bars → notes. Each level
is a **container** (it holds the level below). Operations (figure, transform, §7) and
the voice axis (§4) are **not** containers.

| # | Term | Meaning | Status |
|---|---|---|---|
| 1 | **Piece** | One movement — the unit `compose.py` emits. Never called a "composition" (§8). | [canonical] |
| 2 | **Section** | A rhetorical division of the piece. Currently exactly ONE per piece; multi-section (fantasia, toccata) is the target. | [target] |
| 3 | **Phase** | One of a section's three parts: **exordium** · **body** · **conclusion** (§2). | [target] — real in imitative, absent in figuration |
| 4 | **Device** | A **multi-bar** generative action inside a phase (a few bars). | [target] — figuration today uses coarse key-area spans |
| 5 | **Bar** | The metrical unit; a device spans N bars. | [canonical] |
| 6 | **Note** | The atom: pitch + duration + onset, at a beat position. | [canonical] |

Containment is strict and gap-free. An **assembly** (suite / partita) sits *above* the
piece — it sequences movements, each its own piece. [target]

## 2 · Phases — exordium · body · conclusion

- **Exordium** — the section's opening, where the idea is stated / announced.
- **Body** — the development, where the idea is spun, transformed, modulated.
- **Conclusion** — the section's terminal cadence. Interior cadences that mark
  modulations live in the **body**, not here. (Called "close" in code today —
  `D.close`, the `final` cadence slot.)

## 3 · The classifying triple + the decorating axes

A piece is a point on **five axes**. Three **classify** it (a "genre" is a named triple):

- **Occasion** — the title / rhetorical function (prelude, fugue, minuet…).
- **Form** — the spine-grammar = the `composition_model`. Never a synonym for the piece.
- **Idiom** — the surface manner (broken_chord, chromatic, arioso…).

Two **decorate** it, orthogonally: **Consort** (§5) and **Affect** (the Affekt —
freude, klage… — that colours key, contour, tension).

## 4 · Voice, Beat — not containers

- **Voice** — a tracked line, and the one **orthogonal** axis: the lines run in
  parallel through the whole spine. Strictly **2 voices** (soprano + bass);
  **continuo** is the one sanctioned 3-voice texture. A voice is its **role** and its
  pair, not its register name.
- **Beat** — a **position** within a bar (a coordinate), not a container. Notes sit at
  beats; strong/weak is a property of the position.

## 5 · Consort & Instrumentation  (was: ensemble & forces)  [canonical]

- **Consort** — the named, reusable group of **performers**, carrying the render **mix**
  (profile, pan, level, reverb send, duck). A solo two-hand keyboard is a consort.
  *(Was the `ensemble:` key / `data/ensembles/`.)*
- **Instrumentation** — the **mix-free** voice→instrument assignment the planner sees
  (voice *i* → instrument). May be given inline or projected from a consort; it carries
  no render field, so no mix value can perturb the engraved octaves. *(Was `forces:`.)*

## 6 · Pitch-span: Compass · Ambitus · Tessitura · Register  [canonical]

Kept strictly distinct. Never use the bare word **"range"** in normative text.

- **Compass** — an **instrument's / actuator's** fixed physical span, low to high — a
  capability. Governs the playability clamp (born-in-compass, L003). The interweaving /
  minimum-voice-overlap check is a **compass** overlap (not "ambitus").
- **Ambitus** — a **line's** realised span: the lowest-to-highest note actually present.
  Measured, descriptive.
- **Tessitura** — a **line's** central band: where it predominantly sits / its target
  comfort zone, independent of extremes. A **soft** target. Plural *tessiture*.
- **Register** — pitch space **qualitatively** (high / middle / low). A locator, not a span.

## 7 · Note-making: Material · Figure · Transform

Two — and only two — note-making functions. Their operand is **material**.

- **Material** — the thematic **operand**: a subject / motif / cell (degrees + rhythm),
  abstract until realised. "Idea" is the informal word for material.
- **`figure(slot, window, seat) → notes`** — realise a **harmonic** slot as surface
  notes (arpeggio, scale, hold, walk…). No theme; the operand is the harmony.
- **`transform(material, kind) → material`** — derive new material from a theme
  (augment, diminish, invert, retrograde, fragment, shift / sequence…). The operand is
  a motif; the output is material, realised to notes by a subsequent step.

They compose in **either order**: transform-then-realise (thematic Forms) or
figure-then-transform (rosalia / spun cells).

**Seating a material cell is TRANSPOSITION ONLY** — diatonic / real transposition to
fit the harmony, plus octave transposition to fit compass / register. Transposition
preserves the intervals and rhythm, so it never stops being the theme. **Never** reshape
or snap individual notes to chord tones — that destroys the theme (this is why the
current spun engine flattens a subject). When a cell cannot transpose cleanly onto a
slot, fix it **upstream** (co-select the cell and the harmony, D004), never by bending
notes.

**"verb" is DROPPED** — do not reintroduce it as a term. The action that makes notes is
a **figure** (from harmony) or a **transform** (on material). A **treatment** is a
recipe that assigns a transform (a family of transforms). The code's mined / device-ISA
verb tokens have been renamed to **figures**: the opcode namespace is now `F.` (`F.arpeggio`,
`F.scale`, `F.subject`…), the grammar package is `src/grammar/figures/`, and the mined
recipe file is `figure_recipes.yaml` (rename landed 2026-07-22). [target: `treatment`
becomes **transform** under one engine (A002) — deferred to the engine-unification;
today only the four material-transform treatments (inversion / augmentation / diminution /
fragmentation) are true transforms, the rest are voice-configuration recipes.]

## 8 · Reserved & retired words

- **composition** — the **act** of composing; the `composition_model` is the **Form**.
  Never a synonym for the artifact (that is a **piece**).
- **verb** — dropped (§7).
- **ensemble** — retired as a term → **consort** (§5); fine in prose meaning "a group".
- **forces** — retired as a term → **instrumentation** (§5).
- **section** — reserved for the **rhetorical division** (§1). The code's atomic
  planning **tile** (one contiguous, single-key, single-type bar range that tiles the
  piece) is a **span**, never a "section" (operator ruling 2026-07-22; the code uses
  `build_spans` / `PieceSpan` / `span_boundary`). See `definitions.md` §17.
- **range** — avoid in normative text; say compass / ambitus / tessitura (§6).
