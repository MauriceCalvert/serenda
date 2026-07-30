# vendor / barok / utility

The inherited **general-purpose utility library** — a grab bag from the *barok* project, ranging
from MIDI plumbing to analysis helpers to development conveniences. Vendored as-is.

- **MIDI and score IO** — `readmidi.py`, `midiwriter.py`, `musicxmlwriter.py`,
  `midiplayer.py`, `midikeyboard.py`, `playnotes.py` / `playnotes.vbs` (play a `.note` file
  with score display), `playscore.py`, `keyboard.svg`.
- **Music helpers** — `melody.py` (melody extraction by integer linear programming),
  `meter.py` (metre inference), `motif.py`, `quantise.py`, `notelength.py`,
  `barbeatfromoffset.py`, `pitchclass.py`, `midinotename.py`, `transposer.py`.
- **Development conveniences** — `progress.py`, `remaining.py`, `elapsedlogger.py`,
  `csvlogger.py`, `intervaltrigger.py`, `statistic.py`, `autorepr.py`, `getprojectpath.py`,
  `cpuinfo.py`, `gpuinfo.py`, `constants.py`, `utilities.py`, `seed42.py`, `fortytwo.py`.

Read-only, and not held to this project's coding laws. Note `seed42.py`: fixed-seed
convenience from the predecessor, not the project's own determinism model, which puts all
randomness in the planner.

## Outputs

Whatever its individual tools write — MIDI, MusicXML, CSV logs, audible playback. Nothing in
the composition pipeline depends on these outputs.
