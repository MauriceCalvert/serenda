# Composer UI

Run `.venv\Scripts\python.exe tools\composer\serve.py` from the checkout and open the loopback address printed by the server. Each composition has a separate directory under `output/composer`.

## Command pane

The full-height left pane has a draggable divider and three groups. Every control supplies detailed help on hover and keyboard focus, including when unavailable. The browser remembers the command-pane width, selections, text and checkbox values, and the accepted Custom subject for this local address. A reload restores those settings without drawing a new seed. Custom subjects remain registered while their local upload files are available.

- **Brief** starts with only Genre enabled. Dropdowns start blank and sort by label. Genre lists the enabled YAML presets. Consort lists compatible bindings. Changing Genre, Consort, or the accepted Custom subject draws a seed from 1000 through 9999. Seed is editable. Subject previews the first automatic candidate or displays the accepted Custom filename. Custom validates and pins a monophonic MIDI against the resolved frame. Automatic library selection uses only committed prizes. When the genre mines a range of subject lengths, the composer applies the mined weights to lengths whose frame has an eligible prize for the brief. The planner can advance through that frame's prizes if it refuses a subject. The saved brief records the seed, frame length and the subject the piece used.
- **Tweaks** resolve from Brief. Key and Mode select the tonic and modality. Title is the engraving title. Intricacy is enabled where the form can filter a library draw by intricacy. Tempo is in BPM. Time signature lists eligible metres. Duration is the target playing time in minutes and seconds, including the close. It gives the form room to finish complete musical units. Ornament selects the ornamentation level. Humanise starts checked. Render, Video, Score and Annotate start unchecked. Render produces audio, Video requests a published video, Score produces a PDF, and Annotate adds analytical marks.
- **Actions** are Compose, Play and Publish. Compose submits the brief and streams messages. Play and Publish target a successful completed run. Play uses MIDI playback in the piano roll. Publish uses the captured run inputs, including its performance and output choices.

## Output pane

Compose opens Messages and clears the previous result from all tabs. Each tab receives the new run's output when available. You can switch tabs while Messages continues to update. Piano roll uses the instrument assignments of the completed run. The initial catalogue covers the English harpsichord from VCSL and the concert flute from VSCO 2 Community Edition. Selecting a consort prepares its supported packs over HTTPS and reuses verified samples in `output/composer/sample-cache`. Interrupted downloads retain verified files and can resume using Retry samples. Playback also offers a retry and identifies unsupported instruments. The sample manifest pins source revisions, sizes and Git blob checksums. With Humanise checked it plays the performance MIDI's timing, note lengths and velocities. The roll shows the written score. The preview uses sampled attacks and sustains with a simple release envelope. Score shows the PDF inline. Brief, Note and Trace display the corresponding written files as text.

## Compose contract

`subject_prizes_only: true` restricts the automatic library draw to the committed prize span for the resolved frame. It cannot be combined with a subject pin or the imported library.

`--metre N/D` is an explicit composing metre. Resolve it through the same production validation as a brief's `metre` field. The UI derives metre choices and defaults from the same resolver, including restrictions from formation and mode.

Duration is a target for the written music from its start through the final close, including written rests. It excludes audio-render tails and processing time. Use the resolved tempo and metre to translate the time budget into the planner's musical units. Each form reports how it can approach the target while preserving complete entries, phrases, sections, or cycles. A fixed layout reports its natural duration. The form may finish earlier or later than the request. The UI shows the requested and achieved durations, and the brief records the requested duration for replay. If no duration is set, the form uses its usual length.
