## 2026-11-23 (12:03) — Start browser sample envelopes muted

AudioBufferSourceNode can start on the sample frame immediately before the envelope event, briefly exposing the GainNode default of unity. Starting every note muted removed the recorded violin transient. Chromium replayed the seed-1000 violin fantasia at -23 LUFS (0.041 LU from REAPER) and both replay controls stayed within 0.05 LU.
