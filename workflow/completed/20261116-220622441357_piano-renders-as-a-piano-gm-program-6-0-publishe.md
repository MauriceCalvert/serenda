## 2026-11-16 (22:06) — piano renders as a piano: gm_program 6 -> 0, published 005 delivered on the Steinway

Declared render change: data/instruments/piano.yaml gm_program 6 -> 0 (GM Acoustic Grand Piano). The harpsichord
program had been carried verbatim since the fallback deletion (nvoice_parts S9.3).

What it moves, measured: only the program_change byte of a piano-consort .mid / .human.mid. The REAPER FLAC
never read the program -- each voice's timbre is its mix's fx_source, and src/publisher/fx_sources/piano.rpp
already loads VCSL "Grand Piano, Steinway B" (tools/fix_rpp_sample_paths.py --list). So a piano-consort FLAC
was already a piano; a GM player of its .mid was a harpsichord. Docs: data/instruments/_readme.md and
playability.md (eleven gm_programs remain flagged debt).

Velocity: the piano is NOT flat. It has its own humanisation profile (data/humanisation/instruments/piano.yaml,
velocity 40-110 against the harpsichord's 62-74) and the Steinway patch tracks velocity (vcsl target note).
Like for like, humanise_midi.py on the same .mid at intensity 0.4: harpsichord sd 1.5 (62-74), piano sd 2.7
(49-70). No new style built; the house intensity is an ear call.

Surprise, diagnosed: invention D seed 2 composed with consort: piano is a DIFFERENT piece (609 notes against
591) -- the episode bands and entry octaves are planned from the consort's compass (trace L2 band v0 (62,76) ->
(65,85)). So "the piano holds a harpsichord piece unchanged" is true of playability, not of composition: a piano
brief composes to the piano's compass, and publish_folder's byte check would refuse a harpsichord .note under a
piano brief.

Render delivered: d:\downloads\serenda\invention_D_2_piano\ -- published 005's notes (the .note is byte-equal to
publish/005's), its harpsichord .mid humanised through consort piano by tools/humanise_midi.py (program 0, piano
velocities, no lead/duck phrasing on that route), rendered by reaper_render --consort piano. Pitch sequences
identical per channel to the harpsichord .mid. Plus an intensity-1.0 A/B (sd 6.5-7.0, 40-92) for the ear.
