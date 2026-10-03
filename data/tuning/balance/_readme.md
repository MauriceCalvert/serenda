# tuning / balance

**How loud each instrument of a consort sounds against the others, on the SAME notes** -- a
measurement, never a voicing. Nothing reads these files at render time; they are the evidence a
calibration gain (or a velocity or register cure) is derived from, and the operator rules which.

Written by `tools/measure_consort_balance.py --consort <c> --human-mid <piece.human.mid>` (copy the
record from `output/consort_balance/<c>.yaml`). The probe: every voice SOLO, one at a time, on every
key of its patch's SAMPLED range at the reference velocity (the register curve), and on the keys all
the voices' samples share at the reference plus each part's median velocity in the performed piece.
Rendered dry, centred, unnormalised, twice: `raw` (level 0 dB, no tone shelf) and `consort` (the
consort's own `level_db` and `high_shelf`). Each note: BS.1770 loudness over the sustained window,
and its spectral centroid.

- `sampled_ranges`, `shared_keys`, `velocities`, `reference_velocity`, `passes`, `period_s`, `hold_s`
  -- the probe.
- per voice: `patch_offset_db` (raw, shared keys, reference velocity, vs the voices' mean),
  `shared_centroid_hz`, `consort_seat_db` (consort minus raw), `db_per_velocity`, the
  `register_curve` (key -> LUFS, centroid) and the `shared` grid (velocity -> key -> raw / consort
  LUFS); with `--human-mid`, `c6`: the part's notes, sounding seconds, median velocity and key, and
  the dB its velocity and its register put it above or below the shared-key reading.

## Records

- `recorder_quartet_unregulated.yaml` -- 2026-10-03, against FOUR_fugue4_C_6 (operator: *"the upper
  recorders still drown out the tenor and bass"*): the library patches, the soprano at -6 dB with its
  shelf. Shared sampled keys 72-79 (the consort COMPASSES share none: the great bass stops at 71, but
  its patch -- VCSL's bass recorder -- samples to 79). C_6 parts: +2.2 / +0.7 / -9.8 / -13.8 dB.
- `recorder_quartet.yaml` -- the same probe after the recorders were regulated to one 6 dB rise
  (`../regulation/vcsl_recorder_*.yaml`) and the seat and shelf deleted: +1.6 / -2.0 / -4.8 / -6.3 dB.
- `quadro.yaml` -- 2026-10-03, against FOUR_fugue4_Dm_3 (operator: *"comes over as cacophony"*), regulated
  recorder, VPO oboe and viola, Philharmonia cello; shared sampled keys 72-76. Dm_3 parts: soprano +0.6,
  oboe -1.3, VIOLA -11.6, cello +1.2 dB. Pitch: every instrument's median within +-6 cents of its declared
  Werckmeister pitch; vibrato 2-9 cents; noise share ~0 for all. Diagnosis only, no fix applied.

Each note also carries `cents` (from its declared pitch, the certificates' reader `recording_pitch.note_cents`),
`vibrato_cents` and `noise_share` (`publisher.note_features`). A part's dynamic is its median velocity, or for a
patch that reads CC1 (VPO, Philharmonia) its median CC1, the probe sending CC1 at the note's velocity; keyswitch
notes (outside the sampled range) are not counted.
