# Assembly

An assembly is a work with several movements. The work fixes the order and shared tonal frame. Each movement still goes through the ordinary composer.

- `suite_plan.py` reads the movement plan from `data/taxonomy/suites.yaml`.
- `suite_composer.py` follows the plan and composes the movements.
- `opening_cell.py` derives the opening material that later sections can share.
- `section_join.py` places composed sections in one timeline.
- `work_join.py` writes the joined notes, MIDI, formation and trace.

The movement folders give each movement its own score and records. The joined work serves playback and publication. A work can publish as one score, one FLAC master, one MP3 copy and one score video.
