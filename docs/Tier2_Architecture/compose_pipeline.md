# The Compose Pipeline — stage-by-stage orientation map

A compose starts with a brief and ends with a score. By the time the first note is written, the brief has resolved the genre, the scoring and the material, and the Form has laid out the piece.

## 1. The two phases and the `.note` boundary

The brief and seed set the written music. The `.note`, score MIDI and MusicXML describe those notes. Optional humanisation gives a separate performance MIDI its timing and dynamics. It is the sanctioned place for performance randomness.

## 2. Compose & engrave (deterministic per seed)

| Stage | Where it happens |
| --- | --- |
| Resolve | `tools/compose.py` dispatches a piece, batch, assembly or publication. `brief/brief_resolver.py` applies the preset, variant and user settings. `driver_resolve.py` binds the consort, formation and parts. |
| Choose material | `composition_model.get_model` selects the Form. `driver.py` asks it for material. The imitative path can draw from the DCP library, honour a pin or compose a solo subject. Other Forms take figures, a given tune or material of their own. |
| Plan | `planner/formal_planner.py` lays out key, spans and cadences. The model supplies the Form-specific plan. The harmonic planner settles the grid and the trace records the decisions. |
| Realise | The driver runs the body stages through the Form and `driver_pipeline.py`. Entries, episodes, figures and cadences use the plans prepared for them. |
| Check | `driver_pipeline._gate_and_score` checks the complete score. The checker reports errors and warnings. The scorer records musical measurements. |
| Write | `driver_outputs.py` writes the brief, notes, formation and score MIDI. It can write MusicXML, LilyPond source and PDF. The driver writes the trace. |

A note row gives offset, MIDI pitch, duration, track, bar, beat and spelling. A formation sidecar names the players. A line sidecar marks the melodic member of a chord when needed.

## 3. Performance and publication

The output driver uses the humanisation profile and instrument bindings to make `.human.mid`. The renderer uses that MIDI and the consort to set the instruments, tuning, mix and room in REAPER. Choose **Render** in Composer or `--render` on the CLI to save audio locally. **Play** can prepare its own audition audio.

The publisher checks the score, prepares the performance and bundles the PDF, audio and synchronised score video. A multi-movement work carries movement-level artefacts and a joined work. Start with `compose()` in `src/driver.py` to follow a particular Form, or the runbook for the commands.
