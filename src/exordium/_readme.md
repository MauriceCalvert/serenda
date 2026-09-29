# exordium

The **exordium** — a piece's opening statement. Two things live here: the exordium span renderer
used by the imitative Form, and the MIDI / `.note` writer facade the driver writes through. (The
standalone listening-demo writer that generated audition clips of openings was deleted with the
kopfmotiv engine at 128812bf.)

**The span renderer**

- `exordium_span.py` — the imitative model's exposition span; `exordium_raw` is its unspelled sound, which the
  harmonic planner reads (#0462).
- `exordium_span_assembly.py`, `exordium_span_events.py` — final assembly and per-event note
  materialisation.
- `exordium_span_octave.py`, `exordium_span_register.py` — per-event octave choice and
  per-voice register bands. The exposition's register is ONE decision (`seat_exposition`, #0464):
  the first voice keeps its band octave while the lower voices try the key-octave stack and then
  one octave below it (Bach's answer seats), and only then does the first voice move, so a
  counter-subject that cannot clear the answer is seated over a lower answer, never refused and
  never in a tenor subject. A voice sharing its body (`Scoring.voice_bodies`, the formation's
  performer) is seated in the shared-body frame and keeps the side its body's declared order gives it
  against the voices sharing that body (`Formation.partner_side`); a voice alone on its body is seated
  in its own instrument's band (the parts core's K10).

**Recipes**

- `exordium_recipe.py` — load and resolve an exordium recipe YAML into concrete events.
- `exordium_recipe_material.py` — resolve a material name into degrees, durations, pitch
  levels and alteration; the answer and the countersubject transported against it come from
  `counterpoint.answer_transposition.second_entry` (an exact transposition, #0436; a countersubject note answered at
  the fourth takes the home key's own step, operator ruling 2026-09-29).

**Octave and register math**

- `exordium_octave.py` — tessitura band arithmetic, the shared-body frame (`shared_body_frame`: the
  planning band of the default binding's first part, built through the scoring's one Instrument
  builder; no instrument is named in code, M011, nvoice_parts.md S10.6 item 120), and the collision
  and register-order primitives the dodge reads.
- `exordium_safe_octave.py` — collision-dodging opening-octave search. Only a SEAT is priced: a
  line inside MIDI and its instrument's compass that keeps its register order against every voice
  sharing its body, so the counter-subject is never seated on or under the answer (#0408). No
  seat returns the refusal naming each octave's reason; the exposition refuses only when no
  register seats it (#0464).

**The writer facade**

- `exordium_writer.py` — the facade the driver, output and test code import the writers
  through. Its listening-demo CLI (`exordium_writer_cli.py`) was deleted at 128812bf.
- `exordium_perf.py` — the chord roll on the raw event list (end-preserving; runs after the played length).
- `exordium_played_length.py` — the consort played-length pass (P3): each note's length and lead/duck
  velocity from its performance record (label, shaping, written rest) and the consort mix.
- `exordium_shape.py` — those passes applied in order, then the playability guard on the
  result: no voice may re-attack a pitch it is still sounding, and no played note may sit below
  `MIN_PLAYED_VELOCITY` (velocity 1 is the keyswitch arm's reserved mark, `midi.midi_played`).
- `exordium_dialect.py` — each voice's MIDI dialect, read from the instrument mix its consort
  seats it on (its `target` and its own switch keys), kept separate from the phrasing (the
  `MixPlan`); and the one chord-roll dialect every voice must share.
- `exordium_ccrender.py` — the target-agnostic performance channel: dynamic CC and friends.
- `exordium_buildmid.py` — the MIDI and `.note` writers.
The runnable piece moved out under A010: `tools/exordium/exordium_checker.py`, an automated
counterpoint check on the bars 3+ of a two-voice `.note` file. The writer's argv entry,
`tools/exordium/exordium_writer_cli_entry.py`, went with the CLI at 128812bf. The sweep that ran
that CLI across keys (`tools/exordium/exordium_all_keys.py`) and the demo event builders it fed
(`exordium_events.py`) followed 2026-09-15 (#0375). `exordium_writer.py` stays here as the FACADE
its importers resolve public names through.

## Outputs

Exordium span notes for the imitative Form, and — through the writer facade — the `.mid` and
`.note` files a compose writes.
