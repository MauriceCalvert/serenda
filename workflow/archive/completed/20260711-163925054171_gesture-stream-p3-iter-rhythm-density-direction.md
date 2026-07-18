## 2026-07-11 (16:39) — Gesture-stream P3 iter: rhythm-density DIRECTION + live repeat (finding #118)

Operator audition verdict on the first P3 probe: "right idea, fix weaknesses first" -- first lever =
rhythm density (the start-stop). On s/gesture-stream-d3.

WHAT:
1. RHYTHM-plane DIRECTION (the requested fix): deploy now biases BOTH planes, each on its own axis --
   tonal on pitch (up/down), rhythm on DENSITY (busy {run} vs sparse {sustain}, middle verbs neutral).
   The model derives a per-bar density need from the arch HEIGHT (busy near the climax, sparse at the
   ends). This replaces the mechanical (bar mod k) run/other/sustain rotation with a density SHAPE.
   deploy needs is now {voice: {plane: [need]}}; _pick generalised to a per-plane (forward, backward) axis.
2. LIVE `repeat` (coupled fix): the density made the flat-apex `repeat` bars busy, turning them into
   repeated-note STUTTERS (the ear's other flagged weakness). Re-realised `repeat` as a broken third<->
   fifth reiteration (still static, no net direction) instead of identical notes.

RESULT (compose --genre gesture_stream --home-key C --seed 42): 32 bars, 422 notes, 0 errors. Single-note
bars 14 -> 4 (only the calm ends 1/4/28/32); busy bars now cluster around the climax (8,11,13,16,19,23,26)
-- a density arc, not a per-bar rotation. STUTTER bars 6 -> 0. lawcheck clean; 27 gesture tests (added
rhythm-density + live-repeat fixtures). Re-rendered D:\Downloads\gesture_stream\ (harpsichord).

STILL OPEN (not this pass): the bass is still a held/pulsed root (active bass = CONVERSATION, P4); the
mid-arch is dense broken-chord reiteration (could read busy-but-samey). Ear-gated -- awaiting verdict.
