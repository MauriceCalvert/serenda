# Contrapuntal roles — the complete roster

A catalogue of **every** textural/contrapuntal role a single voice (or layer) can
take, for the engine's function model. This is the roster; the *citation-grounded*
grounding (verbatim sources, the governing laws P1–P5, the 18-source verification)
is `contrapuntal_role_taxonomy.md`, and the engine design that consumes it is
`docs/Tier3_Design/contrapuntal_function_model.md` (build: finding `#0113`). *(Corrected
2026-09-15: that design doc was retired at `6d27e2b8`, the function model was excised from the
engine at `86f059ca`, and #0113 is `disposition: superseded` — this roster is reference, not a
live engine vocabulary.)*

**The governing law.** Exactly **one** voice is the foreground *figure* at any
instant; every other voice takes a **distinct** supporting role; the figure **hands
off** between voices across phrases (rotation), guaranteed legal by invertible
counterpoint. Support functions are combinable (M melodic / H harmonic / S static),
but only one layer is the figure. So the roles are not interchangeable density
settings — each is its **own generative path**, with its own rhythm computed from
the harmonic/motivic budget (D005).

Legend: **M/H/S** = melodic / harmonic / static (Algomus). **B/G** = Baroque-specific
name / general (cross-period). *Kind* = primary generative path · profile-variant of
a primary · modifier · texture-state (not a per-voice role).

---

## I. The seven primary generative paths (the engine functions)

These were the `FUNCTIONS` the schedule assigned and the realisers generated until
the function model was excised at `86f059ca` — one distinct line-type each. The
"*Engine:*" notes below record that model.

| # | Role | Is (literature) | Rhythmic identity | Register | M/H/S | B/G |
|---|---|---|---|---|---|---|
| 1 | **lead** | Subject / primary melody (Fortspinnung figure) | the **one** figuring voice — continuous figuration spun from the subject head | any (rotates) | M | B/G |
| 2 | **follower** | **Countersubject** | a recurring, *invertible* counter-theme — its own coarser counter-rhythm (≈ 8ths against the lead's 16ths), **not** a clone of the lead | against the subject | M | B |
| 3 | **countermelody** | Secondary melody | a slower, independent second melodic line | inner/upper | M | G |
| 4 | **free** | Free counterpoint | a one-time, light independent line (not reused) | inner | M | B |
| 5 | **walking** | Bass line / basso continuo | a directed stepwise chord-tone floor, walking quarters | bottom | H + rhythm | B/G |
| 6 | **filler** | Sustained harmonic support (pad) | held chord tones, re-articulating on harmonic change | inner | H | G |
| 7 | **pedal** | Pedal point / drone / static (ostinato) | a sustained or reiterated single anchor (the dominant-pedal device) | bass / any | **S** | B/G |

---

## II. The roles beyond the seven

### 8. Answer (*comes*)
The subject transposed into a related (usually dominant) key — a **real** answer
(exact transposition) or a **tonal** answer (intervals altered to preserve the key).
It is a *foreground* role: a key-shifted variant of the **lead** (1), and the second
half of the exposition's subject↔answer alternation — the clearest evidence for the
hand-off model. *Rhythm:* as the subject. *Register:* any. **M. B.**
*Engine:* handled today by the entry path (subject statements); within an episode it
is a `lead` whose pitch material is the transposed subject.

### 9. Repeated chords (*oom-pah* / homorhythmic chordal support)
Re-struck harmonic support that marks the metre — block chords on the beat, or a
bass-note/chord alternation off it. A **profile-variant of `filler`** distinguished
by re-articulating *rhythmically* rather than sustaining. *Rhythm:* repeated /
off-beat. *Register:* inner (with a bass). **H + rhythm. G.**
(The Algomus annotation calls this "repeated three-note chords"; "oom-pah" is the
colloquial gloss.)

### 10. Alberti bass / broken-chord figuration
Harmonic support spread as continuous arpeggiation rather than struck as a block —
the harmony *figured* without being thematic. A **profile-variant of `filler`/`free`**;
in the M/H/S scheme it is the canonical combined **HS** layer (harmonic *and* static:
a persistent arpeggio). *Rhythm:* continuous broken-chord. *Register:* inner/low.
**HS. G.**

### 11. Ornamental / colouristic figuration (fills, connective passing)
Embellishment and connective figures — turns, runs, links between phrases — that
*adorn* a structural line rather than constitute one. Brief and interstitial; not a
standalone voice but the surface detail on the **lead** (or a cadential flourish).
*Rhythm:* short, interstitial. *Register:* any. **(ornament). G.**
(Rimsky-Korsakov's instruments "of little sustaining power … chiefly employed for
ornament and colour".)

### 12. Rhythmic support
Pure rhythmic articulation — marking the pulse with little or no pitch content
(percussion; a repeated single pitch struck for drive). One of Rimsky-Korsakov's
three primary elements (melody / harmony / **rhythm**). *Rhythm:* the defining axis.
*Register:* any / indeterminate. **(rhythm). G.**
*Engine:* **out of scope** for a one-pitch-per-voice consort (no unpitched bodies);
listed for completeness and for a future percussion/continuo-strum idiom.

### 13. Doubling (reinforcement) — a *modifier*, not a standalone role
A voice/layer reinforcing **another** at the unison, octave, third/sixth (parallel),
or in homorhythm — thickening an existing role rather than adding an independent line.
Best modelled as a **modifier** that raises a layer's *density* (> 1 voice), not as a
function in its own right. *Rhythm:* mirrors the doubled line. **(modifier). G.**
*Engine:* a density attribute on any of roles 1–10, not a `FUNCTION` entry.

---

## III. Texture-states and other axes (NOT per-voice roles)

Listed so they are not mistaken for voice-roles:

- **Episode / Fortspinnung** — a whole-**texture state**: a transitional, modulatory
  span built from fragmented, sequenced imitations of the subject, in which *no* voice
  holds the full subject. It is a *span type* (where the roles 1–13 are deployed), not
  a role a single voice takes. **B.**
- **Basso continuo / thoroughbass** — the Baroque *realisation* of the bass line +
  figured harmony; it is the continuo idiom of role 5 (`walking`) plus the harmonic
  filling (6/9/10), not a separate contrapuntal function.
- **Vordersatz – Fortspinnung – Epilog** — the German Satzlehre **phrase-architecture**
  functions (begin / spin-out / cadence). A *phrase-span* axis (when), orthogonal to
  the per-voice role axis (who does what). See `contrapuntal_role_taxonomy.md` §7.

---

## IV. How they combine (the model in one paragraph)

Lay the voices out as layers ordered by register (Wallace Berry / Algomus). Exactly
one layer is the **figure** — the `lead` (or its `answer`) — and it figures. Every
other layer takes a **distinct** support: a `follower`/countersubject or
`countermelody` or `free` line (melodic, M, but coarser than the figure); a `walking`
bass (H + rhythm); a `filler` pad or its `repeated-chord`/`Alberti` variants (H, HS);
a `pedal` anchor (S). Support functions may **combine** on a layer (HS = a static
arpeggio); **doubling** thickens any layer without adding a role. Across phrases the
figure **hands off** to another voice, the supports reassigning around it
(rotation) — that hand-off, not simultaneous figuration, is the "conversation."
