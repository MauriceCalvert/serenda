# Sérenda

Sérenda composes Baroque music from a short brief. The brief selects a genre, key and seed. The engine plans the piece, renders it, checks the result and writes a trace of its decisions.

```yaml
genre: invention
home_key: C
seed: 42
```

## Hear the pieces

Open the generated exhibition pages in [English](publish/index.html) or [French](publish/florence.html) from a checkout with published bundles. The repertoire includes inventions, duettos, preludes, a wind sinfonia, an organ trio, variation partitas and a capriccio and fugue. Published bundles include audio, printable scores, MIDI, MusicXML, the brief and the composition trace. The repository tracks [the briefs](publish/) used to regenerate the bundles.

Sérenda is a research project. Results vary by genre, key and seed. A piece can complete with checker warnings or errors, and the planner can refuse a seed. The [workflow findings](workflow/findings/) document reproducible problems and the [activity log](workflow/completed/) records recent checks.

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

Install the project and its dependencies in the checkout's virtual environment.

```bash
python -m pip install -e .
```

Compose a batch (one piece per seed; exit code is the total hard-fault
count):

```bash
python tools/compose.py briefs/v1_freude_c.yaml --seed 42 --seed 7 --seed 13 --out output/freude
python tools/compose.py briefs/v1_2_klage_am.yaml --seed 99 --seed 2026 --out output/klage
```

You get a `.mid`, a `.note` (readable CSV), and a `.trace` per piece,
plus a one-line-per-piece dashboard of fault counts and scores.

### Composer

On Windows, run `.\server.ps1` from the checkout to start the production
Composer. Open [Composer on port 8793](http://127.0.0.1:8793/) to compose,
play, and publish a piece. See the [Composer UI guide](docs/Tier4_Specs/composer_ui.md).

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

The current engine work focuses on reliable generation across keys and seeds, with listening checks alongside the checker. The [plan-and-execute design](docs/Tier3_Design/plan_execute.md) records the work on planning passages before rendering them. [Finding #528](workflow/findings/0528-scarlatti-seeds-beyond-the-four-refuse-or-compose-with-errors.md) tracks the broader Essercizio screen.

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
