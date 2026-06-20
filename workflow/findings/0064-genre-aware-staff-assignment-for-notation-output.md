---
id: 64
slug: genre-aware-staff-assignment-for-notation-output
severity: medium
scope: output/musicxml_writer, output/output_port, output/lilypond_writer (new), output/staff_layout (new)
rules: [A005, A006, D002, D008]
blocked_by: []
disposition: superseded
---

# Notation output maps voice→part, so keyboard genres engrave as N separate one-line staves instead of a braced grand staff — the layout is idiomatically wrong, and a fixed voice→staff map cannot fix it because the music crosses voices

## Status — superseded by parked future-work (operator ruling 2026-06-20)

Parked. The "current behaviour" this finding fixes **does not exist yet**:
there is no `musicxml_writer.py` — `src/` holds only `driver.py`,
`tracer.py`, and the package dirs; `docs/Tier4_Specs/musicxml_writer.md`
is a spec for an unbuilt module, and the driver emits `.note` / `.mid` /
`.trace` / `.humanise.json` only, with no notation path wired anywhere. So
the queue was presenting this as a ready "stop mapping voices to parts" fix
when the thing to amend has not been built. It is also off the v1.6 plan,
which is ear-driven musical quality (M0 → B1/B2), not notation output.

The work is reframed writer-first in `workflow/todo.md` →
**"Future: notation output"**, which orders the prerequisite chain
correctly (build `musicxml_writer` from its spec → this finding's
`staff_layout` resolver → [[0065-affect-sourced-tempo-term-for-score-output]]
tempo term → `lilypond_writer`). The design below is preserved verbatim as
the record that entry points back at, so nothing is reconstructed when the
work is picked up.

Reopen as a live finding only when notation output is on-plan **and**
`musicxml_writer.py` exists to carry the per-note staff tags. Acceptance is
by the falsifiable layout tests below (programmatic), never by score
reading — the operator judges by ear and does not read notation.

## Origin (notation-output design discussion, 2026-06-19)

Operator asked what it would take to emit LilyPond → PDF and how good the
engraving would be. The engine (LilyPond, or any score backend) is not the
limiter — the symbolic layout we hand it is. Two gaps stand between the
current model and publication-grade output; this finding is the larger one,
the **staff-assignment** gap. (The enharmonic-spelling gap is nearly free —
`Note.degree` + `local_key` + MIDI already recover correct spelling — and is
tracked separately as part of any score-writer work. The tempo-presentation
gap is [[0065-affect-sourced-tempo-term-for-score-output]].)

This is forward design work surfaced from a discussion, not an audition
defect — there is no seeded repro. The "current behaviour" below stands in
for one.

## Current behaviour

`musicxml_writer` maps **one voice → one `<part>`** (output_port.md /
musicxml_writer.md §Voice-to-part mapping: "Voice 0 is part `P1`, voice 1 is
part `P2`"). For a 2-voice **invention** — a single keyboard player — that
renders as two *separate, unbraced, single-line staves*, each in its own
default clef. A real invention is engraved on a **piano grand staff**: one
braced system, treble (G) over bass (F), voices distributed by register with
stems up/down.

The same mapping is *correct* for **ensemble** scoring — a trio sonata or a
fugue with one instrument per voice genuinely wants one staff per part. So
the layout is not globally wrong; it is **genre/scoring-dependent**, and the
writer currently has no branch.

A naive "fix" — keyboard genre ⇒ voice 0 to treble, voice 1 to bass — is
*also* wrong, because this project **deliberately allows voice crossing**
(see [[0044-episode-upper-voice-undercrosses-bass-bar12-seam]],
[[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]]). A fixed
voice→staff map produces ledger-line spaghetti exactly at the crossings the
music intends: the lower voice rising a sixth above the upper would be drawn
hanging off the top of the bass staff instead of moving to the treble.

## Root cause

Staff layout is being inferred from **voice identity** (a generation-time
concept) rather than from **register + genre** (a notation-time concept).
Voice identity is the wrong key: it is stable across crossings by design,
which is precisely the property that makes it unreadable on a grand staff.
There is currently no output-time layer that owns "which staff, which stem
direction" as a function of the realised pitches and the scoring.

## Direction — the Rolls-Royce solution

Introduce a format-agnostic **staff-layout resolver** at the output boundary
(A006) that tags every `Note` with `(staff_index, stem_direction)`, consumed
identically by `musicxml_writer` and a future `lilypond_writer`. The
representation both backends share already exists in MusicXML: **one `<part>`
with `<attributes><staves>2</staves>`**, each `<note>` carrying
`<staff>1|2</staff>`, the part wrapped in a `<part-group>` with a brace; in
LilyPond it is a `PianoStaff` with `\change Staff` mid-voice. So the
musicxml_writer change is "stop mapping keyboard voices to separate parts;
emit one 2-staff part with per-note staff tags."

Build it as a ladder; each rung is shippable and falsifiable.

### 1. Decision authority — branch on instrument, not voice count
A new `StaffLayout` policy resolved at output time from `FormalPlan.genre`
and `Scoring.assignments` (voice→`Instrument`):
- **All voices on one keyboard `Instrument`** ⇒ grand-staff policy (brace,
  2 staves, register distribution).
- **Distinct instruments across voices** ⇒ one-staff-per-voice (today's
  behaviour, now explicit and correct).
The signal is the instrument set, not `voice_count`: a 3-voice keyboard fugue
is still a grand staff; a 2-voice trio is still two staves.

### 2. Grand-staff skeleton
Two staves: treble (G clef), bass (F clef), braced. The divide is the
register boundary, conventionally **middle C** (MIDI 60); make the threshold
a named constant in `constants.py`, not a literal.

### 3. Per-note staff assignment with hysteresis (the hard part)
Do **not** assign by voice. Assign each note to a staff by register, with
**hysteresis + minimum dwell** so the layout does not thrash:
- Each voice has a *home staff* (upper voice → treble, lower → bass) used as
  the tie-breaker and default.
- A note migrates to the other staff only when it crosses the register
  boundary **and** the excursion lasts at least a minimum dwell span
  (a single passing note poking above middle C stays on its home staff and
  is drawn with a ledger line + stem direction; a sustained run above it
  migrates). The dwell threshold is an ear/eye-sized constant calibrated
  against rendered output, like the exposure threshold in [[0062]] — not a
  hard rule.
- Stem direction is set per staff occupancy (upper-staff voice stems up,
  lower stems down) so two voices sharing a staff during a crossing remain
  visually disambiguated.

### 4. Cross-staff beaming (the finish)
Figuration that sweeps across the divide (a semiquaver run from bass up
through middle C) should use **cross-staff beams** (`\change Staff` inside a
beamed group) rather than a wall of ledger lines. This is the difference
between "readable" and "engraved." MVP may clef-place each note; the
Rolls-Royce target beams across the break.

### 5. Determinism (A005)
The resolver is a pure function of `(notes, genre, scoring, thresholds)` —
no RNG, no state. It lives at the realisation/output boundary and is fully
deterministic; the same plan always produces the same staff tags.

### Shipping ladder (each rung independently valuable)
- **MVP:** genre branch; keyboard ⇒ 2-staff part, voice 0 treble / voice 1
  bass, no migration. Kills the "separate unbraced staves" wrongness; still
  shows ledger lines on crossings.
- **Better:** register-threshold per-note assignment with hysteresis +
  min-dwell (handles crossings).
- **Rolls-Royce:** cross-staff beaming for figuration straddling the divide;
  3+ voice keyboard register distribution; per-staff stem-direction policy.

## What the goal requires that the naive approach does not address

A fixed **voice→staff** map (voice 0 = treble, voice 1 = bass) does not
address **voice crossing**, which this project allows on purpose. At every
crossing the lower voice climbs above the upper; a voice-keyed map then draws
it on the bass staff far above its clef, in ledger lines, when the engraving
convention is to move it onto the treble staff. The discriminator that makes
the page readable is **register + dwell**, not voice identity — and getting
the dwell wrong in the other direction (migrating on every transient
boundary-crossing note) produces staff-thrash, which is *also* unreadable.
The threshold is a calibrated eye-sized number validated against rendered
output, not a value that can be derived a priori. A solution that omits the
hysteresis/min-dwell logic has not solved the problem; it has only moved the
ugliness from "wrong staff" to "flickering staff."

## Tests (falsifiable — must reject, not only accept)

- 2-voice invention with a voice crossing → assert the crossing note lands on
  the expected staff and stems disambiguate the two voices.
- Single passing note above the divide → assert it stays on its home staff
  (min-dwell honoured; **rejects** a layout that migrates it).
- 3-voice keyboard fugue → assert one 2-staff braced part with register
  distribution (not three parts).
- Ensemble scoring (distinct instruments) → assert one staff per voice; the
  grand-staff policy is **not** applied.
- A fixture with a note deliberately tagged to the wrong staff → the layout
  validator must **reject** it (a validator that never fails proves nothing).

## Notes

Motivated by the LilyPond→PDF route but **not blocked on it**: the fix lands
in the existing `musicxml_writer` (multi-staff part) and is shared by any
future `lilypond_writer`, so it is actionable now. Same "fix at the layer
that can satisfy the requirement" lesson as [[0054]]; the crossing-awareness
requirement is the notation-side mirror of the generation-side crossing work
in [[0044-episode-upper-voice-undercrosses-bass-bar12-seam]] and
[[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]].
