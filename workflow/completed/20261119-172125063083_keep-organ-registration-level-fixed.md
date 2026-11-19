## 2026-11-19 (17:21) — Keep organ registration level fixed

Fixed-registration organ voices use ordinary articulation without role overlays. The renderer strips role CC7 on legacy performances and bypasses per-note calibration lanes for this mix. Other calibrated instruments apply role gain once, on the voice bus. Initial duck depths are 1 dB for harpsichord and lute stop and 4 dB for piano. Existing wind and string depths are retained pending their own auditions.

The two existing Duetto performances were rerendered for regression verification with the exact same MIDI. The six fixed projects have unity masters, no dynamic-gain envelope and no calibration lanes. In bars 3–4, raw mix levels changed from -26.99 to -20.50 LUFS at 93 BPM and from -22.64 to -20.11 LUFS at 46 BPM. These level increases reflect the removed cuts. The renders were at common gain. 143 targeted tests passed.
