![Sérenda](logo.png)

# Sérenda

Sérenda composes Baroque music. You choose a genre and a consort, click compose and then play to listen to it.
For a different piece in the same style, change the seed. Changing the Affect will adjust the tweaks to correspond to the
chosen style. Use the tweaks to refine your composition.

[▶ Play Toccata in D minor (organ)](publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.mp4?raw=true)

**TLDR** I want to play with it now.

- It works only on Windows 10+
- Download the repo, unzip to a folder
- Double-click [`setup.cmd`](setup.cmd).

```yaml
genre: duetto
home_key: Gm
seed: 4513
```

It is a one-person research project, built over a long stretch with Claude. The code, the rules and the working notes are all here, so you can see how the music is made and why each choice was taken.

## What it composes

29 genres, each a small YAML file in [`data/genres/`](data/genres/): inventions, sinfonias, fugues, canons, duettos, toccatas, partitas, passacaglias, chaconnes, preludes, trio sonatas, sonatas da chiesa, voluntaries and a handful of dances. A piece comes out as a LilyPond score (PDF), MusicXML, MIDI, a readable note list and a trace. An optional render turns it into audio through REAPER.

[`publish/`](publish/) holds the resolved briefs of seventeen pieces I have published. The Toccata video above is included. The separate audio files are not in this repository.

## Try it

On Windows, from a clone, in PowerShell:

```powershell
.\setup.cmd
```

Setup creates the checkout's Python environment, installs missing tools (LilyPond, REAPER, sforzando) with WinGet, and opens the Composer in your browser. It is new and still being tested on clean machines. `.\setup.cmd --check` shows what it would do without installing anything; the [setup guide](tools/setup/windows_setup.md) has the details.

From the command line:

```powershell
.venv\Scripts\python.exe tools\compose.py --genre toccata --list-variants
.venv\Scripts\python.exe tools\compose.py --genre toccata --home-key Dm --seed 1002 --out output\try
```

`.\tools.cmd` opens a menu of the other tools: composing, publishing, analysis, sweeps. The [project guide](docs/serenda_readme.md) shows where each kind of question is answered.

## How it works

A piece is built in layers that are kept apart:

1. **Decisions.** The brief picks a genre; the genre binds a form and an idiom. The planner decides the key journey, the entries, the episodes, the cadences and where the climax falls, bar by bar, before any note exists. The current design is *plan, then execute*: a planner that may optimise, a plausibility check, an executor that works left to right and never backtracks, and a checker that runs once. A fault is a bug, not something to search around.
2. **Realisation.** The plan becomes notes deterministically. Nothing random is added after the decisions are made.
3. **Checking.** A checker reports hard faults (wrong notes, unplayable parts) and softer ones (parallels, crossings), which generators treat as costs, not vetoes. It ships with fixtures it must reject: a checker that has never failed proves nothing.
4. **The trace.** Every decision is logged, so any bar can be explained without reading source.

The musical material comes from **subjects**: a line plus the countersubject built with it, so that they invert, sit in stretto, and break into episode cells. A subject has no metre of its own; it is valid in every metre whose bars its length fills, and each metre is certified separately ([`docs/Tier3_Design/subject_search_meterless.md`](docs/Tier3_Design/subject_search_meterless.md)). Rules and choices live in YAML under [`data/`](data/); Python implements the operations that apply them.

## The repository

- [`docs/`](docs/): the design, in tiers. [`Tier1_Normative`](docs/Tier1_Normative/) holds the laws, the vocabulary and the model of a piece, and wins any disagreement with the code. Tiers 2 to 6 are architecture, design, specifications, guides and reference.
- [`src/`](src/): the engine. [`tools/`](tools/): command-line tools, the Composer UI and the launcher. [`tests/`](tests/): the tests.
- [`data/`](data/): rules as data (genres, affects, cadences, figuration, mined measurements) and the subject library.
- [`workflow/`](workflow/): how the work is done. [`findings/`](workflow/findings/) is the defect log (closed ones are in [`archive/`](workflow/findings/archive/)); [`completed/`](workflow/completed/) is the dated log of every change and why; [`bob.md`](workflow/bob.md) and [`chaz.md`](workflow/chaz.md) are two review roles, one that only describes what it hears and one that only traces causes in the code.
- [`CLAUDE.md`](CLAUDE.md) and [`workflow/way_of_working.md`](workflow/way_of_working.md) are the standing instructions the AI works under. They are kept in the open on purpose.

## What is not here

- **The corpus databases.** The analysis databases (the Bach corpus in SQLite, 1.4 GB, and others) are too large for the repository. [`data/mined/`](data/mined/) holds the measurements the engine reads from them, so composing does not need them; re-running the analysis does.
- **Audio** of generated pieces, the engraved score PDFs of the subject library, and the Bach source MIDI the corpus is built from.
- Tooling folders that begin with a dot, which are local configuration.

Commit hashes quoted in the notes and findings refer to the private history this repository grew from and will not resolve here.

## Status

Results vary by genre, key and seed. A piece can finish with checker warnings, and the planner can refuse a seed. Listening decides what is good; the checker is a floor. Issues and observations are welcome, most of all a description of what sounds wrong, and where.
