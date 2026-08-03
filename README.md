# Sérenda

*An engine that composes two-voice baroque counterpoint -- subject,
answer, countersubject, episodes and all -- from a one-line brief, and
can tell you why it wrote every note.*

```yaml
genre:         invention
affect:        Freude
home_key:      C
tension_curve: arch
seed:          42
```

Five lines in; a 32-bar invention out, as MIDI you can play and a
trace you can read. That is the whole pitch.

---

> ## :construction: Loud, unembarrassed disclaimer
>
> **This is a work in progress, not a finished instrument.** I am
> publishing it because the architecture is interesting and the failures
> are honest, not because it writes Bach. Specifically, today:
>
> - Only **two-voice inventions in C major (Freude)** and **fugues a 2**
>   are genuinely exercised. Six other affects (Klage, Majestaet,
>   Sehnsucht, Seufzer, Zorn, Zaertlichkeit, Stolz) are *data-complete
>   and have never been heard*.
> - Harmony is **strictly diatonic**. No secondary dominants, no
>   chromatic enrichment, no deceptive cadences. The interesting harmony
>   is the headline post-v1 feature, not a thing it does yet.
> - The **subjects are not good yet.** My own most recent verdict on a
>   batch of them was, and I quote the project log, *"all equally bland
>   (and quite poor)."* Fixing that -- teaching the generator *gestures*
>   instead of merely legal note-sequences -- is the active work.
> - It writes for **harpsichord only**, two voices, ~30-33 bars. Three
>   voices, other instruments, and longer forms are plumbed-for but not
>   wired.
>
> If you came hoping to press a button and get a finished fugue, this
> will disappoint you today. If you came to see how far you can get
> treating composition as *specification then deterministic
> realisation*, pull up a chair.

---

## Hear it first

The honest thing is to let you listen before I explain anything.
[`examples/`](examples/) holds five short inventions -- three joyful in C
major, two grieving in A minor -- each verified to contain **zero hard
faults** (no parallel perfects, no unprepared strong-beat dissonance, no
out-of-range or boundary breaks). They still have warnings, and they are
not masterpieces, but they are real counterpoint with a beginning, a
modulation, a climax and a cadence.

Open any `.mid` in your DAW or notation app. Each one ships with a
`.note` CSV next to it so you can read the voice-leading on the page --
see [`examples/README.md`](examples/README.md).

## What it actually is

Sérenda treats a piece as two layers, and keeps them ruthlessly apart:

1. **Specification** -- every musical *decision*. Which subject, which
   answer (tonal or real), where the keys travel, where the climax
   lands, which voice leads each entry, where the episodes sequence and
   by what interval, where the cadences fall and of what type. This is
   where all the intelligence lives.
2. **Realisation** -- turning that fully-decided plan into notes,
   **deterministically**. No choices, no randomness, no "fixing it up
   afterward." Same brief + same seed = byte-identical score, forever.

The governing belief, lifted from the figuration literature and pinned
to the wall of the repo:

> Baroque melody is **figure-driven, not rule-driven**. Rules filter;
> figures generate. Style is the distribution of figures, not their
> legality.

So the unit of design is not a melody -- it is a **subject pair**: a
subject and a countersubject built *together*, so that they are
invertible, strettable, sequenceable, and fragmentable from birth. A
subject that cannot answer itself at the fifth, or invert at the octave,
or be chopped into a usable episode cell, is a bad subject no matter how
well it sings. The generator knows this and scores for it.

### How a piece gets built

A composer will recognise the assembly line:

- **Subject generation.** A CP-SAT constraint solver (Google OR-Tools)
  builds the subject in its three classical zones -- *Kopfmotiv* (the
  head you recognise on every entry), *Fortspinnung* (the spinning-out),
  *Kadenz* (the close) -- under real contrapuntal constraints: strong
  beats are chord tones, dissonance is prepared and resolved by step,
  the head reverses direction, the range stays a fourth (fugue) or a
  sixth (invention). Then it derives the **answer** (deciding tonal vs
  real from where the subject crosses the tonic-dominant boundary) and
  solves a **countersubject** against the subject at every inversion
  distance at once.
- **Planning.** The subject pair *determines the piece.* A formal
  planner lays out the key journey, a dramaturgic tension arch, the
  entry sequence (statement, imitation, stretto, inversion,
  fragmentation), the episodes (Kopfmotiv sequenced down a step for
  relaxation, up for drive, both voices shifted together so the vertical
  intervals survive), and the cadences -- bar by bar, before a single
  note is rendered.
- **Realisation.** Exposition, entries, episodes and cadences are
  rendered to notes. Octaves are *explicit by construction* (one of the
  house laws: there is no such thing as the nearest correct pitch -- a
  pitch is exactly right or it is wrong). Section seams are threaded so
  the last sonority of one section vetoes a parallel into the first of
  the next.
- **Checking and scoring.** A piece-level checker reports hard faults
  (and ships with mutation fixtures that prove it can actually reject --
  a validator that has never failed proves nothing). A scorer reports
  melodic smoothness (Huron), metrically-weighted harmonic quality, and
  Krumhansl key-profile correlation -- as a *dashboard*, never a gate.
- **The trace.** Every decision is logged. You can explain any bar of
  the output without reading a line of source. That was a design law
  from day one, not an afterthought.

The affects -- *Freude*, *Klage* and the rest -- are first-class inputs,
not decoration. Each one is a small YAML file fixing mode, key set,
interval vocabulary, contour, rhythmic archetype and default tension
curve. Choosing *Klage* over *Freude* genuinely changes what the solver
will accept.

## Run it

Python 3.14, and three small dependencies:

```bash
pip install ortools mido pyyaml
```

Compose a batch (one piece per seed; exit code is the total hard-fault
count):

```bash
python tools/compose.py briefs/v1_freude_c.yaml --seed 42 --seed 7 --seed 13 --out output/freude
python tools/compose.py briefs/v1_2_klage_am.yaml --seed 99 --seed 2026 --out output/klage
```

You get a `.mid`, a `.note` (readable CSV), and a `.trace` per piece,
plus a one-line-per-piece dashboard of fault counts and scores.

### The lab

There is a small browser studio for turning the guesswork knobs and
hearing the result -- twiddle a weight, click compose, watch the piano
roll, A/B two runs at the same playhead. It never writes the live tree
(every compose runs in a shadow copy), and it can audition raw subject
pairs without rendering a whole piece.

```bash
python tools/lab/serve.py     # http://127.0.0.1:8765/
```

![The Sérenda lab](serendalab.png)

## How the repo is organised (warts and all)

I have left the workings in. This is research code with a paper trail,
and the trail is half the point:

- `docs/Tier1_Normative/` -- the **laws**. Non-negotiable rules
  (`laws.md`), the authoritative vocabulary (`definitions.md`), and the
  six-layer model of a piece (`ontology.md`). When a doc and the code
  disagree, this tier wins.
- `docs/Tier2_Architecture/` ... `Tier5_Guides/` -- architecture, design
  notes, per-module specs, and baroque technique guides, in decreasing
  order of normativity.
- `docs/Tier6_Reference/` -- frozen reference: a salvaged predecessor
  project (Andante) and a small Bach two-voice corpus.
- `src/` -- the engine. `driver.py` is the front door; `subject_generator/`
  is the heart; `planner/`, `entry/`, `episode/`, `cadence/`, `exordium/`
  do the rest; `checker/` and `scorer/` judge it.
- `data/` -- the rules-as-data: affects, figuration tables, cadence
  templates, genre defaults, tunable weights. `index.md` maps every YAML
  file to its consumer and its status (live / selectable / unwired /
  legacy).
- `workflow/findings/` -- the **defect log**, kept in the open. A bug big
  enough to deserve a work session of its own lives here; smaller ones are
  fixed in the session that found them. `workflow/bob.md` and `workflow/chaz.md`
  are the two personas I use to evaluate output: Bob is the ear (says
  what he hears, no code), Chaz is the diagnostician (traces what Bob
  heard to a line of source, no aesthetics). They are not allowed to use
  each other's vocabulary, and the discipline is genuinely useful.
- `v1_plan.md` ... `v1_5_plan.md` -- the version-by-version build log and
  the operator rulings behind each decision.

Start with `summary`-level orientation in `CLAUDE.md` and `index.md`.

## A note on how this was made

I should be straight about this: **Sérenda was directed by a human and
built in close collaboration with Claude (Anthropic).** The musical
judgements, the rulings, the "that sounds bland, find out why" -- those
are mine. A great deal of the code, the specs, and the relentless
defect-tracking discipline came out of that collaboration. I think the
result is more interesting *because* it was built that way: the laws,
the findings, the Bob/Chaz split, and the insistence on traceability are
exactly the scaffolding that makes a large generative system steerable
by one person. If you are curious what serious, sustained AI-assisted
software looks like with the seams showing, this repository is an honest
specimen.

## Where it's going

In rough priority, by ear rather than by architectural temptation:

1. **Subjects that sing.** Seed the generator with a *gesture*
   vocabulary -- hammer arpeggios, mordent turns, sighing appoggiaturas
   -- so it builds from figures, not just from legal degree-sequences.
   This is the active front (the `Phase S` work), and the reason for the
   candid disclaimer above.
2. **Real harmony.** A proper harmonic grid: secondary dominants,
   chromatic inflection where a function warrants it, deceptive
   cadences.
3. **More voices, more affects, more forms.** Three-voice fugues, the
   six unheard affects, and eventually free fantasias and the dances.

None of this is promised on a date. It is a personal research project
that I am letting you watch.

## Contributing

Issues and observations -- especially from composers who can tell me
*what specifically sounds wrong* -- are welcome. If you file a bug,
a `.mid` or `.note` plus "bar 14 has a clunky leap in the lower voice"
is worth more than a stack trace. The defect format lives in
`workflow/findings/`.

## License

[Apache License 2.0](LICENSE). See [`NOTICE`](NOTICE) and
[`SOURCES.md`](SOURCES.md) -- the latter credits the treatises and modern
scholarship the engine stands on. The in-copyright works are referenced,
not redistributed.
