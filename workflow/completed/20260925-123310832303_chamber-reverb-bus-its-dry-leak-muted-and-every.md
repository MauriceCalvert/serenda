## 2026-09-25 (12:33) — Chamber reverb bus: its dry leak muted, and every render refuses a leaking bus

Found while measuring the organ room, ruled "fix" by the operator. The chamber bus (reverb_bus.rpp, St Margaret's, every non-organ consort) was saved on 2026-07-09 with ReaVerb Dry at 0 dB, so every chamber render since carried a copy of each voice one pre-delay (31 ms) late at the send's own level: -12.4 dB at send 0.25.

ReaVerb's wet and dry are the 2nd and 3rd f32 of its 40 parameter bytes (measured by render: chamber 0.2512/1.0 leaked, organ 1.0/0.0 did not). publisher.reverb_ir gains reaverb_gains / with_reaverb_gains (every other byte kept, read back and compared), and render_bus_text now refuses a bus whose Dry is not -inf or whose Wet is. The chamber bus is Wet -12 dB, Dry -inf. Reject fixtures: a leaking bus, a wet-less bus.

Measured after: the chamber's strongest copy of a note is now the IR's own faint direct sound, 58 ms late at -22.6 dB; total wet -13.9 dB (predicted -13.7). Its late tail fell 1.2 dB too (-14.1 -> -15.3; I had predicted no change -- the leaked copy carried each note's release into the late window), so the organ room, calibrated against the leaky chamber, now sits 1.2 dB wetter in the tail. Kept: he approved the organ room at that level by ear. reverb_setup.md records both. Render: 008_Pour_Albane_chamber_room_fixed.flac.
