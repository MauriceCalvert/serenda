# Composer UI

Run `.venv\Scripts\python.exe tools\composer\serve.py` from the checkout and open the loopback address printed by the server. Each composition has a separate directory under `output/composer`.

## Command pane

The full-height left pane has a draggable divider and three groups. Every control supplies detailed help on hover and keyboard focus, including when unavailable.

- **Brief** starts with only Genre enabled. Dropdowns start blank and sort by label. Genre lists the enabled YAML presets. Consort lists compatible bindings. Changing Genre, Consort, or the accepted Custom subject draws a seed from 1000 through 9999. Seed is editable. Subject displays the chosen filename and Custom validates a monophonic MIDI against the resolved subject frame before accepting it. Automatic selection uses the committed prize manifest for that frame. The saved brief records the seed and subject identity.
- **Tweaks** resolve from Brief. Key and Mode select the tonic and modality. Title is the engraving title. Intricacy is enabled where the form can filter a library draw by intricacy. Tempo is in BPM. Time signature lists eligible metres. Duration is the target playing time in minutes and seconds, including the close. It gives the form room to finish complete musical units. Ornament selects the ornamentation level. Humanise starts checked. Render, Video, Score and Annotate start unchecked. Render produces audio, Video requests a published video, Score produces a PDF, and Annotate adds analytical marks.
- **Actions** are Compose, Play and Publish. Compose submits the brief and streams messages. Play and Publish target a successful completed run. Play uses MIDI playback in the piano roll. Publish uses the captured run inputs, including its performance and output choices.

## Output pane

Messages activates when new job output arrives. Piano roll inherits the lab's roll and playhead. It plays the MIDI in real time through the lab's sampled harpsichord, with a softer built-in synth available offline. Score shows the PDF inline. Brief, Note and Trace display the corresponding written files as text.

## Compose contract

`--metre N/D` is an explicit composing metre. Resolve it through the same production validation as a brief's `metre` field. The UI derives metre choices and defaults from the same resolver, including restrictions from formation and mode.

Duration is a target for the written music from its start through the final close, including written rests. It excludes audio-render tails and processing time. Use the resolved tempo and metre to translate the time budget into the planner's musical units. Each form reports how it can approach the target while preserving complete entries, phrases, sections, or cycles. A fixed layout reports its natural duration. The form may finish earlier or later than the request. The UI shows the requested and achieved durations, and the brief records the requested duration for replay. If no duration is set, the form uses its usual length.
