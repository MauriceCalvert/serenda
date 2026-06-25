---
id: 65
slug: affect-sourced-tempo-term-for-score-output
severity: low
scope: planner/brief_resolver, data/affects, output/musicxml_writer, output/lilypond_writer (new), tracer
rules: [A005, A006, D002, D005]
blocked_by: []
disposition: implemented
---

# Tempo is a flat constant (96 bpm) threaded as a raw integer; an engraved score should carry an Italian tempo term (or nothing), and both the term and the bpm should descend from affect — not be bucketed from the number at the writer

## Origin (notation-output design discussion, 2026-06-19)

Follow-up to the score-output discussion (the staff-assignment half is
[[0064-genre-aware-staff-assignment-for-notation-output]]). Operator
proposed displaying `Allegro` / `Andante` on the page instead of `bpm=x`.
Correct instinct, but the move is not "swap the number for a word at output
time" — it is "let affect own a tempo *character* upstream, derive the bpm
from it, and let each output medium show its own representation."

Forward design work surfaced from discussion; no seeded repro.

## Current behaviour

Tempo is a single hard-coded constant `DEFAULT_TEMPO_BPM = 96`
(`src/driver.py:72`), threaded as a bare `int` through `driver` → writers →
tracer (`tracer.py:71` prints `tempo={tempo}`). Consequences:

1. **Every piece plays at one speed**, independent of its affect. A grave
   minor invention and a brisk major one both render at 96.
2. **The score has no idiomatic tempo presentation.** A printed
   `tempo=96` is a debug dump, not engraving. The MIDI needs the bpm
   (`set_tempo`, `exordium_writer.py:485`) and humanisation's rubato/inégales
   math is in seconds and needs a concrete bpm (`timing.py:74`) — so the
   number must stay in the model — but it is the wrong thing to *print*.
3. **Affect is already present and unused for tempo.** `ResolvedBrief.affect`
   (plus `rhythmic_archetype`, `notes_per_bar`) is the natural source of
   tempo character; nothing connects it to `tempo_bpm`.

## Root cause

The tempo *intent* (a character — Allegro, Andante, or deliberately unmarked)
is not modelled. Only the realised *number* exists, as a constant divorced
from the affect that should own it. There is no upstream field for the term,
so any attempt to show a word on the page can only **reverse-engineer it from
the bpm at the writer** — inverting the dependency (D002/D005: intent flows
down to realisation, not up from it).

## Direction

### 1. Model tempo character upstream, in affect
Add `tempo_term: str | None` sourced from the affect tables (`data/affects`)
and carried on `ResolvedBrief`. `None` is **first-class**: it means "leave the
score unmarked," which is the honest default for Bach-style **inventions**
(urtext inventions are almost always unmarked — fabricating an `Allegro` is
*less* authentic than printing nothing).

### 2. Derive bpm from the term, not the reverse
Compute `tempo_bpm` from `tempo_term` + `metre` + note density
(`notes_per_bar`), in the planner. The same term sits at different bpm under
different metre/note-value contexts (Andante in 6/8 with running semiquavers
≠ Andante in 4/4 with minims), so the mapping is term × context → bpm, not a
flat constant. This also fixes consequence (1) above: tempo becomes
affect-driven instead of fixed at 96.

### 3. Each output medium shows its own representation
- **Engraved score** (musicxml, future lilypond): print the **term**, and
  where a term is present, optionally a metronome mark — `Andante (♩ = 96)`,
  the term and number side by side, never the number alone. When
  `tempo_term is None`, print no tempo marking at all.
- **MIDI / humanisation:** consume `tempo_bpm`. Unchanged.
- **Trace / `.note`:** keep the numeric `tempo=N` (different audience — a
  debug artefact, not a score).

### 4. Determinism (A005)
Term → bpm is a pure deterministic function in the planner (RNG already lives
in the planner; the executor stays deterministic). No new randomness.

## What the goal requires that "bucket bpm → word at the writer" does not address

Italian tempo terms encode **affect and character, not raw speed**. The same
bpm maps to different terms across metres and note values, and the same term
maps to different bpm — so a writer that buckets `96 → Allegro` can emit a
label that **contradicts the affect that generated the piece**, the tail
wagging the dog (D002/D005). It also cannot represent the most authentic case
for this repertoire — a deliberately **unmarked** invention — because a
bucketing function over a non-null integer always yields *some* word. The
requirement is a tempo *intent* that owns both the printed term and the bpm;
deriving the word from the realised number cannot supply that intent and
cannot say "nothing." The visible word is just the face of an affect-sourced
tempo; without the upstream field, you are painting the face on the wrong
layer.

## Tests (falsifiable)

- Two affects with different tempo character → assert different `tempo_term`
  **and** different derived `tempo_bpm`.
- An invention affect whose convention is unmarked → assert `tempo_term is
  None` and the engraved output contains **no** tempo marking (rejects any
  layout that prints a fabricated term).
- Same term, two metres / note densities → assert the derived bpm differs
  (rejects a flat term→bpm table).
- Score writer with a non-None term → assert the page shows the word, and (if
  the metronome option is on) `term (♩ = N)`; MIDI for the same piece carries
  the matching `set_tempo`.

## Notes

Independent of [[0064-genre-aware-staff-assignment-for-notation-output]]
(different scope: brief/affect + writers vs. notation layout), but both are
prerequisites for a score that reads as an urtext rather than a debug dump.
Lower severity than 0064 because it is presentation/character rather than a
structurally wrong layout — though the latent "every piece at 96" issue it
exposes is itself worth fixing regardless of the printed word.

## Resolution

Tempo *intent* now lives upstream and the bpm descends from it.

**New field.** `ResolvedBrief.tempo_term: str | None = None`
(`src/common/domain.py`). Sourced from the affect tables: each
`data/rhetoric/affects/*.yaml` gained a `tempo_term:` line — Klage→Grave,
Seufzer→Adagio, Sehnsucht/Zaertlichkeit→Andante, Majestaet→Maestoso,
Freude/Stolz→Allegro, Zorn→Presto. The non-rhetorical baseline affect **Full**
carries `tempo_term: null` — the first-class unmarked case (the urtext
invention; `invention`'s default_affect is Freude, but the audition baseline is
Full). `brief_resolver.resolve` reads `tempo_term` defensively and rejects any
value outside the closed `VALID_TEMPO_TERMS` set
(`common/constants.py`) — a typo is a hard error at resolve time, not a silent
fallback.

**Derivation (the pure planner function).** `derive_tempo_bpm(tempo_term,
metre, notes_per_bar)` in the new `src/planner/tempo.py` maps term × context →
bpm: a per-term base bpm shifted by the metre denominator (compound `/8`
faster, alla-breve `/2` slower) and by note density. So the SAME term lands on
a different bpm under a different context — not a flat table (Freude/Allegro at
density 5.5 → 134, Stolz/Allegro at density 6 → 132). Pure and deterministic,
no RNG (A005). `tempo_term is None` → `DEFAULT_TEMPO_BPM` (96), so an unmarked
piece still plays. `brief_resolver` calls it only when neither the genre nor
the brief declares an explicit `tempo:` — an explicit notated speed (the
minuet's 159) stays sovereign, keeping every existing genre's tempo
byte-stable.

**Engraved term display.** `engraved_tempo_marking(tempo_term, tempo_bpm,
metronome=False)` in the same module returns the WORD, or `"Andante (♩ = 84)"`
with the metronome flag (term and number together, never the number alone), or
`None` when `tempo_term is None` (no marking printed). **Scope note:** the
finding's scope line lists `output/musicxml_writer` and a new
`output/lilypond_writer`, but **neither engraver exists in the serenda
pipeline** — `src/musicxml_writer.py` is an unbuilt Tier4 spec
(`docs/Tier4_Specs/musicxml_writer.md`) and the only musicxml code lives in the
separate `gestures/` subtree. Per the operator's scope ruling, no new LilyPond
engraver was built (that is #0064 territory). The term-rendering contract is
delivered as the pure planner function above with falsifiable tests; wiring it
into an actual score engraver is blocked on that engraver existing. The
pre-existing `src/common/tempi.py` is the *rejected* bpm→word direction and
stays unwired/untouched.

**MIDI / humanisation:** consume `tempo_bpm`, unchanged — the rendered `.mid`'s
`set_tempo` now carries the derived number (Freude invention → 134, Klage
invention → 41). **Trace / `.note`:** the trace keeps the numeric `tempo=N`
(`tracer.trace_plan` already received the resolved bpm; unchanged), and the
`.note` never encoded tempo, so it is untouched.

**`.note` / goldens: UNCHANGED.** Verified by composing `invention_C_42`
(`{genre:invention, affect:Freude, home_key:C, tension_curve:arch, seed:42}`)
and diffing the engraved `.note` against the committed golden: byte-identical
(8608 == 8608 bytes). Tempo is MIDI/trace metadata, not engraved-note content,
so the byte-identity guard passes unchanged and the goldens were **not**
regenerated.

**Tests** (`tests/tempo_term_test.py`, 18 cases): contrasting affects → distinct
term and bpm; unmarked Full invention → `None` term and `None` marking; same
term across two metres / two densities → different bpm (rejects a flat table);
marking shows the word, and word+number together with the metronome flag; the
rendered `.mid`'s `set_tempo` equals the derived bpm; explicit genre `tempo:`
wins; plus guard-falsifiability cases (unknown term rejected by the derivation,
the marking builder, and the resolver).
