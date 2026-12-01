# ly2video (vendored, MODIFIED)

Sérenda calls this tool to make the publication's score video. It passes the engraved score and a beat map for the performed sound. The fork and its local changes are recorded below.

**A maintained fork** of [ly2video](https://github.com/aspiers/ly2video) -- "generate performance
videos from LilyPond source files" -- copied at upstream commit **`23f7e5c`** (2026-10-05).
Copyright (C) 2012-2014 Jiri "FireTight" Szabo, Adam Spiers, Emmanuel Leguy; midi-rubato
Copyright (C) 2013 Adam Spiers.

**Licence: GNU GPL version 3 or later** -- the full text is [`COPYING`](COPYING), kept beside the
code as the licence requires. Every file here keeps its upstream copyright and licence notice.

## Why it is here, and the GPL boundary

The publisher's opt-in score video (`publish --video`, `src/publisher/score_video.py`) runs it to
turn the bundle's engraved `.ly` into a video of the score scrolling under a cursor. Serenda runs
it **only as a separate process** (`python -m vendor.ly2video.cli ...`) and **never imports it**:
Serenda's own code talks to it through files and a command line, as it would to any other
program, so Serenda stays outside the GPL. Do not import anything from this package into
Serenda-authored code.

Every `.py` here carries the `# lawcheck: vendored` marker: it keeps its upstream conventions and
is not held to Serenda's laws.

## Local modifications (GPL-3 section 5a notice)

These files are MODIFIED versions of upstream, changed by Serenda on 2026-10-05:

1. **Python 3.12+ / 3.14** (fixed in the code, not by runtime patching):
   - `pipes.quote` -> `shlex.quote` (`pipes` was removed in Python 3.13);
   - `distutils.version.StrictVersion` -> a plain version-tuple compare, `cli.versionTuple`
     (`distutils` was removed in Python 3.12);
   - `__init__.py` no longer reads `__version__` through `pkg_resources`;
   - raw strings for every regex / LilyPond literal that held an invalid escape sequence (the
     space-time dumper's text is unchanged, checked character for character);
   - Pillow's removed `FreeTypeFont.getsize` -> `getbbox` (`cli.textSize`, title frame only);
   - `getVersion` decodes `git describe`'s bytes before matching them.
2. **`scripts/midi-rubato` ported to Python 3 as `midi_rubato.py`**, a module that `cli.applyBeatmap`
   calls in-process (upstream ran it as a `midi-rubato` subprocess, which cannot run on Windows):
   `xrange` -> `range`; `get_final_tick` starts from 0, not `None` (unorderable in Python 3);
   `secs_to_timestamp` uses integer division; the beatmap is read as UTF-8 under `with`; its per-event
   and leftover debugging prints go through ly2video's `debug`/`progress`; the docstring lists the
   beat-value fields the code reads. It still runs standalone: `python -m vendor.ly2video.midi_rubato
   SRC-MIDI BEATMAP DST-MIDI`.
3. **Package-relative imports** (`from .utils import *`), so the package runs from
   `src/vendor/ly2video/` as `vendor.ly2video` without being installed.
4. **New options**: `--audio FILE` (use this audio as the soundtrack instead of a TiMidity++ render;
   TiMidity++ is then not required), `--ffmpeg PATH` (the ffmpeg executable, whatever its name --
   imageio-ffmpeg's binary is not named `ffmpeg`), `--lilypond PATH` (the LilyPond executable,
   `cli.LILYPOND`), `--save-midi FILE` (copy LilyPond's MIDI of the score, before any beatmap, so a
   caller can check its timeline).
5. **Windows robustness**: executables are probed and run without a shell (an executable path with
   spaces works); `pexpect`'s `PopenSpawn` replaced by `subprocess.Popen` writing frames to ffmpeg's
   stdin (one dependency fewer); `convert-ly` runs only across a LilyPond stable series (2.22 -> 2.24),
   found with `shutil.which` and run without a shell -- within one series LilyPond reads its older
   input unchanged; the single-video output is moved with `shutil.move` (works across drives); the
   run leaves its temp directory before deleting it (Windows cannot delete the current directory).

6. **Opening rests (2026-11-25)**: the frame timeline starts at MIDI tick zero. During a
   written opening rest the first score view is shown without a cursor. Fractional beat
   boundaries are accumulated as exact quarters and converted to absolute ticks. Each
   frame interval is timed using the tempo active in each of its spans.

Not copied: upstream's tests, Docker files, `setup.py`, `scripts/xsc2beatmap` and docs (the beatmap
format is in upstream `doc/beatmap-files.md`; `midi_rubato.py`'s docstring states the fields).

## Outputs

None of its own: it writes the video file its caller names (`-o`), and its temp files under the
system temp directory (the publisher points `TEMP`/`TMP` into its own work dir).
