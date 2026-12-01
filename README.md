# Sérenda <img src="docs/assets/logo-readme.png" alt="Sérenda" width="120" height="120">
Sérenda composes Baroque music. Pick a genre and a consort, click **Compose**, then **Play**.

[▶ Listen to a toccata in D minor (organ)](publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.mp4?raw=true)

Want to try it? [Start here](#try-it).

## What it is

Baroque music follows strict conventions. Sérenda uses some 600 musical rules and preferences, drawing on historical treatises by Johann Joseph Fux, Jean-Philippe Rameau, Johann Mattheson, C. P. E. Bach and Heinrich Christoph Koch, as well as modern scholarship by Joel Lester, Job IJzerman and Robert O. Gjerdingen.

Sérenda writes for up to four voices. Pick a key, set the tempo, or change the seed for a different piece in the same style.

A library of thousands of subjects and their countersubjects gives Sérenda plenty to play with. Voices can swap places, overlap in stretto, or take up the same tune faster, slower or upside down.

There are canons, capriccios, fugues, inventions, passacaglias and more. The consorts range from a solo instrument to period ensembles.

## Try it

Download and unzip Sérenda, or clone it. Open PowerShell in that folder and run the command below.

```powershell
.\setup.cmd
```

Setup installs what Composer needs and opens it in your browser. If REAPER opens along the way, click **Yes**, choose your audio output, click **OK**, then close REAPER so setup can finish. For more detail, see the [Windows setup guide](tools/setup/windows_setup.md).

In Composer, click **Compose**, then **Play**. The first play can take a little longer while it gets the samples ready.

If you prefer the command line, try these from the same folder after setup.

```powershell
.venv\Scripts\python.exe tools\compose.py --help
.venv\Scripts\python.exe tools\compose.py --genre toccata --list-variants
.venv\Scripts\python.exe tools\compose.py --genre toccata --home-key Dm --seed 1002 --out output\try
```

## The user interface

![Sérenda Composer playing a D-minor toccata in the piano roll](docs/assets/composer_screenshot.jpg)

The **Help** tab opens when you first launch Composer. Hover over a control to see what it does.

## Output

Look in `output\composer\` for your piece, its MIDI and MusicXML. Tick **Score** for a PDF or **Render** for a FLAC. **Publish** puts a score, audio and score video together under `publish\`.

Curious how a piece came together? The **Brief** shows the settings, the **Trace** follows the piece bar by bar, and the **Note** file lists every note in CSV format.

## How it works

The idea is simple. Plan the piece, write the notes, then check the result. The genre gives Sérenda a form and an idiom. The planner lays out where the music goes, where the voices enter and where the cadences fall. The trace lets you follow those decisions as the piece unfolds.

The musical rules and choices live in YAML under [`data/`](data/). For the details, see [*plan, then execute*](docs/Tier3_Design/plan_execute.md) and [how subjects are certified for each metre](docs/Tier3_Design/subject_search_meterless.md).

## The repository

- [`docs/`](docs/): the design, in tiers. [`Tier1_Normative`](docs/Tier1_Normative/) holds the laws, the vocabulary and the model of a piece, and wins any disagreement with the code. Tiers 2 to 6 are architecture, design, specifications, guides and reference.
- [`src/`](src/): the engine. [`tools/`](tools/): command-line tools, the Composer UI and the launcher. [`tests/`](tests/): the tests.
- [`data/`](data/): rules as data (genres, affects, cadences, figuration, mined measurements) and the subject library.
- [`workflow/`](workflow/): how the work is done. [`findings/`](workflow/findings/) is the defect log (closed ones are in [`archive/`](workflow/findings/archive/)); [`completed/`](workflow/completed/) is the dated log of every change and why; [`bob.md`](workflow/bob.md) and [`chaz.md`](workflow/chaz.md) are two review roles, one that only describes what it hears and one that only traces causes in the code.
- [`CLAUDE.md`](CLAUDE.md) and [`workflow/way_of_working.md`](workflow/way_of_working.md) are the standing instructions the AI works under. They are kept in the open on purpose.

## What is not here

- **The corpus databases.** The analysis databases (the Bach corpus in SQLite, 1.4 GB, and others) are too large for the repository. [`data/mined/`](data/mined/) holds the measurements the engine reads from them, so composing does not need them; re-running the analysis does.
- Local **FLAC masters** and the Bach source MIDI the corpus is built from.
- Tooling folders that begin with a dot, which are local configuration.

Commit hashes quoted in the notes and findings refer to the private history this repository grew from and will not resolve here.

## Status

Results vary by genre, key and seed. A piece can finish with checker warnings, and the planner can refuse a seed.

Listening decides what is good; the checker is a floor.

Issues and observations are welcome, most of all a description of what sounds wrong, and where.
