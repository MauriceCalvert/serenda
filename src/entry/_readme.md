# Entry renderer

The planner chooses who enters, when, at what interval and with which treatment. The entry renderer turns that instruction into notes at absolute offsets.

- `entry_renderer.py` reads each `EntrySpec` and renders it in its planned entry window on the assigned parts. Its raw sound is also available to the harmonic planner.
- `entry_renderer_treatments.py` emits the lines for the chosen treatment. The mirror and fragment modules handle those specialised cases.
- `entry_renderer_register.py` seats the lines in register and spells their chromatic notes.

Stretto and mirror stretto record both sounding parts on their entry. The mix can then read the same parts the score actually sounds.
