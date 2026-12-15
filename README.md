# Sérenda <img src="docs/assets/logo-readme.png" alt="Sérenda" width="120" height="120">
<!--
<a href="#how-it-works">How it works</a> · <a href="#try-it">Try it</a> · <a href="#how-it-works">How it works</a> · <a href="#the-repository">Repository</a> · <a href="#status">Status</a>
-->
Sérenda composes Baroque music.

Example:

https://github.com/user-attachments/assets/503f6437-3e60-41df-af19-f841a220610a

<a href="https://mauricecalvert.github.io/serenda/publish/index.html">More examples...</a>

<a href="https://mauricecalvert.github.io/serenda/docs/index.html">How Sérenda was made...</a>

**TLDR**: I want to try composing with it now <a href="#try-it">Try it</a>.

## What it is

Baroque music follows strict conventions. Sérenda uses some 600 musical rules and preferences, drawing on historical treatises by Johann Joseph Fux, Jean-Philippe Rameau, Johann Mattheson, C. P. E. Bach and Heinrich Christoph Koch, as well as modern scholarship by Joel Lester, Job IJzerman and Robert O. Gjerdingen.

The engine composes up to 4 voices in either mode, with a choice of tempo and time signatures supported by the genre.

It has a precomputed library with thousands of subjects, with their countersubjects. Many support invertible counterpoint at the octave, tenth and twelfth, as well as direct and mirror strettos. With this material, Sérenda can weave augmentation, diminution, melodic inversion, and exchanges of subject and countersubjects into florid counterpoint.

There is a large selection of Baroque genres (canon, capriccio, fugue, invention, passacaglia, ...). New genre presets can be added in YAML.

The consorts, also readily extendable, cover most of the period ensembles.

## The user interface

Select a genre and a consort, click compose. When it's done, click Play.
Then, in Tweaks, you can refine the generation. Once you're happy, change the seed to get a new piece in the same style.

![UI](docs/assets/composer_screenshot.jpg)

The Help tab shows the first time.
Hover over any control to see its function.

## Output

The results are written to `output\composer\` in numbered folders. They include MusicXML and MIDI, a score (PDF with LilyPond) with **Score** enabled, and audio (FLAC) with **Render** enabled. **Publish** writes audio (FLAC, MP3), a score and video (MP4) to `publish\`.

The BRIEF holds the full parameter set used to compose.
The bar-by-bar composition process is available in the TRACE. The raw notes are also in CSV form (NOTE file).

## How it works

A piece is built in layers that are kept apart:

1. **Decisions.** The brief picks a genre; the genre binds a form and an idiom. The planner decides the key journey, the entries, the episodes, the cadences and where the climax falls, bar by bar, before any note exists. The design is moving towards *plan, then execute*: a planner that may optimise, a plausibility check, an executor that works left to right and never backtracks, and a checker that runs once. A fault is a bug, not something to search around.
2. **Realisation.** The plan becomes notes deterministically. Nothing random is added to the written notes.
3. **Checking.** A checker reports hard faults (wrong notes, unplayable parts) and softer ones (parallels, crossings), which generators treat as costs, not vetoes. It ships with fixtures it must reject: a checker that has never failed proves nothing.
4. **The trace.** Every decision is logged, so any bar can be explained without reading source.

The musical material comes from **subjects**: a line plus the countersubject built with it, so that they invert, sit in stretto, and break into episode cells. A subject has no metre of its own; each metre in which it can be used is certified separately ([`docs/Tier3_Design/subject_search_meterless.md`](docs/Tier3_Design/subject_search_meterless.md)). Rules and choices live in YAML under [`data/`](data/); Python implements the operations that apply them.

## Try it

**Requirements.** Sérenda runs on 64-bit Windows 10 or 11, with 64-bit Python 3.12, 3.13 or 3.14 (setup installs Python 3.13 when none is present). Setup needs an internet connection, and so does the first play of each instrument: Composer then downloads that instrument's samples, usually 15 to 75 MB each (the piano 1.3 GB), about 1.8 GB for all of them. The engine itself is plain Python, so composing from the command line to MIDI and MusicXML may work on macOS or Linux, but only Windows is supported and tested; scores need LilyPond, and audio needs REAPER and sforzando.

### Windows

On Windows, open PowerShell in the cloned or extracted folder:

```powershell
.\setup.cmd
```
Setup creates the Python environment, installs LilyPond, REAPER and sforzando with the Plogue installer, and opens the Composer in your browser. `.\setup.cmd --check` shows what it would do without installing anything; the [setup guide](tools/setup/windows_setup.md) has the details.

Setup will take some 8 minutes. When asked if you want to set up REAPER audio, reply Yes, choose an audio output and click OK, then close REAPER so setup can continue.

Compose can also run from the command line:

```powershell
.venv\Scripts\python.exe tools\compose.py --help
.venv\Scripts\python.exe tools\compose.py --genre toccata --list-variants
.venv\Scripts\python.exe tools\compose.py --genre toccata --home-key Dm --seed 1002 --out output\try
```

### Linux

Linux support is best-effort. Limited success has been achieved with the following commands:

```sh
# From the project root, create a virtualenv and install required packages.
python3 -m venv .venv
.venv/bin/pip install mido ortools pyyaml soundfile psutil filelock wheel
.venv/bin/pip install --no-build-isolation --no-deps -e .

# Optional: install LilyPond to support generation of PDF scores (Score tickbox)
sudo apt install lilypond

# Run the composer web server on localhost port 12345 (http://127.0.0.1:12345)
.venv/bin/python3 tools/composer/serve.py --port 12345
```

Currently audio generation does not work: the `src/publisher/reaper_desktop.py` file uses Win32 APIs to run the Reaper GUI on a hidden desktop. Reaper does exist for Linux so it may be possible to rework this at some point.

## The repository

- [`docs/`](docs/): the design, in tiers. [How Sérenda was made](https://mauricecalvert.github.io/serenda/docs/index.html) is the reading map through it. [`Tier1_Normative`](docs/Tier1_Normative/) holds the laws, the vocabulary and the model of a piece, and wins any disagreement with the code. Tiers 2 to 6 are architecture, design, specifications, guides and reference.
- [`src/`](src/): the engine. [`tools/`](tools/): command-line tools, the Composer UI and the launcher. [`tests/`](tests/): the tests.
- [`data/`](data/): rules as data (genres, affects, cadences, figuration, mined measurements) and the subject library.
- [`workflow/`](workflow/): how the work is done. [`findings/`](workflow/findings/) is the defect log (closed ones are in [`archive/`](workflow/findings/archive/)); [`completed/`](workflow/completed/) is the dated log of every change and why; [`bob.md`](workflow/bob.md) and [`chaz.md`](workflow/chaz.md) are two review roles, one that only describes what it hears and one that only traces causes in the code.
- [`CLAUDE.md`](CLAUDE.md) and [`workflow/way_of_working.md`](workflow/way_of_working.md) are the standing instructions the AI works under. They are kept in the open on purpose.

## What is not here

- **The corpus databases.** The analysis databases (the Bach corpus in SQLite, 1.4 GB, and others) cannot be distributed. [`data/mined/`](data/mined/) holds the measurements the engine reads from them, so composing does not need them; re-running the analysis does.
- Local **FLAC masters** and the Bach source MIDI the corpus is built from.
- Tooling folders that begin with a dot, which are local configuration.

Commit hashes quoted in the notes and findings refer to the private history this repository grew from and will not resolve here.

## Status

Results vary by genre, key and seed. A piece can finish with checker warnings, and the planner can refuse a seed.

Listening decides what is good; the checker is a floor.

Issues and observations are welcome, most of all a description of what sounds wrong, and where.

## Licence

Serenda is released under the GNU General Public License, version 3 or later (see `LICENSE`). The vendored `src/vendor/ly2video` is GPL-3 and keeps its own `COPYING`.
