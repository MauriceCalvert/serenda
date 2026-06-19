---
id: 65
slug: affect-sourced-tempo-term-for-score-output
severity: low
scope: planner/brief_resolver, data/affects, output/musicxml_writer, output/lilypond_writer (new), tracer
rules: [A005, A006, D002, D005]
blocked_by: []
disposition: open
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
