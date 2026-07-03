# The prelude planner — a complete end-to-end recipe

Status: design, 2026-07-03. Written for a reader who **cannot read music**. Every
technical word is defined in plain English in the Glossary (§11); on first use a
term is *italicised*. It builds on [`bach_prelude_grammar.md`](bach_prelude_grammar.md)
(the grammar mined from real Bach) and describes the layer that sits **above** the
existing Fortspinnung engine (`src/figuration/fortspinnung/`). Worked examples run
through every step; §6 is a single example carried from first choice to finished
chord-stream.

This is the design for a part that is **not built yet** — the *planner*. The engine
underneath it (§5) is built. §7 is the honest inventory of which is which.

---

## 1. The one idea everything hangs on: **home**

Pick one chord and call it **home**. In the key of C major, home is the chord
**C major**. Every other chord is *away from home*. When the music lands on home,
your ear says "…ahh, we're back — that was the end." That "we're home" feeling is
the only thing the word *cadence* means: **arriving home** (§11).

A Bach prelude is built on one rule about home:

> **Leave home, wander, and do not truly arrive back until the very last chord.**

The whole piece is a single journey. There are little touches near home and far
from home along the way, but the ear is only allowed to feel "we've arrived" **once**,
at the end. That single arrival is what makes the ending feel earned instead of
just stopping. Musicians call this continuous-wandering style *Fortspinnung* —
"spinning-out" (§11). It is the opposite of the later dance/song style, which is
chopped into little phrases each rounded off by its own arrival.

Everything below is machinery for doing exactly that: leave home, take an
interesting route, refuse to arrive until the last moment, then arrive once.

---

## 2. The pieces on the board

Five things, in plain terms. Full definitions in the Glossary.

- **Home / the tonic.** The chord (and *key*) the piece is centred on. C major → home is C.
- **A key.** A "neighbourhood" of seven notes the music lives in for a while. C major's
  seven notes are the white piano keys. You can *move house* to another key
  (that's *modulation*, §4).
- **The map — the circle of fifths.** A clock-face that arranges the twelve possible
  homes so that **near neighbours on the clock are near neighbours in sound**. Moving
  one step around the clock changes the neighbourhood by the smallest possible amount
  (one note). This map is how we measure whether a journey is easy or hard (§4).
- **The head (the *Kopfmotiv*).** The short tune you hear in the first half-second — a
  little run of notes the piece is grown from. In our engine it is a fast
  arpeggio-shaped figure (§5). It turns out to decide far more than the opening (§4b).
- **The wheel.** The engine's harmonic motor: a fixed loop of eight chords the head
  rides around. It is nearly the *only* harmonic material there is inside one key —
  and that rigidity is a feature, not a limitation (§3).

---

## 3. Why the harmony is almost fixed — and why that is good news

Inside a single key there is basically **one** chord-loop worth using: the **wheel**.
In C major it is these eight chords, in this order (the last is home again):

```
C major → F major → B diminished → E minor → A minor → D minor → G major → C major
```

(*"B diminished"* just means a tenser, unsettled-sounding chord; *major* and *minor*
are two flavours of chord, one brighter, one darker. You don't need to hear the
difference to follow along — treat them all as chord names. Everything is in the
Glossary.)

Two facts about this loop, both of which matter later:

**(a) It closes in eight, not twelve.** Each step drops the *root* — the note a chord
is named after — by *a fifth* (a fixed musical distance: C down to F is a fifth, F down
to B is a fifth, and so on). On the map, a fifth is **one click**. Six of the seven
steps are exactly that — one click at a time. But the step **F → B** is a slightly
*short* fifth (a *tritone*), and a short fifth doesn't land one click over — it leaps
**six clicks, halfway across the map, in a single bound**, skipping the five far-flung
homes on the other side. Because of that one shortcut the loop gets all the way round
and back in **eight chords instead of twelve**. The other seven steps are the smooth,
one-click kind.

**(b) It is secretly two scales walking downstairs.** Take every other chord of the
loop:

```
odd chords :  C     B     A     G          →  C-B-A-G   (a scale, stepping down)
even chords:     F     E     D     C       →  F-E-D-C   (a scale, stepping down)
zipped      :  C  F  B  E  A  D  G  C       =  the wheel
```

So the "leaps of a fifth" are a disguise. Underneath, nothing leaps — it is two
lines strolling *down the scale a step at a time*, a fifth apart, taking turns. That
is why the wheel sounds so smooth and inevitable: your ear hears the two gentle
scale-lines, not the leaps. It also means the good voice-leading is **already inside
the wheel** — the engine doesn't have to invent it, only expose it (hand one
staircase to each hand).

**Why the rigidity is good.** Because there is essentially one wheel per key, the
local chord-by-chord harmony has almost no freedom — and that is exactly what makes
it sound like Bach rather than like guessing. **You were never meant to compose by
choosing chords.** The freedom lives *above* the wheel:

| where the freedom is | what you choose |
|---|---|
| **the journey** | which keys to visit, in what order (the big one — §4) |
| the engine | which motor drives each stretch (wheel, or a *Monte* / *Fonte* / *Ponte*, §4d) |
| how far | where to break the wheel; how many laps |
| the shape | the intensity arch — the loudness/busyness rise and fall (§4g) |
| the texture | who plays the running line; the register |
| the figure | which arpeggio shape (the head) rides the chords |

The composing happens in that table, **not among the chords**. This is why "just
randomise the harmony" always sounds wrong: the freedom was never there to take.

---

## 4. The recipe, step by step

The spine of the whole method is short:

> **head → journey → key list → engine spins each leg → one arrival at the end.**

Each step below is worked with a concrete example. §6 carries a single example
through all of them without interruption. (The steps are labelled **(a)–(g)**;
elsewhere in this document they are cited as **§4a–§4g**.)

### Step (a) — choose a head (the Kopfmotiv)

Pick the short opening figure. In our engine it is a fast arpeggio — a few notes
outlining a chord. What matters for the whole design is the head's **outline**: the
main notes it reaches. (That outline shapes the *journey*; whether the head is any
good on the *surface* — whether it **sings** rather than sits still — is a separate
test, settled in **§10**.)

*Worked:* choose a head that rises up the home chord and touches the fifth — its
outline is **C … G** ("home, up to the fifth, back"). Hold onto that outline; it is
about to decide the entire piece.

### Step (b) — project the head onto the journey

Here is the elegant part. **The journey — the list of keys the piece visits — is the
head's outline, blown up to the size of the whole piece.** The little shape you hear
in the first half-second is stretched across minutes and becomes the *plan of keys*.
Musicians call this a *hidden repetition* (Schenker, §11): the same shape appearing
at two sizes at once — tiny on the surface, huge underneath.

*Worked:* the head's outline was **C … G … (home)**. Blow it up and it becomes the
**journey**:

```
home (C)  →  the key of G  →  home (C)
```

The piece will leave C, spend time in G, and come home to C. The head "went up to the
fifth and back"; now the whole piece does too.

**Lucky break for us:** our heads are *triadic* (they outline the home chord). The
deepest, most normal shape in ordinary Western music is *also* the home chord spelled
out slowly across a whole piece. So a triadic head projected onto the journey gives a
completely ordinary, natural route — home → dominant → home. For our heads this is
nearly automatic; it is the norm, not a trick.

### Step (c) — check the journey is navigable (cheap vs expensive)

Not every head gives an easy journey. Use the **map** (the circle of fifths) to check
how *far apart* the journey's keys are. Near on the map = cheap to travel between;
far on the map = expensive (needs extra machinery).

The key rule, and its twist:

- The **dominant** (the "fifth" key — G, when home is C) is **one step away on the
  map**. It is the cheapest possible destination. The wheel's own home stretch already
  arrives there, so travelling home→dominant→home costs *nothing extra*.
- Keys only **a step or two apart in letter-name** (C and D, C and E) are, surprisingly,
  **far apart on the map**. The map's order runs **C → G → D → A → E → B → …**, so if you
  count clicks around it, **C to D is two clicks** and **C to E is four**. So a head
  whose outline moves by *step* implies a journey between *distant* keys — and each hop
  then needs a special bridge (a *Monte* or *Fonte*, §4d).

**The twist:** *smooth on the surface = jumpy in the plan, and vice-versa.* A silky
step-by-step head implies a lurching, far-flung journey (bridges everywhere); a leapy
tonic-and-fifth head implies a journey the wheel simply *walks*. So:

> **Choose a head whose blown-up journey lands on nearby keys** — one that asks for a
> *few, purposeful* bridges, not a *pile* of corrective ones.

*Worked:* our head's journey is C → G → C. C to G is one click on the map — the
cheapest hop there is. **No bridge needed.** This head is well chosen.

*(Counter-example — a poorly chosen head:* a head outlining C-D-E, stepping up. Its
journey is C → D → E, keys that are 0, 2, 4 clicks out — far and getting farther. Every
hop now needs a *Monte*. Playable, but it fights the grain. Avoid unless you want that
climb on purpose.)*

**This makes head-choice a scoreable thing.** We already rank mined heads by how
"Bach" they sound on the surface. We can now *also* score each by *does its journey
land on nearby keys?* — one number that couples the surface and the structure. Pick
the head, and a good journey comes attached.

### Step (d) — the toolbox for each leg of the journey

Between two keys, or to fill a stretch, the engine has a small toolbox. Each tool is a
little harmonic motor (§11 for the names). You never *nest* them; you *string* them
end to end — this stretch is a wheel, that stretch is a lock, etc.

- **the wheel** — spin the eight-chord loop (§3). The default motor for the middle.
- **the Ponte** ("bridge") — hold the *doorstep* chord (the dominant), building tension.
  Our engine has this as `pedal_point` — which actually rocks the doorstep chord against
  a home-flavoured chord over a held bass and then resolves, so it doubles as a
  ready-made ending device.
- **the Fonte** ("fountain") — a short motor that steps **down** by a whole step, twice,
  leaning into each new step. Our engine has a *related* falling-stepwise motor
  (`descending_step`, the full scale-walk-down from BWV 779), but not this exact
  two-step gesture; adding the "leaning" chords (the same trick as §4e) is what would
  turn a plain falling motor into a true Fonte.
- **the Monte** ("mountain") — a short motor that steps **up** by a whole step, twice.
  Used only when you deliberately want to climb. Not built yet.

The wheel is the workhorse; the others are connectors and specials.

*Worked:* for our C → G → C journey we need just two of these — the **wheel** for the
middle and the **Ponte** to lock the ending. No Monte or Fonte: the journey's single
hop (C to G) is so short the wheel makes it by itself (§4e).

### Step (e) — how you actually change key: bend the wheel

To move from home into another key you do **not** usually need a separate bridge. You
**bend the wheel itself**. Recall the map: the neighbourhood of C is one set of seven
notes; the neighbourhood of G is *almost the same set*, but with one note swapped —
**F becomes F♯** ("F-sharp": a note just above F, one of the piano's black keys, not in
C's seven). So to slide from C's world into G's world you just **introduce that one new
note** at the right moment.

Concretely: as the wheel nears its home chord, change one chord so it carries the new
note. In the C-wheel, the chord before the final G is **D minor**. Every chord is a
handful of notes, and this one contains an **F**; switching the chord from "minor" to
"major" (its brighter flavour) **raises that F to F♯** — which is exactly the one new
note G's neighbourhood needs. So **D minor → D major** quietly carries us out of C and
into G, and the G that follows now sounds like a *new home* rather than a passing chord.
That single altered chord is the entire modulation. Musicians call it an *applied
dominant* — a "leaning chord" that points at the next key (§11).

### Step (f) — refuse to come home, until the end

Every leg of the journey *would*, if left alone, come home to its own key (the wheel
always closes on its own home chord). The planner's job is to **deny that homecoming**
on every leg except the last:

- on an interior leg, at the moment the wheel would land home, **bend it** (§4e) so
  it lands in the *next* key instead. The music slips onward without ever stopping.
- on the **final** leg only, let it come home — and make that the one real arrival.

The last arrival is done in two moves:

1. **Lock the doorstep** (the *Ponte*). Turn the dominant chord into its "seventh" form
   — **G7 is the G chord with one extra note added, and that added note sharpens its
   pull toward home** — and sit on it, drawing out the suspense.
2. **Step inside, once.** Resolve that G7 to **C major** and *stop*. This is the only
   full stop in the whole piece. It is the *PAC* — the "perfect arrival" (§11).

*Worked:*
```
lock:     G7 · C-over-G · G7 · C-over-G · G7      (the doorstep, held)
arrival:  G7 · C major (held)                     (the one and only ending)
```

### Step (g) — the other dial: the intensity arch

Everything above is *which chords / which keys*. There is one more dial, completely
separate from harmony: **how loud and how busy** the music is, moment to moment. Since
a prelude has no interior arrivals to shape it, **this rise-and-fall is what gives the
piece its form** — its sense of building and releasing.

The engine already has a *density* control for how busy the accompaniment is
(from a single held note, up to a full run of fast notes — §5). Left flat it is dull.
Made to **rise and fall across the piece** — start sparse, thicken toward a climax at
the doorstep-lock, then thin out into the ending — it becomes the arch that carries
the whole span. The thinning at the end is also what lets the single arrival *land*
softly instead of stopping dead.

Think of it as the volume/energy shape drawn *over* the journey, independent of it.

---

## 5. How our engine actually works

This is the part that is **built** today (`src/figuration/fortspinnung/`). It renders
**one key** at a time; the planner (§4) is the missing layer that would drive it
across a journey.

**Inputs.** A key (e.g. C major); a head (the arpeggio figure); an *engine* = one of
the wheels in [`engines.yaml`](../../src/figuration/fortspinnung/engines.yaml); a
*register* (how high/low, roughly); and a few knobs (below).

**What it does, in order** (the pure planner core is
[`period.py`](../../src/figuration/fortspinnung/period.py)):

1. **Take the wheel.** The default wheel `descending_fifths` is the list of eight
   chords from §3 (`circle: [1, 4, 7, 3, 6, 2, 5, 1]`, which spells C · F · B° · E
   minor · A minor · D minor · G · C in C major). Other wheels exist in the same file:
   `descending_step` (the full stepwise scale-walk-down, our BWV 779 model), `pedal_point`
   (the *Ponte* / doorstep lock), `imitation_restate` (a home↔doorstep rock used for
   imitation).
2. **Ride the head over each chord.** For every chord in the wheel, the head-figure is
   transposed to sit on that chord's notes and played as fast arpeggios — **one figure
   per chord** (`figure.ride_figure`). This is the running surface you hear.
3. **Add the low voice.** Underneath, a second voice plays at a chosen **intensity**
   (`bass.py`): `held` (one sustained note), `sparse`, `broken`, or `running` (a full
   fast line). *Or* — if the "dialogue" mode is on — the two voices **trade** the
   running line back and forth every few chords (`dialogue.py`, the *carrier swap*),
   which is how the two-hand Bach texture is made.
4. **Spin `repeats` times, then close once.** The knob `repeats` spins the whole wheel
   N times before a single closing chord (default 1; the shipped production setting is 2).
   The close (`_close`) is, today, just a plain held home chord — a **placeholder**, not
   yet the real "locked doorstep → arrival" ending of §4f.
5. **Optional solo opening.** `solo_chords` keeps the low voice silent for the first
   few chords so the head enters alone, the way many Bach preludes begin (default 0).

**Output.** A flat list of notes (pitch, start-time, length, which voice) turned into
a MIDI file (`audition.py`). The shipped "production" batch renders several short
preludes in different keys, one after another (one wheel-period per key), for listening.

**A subtlety worth knowing:** in a *minor* key the engine raises one note (the standard
*harmonic-minor* adjustment, `scale.py`) so the doorstep chord comes out bright and
pulls home properly. A side effect is that one chord of the minor wheel comes out
*augmented* — an unusual, strained-sounding chord — worth listening for.

**In one sentence:** today the engine spins one wheel, in one key, rides the head over
it, adds a second voice, and stops on a placeholder home chord. It is a beautiful
**miniature** — one lap of one wheel. The planner (§4) is what would turn a miniature
into a real prelude with a journey.

---

## 6. A full worked example, start to finish (C major)

Carrying one choice all the way through.

**1. Head.** A triadic head that rises to the fifth and back — outline **C … G**.

**2. Journey (project the head).** Blow the outline up to the whole piece:

```
home C  →  key of G  →  home C
```

**3. Navigability check.** C to G is one step on the map — the cheapest hop. No bridge
needed. Good head.

**4. Key list handed to the engine.** `[C, then bend to G, then home to C]`.

**5. The engine spins, the planner bends the seams.** The chord-stream that comes out
(read left to right; the **bold** chord is the one that does the modulating):

```
Spin out of home, bend toward the dominant:
    C major · F major · B° · E minor · A minor · D MAJOR · G major
        (the wheel — but stopped one chord early, before its closing C, and with its
         6th chord sharpened to D major, so we arrive in G instead of back home)

Lock the doorstep (G becomes G7; "C-over-G" = a C chord sounded over a still-humming
G bass — heard as tension, not as arrival):
    G7 · C-over-G · G7 · C-over-G · G7

Arrive — once:
    G7 · C major (held)
```

Notice two deliberate things. The spin **stops before the wheel's closing C** — that is
the "refuse to come home" of §4f in action (the full eight-chord wheel of §3 ends on C;
here we cut it off at G). And although a C-ish sound flickers by in the lock
("C-over-G"), it sits *on top of the doorstep G* and the ear reads it as more tension,
not as the homecoming — so "arrive only once" still holds. Everything before the final
C is wandering; the last chord is the single homecoming. Over the top of it all the head
runs as fast arpeggios; underneath, the second voice trades or accompanies; and the
**intensity arch** (§4g) rises toward the doorstep-lock and thins into the final C.

**A richer variant (sketch).** Choose a head that reaches the *third* as well — outline
**C … E … G**. Its journey grows a middle stop: **C → (E-minor region) → G → C**. (This
is *not* the "C to E is far" case from §4c: that warned about the *key* of E major, four
clicks away; the **E-minor chord** used here already lives inside C's own seven notes,
so brushing past it is cheap.) The extra hop is a gentle bend, not a *Monte* — same
recipe, one more station, because the head reached one note further.

---

## 7. What is built, and what this design adds

**Built (the engine, §5):**
- the wheels (`engines.yaml`): `descending_fifths`, `descending_step`, `pedal_point`,
  `imitation_restate`;
- riding the head over a wheel, in one key (`figure.py`, `period.py`);
- the second voice at four intensities, and the two-voice carrier-swap dialogue
  (`bass.py`, `dialogue.py`);
- the solo opening; `repeats`; MIDI output (`audition.py`).

**Built 2026-07-03 (the planner — this document; interfaces in
[`../Tier4_Specs/prelude_planner.md`](../Tier4_Specs/prelude_planner.md)):**
- **the journey** (`journey.py`, `plan.py`, `prelude.py`): the key list compiled
  into one flat stream of per-key engine steps, run leg by leg;
- **projecting the head onto the journey** (`journey.py`): the hidden repetition,
  plus `navigability` (§4b–§4c) — the map lives in `keys.py`;
- **bending the wheel** (`plan.py`): the applied dominant expressed diatonically
  in the NEXT key (degree 5 + seventh), aligned on the arrival step — which is
  what lets a minor key slip into its relative major (ii of Em becomes D7);
- **refusing the interior homecomings** and the real ending (`plan.py`,
  `prelude.py`, engines.yaml `ending.lock`): every leg bent onward, the final
  wheel's closing tonic dropped, the locked doorstep (V7 ↔ I6/4 over the
  dominant pedal), one PAC with the soprano on the tonic (`close_pac`);
- **the connectors** *Monte* and a true *Fonte* (engines.yaml `connectors`,
  `compile_connector`): leaning V7→I cells stepping by whole steps — built as
  spliceable plan segments; automatic splicing into far journeys is not wired
  (our triadic-head journeys never need it — the bend covers every station);
- **the intensity arch** (`plan.py`): rise to the lock, thin into the close;
- **the §10 head gate and generated space** (`head_gate.py`, `head_space.py`):
  the two ANDed floors + no-repeat clause, per-head key sets, the 5^(N−1)
  enumeration — the audition batch (`planner_audition.py`,
  `tools/prelude_audition.py --mode planner`) draws gated heads whose own
  journeys they sing in.

**Built 2026-07-03 (the full-length prelude — operator ask):** one *complete*
prelude (`full_prelude.py`, `tools/prelude_audition.py --mode full`) whose
journey is the wheel raised to the **piece scale** — a descending-fifths tour
of related keys (§9's fractal: the same shape at every zoom level) — ending on
the **dominant**, with the lock in home so that **home is tonicised exactly
once, at the PAC** ("no cadence but the PAC" made literal — no interior V–I onto
home anywhere). The `_spin` seam-elision lets the wheel flow continuously across
`repeats` (no re-struck tonic), and `final_repeats` sizes the structural
dominant. A generated head is chosen that sings across every key the tour visits
(§10 per-head keys, softened to the journey). C major, 7-note head, ≈30 whole
notes: **C → Am → Dm → G → (lock) → C**, every modulation sounding its new
leading tone.

**Built 2026-07-03 (per-section texture — finding #0120 Tier 1, operator-
approved map):** each journey leg now carries its **own** voice relationship
(`textures.py` `LegTexture`; the marks live on `PlanStep` — who leads each
chord, the second voice's density, the solo chords — and the executor only
dispatches). The full prelude's approved map: **conversation** (the invention
solo-and-answer dialogue, trading every 4 chords, quiet held answers) →
**stillness** (the running line alone over one long low note per chord) →
**quicker conversation** (trading every 3, busier sparse answers; every
dialogue section restarts its trade with a fresh statement — the swap phase is
leg-local, no longer one global clock) → **drive** (the line leads for good
over an arpeggiated broken bass, peak density) → **dissolution** (the lock as
a true dominant pedal, octave-rocked per the harpsichord rule, under the
still-spinning line; on the final doorstep chord even the pedal falls away —
the line utterly alone — then the PAC). The ending is designed as its own
section, not a fade of the previous one. En route the pedal's octave rock was
found able to climb above the running figure's dive floor (a voice crossing —
the §10 gate selects wide-walking heads, so deep dives are the norm); its
direction is now geometric — up when the upper octave stays under the
figure's floor (a subcontra dip is "silly", operator 2026-07-03), else down
into 846's own low-pedal register. What this build
does NOT fix (stated at proposal): the running line itself never slows —
rhythm contrast between sections is the Tier-2 figure model; the answers have
only two densities until the voicing spine (grammar Step 0).

**Built 2026-07-03 (the voicing spine — grammar Step 0, the skipped
foundation):** bare-root chord emission is replaced by a **voiced 5-pitch
spread** per chord (`voicing.py`), voice-led across the whole piece: the
bass exactly where the held floor already sat (byte-compatible), a
**structural inner tone** strictly below the running line's register that
walks by common tone or step around the wheel (grammar R1's "p1 walks by
step" — on the descending-fifths wheel the walking line falls out of
nearest-tone voice-leading, because the wheel is secretly two scales
descending, §3b), and a three-tone upper stack reserved as the Tier-2 figure
model's tone supply. What it sounds like (the one consumer wired now): every
**held floor becomes the 846 sustained dyad** — the stillness section gains a
quietly walking inner line above its long low notes, and the lock's
alternating doorstep/home harmony is now HEARD inside the sustained floor
over the rocking pedal, instead of existing only in the fast figuration.
The pedal keeps its octave rock; on a chord where the lifted pedal would
reach the inner tone, the inner tone yields (the pedal never leaps over its
own line). Dialogue, sparse, broken and the running figure are untouched;
`voiced=False` reproduces the pre-spine output byte-identically, and the
production full prelude ships voiced (the ear-gate for this build). Cross-bar
suspensions and the figure riding the spread's upper tones are the declared
next consumers (grammar R2 / the Tier-2 build).

**Built 2026-07-03 (the rhythm-bearing figure model, first slice — §10's
flagged next build / grammar Move 3 / #0120 Cause 3):** a figure is no longer
always the full head in running 16ths. Each plan step carries a **StepFigure**
(note value, head-note count, rider), and the chord's duration follows it —
the harmonic rhythm broadens with an augmented figure (grammar axis 2). The
new **metric-slot rider** (`slot_figure.py`) walks the *diatonic* ladder with
interval **magnitude respected** — a mined third travels two scale steps where
a step travels one, un-collapsing the ±2-rung law (§10's asterisk: mining and
a fine search are worth compute again) — with strong slots and final notes on
chord tones by construction and weak slots admitting only isolated stepwise
passing/neighbour tones. A figure may carry a **contour-family move pattern**
instead of the head's own moves — the first family delivered is the **846
straight-up arpeggio** (three rising thirds). **Audition outcome (two
rounds, 2026-07-03): augmented 8th-note figures are OUT OF IDIOM for these
preludes.** Round 1 (the head's own 4-note arc, re-seated identically every
chord) was ruled "nonsense at bars 9-15" — a short per-chord cell must
follow the harmony, not the register anchor. Round 2 (rising 846 arpeggios
in 8ths + a drive acceleration) was ruled **"not bach, not baroque, not
nice" and removed**: the prelude's running line lives on the 1/16 grid (the
same ruling as the fantasia's), and rhythmic character between sections is
carried by the texture map (the second voice's density and the voice
relationships), not by the lead's note values. The slot rider and the
contour-family mechanism remain in the package, tested and unwired — their
future use is 16th-grid contour variety, not augmentation. En route the
harpsichord drone
rule was found to reach the *dyad* at augmented spans (a common inner tone
across two half-note chords is a bar; so is a bass-then-inner chain on one
pitch) — `voice_spreads` now keeps a contiguity ledger over the whole floor.
Remaining figure-model roadmap (not this slice): the five contour families,
the four NCT policies, the DUAL fixity switch, chained scale runs (want the
seventh-chord vocabulary), and mining/fine-search over true magnitudes.

**Built 2026-07-03 (accompaniment engines — finding #0121, Engines 1-2):**
the second voice's vocabulary grows from one gesture at three densities to a
real palette (`bass_engines.py`): a **walking bass** — a directed continuo
line that steps from each chord's bass toward the next chord's, mixed steps
and consonant skips, D013-vetoed against the lead, capped under the figure's
register — for the drive section; a **pulsing pedal** (the drum-bass
re-strike, composing with the octave rock and the dyad) for the lock; and an
**ornamented pedal** (a written lower mordent then the sustained dyad —
926's living drone) for the stillness section. The lead stays on the 1/16
grid throughout; what varies per section is who the low voice IS. Engine 3
(suspension chains) is now unblocked by the voicing spine and remains the
next build; seat-seam parallels are the shared residual (finding #0122).

**Built 2026-07-03 (Engine 3 — the suspension chain; audition waived by the
operator):** the stillness section's inner line now *suspends*: its tone is
the chord's third, **held across the fifths-change as the new chord's
prepared seventh** — a true dissonance leaning on the beat — then falling by
step to the next third, chord after chord (the chained sevenths of Corelli
and of BWV 846's approach). Mechanically it is one flag on the texture map
(`suspend=True`, dyad floors only): the compiler marks alternating
anchor/hold roles and gives hold chords their seventh (so the figure gains
the 7th colour too), and the voicing spine's inner-tone rule keeps the held
pitch instead of moving. The chain is honest about geometry: where the
bass's own octave window climbs over the chain tone, or the harpsichord
drone rule would be breached, the chain re-anchors rather than fake a
suspension. The inner voice's ceiling also tightened to the exact per-chord
figure floor (the arch only raises the figure, so the mid-piece band widens
— precisely where the suspended legs live). Unbroken chains, and chains in
the soprano register, belong to the ≥3-voice / figure-model future.

Filed the same day: **#0123** (interior legs spin verbatim laps — the
external review's "engine-writing" critique, with candidate lap-variety
mechanisms) and **#0124** (preludes bypass compose(): no humanisation, no
.note, no engraving — the wiring scope, including the modulating
HarmonicGrid design question that deferred it).

Still open (unchanged by this build): wiring preludes through the real
compose() writer (the audition scaffold still serialises MIDI directly). The
S1/S2 `render_period` path — including its placeholder close — is untouched
and byte-identical; the planner is auditioned via `--mode planner` and
becomes the production default only after the operator's ear rules.

---

## 8. The order to build it (suggested)

Each item is independently testable by ear, smallest/safest first:

1. **The real ending.** Replace the placeholder close with *lock-the-doorstep → one
   PAC*, with the surface thinning into it (§4f–§4g). Biggest audible win, contained
   change.
2. **The intensity arch.** Make the existing density control rise and fall across the
   piece (§4g). Gives the miniature a shape.
3. **One modulation.** The wheel-bend (`applied dominant`) so a piece can go home →
   dominant → home as a real two-key journey (§4e–§4f). This is the first true "planner".
4. **Head → journey projection.** Derive the key list from the head, and score heads by
   navigability (§4b–§4c). Now one choice (the head) drives the whole piece.
5. **Longer journeys and the connectors.** Extra stations; *Monte* / real *Fonte* for
   the hops that need them (§4d).

---

## 9. Appendix — the three lenses (for the curious)

Everything above quietly uses three traditions, which are really three **zoom levels**
on the same music:

- **Gjerdingen's galant schemata** — the *surface* vocabulary (little stock phrases).
  Most are closed "words"; only three are the *motors* we use — the *Ponte* (doorstep
  lock), *Fonte* (step down), *Monte* (step up).
- **The partimento tradition** (Durante, Fenaroli; codified by Sanguinetti) — the
  *middle-level* engines: the "movements of the bass," of which our **wheel** is the
  most famous, and where the elided (never-quite-closed) cadence is taught explicitly.
- **Schenker** — the *long-range* shape: the idea that the whole piece is one big slow
  chord, and that the head can reappear, hugely stretched, as the plan of keys (the
  *hidden repetition* of §4b).

Our design's one big idea — *the head, blown up, is the journey* — is precisely the
claim that the **same shape shows up at all three zoom levels**.

---

## 10. Head quality — the journey, and the verdict

Step (a) said "choose a head" and left *which* head to your ear. This section is the
follow-up: **how to tell a good head from a dead one, mechanically** — a scoring
journey (2026-07-03, ear-driven throughout) that ended in a settled rule, a scoring
function, and a strategic verdict on *generating* heads versus *mining* them.

### The audition, and the fault

Nine running-16th heads (the triadic running-16th mined vocab across all composers)
were rendered and judged by ear. Two sang (**#1**,
`+1 +1 −6 +1`; **#2**, `+2 +2 −2 −2`); three were dead (**#3/#4/#5**). The diagnosis
of the dead ones was exact: **their bottom note keeps repeating** — the figure leaps
out and snaps straight back to the same pitch, over and over. Motion that goes nowhere.

### The score: distinct pitches in bar 1

That fault has a one-number measure: **count the distinct pitches the head paints in
the first bar.** A traveller like #2 spreads across a wide arpeggio → many distinct
pitches (12); a bouncer like #5 ping-pongs between two → few (5). The count reproduced
the ear-verdicts exactly, so it became `head_score` — a pure, deterministic function
(no RNG, A005) that rides the head over the wheel's first bar and counts distinct
pitches. It *equals* what actually gets rendered, because it calls the engine's own
figure-rider. (It lives in a scratchpad probe today, validated against the nine
ear-scores; the settled recipe at the end of this section is what gets built into the
package — the planner as a whole is unbuilt, see §7.)

### Why it works — the maths

The engine turns a head into pitches by walking a **ladder** of the chord's tones and
— crucially — throws away interval *size*: every real move is a fixed ±2 rungs, a tiny
sub-step ±1, a unison 0. So a head is really just its **pattern of up/down/stay moves**,
and the figure is a *walk* on the ladder. Distinct-pitch-count is the **range of that
walk**: moves that cancel (up-down-up-down) keep returning home → few pitches (the
bounce); moves that accumulate → spread wide → many. The wheel's three different bar-1
chords amplify the difference. *(This magnitude-collapse comes back to bite us at the
end — hold onto it.)*

### One axis isn't enough: add direction-changes

Maximising distinct-count *exhaustively* backfired — the top scorers were smooth
mechanical sweeps: wide, but utterly **predictable**. Lesson, learned twice:
**the score is a floor, not a target. Maximising a proxy walks off a cliff.** What the
sweeps lacked was *intricacy*, and intricacy has its own measure: **direction-changes**
— the number of turning points in the line. #1 sings because of a *surprising*
reach-over (many turns); a sweep barely turns.

So there are **two orthogonal faults**, and a head must dodge both:

|  | predictable (few turns) | intricate (many turns) |
|---|---|---|
| **static** (few distinct) | dead | **bouncers** #3/#4/#5 |
| **moving** (many distinct) | **sweeps** | **singers** #1/#2 ✓ |

The good heads are the one corner high on *both*.

### The gate: two floors ANDed (not a product)

"High on both" tempts a product (`distinct × dir-chg ≥ 80`), which *did* cleanly drop
both failure modes — but it has a fatal flaw: **it lets one axis trade against the
other.** #2 sings via a *wide* arpeggio (distinct 12) with only moderate turns (6), so
12 × 6 = 72 < 80 → **rejected.** A gate that bins a proven singer is wrong. The fix is
to treat the axes as **two independent floors, ANDed** — neither able to veto the other:

> **A head passes iff `distinct ≥ 10` AND `dir-chg ≥ 5` AND no immediately-repeated note.**

(The third clause catches a *re-struck* note — a unison, or the walk stalling against
the ladder ceiling — which the count alone under-penalises.) This keeps both #1 and #2,
drops the bouncers on the first floor and the sweeps on the second.

### Generate, don't mine — with an asterisk

Because the engine collapses magnitude, the *entire scoreable head space is tiny*: a
head is just its up/down/stay pattern, so there are only `5^(N−1)` of them — 625 /
3,125 / 15,625 for 5/6/7-note heads. That enumerates in **a second on one core**. Two
consequences:

- **Mining is redundant.** Every mined head *is* one of the enumerated patterns —
  proven: mined #1 collapses to the generated pattern `(2,2,−2,2)` and renders
  byte-identically. So `generate + gate + ear` already contains every mined head *and*
  the rest. Mining was a lucky, tiny sample of the exhaustive space.
- **…but only because the engine is coarse.** "Mined ⊆ generated" is the
  magnitude-collapse looking back at us. The moment the engine honours interval size,
  mining (real-Bach magnitudes) and a *fine* enumeration diverge — and *that* is the
  search worth serious compute.

### Robustness is the wrong constraint — keys are per-head

The score is **key-dependent**: the same head rides different notes in different keys,
so it can clear the gate in some and flunk it in others. That splits "passes" in two:

- **usable** — passes in *at least one* key (there is a home where it sings);
- **robust** — passes in *every* key.

Robust looks safer, but it is the **wrong** filter, for two reasons proven by ear:

1. **It excludes the best heads.** #1 — the finest singer — is *not* robust (it clears
   the gate in C major and D minor, dips below in G major and A minor). A filter that
   throws out your gold standard has failed.
2. **It forces uniformity.** Character and robustness are in tension: a head sings
   *because* it does something bold and key-specific, and that same boldness makes it
   stumble in some other key. So the heads that pass *everywhere* are the *generic* ones
   — the safe middle — and they all sound like cousins. (Confirmed: a maximally-diverse
   spread of the robust set still sounded samey; the same spread from the wider
   *usable* pool sounded varied, and was approved.)

**Verdict: drop robustness. A head carries the set of keys it sings in; use it only
there.** #1's home is `{C major, D minor}`; you pick the head *and* a key it likes,
together — which is how composing works anyway. This admits the gems and a far wider,
more varied pool (at N=7: **2,003 usable vs 302 robust**). For a modulating prelude the
constraint softens to "good in the keys *this journey* visits" — decided per piece, not
a blanket demand to sing in all twelve.

### The floor of sameness, and the next build

One honest limit remains: even the wide pool shares a **textural** sameness, because
*every* head is a ±2-rung arpeggio on the same ladder — the magnitude-collapse again, a
floor of similarity beneath any filter. Dropping robustness widens the *contour*
variety (and lets #1's flavour back in), but the samey *texture* is the coarse engine.
**The real variety unlock — and the thing that makes generation and search non-trivial
— is the magnitude-respecting figure model: un-collapse the rider so a third and a
seventh stop being the same move.** That is the next build (and where a big machine
finally earns its keep).

### The settled recipe (head selection)

1. **Gate** each head: `distinct ≥ 10` AND `dir-chg ≥ 5` AND no immediate repeats — a
   *floor* that removes static bouncers and predictable sweeps. Ship it as a falsifiable
   checker with #3/#4/#5 (bouncers), a smooth sweep, and a unison-head as the
   reject-fixtures.
2. **Never maximise it** — take the pool that clears the gate, not the peak (the peak is
   a metronomic zigzag).
3. **Keys are per-head:** attach each head's good-key set; use it in one of them (or in
   the keys the journey visits). Do *not* demand all-key robustness.
4. **Prefer generation** to mining while the engine is coarse (mined ⊆ generated); the
   ear picks from the gated pool.
5. **Then enrich** `ride_figure` to honour interval magnitude — the real fix for
   textural variety, and the point at which mining and a fine exhaustive search regain
   their worth.

---

## 11. Glossary (plain English)

- **Tonic / home.** The central chord and key; where the piece "lives" and finally
  returns. C major → home is the C-major chord.
- **Dominant / the doorstep.** The chord/key one *fifth* above home (G, when home is C).
  It pulls strongly toward home — the chord that sits *just outside the front door*. Its
  tenser "seventh" form (G7) pulls even harder.
- **Key.** A neighbourhood of seven notes the music uses for a while (C major's seven =
  the white keys). Changing key = *modulation*.
- **Scale.** Those seven notes written in order, low to high.
- **Root.** The note a chord is named after and built on (the root of "C major" is C).
- **A fifth (as a distance).** A fixed musical gap — e.g. C up to G, or C down to F. On
  the map, one fifth = one click. (Confusingly, "the fifth" can also mean *the dominant
  chord*; context tells which.)
- **Sharp (♯).** A note nudged slightly up — F♯ ("F-sharp") sits just above F (a black
  key on the piano). Introducing a sharp is how you step into a new key (§4e).
- **Major / minor (chord flavours).** Two flavours of the same chord — major sounds
  brighter, minor darker. Switching a chord between them changes exactly one of its notes.
- **Diminished (°).** A tense, unsettled chord flavour (written like "B°"). Treat it as
  just another chord name.
- **Augmented.** Another tense, slightly strange-sounding chord flavour; it turns up once
  in the minor wheel (§5).
- **Seventh (e.g. G7).** A chord with one extra note added that sharpens its pull toward
  home. G7 is the doorstep chord at maximum tension.
- **Triad / triadic.** A plain three-note chord is a "triad"; a "triadic" head is one
  that outlines such a chord. Our heads are triadic.
- **Harmonic minor.** A small, standard adjustment in minor keys (raising one note) so
  the doorstep chord is bright and pulls home properly (§5).
- **Slash chord (e.g. C-over-G).** A chord played with a different note humming
  underneath — "C-over-G" is a C chord over a G bass. Here it is heard as tension, not
  as a real arrival.
- **Circle of fifths (the map).** The twelve possible homes arranged so neighbours on
  the clock are the most closely-related keys. One click = swap exactly one note. It
  measures how *far* a journey travels.
- **Head / Kopfmotiv.** The short opening figure the piece grows from. Here, a fast
  arpeggio. Its *outline* (main notes) decides the journey (§4b).
- **Wheel.** The engine's fixed eight-chord loop (§3), the default harmonic motor.
- **Fortspinnung.** "Spinning-out" — the continuous, wandering Baroque style with one
  arrival at the very end. The style a prelude is written in.
- **Cadence.** The feeling of arriving home. Our preludes have exactly one, at the end.
- **PAC (perfect authentic cadence).** The strongest arrival: doorstep-seventh (G7)
  resolving to home (C) with the surface coming to rest. The single ending of the piece.
- **Modulation.** Moving house to another key — done by introducing the one note that
  belongs to the new neighbourhood (§4e).
- **Applied dominant / leaning chord.** A chord altered to point at (lean toward) a key
  other than home — the tool that performs a modulation. In C, a **D major** chord
  (borrowing an F♯) leans toward G.
- **Tritone.** The one "short" fifth; the step that jumps *straight across* the map (six
  clicks, halfway round). It is why the wheel closes in eight, not twelve (§3a).
- **Monte / Fonte / Ponte.** Three little motors (from Riepel; catalogued by
  Gjerdingen): *Monte* climbs by step, *Fonte* falls by step, *Ponte* sits on the
  doorstep. *Ponte* is built (`pedal_point`); a full *Fonte* is not (`descending_step`
  is a related falling motor); *Monte* is not built.
- **Hidden repetition.** The same shape appearing at two sizes at once — the head on the
  surface, and the head hugely stretched as the plan of keys (Schenker).
- **Register.** Roughly how high or low the notes sit.
- **Voice / carrier.** One of the two "hands." The *carrier* is whichever hand is
  running the fast figure at a given moment; the *carrier swap* is them trading it.
- **Intensity / density.** How busy the accompaniment is, from one held note up to a
  full fast run — the dial behind the intensity arch (§4g).
