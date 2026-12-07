# Contrapuntal & textural voice-roles — a literature taxonomy

**Status: REFERENCE.** This is the literature grounding for the engine's
contrapuntal-function vocabulary — *what the distinct roles a single voice can
take actually are*, according to music theory and orchestration, not a design.
The engine design that consumes it is `docs/Tier3_Design/contrapuntal_function_model.md`;
the build that applies it is finding `#0113`. *(Corrected 2026-09-15: that design doc was
retired at `6d27e2b8`, the function model was excised from the engine at `86f059ca`, and
#0113 is `disposition: superseded` — this taxonomy stands as literature reference only.)*

**Provenance.** Synthesised from a citation-grounded deep-research pass over five
search angles (Baroque counterpoint & German Satzlehre; general theories of
musical texture; orchestration-treatise functional layers; historical
orchestration manuals; computational/MIR voice-function taxonomies). 18 sources
fetched, 80 claims extracted, 25 adversarially verified by independent
three-vote panels, **24 confirmed, 1 refuted**. Each claim below carries its
sources; the one refuted claim and the source-tier caveats are recorded in §6 so
nothing is over-stated. Where a claim hedges ("customarily", "usually"), the
hedge mirrors the source's own qualification.

The one-paragraph synthesis: music theory and orchestration recognise a far
richer set of textural/contrapuntal voice-roles than *melody / bass / filler*,
drawn from three converging literatures — (1) the Baroque/fugal **Satzlehre**,
which names subject, answer, countersubject, free counterpoint, episode/
Fortspinnung, pedal point and basso continuo, and makes role **rotation** a
structural law; (2) **orchestration treatises** (Rimsky-Korsakov, Forsyth) which
organise the score around the **figure-vs-ground** principle, the three primary
elements melody/harmony/rhythm, and discrete functional layers, noting one
instrument can hold several roles over time; and (3) **Wallace Berry** and its
computational descendants (Algomus: Giraud/Couturier/Bigo/Levé), which treat
texture as a quantifiable structural element and reduce per-layer *function* to a
small **combinable** label set — **M** (melodic), **H** (harmonic), **S**
(static: pedals/ostinati) — qualified by rhythmic/figuration profiles.

---

## 1. The governing principles (the laws the roles obey)

These are not roles but the architecture the roles sit in. They are what make a
role *model* — rather than a flat list — and they are directly load-bearing for
the engine (exactly one figure at a time; the figure hands off; supports are
distinct and combinable).

**P1 — Figure vs ground is the master principle.** The principal melodic line
must always be perceptually foregrounded against the accompaniment.
> Rimsky-Korsakov, *Principles of Orchestration*, opening of Ch. II "Melody"
> (verbatim): "Whether it be long or short, a simple theme or a melodic phrase,
> **melody should always stand out in relief from the accompaniment.**" (The
> "always" is in the original.)

The computational literature formalises the same split: Giraud et al. (ISMIR
2014) divide layers into "two main roles … melodic (mel) layers (dominated by
contiguous pitch motion), and accompaniment (acc) layers (dominated by harmony
and/or rhythm)." This two-role perceptual base is the irreducible floor onto
which the finer roles attach.
*Sources:* gutenberg.org/files/33900 (R-K); ismir2014 paper 000143.
*Verification: 3-0.*

**P2 — Role rotation / hand-off is itself a structural law,** not an optional
flourish. The foreground passes successively from voice to voice; the supporting
roles are reassigned around it; and **invertible counterpoint** guarantees any
voice can take any role, including serving as the bass.
> Wikipedia *Fugue* (verbatim): a fugue's subject "**sounds successively in each
> voice**"; the exposition customarily "alternate[s] entrances of the subject
> (S) with entrances of the answer (A)". Invertibility means "each voice can
> serve as an effective bass for the other voices."

So the LEAD role rotates while the others assume *defined supporting* roles
(countersubject / free counterpoint / foundation) — the supports are not freely
rotating, they are reassigned around the moving lead.
*Sources:* Wikipedia Fugue; R-K (figure-ground); ismir2022 paper 000061.
*Verification: 3-0 (synthesised from the unanimous rotation, figure-ground and
combinable-function claims).*

**P3 — Per-instant exclusivity of the lead; support functions COMBINE.** Within
one texture the roles are largely mutually exclusive per voice at a given moment
(one foreground lead; others take defined supporting roles), while the function
*labels* can combine on a single layer.
> Couturier/Bigo/Levé (ISMIR 2022, verbatim): "HS1 … one single layer having
> both a harmonic and a static function" — e.g. a persistent arpeggio that is
> both harmonic (H) and static (S). M/H/S functions combine even though only one
> layer is the melodic figure.

**P4 — One instrument can occupy multiple distinct roles over time** (the
mechanism that makes hand-off possible).
> Forsyth, *Orchestration*, Cello chapter (verbatim): "The Cello then is
> bequeathed to modern orchestral music in a **three-fold capacity**: (1) As a
> plastic bass-instrument … (2) As a melodic vehicle … (3) As a medium for
> elaborate passage- and figure-playing." (Forsyth presents this as the cello's
> historical evolution; the load-bearing point — one instrument = multiple
> distinct textural functions — is directly demonstrated.)
*Source:* timbreandorchestration.org/treatises/forsyth. *Verification: 3-0.*

**P5 — Texture is a quantifiable STRUCTURAL element** (the framework that says
*how many* roles co-occur and *how* they are ordered). Wallace Berry's
*Structural Functions in Music* treats texture on a par with tonality and rhythm,
measured by **density-number** (count of sounding components),
**density-compression** (components per unit of vertical space) and **textural
space** (vertical span). Its computational descendants model texture as a stack
of independent **layers ordered by descending register**, each with a *function*
(M/H/S), a *density* (= number of voices in the layer) and a *diversity* (=
number of distinct layers = number of concurrent roles).
> Couturier/Bigo/Levé (ISMIR 2022, verbatim): texture "split into independent
> textural layers … ordered by descending register"; "density … corresponds to
> the number of voices it includes"; diversity = "number of distinct layers".

For the engine: **diversity = the concurrent role count; register order is the
assignment rule; the configurations are finite per voice-count but transitions
between them are continuous (the hand-off dimension).**
*Sources:* archive.org structuralfuncti0000berr (Berry); UFMG Per Musi 40979;
hal-01791398; ismir2022 000061; Couturier PhD (hal tel-05046000).
*Verification: 3-0.*

---

## 2. The source strands

### 2.1 Baroque counterpoint & the German Satzlehre (the fugal roles)

The most sharply *named* per-voice contrapuntal roles come from fugal theory.

- **SUBJECT** (Ger. *Thema*; Lat. *dux*) — the principal melodic foreground; the
  main theme stated alone in one voice in the tonic, then sounded successively in
  each voice. Melodically active/characterful; any register (it rotates); the
  *figure* against which all else is ground.
  > Wikipedia *Fugue*: "A fugue begins with the exposition of its subject in one
  > of the voices alone in the tonic key"; "Most fugues open with a short main
  > theme, called the subject, which then sounds successively in each voice."
  *Sources:* Wikipedia Fugue; Britannica. *Verification: 2-1 (descriptive core
  unanimous; one dissent on the "fixed roles" over-simplification — the lead
  rotates, the others take defined supporting roles).*

- **ANSWER** (Lat. *comes*) — a distinct foreground role: the subject transposed
  into a related (usually dominant) key. A **real answer** is an exact
  transposition; a **tonal answer** alters intervals to preserve the key. The
  exposition customarily alternates S and A entries.
  > Wikipedia *Fugue* (verbatim): "When the answer is an exact transposition of
  > the subject into the new key, the answer is classified as a real answer …
  > if the intervals of the subject are altered in any way, the answer is a tonal
  > answer." Concrete evidence for a turn-taking hand-off model and a second,
  > key-shifted variant of the lead.
  *Sources:* Wikipedia Fugue; Britannica; Open Music Theory. *Verification: 3-0.*

- **COUNTERSUBJECT vs FREE COUNTERPOINT** — two distinct accompanying-voice roles
  separated by **recurrence**. When the voice that just stated the subject
  accompanies the answer with new material, that material is a **countersubject**
  if it *recurs* against later subject statements (and must be **invertible** —
  work above *or* below the subject); it is **free counterpoint** if heard only
  once.
  > Wikipedia *Fugue* (verbatim): "If this new material is reused in later
  > statements of the subject, it is called a countersubject … if this
  > accompanying material is only heard once, it is simply referred to as free
  > counterpoint." And the rationale via invertible counterpoint: "the
  > countersubject must be capable of sounding correctly when played above or
  > below the subject."
  This is the strongest distinction for the engine: a *reusable, invertible*
  thematic counter-role vs a *disposable* one-time accompanying line.
  *Sources:* Wikipedia Fugue; Britannica; Open Music Theory; teoria.com; earsense.
  *Verification: 3-0.*

- **EPISODE / Fortspinnung** ("spinning-out") — a transitional, modulatory
  textural *state*, typically built from fragmented and sequenced imitations of
  the subject, whose function is to transition to the next subject entry. It is a
  **whole-texture state** (no voice holds the full subject), *not* a per-voice
  role.
  > Wikipedia *Fugue* (verbatim): "Episodic material is always modulatory and is
  > usually based upon some musical idea heard in the exposition. Each episode has
  > the primary function of transitioning into a new key for the next entry of the
  > subject … André Gedalge … stated that the episode of the fugue is generally
  > based on a series of imitations of the subject that have been fragmented."
  *Sources:* Wikipedia Fugue; Gedalge, *Traité de la fugue*; teoria.com.
  *Verification: 3-0.* (Caveat: "always modulatory" is a textbook generalisation
  with rare exceptions.)

- **The Vordersatz–Fortspinnung–Epilog phrase-function scheme** (Wilhelm Fischer,
  1915) is the same Satzlehre lineage, but it is a **phrase-architecture** axis
  (begin / continue / cadence), not a per-voice role — see §7 open question.

- **PEDAL POINT** and **BASSO CONTINUO / thoroughbass** are also named Baroque
  devices, treated under the general roles below (pedal → the static role §3;
  continuo → the walking-bass role §3).

### 2.2 Orchestration treatises (the functional layers)

- **Rimsky-Korsakov** establishes the three **primary functional elements** and
  the subordinate ornamental/rhythmic roles.
  > *Principles of Orchestration* (verbatim): "The principal part in music is
  > undertaken by three instrumental groups of sustained resonance, representing
  > the three primary elements, **melody, harmony and rhythm**. Instruments of
  > little sustaining power … are chiefly employed for **ornament and colour**;
  > instruments producing indeterminate sounds … [have] functions being purely
  > **rhythmical**." (Verifier caveat: the three groups *collectively* represent
  > all three elements — it is not a 1:1 group-to-element mapping; and "ornament
  > and colour" vs "purely rhythmical" are two distinct R-K categories, not one.)
  This grounds three distinct support functions beyond a single "filler":
  **harmonic support, rhythmic support, and ornamental/colouristic figuration.**
  *Source:* gutenberg.org/files/33900. *Verification: 3-0.*

- **Forsyth** names the **bass line** as a principal, distinct textural function.
  > *Orchestration* (verbatim): "It need hardly be said that one of the principal
  > functions of the Cellos, in their middle and bottom registers, is to play the
  > bass." (Corroborated by Wikipedia *String section*, Philharmonia, Orchestration
  > Online, open.lib.umn.edu.)
  And via the cello's three-fold capacity (P4), that one instrument moves between
  bass / melody / figuration over time.
  *Source:* timbreandorchestration.org/treatises/forsyth. *Verification: 3-0.*

- **"Type I" orchestration** (hierarchical, one functional layer per
  instrument/group) is attested with an explicit four-role delineation:
  > open.lib.umn.edu (verbatim): "Type I orchestration is a hierarchical
  > treatment … each layer of the texture is carried by a distinct
  > instrument/group" — exemplified by **(1) primary melodic voice, (2) secondary
  > melodic voice [countermelody], (3) accompanimental voice, (4) bass.**
  *Source:* open.lib.umn.edu/musiccomposition/chapter/type-i-orchestration.
  *Verification: 3-0.*

- **Named but NOT directly verified** in this pass (their role lists are widely
  attested but not citation-grounded here): **Samuel Adler** (*The Study of
  Orchestration* — known for an explicit functional-layer taxonomy: primary
  melodic line, secondary melodic line / countermelody, rhythmic support,
  harmonic support, bass line), **Walter Piston** (*Orchestration*), **Kent
  Kennan** (*The Technique of Orchestration*). See §6 caveats and §7.

### 2.3 General theory of texture — Wallace Berry

Covered as principle **P5**: *Structural Functions in Music* makes texture an
analysable structural element measured by density-number, density-compression and
textural-space. The book's three chapters are Tonality, Texture, Rhythm/Meter —
texture is treated as a first-class structural agent, not coloristic surface.
*Sources:* archive.org structuralfuncti0000berr; UFMG Per Musi 40979 ("Berry
quantifies via density-number, density-compression and textural-space").

### 2.4 Computational / MIR — the Algomus M/H/S model

Giraud, Couturier, Bigo and Levé (Algomus) operationalise a per-layer **function**
vocabulary on symbolic scores:

- **Three combinable function labels: M (melodic), H (harmonic), S (static)** —
  S "for static function like **pedals and ostinati**" — combinable on one layer
  (HS = a persistent arpeggio that is both harmonic and static).
  *Source:* ismir2022 000061; Couturier PhD (hal tel-05046000). *Verification: 3-0.*
- **Accompaniment subtypes by rhythmic/figuration profile.**
  > Giraud et al. (ISMIR 2014, verbatim): an accompaniment layer "can contain
  > **sustained, sparse or repeated chords, Alberti bass, pedal notes, or
  > syncopation**." (Introduced with "for example" — illustrative, not closed;
  > the algorithm names the subtypes, it does not operationalise them.)
- **Figuration tags** (Couturier et al. annotation notation, *not* canonical
  theory vocabulary): homorhythm (h), parallel motion (p), octave (o), sustained
  (t), repeated (r), oscillations (b), scales (s); "Alberti bass" = HS1; example
  "M2p/HS3hr = a melody doubled at the third accompanied by repeated three-note
  chords."
  *Sources:* ismir2014 000143; ismir2022 000061; Couturier PhD. *Verification:
  2-1 on the ISMIR-2014 catalogue (illustrative not closed); 3-0 on the figuration
  tags.*
- **DOUBLING (reinforcement)** is best modelled as a *modifier* on another role
  (it raises a layer's density > 1: unison/octave (o) / third-sixth parallel (p) /
  homorhythm (h)), not an independent standalone role.
  *Sources:* ismir2022 000061; Couturier PhD; R-K. *Verification: medium / 3-0 as
  a layer-attribute.*

(Note: **Moreira / Gentil-Nunes partitional analysis** is a component-*counting*
model — it counts and lays out sounding components — **not** a source of named
voice-role vocabulary, and is not cited as authority for role names.)

---

## 3. The synthesised master taxonomy (deduplicated)

The ~12 distinct roles, merged across the strands. **B** = Baroque-specific in
name; **G** = general (cross-period). M/H/S per Algomus. "Engine" maps to the
`#0113` function vocabulary.

| # | Role (name; Ger./Lat./It.) | Definition | Rhythmic profile | Register | M/H/S | B/G | Engine |
|---|---|---|---|---|---|---|---|
| 1 | **Subject / primary melody** (Thema, dux) | the principal thematic foreground; rotates voice to voice | active/characterful; in an episode, continuous figuration (Fortspinnung) | any (rotates) | M | B/G | `lead` |
| 2 | **Answer** (comes) | subject transposed (usually to the dominant); real or tonal | as the subject | any | M | B | a key-shifted `lead` |
| 3 | **Countersubject** | a *recurring, invertible* counter-theme against the subject | a contrasting, often steadier counter-rhythm (commonly 8ths vs the subject's 16ths) | against the subject; invertible | M | B | `follower` |
| 4 | **Free counterpoint** | a *one-time* accompanying contrapuntal line (not reused) | independent, moderate | inner | M | B | `free` |
| 5 | **Secondary melody / countermelody** | a subordinate second melodic line | melodic, *slower/less active* than the lead | inner/upper | M | G | `countermelody` |
| 6 | **Bass line / walking bass / basso continuo** | the lowest moving line that defines the harmony from below | walking quarters / steady harmonic motion | bottom | H (+rhythm) | B/G | `walking` |
| 7 | **Pedal point / drone / static (ostinato)** | a sustained or persistently-reiterated harmonic anchor | sustained, or fixed-repeating | bass (also inverted/internal) | **S** | B/G | `pedal` |
| 8 | **Sustained harmonic support (pads)** | held chord tones completing the harmony | sustained; re-articulate on harmonic change | inner | H | G | `filler` |
| 9 | **Repeated chords** (oom-pah / homorhythmic) | re-struck harmonic support marking the beat | repeated / off-beat | inner | H (+rhythm) | G | (`filler` variant) |
| 10 | **Broken-chord figuration / Alberti** | arpeggiated harmonic support | continuous broken-chord | inner/low | **HS** | G | (`filler`/`free` variant) |
| 11 | **Ornamental / colouristic figuration** (fills, connective) | embellishment and connective figures, not a structural line | brief, interstitial | any | (ornament) | G | (lead-figure adornment) |
| 12 | **Rhythmic support** | pure rhythmic articulation | rhythmic | any | (rhythm) | G | (not used; mono-pitched consort) |
| – | **Doubling (reinforcement)** | a voice reinforcing another at unison/octave/3rd-6th/homorhythm | mirrors the doubled line | — | modifier | G | (a density>1 modifier, not a role) |

Roles 9–11 are *profile variants* of the harmonic-support family (the Algomus
accompaniment subtypes) rather than wholly separate contrapuntal functions; the
engine folds them into `filler`/`free` profiles. Role 12 is out of scope for a
one-pitch-per-voice consort. Doubling is a modifier, not a standalone role.

---

## 4. Co-occurrence & rotation rules (directly usable)

- **Exactly one foreground figure at a time** (P1): one `lead` per phrase; every
  other voice takes a *distinct* supporting role. Two simultaneous figures only as
  an *explicit* dialogue (subject + answer in stretto; subject + recurring
  countersubject).
- **The lead rotates across time** (P2); supports are reassigned around it;
  invertible counterpoint lets the lead (and the bass) land on any voice.
- **Support functions combine on a layer** (P3): M/H/S are not mutually exclusive
  (HS = a static arpeggio); but only one layer is *the* melodic figure.
- **Layers are register-ordered** (P5); the concurrent role count is the texture's
  *diversity*; configurations are finite per voice-count, transitions continuous
  (the hand-off is gradient, not a snap — see §7).

---

## 5. Mapping to the engine's function vocabulary (`#0113`)

*Historical (corrected 2026-12-07): this mapping describes the function model excised at
`86f059ca` (#0113 `superseded`); it is kept as the record of that design.*

The taxonomy seeded the engine's per-voice contrapuntal-function set. Each engine
function is a **distinct generative path** — its own rhythm computed from the
harmonic/motivic budget (D005), *not* one figuration generator at varied density:

- `lead` ← **Subject / primary melody** (1): the figuration foreground; the only
  voice that figures (P1). In an episode it spins the subject head (Fortspinnung).
- `follower` ← **Countersubject** (3): an invertible counter-theme at a contrasting
  (coarser) rhythm — *not* a clone of the lead. Carries the lead's recent motif
  referentially (the FD-5 `lead_material`).
- `countermelody` ← **Secondary melody** (5): an independent, slower melodic line.
- `free` ← **Free counterpoint** (4): a one-time light independent line.
- `walking` ← **Bass line / continuo** (6): a directed stepwise chord-tone floor in
  quarters.
- `filler` ← **Sustained harmonic support** (8, with 9/10 as profile variants): a
  held inner pad re-articulating on harmonic change.
- `pedal` ← **Pedal / static** (7): a sustained/reiterated single anchor (the S
  function; the dominant-pedal device).

The governing laws (P1–P5) are the engine's schedule contract: exactly one `lead`
per phrase; foundation present in the lowest active slot; the lead hands off across
phrases (rotation); supports distinct and combinable; voices register-ordered.

---

## 6. Caveats & source tiers (so nothing is over-stated)

- **Source-tier mix.** The most authoritative grounding for the *named
  contrapuntal* roles (subject, answer, countersubject, free counterpoint,
  episode) came from **secondary** sources (Wikipedia / Britannica / Open Music
  Theory), not the primary treatises (Fux, Gedalge, Riemann, the Satzlehre
  theorists Erpf / Schmalzriedt). These are settled, centuries-stable textbook
  facts, so secondary sourcing is adequate — but a primary-treatise pass would
  harden them. The **orchestration** roles are primary (Rimsky-Korsakov via
  Gutenberg; Forsyth via Timbre & Orchestration Resource).
- **Three named treatises were NOT verified** in this pass — Adler (*The Study of
  Orchestration*), Piston (*Orchestration*), Kennan (*The Technique of
  Orchestration*). Their canonical role lists are widely attested but not
  citation-grounded here (§7).
- **The M/H/S scheme and figuration letter-codes are ONE research group's
  (Algomus) annotation syntax for classical-piano texture**, not canonical
  music-theory vocabulary, and are *coarser* (3 functions / 2 perceptual roles)
  than the engine's role model — they **supplement, not replace** the contrapuntal
  roles. "oom-pah" is the synthesiser's gloss; the source says "repeated
  three-note chords."
- **Discrete vs continuum.** A real competing school (Huron's "texture space",
  Berry's own "textural energetics") treats texture as a *continuum*. Per-phrase
  role assignment is a valid finite formalisation, but role *transitions* are
  gradient — the hand-off should interpolate, not snap.
- **One claim was REFUTED (1-2)** and is excluded: the Wikipedia *Counterpoint*
  framing that "voice independence" is counterpoint's prime design concern (and
  therefore underwrites distinct per-voice roles). The panel judged this an
  over-reading; the role distinctions stand on the fugal/orchestration sources
  above, not on this definition.
- **Access.** Several primary PDFs (HAL theses, ResearchGate) were 403/Anubis
  blocked during verification; content was confirmed via the authors' own
  peer-reviewed ISMIR papers, so attribution holds but the exact thesis PDF was
  not directly read.

---

## 7. Open questions

1. **Adler/Piston/Kennan exact role lists** — confirming Adler's explicit
   functional-layer taxonomy (primary melodic line, secondary melodic line/
   countermelody, rhythmic support, harmonic support, bass line) from the primary
   source would seed the engine's role enum with treatise authority.
2. **Where does Vordersatz–Fortspinnung–Epilog belong** — as VOICE roles, as
   PHRASE-SPAN functions, or both? It is most likely a *phrase-architecture* axis,
   distinct from per-voice role assignment.
3. **Discrete vs gradient transitions** — how to reconcile the discrete per-phrase
   role-configuration space (good for assignment) with the continuous nature of
   role hand-offs (Huron/Berry), i.e. how to interpolate between two enumerable
   configurations without an audible snap.
4. **Free counterpoint ↔ countersubject boundary in generation** — does the engine
   plan countersubject recurrence + invertibility up front, or promote a free line
   to countersubject status retroactively when it reuses the material?

---

## 8. Sources

Primary = the treatise/theorist/peer-reviewed paper itself; secondary = an
authoritative encyclopaedia/courseware summary of settled fact.

| # | Source | Tier | Strand |
|---|---|---|---|
| 1 | Rimsky-Korsakov, *Principles of Orchestration* — gutenberg.org/files/33900/33900-h/33900-h.htm | primary | orchestration manual |
| 2 | (mirror) imslp.org/wiki/Principles_of_Orchestration_(Rimsky-Korsakov,_Nikolay) | primary | orchestration manual |
| 3 | Forsyth, *Orchestration* — timbreandorchestration.org/treatises/forsyth | primary | orchestration manual |
| 4 | Wallace Berry, *Structural Functions in Music* — archive.org/details/structuralfuncti0000berr | primary | texture theory |
| 5 | Per Musi (UFMG) on Berry — periodicos-hml.cecom.ufmg.br/index.php/permusi/article/view/40979 | primary | texture theory |
| 6 | Giraud, Déguernel, et al. (ISMIR 2014) — archives.ismir.net/ismir2014/paper/000143.pdf | primary | computational/MIR |
| 7 | Couturier, Bigo, Levé (ISMIR 2022) — archives.ismir.net/ismir2022/paper/000061.pdf | primary | computational/MIR |
| 8 | Couturier PhD thesis — hal.science/tel-05046000 (file: PhD_LouisCouturier.pdf) | primary | computational/MIR |
| 9 | de Paiva Santana & Guigue (computer-assisted orchestration analysis) — hal.science/hal-01791398; hal.science/hal-04238621 | primary | texture theory |
| 10 | Moreira, *Textural Design* (PhD 2019) — academia.edu/43377418 | primary | texture theory (counting model) |
| 11 | "Type I orchestration" — open.lib.umn.edu/musiccomposition/chapter/type-i-orchestration | secondary | functional layers |
| 12 | Wikipedia, *Fugue* — en.wikipedia.org/wiki/Fugue | secondary | Satzlehre |
| 13 | Open Music Theory, High-Baroque fugal exposition — viva.pressbooks.pub/openmusictheory/chapter/high-baroque-fugal-exposition | secondary | Satzlehre |
| 14 | Wikipedia, *Fortspinnung* — en.wikipedia.org/wiki/Fortspinnung | secondary | Satzlehre |
| 15 | Wikipedia, *Texture (music)* — en.wikipedia.org/wiki/Texture_(music) | secondary | texture |
| 16 | Wikipedia, *Counterpoint* — en.wikipedia.org/wiki/Counterpoint | secondary | (one claim refuted, §6) |
| 17 | Britannica, *Fugue* — britannica.com/art/fugue | secondary | Satzlehre |
| 18 | André Gedalge, *Traité de la fugue* (~1900); teoria.com (corroboration) | primary/secondary | Satzlehre (episode) |

*Pass statistics: 5 search angles, 18 sources fetched, 80 claims extracted, 25
verified by three-vote panels, 24 confirmed / 1 refuted, 13 findings after
synthesis.*
