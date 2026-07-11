## 2026-07-11 (17:36) — rameau_musette (La Pastourelle) — gated drone-bass idiom (ear-approved)

Built Rameau opening archetype A3 -- La Pastourelle, a pastoral musette dance-air
over a FIXED tonic DRONE -- as data/genres/rameau_musette.yaml on the periodic gait
renderer. Ear-approved (seed 1001, E major, mechanical .mid).

Gated bass_drone idiom: when set, the gait bass emits a SINGLE FIXED pitch = the home
key's tonic (a bagpipe drone held under the whole span), re-struck on each strong beat,
instead of the consonant chord-tone-per-beat gait bass. The melody's harmony floats over
the unchanging drone. No checker edit: the fixed drone is auto-exempt from R015 strong-beat
dissonance via the existing _is_pedal_at pedal detector, and whitelisted in the repetition
gate. Threaded like figure_trading: bass_drone on ResolvedBrief <- genre YAML <-
brief_resolver; periodic model sets FigurationSpec.drone_pitch (home tonic in the bass
register); gait_renderer_gait_span._lay_bass_bar emits it on drone bars. drone_pitch None
(default) => every existing periodic genre byte-identical.

VERIFY: minuet + fantaisie_cantabile 0-diff vs master's code (independently, drone OFF);
tests/gait_drone_test.py 4 passed (pedal-across-span + guard-both-ways); validate OK
(147 findings); lawcheck clean. rameau_musette E/1001 = 16 bars, 83 notes, 0 errors
(the pedal exemption holds under the modulation -- e.g. a strong-beat tritone over the drone).

BOB (perceptual): a gentle E-major 3/4 pastoral -- a singable stepwise tune floating over a
fixed E drone (the bagpipe ground), non-functional harmony BY DESIGN (the musette topic),
cadences punctuating the phrases. Ear-approved.
CHAZ (architectural): gated opt-in, byte-identical off; reuses the existing pedal detector +
whitelist (A007, no checker edit); determinism (A005) intact; threading mirrors figure_trading;
falsifiable test ships.
