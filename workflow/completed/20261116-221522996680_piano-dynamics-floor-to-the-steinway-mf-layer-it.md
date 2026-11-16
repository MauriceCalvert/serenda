## 2026-11-16 (22:15) — piano dynamics floor to the Steinway mf layer (it played pp, heard as a harp)

Operator heard the first piano render of published 005 as "more like a harp". Measured: 97% of its notes struck the
VCSL Steinway B's pp layer (velocity layers 0-65 / 66-99 / 100-127). Cause: apply_dynamics shapes each note about its
nominal velocity clamped into the profile window, and the mechanical .mid writes 58; the piano's floor of 40 left
58 standing (the harpsichord's 62 lifts it). Fix, data only, to the measurement: data/humanisation/instruments/piano.yaml
velocity_min 40 -> 66 (the mf layer floor), as the harpsichord window is calibrated to its samples; humanisation.md
updated. Re-render: 100% mf layer at 0.4 (66-87), intensity 1.0 reaches f on 4% (66-110); pitches identical, program 0.
Re-delivered to d:\downloads\serenda\invention_D_2_piano\ over the old files. Not changed: note lengths (median
gate 0.84, damped with no pedal), the second candidate cause if the timbre is still plucked.
