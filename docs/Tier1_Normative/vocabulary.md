# Vocabulary — Canonical Terms

**Tier 1, Normative.** Use this dictionary for what a Sérenda term means, from the work and its movements down to parts, figures and notes. Where a usage differs, this vocabulary governs the term. Definitions supplies the numerical encodings and the values accepted by the engine.

`definitions.md` remains the source of truth for **numeric / encoding conventions**
(durations, metre, MIDI, octave, spelling) and permitted keyword **values**. This file
governs the **terms**. Where they overlap, this file **supersedes** `definitions.md`
§17 (Piece Decomposition) and its `Forces` table; `definitions.md` now defers to this
file for those terms and keeps only the encoding conventions and the values the code
accepts today (reconciled — finding 0180).

A **[status]** tag marks how far the code realises a term:
**[canonical]** = the settled meaning, used consistently ·
**[target]** = the agreed meaning the unified engine will realise, only partly true today ·
**[fixing]** = a rename/audit in flight.

---

## 1 · The composition hierarchy (containment spine)

A piece decomposes along ONE containment spine, measured in bars → notes. Each level
is a **container** (it holds the level below). Operations (figure, transform, §7) and
the voice axis (§4) are **not** containers.

| # | Term | Meaning | Status |
|---|---|---|---|
| 1 | **Piece** | One movement — the unit `compose.py` emits. Never called a "composition" (§8). | [canonical] |
| 2 | **Section** | A rhetorical division of the piece. Currently exactly ONE per piece; multi-section (fantasia, toccata) is the target. | [target] |
| 3 | **Phase** | One of a section's three parts: **exordium** · **body** · **conclusion** (§2). | [target] — real in the imitative Form; the spun Forms plan their own phases (the arch's HEAD, SPIN, GATHER, PEDAL) |
| 4 | **Device** | A **multi-bar** generative action inside a phase (a few bars). | [target] — real in the device-schedule Form's device walk (`D.trade`, `D.pedal`, ...) |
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

## 3 · Genre terms — occasion · form · idiom · affect · consort

A genre is a **correlated signature across the five dimensions / ~20 axes of
axes.md** (rhetoric · metre · tonality · counterpoint · surface), never a triple
of classifying axes. For the genre parameter model, **axes.md is authoritative**.
The terms below are defined here; whether each is an axis or a preset defers to
axes.md §5:

A **container** is not a genre by that definition, and the distinction is load-bearing
in the corpus. `sonata`, `suite`, `partita`, `cantata`, `concerto`, `variation` name an
ordered **assembly of movements**: a sonata's movements run slow-fast-slow-fast and span
the axis space rather than occupying a point in it, and Goldberg 5 and Goldberg 25 share
no signature. So a container names a WORK, never one movement's form — `corpus/canonical.db`
declares which is which in `tGenre.container` (from `genre_vocabulary.yaml`), admits
containers on `tWork.genre` only, and gates both columns at certify invariant 16. Where a
movement's sources name no form, its genre is `''` — the honest answer, and 294 movements
of the BWV slice give it (operator ruling, 2026-08-03).

- **Occasion** — a title + constraint-bundle (rhetorical function: prelude, fugue,
  minuet…). A **preset** (a label / macro over the axes), not an axis (axes.md §5).
- **Form** — a **preset**, not a classifying axis: it is **dissolved** into the
  bundle `opening-gambit + development-strategy + cadence-architecture + length`
  (axes.md §5/§8 supersedes form as a chooseable class). The name
  `composition_model` denotes this bundle; still never a synonym for the piece.
- **Idiom** — the surface manner (broken_chord, chordal, dialogue…): a real
  surface axis (axes.md §3).
- **Affect** — the Affekt (freude, klage…) macro that expands into mode, density,
  surface-rhythm, contour, tempo-character and the tension shape. A **preset**,
  not an axis (axes.md §5).
- **Consort** (§5) — the render group, orthogonal.

## 4 · Voice, Beat — not containers

- **Voice** — a tracked line, and the one **orthogonal** axis: the lines run in
  parallel through the whole spine. *Definition:* a voice is a **part** (§5: one line bound to
  one actuator, an instrument or one hand) with its **role** and its **pair(s)**, never its
  register name or rank — at N voices a voice pairs with every other voice, and each pair's
  relation policy (crossing, spacing) is keyed by **body topology** (shared body strict,
  distinct bodies idiomatic — L004, #0103). Roles (lead/runner, companion, hold, tacet) rotate
  over EVERY part (operator 2026-09-28: *"each recorder gets a crack of the whip"*). *Voice count:* the
  number of voices is a genre-level structural scalar — FIXED in the genre YAML (`voice_count`) or DECLARED as the
  counts it admits (`voice_counts`, N then the consort's part count; `brief.brief_voice_count`, KB3.4) and validated
  to {1, 2, 3, 4} — not a drawable axis and never varied within a piece (`axes.md` §6/§8). The historical duet is 2, the keyboard
  sinfonia 3, the Vordersatz triad 4; continuo remains the sanctioned 3-voice texture.
  The N-voice engine is the delivered campaign in `docs/Tier3_Design/nvoice_readiness.md`.
- **Beat** — a **position** within a bar (a coordinate), not a container. Notes sit at
  beats; strong/weak is a property of the position.
- **Subdivision** — the beat's FIRST subdivision: half a simple beat, a third of a compound
  one (`theory.metre_beats.subdivision_length`) — an eighth in 4/4, 3/4, 6/8, 9/8 and 12/8, a
  sixteenth in 3/8, a quarter in 2/2. Like the beat, a coordinate, never a container. Not
  "section", which is reserved for the rhetorical division (§1, §8).
- **Felt beat** — the beat the conductor beats and the metronome mark prints
  (`theory.tempo_notation.metronome_unit`, read as a length by `felt_beat_length`): a dotted
  crotchet in a compound /8 metre, **3/8 included** (his ear: one-in-a-bar), a minim alla breve, else
  a crotchet. It is the unit the **phrase breath** is sized in (its span, its tiers' two-felt-beat
  window). Not `theory.metre.beat_length`, the NOTATED beat (three quavers in 3/8): the two answer
  different questions and disagree on 3/8 by design.
- **Metric parallels** — two perfects of one class on consecutive points of the beat grid or
  the subdivision grid, both pitch classes moved, in similar motion (fifths or octaves) or
  contrary octaves, with any notes between (D013's metric class,
  `docs/Tier4_Specs/metric_parallels.md`). The checker kind `metric_parallels` names the members
  that neither `parallel_perfect` (D013's note-to-note walk) nor `beat_octaves` (W4) already names.
- **Runner · owner · turn** — the *runner* is the voice running the running figure in a bar, the
  busier line of a spun texture. The planner's **owner schedule** (`prelude_voices.md` §4.4,
  `nvoice_parts.md` §4.1) names, for every body bar, the PART that is runner there -- the bar's
  *owner*, a part index, never a rank -- and why (its *cause*: swap turn, migration, solo, develop,
  spin, pedal, phase). A **turn** is a maximal run of bars with one owner and one cause. A
  **hand-off** is an owner change; its **marks** (`entry`, `yield`, `echo`) are what the ear hears
  change hands. A **co-owner** is the second part running in a co-run turn; a **co-run** is such a turn (since A3b
  the realised swell's, cause `swell`), and its **co-runner** the co-owner's line, the fixed spun family
  `spun_corun`. A co-run bar is **B** (both parts run), **F** (the figure runs, the co-runner walks) or **C** (the
  co-runner runs, the figure walks); "walk" is the engine's relief rhythm, every duration doubled. The **rotation** is the
  preset's ordered owner selectors a tenure law alternates (the figure's per-bar opening on its rotation's member is a different thing,
  `definitions.md` § *Figure Entry*); an **owner selector** (`first_in_order`,
  `foundation`) names a part through the formation, never by name. *Carrier* is the same idea under its older names -- the "carrier swap"
  (`D.trade`, `CARRIER_SWAP_COPRIME_BARS`) and the W6 episode texture's `carriers` -- and those names
  stand; a plan object says **owner** (settled 2026-09-23, S1.0).
- **Tenure law** — the rule that builds an owner schedule: `period_pair` (a per-piece swap period,
  the device walk) or `even_split` (near-equal turns, the prelude arch); `definitions.md` § *Tenure
  Laws*.
- **Texture preset** — a genre's named texture, one file under
  `data/grammars/device_schedule/textures/` (the genre key `texture:`): its voice count, contract,
  tenure law and where the law's population lives. Required on a Form that runs a tenure law.
- **Phrase breath** (stage BR, 2026-10-01; `common/domain_breath.py`) — a JOINT two-part gesture of
  a spun piece at a **phrase end** (the last bar of a planned unit: an interior phrase close, a
  device-block seam at a key or runner change, an owner-turn hand-over; on the arch the circle's
  seam, the spin's end, the head's end): both parts land, hold, and fall silent together for about
  a quarter of the span before the next unit's downbeat -- his exemplar `invention_C_1008` bars 17
  and 26. Placed in TIME (after 30 s of motion the first suitable phrase end, a comma within 10 s
  preferred) by `planner.phrase_breath_plan`, traced as the `L2br` lines. Its three tiers: the
  **comma** (the plan's own V -> I into a tonic window of at most two felt beats: the bass holds the
  dominant root, the upper part closes 2 -> 7 -> 1, both land on the tonic), the **thinning comma**
  (V -> I into a longer tonic window: the bass lands on the tonic at the arrival and holds, the
  upper part resolves and settles into its own landing a felt beat later, both then release
  together -- one arrival with a settle, not Bach's running-on figure), and the **plain** landing
  and release on the phrase end's own chord. Built at source by both fills (stage BR.1); its post-fill-2 assert
  was deleted 2026-10-07, and the breath report's MISSED line says whether it is heard. **Not** an **instrument breath**: `PresenceRest`'s
  cause `breath` (`nvoice_parts.md` §4.7) is ONE part's planned silence for a wind or voice part to
  breathe, its rest the whole event. **Neither** is the relief bar's "the figure breathes"
  (`realizer.spun_elaboration`): an augmented bar in which the runner keeps sounding, slower; no
  silence at all.
- **Clausula · encircling clausula** (stage BR.1; `planner.phrase_breath_clausula`) — a phrase
  breath's approach is built TOWARD its landing: its last note, the **clausula**, is a step from the
  landing tone (the leading tone at a comma). Where the clausula would repeat the approach's previous
  note, the two are merged into one held step only while that note stays under a felt beat; otherwise
  the previous note takes the landing's OTHER step neighbour, so the line circles the landing tone
  from both sides into it -- the **encircling clausula**, his exemplar's A4 F#4 -> G4 and F#5 D#5 -> E5.
  At a comma the note before the leading tone is a step from it or the tonic's upper step a third
  above it (2 -> 7 -> 1, `LEADING_TONE_APPROACH`). Not a cadence formula (`cadence_*`): the breath
  stamps no harmony.

## 5 · Consort & Instrumentation  (was: ensemble & forces)  [canonical]

- **Consort** — the named, reusable group of **performers**, carrying the render **mix**
  (profile, pan, level, reverb send, duck). A solo two-hand keyboard is a consort.
  *(Was the `ensemble:` key / `data/ensembles/`.)*
- **Instrumentation** — the **mix-free** voice→instrument assignment the planner sees
  (voice *i* → instrument). Projected from a consort's formation binding (or the default
  binding); the inline `instrumentation:` key was retired at the N-voice parts core's K1 and
  deleted at its K12. It carries no render field, so no mix value can perturb the engraved
  octaves. *(Was `forces:`.)*
- **Part** (2026-09-28, the parts ruling) — one line bound to one **actuator**: an instrument, or
  one hand of a keyboard -- or, for a HAND-FREE keyboard part (`nvoice_parts.md` §2.3, keyboard N=3
  on), its body's hands, one chosen per chord window. The engine's *voice* IS a part (§4). A part keeps its identity when it
  crosses another and is **never** its register rank: "the top voice" names a pitch position at a
  moment, not a part. *(Not the orchestral "part" = everything one performer plays: that is a
  **body**'s parts.)*
- **Grip** (2026-10-09, G3d, `docs/Tier3_Design/scarlatti_grips/design.md`) — one part's lockstep
  simultaneity: its LINE NOTE struck together with one or more GRIP TONES, all released together. One
  harmonic gesture of one part (*"a chord is one harmonic gesture, not N voices"*, the operator
  2026-10-09), never a voice, never two parts. NOT the slot's chord (a *chord tone* is a member of
  that), and NOT the engraver's notational chord (`output.chord_group`, whose anchor is the lowest
  member).
- **Grip tone** — each pitch a part strikes with its line note: same voice, same onset, same
  duration. `Note.grip`. Line readers skip it; sonority readers include it
  (`theory.voice_line.voice_members`).
- **Line note** — the one unmarked member of a grip: what every line reader reads
  (`theory.voice_line`). A co-onset group with no grip tone (every producer before G3d: the duetto's
  pseudo-third double, the struck support, the sequence stacks, the arioso octaves, a corpus double
  stop) reads its LOWEST member as its line note. In the essercizio genre "head" also means the
  subject's Kopfmotiv, so documents say "line note". The names G3d's later build steps take (its
  design S2): the surface family key `grip:` (values `none`, `lockstep`), the sidecar `<stem>.lines`,
  the trace lines `L1 Grips` and `L2g`. "Double-stop" stays the bowed and corpus term
  (`analysis/*`).
- **Actuator** — one producer of sound. In the engine: an instrument, or one hand of a keyboard
  (`data/instruments/*.yaml` → `actuators:`). In the corpus: a `tActuator` row (a MIDI track or
  channel), which is NOT a part until the reviewed part map says so — a file carries doublings,
  realisations and registration copies (`nvoice_parts.md`, the parts census).
- **Body** — the **performer** (L004). Two parts share a body iff ONE player plays both: a keyboard's
  two hands. Separate instruments are separate bodies, **identical instruments included** (two flutes
  are two players), and the two **manuals of one organ count as separate players** (operator
  2026-09-28: *"organ manual = separate player"*). Order between parts is kept within a body;
  between bodies crossing is texture.
- **Formation** — the ENSEMBLE CLASS read as PLAYERS: which parts, on which bodies, each part's
  function and home source, which players share a home, and each body's own constraints — a keyboard,
  an obbligato, a trio sonata, a consort (`data/formations/`). It names NO instrument: a **consort**
  binds each part to an instrument and actuator (hand) and carries the mix (`nvoice_parts.md` §2.1).
  Data, never code (M010, M011). The planner composes for a formation; the keyboard is ONE formation,
  with extra constraints (two hands, span, staves), not the model of all N-voice writing. Its one
  **foundation** part (`function: foundation`, the formation's last part) owes the chord roots: the root
  pin, the close floor and the close's bass sit on it, never on "the lowest voice" (`nvoice_parts.md`
  S38, the parts core's K6). The **close order** is the order a close's lines map onto the parts, top line
  first: each body's order, the bodies by their first part, the foundation last (`common/close_order.py`).
- **Render target** (MIDI **dialect**) — how one render engine's PATCH wants the performance written:
  loudness by note velocity or on a CC, articulation by note length or by switch keys
  (`data/humanisation/targets/`). A property of the patch, so it is **named by each instrument mix**
  (`data/humanisation/mix/<stem>.yaml` `target:`, 1:1 with the fx_source that loads the patch), which
  also carries the patch's own switch keys -- never by the operator, and never one for a whole piece:
  a consort speaks one dialect per part (2026-09-29, retiring `--target`).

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

> **Design-layer note (not a redefinition).** The register-authority campaign
> (`docs/Tier3_Design/register_authority.md`, `docs/Tier4_Specs/register_authority_specs.md`)
> uses a family of *quantitative* register terms — **register frame**, **seat** / **home**,
> **register window**, **register script**, **walk (support) voice**, **gather**. Those are
> DESIGN-layer machinery names for concrete MIDI-space plans; they do **not** override this
> canonical qualitative locator. Any promotion of a campaign term into normative vocabulary is
> R2 work in `docs/Tier3_Design/nvoice_readiness.md` (§R2.1/R2.5). Gate R1a passed (2026-08-28),
> so R2 is unblocked — but no register-campaign term has yet been promoted; they remain
> design-layer machinery names, not normative terms. Not a drift edit.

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
notes. **Two standing exceptions on the spun figure**, both ear-approved: the strong-beat
snap on `elaborate` spans (a note on a strong beat and at least a sixteenth long is snapped
to the chord; the one clause of the passing-tone rule the operator kept on 2026-07-13,
`realizer/spun_cell.py`), and the quality-tone weave, which states an owed quality tone on
a weak onset (`realizer/spun_weave.py`). A third, **CHORALE** (the cell voiced as a shape, his
2026-09-30 "both, by texture", item 169), was built at M1c, REFUSED by Bob on the arch (2026-10-02,
`figure_memory.md` S3.0, A.0 R42) and DELETED when M1p closed (2026-10-06, S3.6), so every spun preset keeps the
literal cell.

**The runner plan** (`figure_memory.md` S3.5; the parts core's M1) -- fill 1's terms:
- **Statement** — one tiling of the spun cell from the barline (the relief rhythm scales its
  durations; no statement crosses a barline). It belongs to the chord window it STARTS in.
- **One-statement / multi-statement / tail window** — a spun chord window in which exactly one,
  two or more, or no statement starts. A tail window's notes are the B3 refit of the statement begun
  earlier in its bar; it carries no choice.
- **Runner opening** — the first note of a window's first statement; the **barline opening** is
  that of a bar's first window.
- **Opening member** — the chord member (a diatonic offset over the seated root) a window's first
  statement opens on: the rotation's (the third for an upper figure, the root on the foundation or
  under the #0329 shadow); recorded on the window's `RunnerPlan`. (The `voice_led` planned entry, the
  third or the fifth, was deleted with the praeludium, 2026-11-25.)

**The second voice's solve** (`figure_memory.md` S4.2 "M1w"; the parts core's M1w) -- fill 2's terms:
- **Skeleton** — a solved second voice's pinned, change and strong-beat onsets (`spun_line_facts.row_of`):
  a chord tone each, kept in the planned lane. Not `register.skeleton` (the seat geometry) nor
  `melody_skeleton` (the periodic Form's line).
- **Fill** (a **fill note**) — every other onset of a solved second voice, licensed by census C's
  R1-R4 between its skeleton neighbours; it may leave the lane. Not **fill 1 / fill 2**, the plan's
  layers (the runner, the principal).
- **Licence** — a fill note off its window chord is LICENSED when stepped into and out of and not a
  bare fourth with the figure at its attack; L's `licence` unit lets L carry an unlicensed fill note
  only where G has one.

**The carry: M1c** (`figure_memory.md` S3.0-S3.3, landed 2026-10-02). LINE runs on the prelude (and ran
on the praeludium, deleted 2026-11-25); CHORALE was built, refused by Bob on the arch (A.0 R42) and deleted (M1p closed, 2026-10-06):
- **Carry** (`figure_carry`) — how the runner carries its statement from bar to bar, one mode per
  preset: `line`, or `rotation` (today's figure, no carry: the arch).
- **LINE** — the carry mode that keeps the cell literal and carries its statements across the
  part's line: the bar's octave, the window's opening member and each later statement's anchor,
  chosen over every statement seam of the part (gaps included); it generalises the ear-approved
  praeludium entry programme.
- **CHORALE** (deleted 2026-10-06; `figure_memory.md` S3.3 is its record) — the carry mode that read
  the cell as a shape (strands and ornaments) and voiced each statement over a voice-led chorale of
  the window's chords. Its terms (shape, strand, ornament) are not terms of the running code.

"Regime" (a piece's one- or multi-statement **statement regime**) was M1p's selector (M1p closed
2026-10-06), not a term of the running code.

**"verb" is DROPPED** — do not reintroduce it as a term. The action that makes notes is
a **figure** (from harmony) or a **transform** (on material). A **treatment** is a
recipe that assigns a transform (a family of transforms). The code's mined / device-ISA
verb tokens have been renamed to **figures**: the opcode namespace is now `F.` (`F.arpeggio`,
`F.scale`, `F.subject`…), the promoted recipes are `data/grammars/device_schedule/figure_recipes.yaml`,
and the mined ones `data/mined/<slice>/figure_recipes.yaml`, written by
`src/analysis/device/figure_recipes.py` (rename landed 2026-07-22). A **treatment** is a **preset** over the five counterpoint axes (material-source ·
time-offset · pitch-offset · follower-transform · lead — axes.md §5/§6). Under A002 it
does **not** *rename* to `transform`; it **decomposes** (finding 0188): the
material-altering part is the `follower-transform` axis, which uses the §7 `transform`
primitive; the voice-configuration part is the other four counterpoint axes. The four
material-transform treatments (inversion / augmentation / diminution / fragmentation)
are follower-transform values; the rest are voice-configuration presets.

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
- **toccata** — the organ genre (operator ruling 2026-10-09: *"to me, toccata is
  an organ work"*). Our keyboard work of a free opening, a slow body and a fugue is the **capriccio**. Composer calls its standalone movement **Fantasia**
  (`data/genres/capriccio.yaml`; suites `capriccio_fugue`, `capriccio_work`, `capriccio_arioso_fugue`,
  `capriccio_fast_arioso_fugue`, `capriccio_imitation_fugue`; `tools/capriccio_fugue.py`), modelled on Bach's
  manualiter toccatas BWV 910-916. Its body's sections, in Bach's order where it has several: the **fast section** (a
  short one in the home key, not a fugue: 911/1 b5-11, 913/1 b7-14), the **slow section** (the arioso), then the
  fugue (`idiom: fast_arioso`, toccata.md S6s). Its occasion is `capriccio` and the slice it reads
  `plan_models: manualiter_toccata` (`data/mined/manualiter_toccata/`): renamed from `toccata` 2026-10-09 (his
  *"rename both"*), so the organ genre takes `toccata` whole. The corpus side keeps his title: the corpus form
  label, the labels the miners write inside the mined files (`toccata_openings`, `toccata_adagios`, `toccata_fugues`,
  the last also the fugue's `restatement_variation`), the studies and miners (`tools/research/toccata_*_study.py`,
  `tools/research/mine_toccata_*.py`). The design records (`docs/Tier3_Design/toccata.md`, `toccata/`) keep their names and text
  as written.

## 9 · Build states — dark · audible  [canonical]

How far a change reaches the music. Defined at the operator's request (2026-10-02); the
design docs, stage cards and commit messages use both words in exactly this sense.

- **dark** — built, tested and committed, but read by **no composed piece**. A dark
  change moves no note and nothing in it is audible. It is **proven** dark, not asserted:
  a Q1 run over the stage's sets is byte-identical to its BEFORE (e.g. "KB3.0 lands dark,
  Q1 byte-identical"). Data loaded by name only (a formation no consort binds, an
  instrument no genre composes on) is dark. A **dark reporter**, **dark census**,
  **dark plan check** or **dark count** is a measurement tool that reads a plan or a
  surface without changing it; a **dark render** is a piece a measurement harness
  composes off the production path for diagnosis, never auditioned and never shipped.
  The sense dies with the code it describes: "dark code" left unconnected past its stage
  is a defect (a dead path), not a state.
- **audible** — the stage that wires dark machinery into composition, so notes move. An
  audible stage is **ear-gated**: E010 error-clean, then Bob, then the render to the
  operator where Bob cannot take the measurement (timbre, pan, felt tempo). Example: the
  trio sonata lands T2 dark, T3 audible.

*Not this sense:* reading **"in the dark"** (`workflow/bob.md`) means BLIND — Bob reads
the notes and nothing else. It is an idiom about the reader, not a build state.
