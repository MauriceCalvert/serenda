## 2026-07-17 (23:57) — Continuo texture: arpeggiated-quaver 3-voice surface

Built the continuo texture: a 3-voice render_surface texture (soprano lead + one subordinate RH
companion + a narrow root bass, all on one harpsichord), designed analysis-first, ear-approved.

- continuo_realize ACCOMPANY producer (surface_continuo.py) + continuo register layout (acc_voices
  1,2) + harpsichord3 ensemble + continuo genre YAML. No new render path -- rides render_surface,
  which already co-emits and co-spells all voices in one spell_and_emit.
- The RH companion (surface_companion.py) arpeggiates the chord as ASCENDING QUAVERS over each
  strong-beat slot -- the figure chosen by MINING the middle voice of 3-voice Baroque corpus
  textures (8th/16th currency, ~3 notes/bar, faster than the bass; keyboard idiom split scalar vs
  arpeggiated -- arpeggiated fits the chord-tone voicer; the scalar/passing-tone idiom is deferred).
  Voice-led hard-veto at source (L017) vs BOTH outer lines, strong-beat consonance only, bass-gated
  rest with hysteresis, natural chord tones only (never doubles the leading tone -- R014 fix).
- Root fixes during the build: (1) the stateless render_surface span seam left the companion's first
  note unvetoed -> placed-threading (render_surface + ACCOMPANY contract + periodic loop), mirroring
  the socket's placed field (#0122); (2) the arpeggio doubled the leading tone as natural -> false
  relations vs the melody's raised form; restricted the companion to natural chord tones.
- Refactored bass_line to share root_bass_pulses (A007).
- Ear-approved at 90 bpm (seed 1000, Am, 28 bars): 231 notes, 0 errors, 0 warnings. 23 targeted
  tests green; arioso/siciliano 2-voice surface path regression-clean. Design: continuo_realization.md.
