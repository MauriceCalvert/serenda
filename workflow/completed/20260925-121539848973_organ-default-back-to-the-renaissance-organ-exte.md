## 2026-09-25 (12:15) — Organ default back to the Renaissance Organ, extended to key 96

Operator 2026-09-25, after hearing both organs through the fixed room: "with the reverb fixed the renaissance organ is much better now, make it the default".

The Renaissance Organ patch samples keys 36-89 against the organ compass 36-96: the #0420 silence (227 of 11,443 notes over a 20-piece sweep) that made the Pipe Organ the default on 2026-09-21. Closed the same way as the harpsichord's F1-A1 (ruling 2026-09-16), mirrored: publisher.sfz_extend gains extend_upward; tools/extend_sfz_downward.py is renamed tools/extend_sfz_compass.py with --lowest-key / --highest-key; it wrote "Renaissance Organ - Full (up to key 96).sfz" beside the library's, keys 90-96 playing the E6 sample transposed up (at most 8 semitones). organ.rpp repointed with tools/fix_rpp_sample_paths.py (CRLF kept), and re-certified: sounding compass 36-96, fits 0.00-0.02 cents, A4 414.75 / 415.03. No note of any piece moves.

Docs: reaper.yaml, consorts/organ.yaml, humanisation/mix/organ.yaml, fx_sources/_readme, certificates/_readme, runbook, publisher/_readme troubleshooting row, sfz_keys docstring. Gates: 157 targeted tests, lawcheck 0, validate 490.

Renders in d:/downloads/serenda/organ_reverb_fix/: the B-minor prelude on it (keys 42-86, so unaffected by the extension), and organ_top_keys_C6-C7.flac so the pitched-up keys can be heard.
