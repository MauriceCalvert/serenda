# Sérenda <img src="docs/assets/logo-readme.png" alt="Sérenda" width="120" height="120">
Sérenda composes Baroque music. In Composer, choose a genre and a consort, then click **Compose** and **Play**.

[▶ Listen to an example, Toccata in D minor (organ)](publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.mp4?raw=true)

[Try it on Windows](#try-it)

## What it is

Baroque music follows strict conventions. Sérenda uses some 600 musical rules and preferences, drawing on historical treatises by Johann Joseph Fux, Jean-Philippe Rameau, Johann Mattheson, C. P. E. Bach and Heinrich Christoph Koch, as well as modern scholarship by Joel Lester, Job IJzerman and Robert O. Gjerdingen.

The engine writes for one to four voices, in major or minor. The available time signatures depend on the form, consort, mode and eligible subjects. In Composer, playback tempo is set in beats per minute.

The library holds thousands of precomputed subjects. Depending on the subject, its certified devices can include invertible counterpoint at the octave, tenth or twelfth, direct stretto, or mirror stretto. Sérenda can also use augmentation, diminution and melodic inversion.

Genres include canon, capriccio, fugue, invention and passacaglia. Genre presets live in YAML and use forms and idioms shared by the engine.

The consorts, also readily extendable, cover most of the period ensembles.

## Try it

Open PowerShell in the extracted or cloned Sérenda folder and run the setup command.

```powershell
.\setup.cmd
```

Setup creates the Python environment, installs missing tools and opens Composer in the default browser. It uses WinGet for LilyPond and REAPER and the Plogue installer for sforzando. Run `.\setup.cmd --check` to report which prerequisites are ready. See the [Windows setup guide](tools/setup/windows_setup.md) for details.

If setup opens REAPER, click **Yes** to choose an audio device, select the output for the speakers or headphones, then click **OK**. Close the main REAPER window. Setup resumes and opens Composer.

Choose a genre and a consort, click **Compose**, then click **Play** when composition finishes. Allow extra time on the first play while Composer prepares the instrument samples.

After setup, the command-line composer is available from the same folder.

```powershell
.venv\Scripts\python.exe tools\compose.py --help
.venv\Scripts\python.exe tools\compose.py --genre toccata --list-variants
.venv\Scripts\python.exe tools\compose.py --genre toccata --home-key Dm --seed 1002 --out output\try
```

## The user interface

![Sérenda Composer playing a D-minor toccata in the piano roll](docs/assets/composer_screenshot.jpg)

The **Help** tab opens by default. Hover over a control to see its description.

## Output

**Compose** writes MIDI, MusicXML and composition records to a numbered folder such as `output\composer\toccata_001`. With **Score** enabled, it also writes a PDF engraved by LilyPond. Enable **Render** to save a FLAC file in the run folder.

**Publish** saves a bundle under `publish\` with the score PDF, FLAC master, MP3 copy and synchronised MP4 score video. Publishing requires a checker-clean run composed with **Humanise** enabled.

The `.brief` records the composition settings, the `.trace` records the process bar by bar, and the `.note` lists the notes in CSV format.

## How it works

1. **Planning.** The brief supplies the genre, which selects a form and an idiom. The planner lays out the key journey, entries, episodes and cadences. The engine is moving towards [*plan, then execute*](docs/Tier3_Design/plan_execute.md), where a plausibility check clears the plan for an executor that works left to right.
2. **Realisation.** The plan produces the written notes deterministically. Optional humanisation shapes timing and dynamics in playback.
3. **Checking.** The checker reports errors and warnings. Generators can use warning costs to rank playable choices.
4. **Tracing.** The trace records the plan, realisation and checker findings bar by bar.

In imitative forms, subjects and countersubjects provide material for entries and episodes. The library [certifies each eligible metre separately](docs/Tier3_Design/subject_search_meterless.md). Rules and choices live in YAML under [`data/`](data/), and Python implements the operations that apply them.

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
