---
id: 0146
slug: ritornello-farpoint-rhetoric
severity: low
disposition: open
scope: ritornello
rules: [E003]
blocked_by: []
---

# B7 far-point paragraph: arrival-then-pedal ordering reads inverted

Repro: `--genre bwv1054 --home-key G --seed 42`, bars 88-99 (B7).

Bob (2026-07-08, inside ranked problem 1): the far-key arrival lands weak and
thin, FOLLOWED by four bars of dominant pedal -- "dominant preparation after
the arrival it should prepare" -- then the dim7 grind and the gate. The
degree-6 close-anchor bug that made the far-key PAC land on a sixth was fixed
in-session (`render_epilog._close_tonic`); what remains is the paragraph
ORDER: station bars (tonic among them) precede the 4-bar pedal, which is the
witness's own layout (stations -> pedal -> dim7 plateau -> cadence -> gate,
bwv1054_grammar.md S6), but in two voices the stations read as an arrival
rather than bar-long harmonic pillars.

Audition-gated: if the operator's ear agrees with Bob, the bounded fix is to
thin the station bars (halve their attack density so they read as freeze, not
arrival) and/or open B7 directly on the dominant station. Do not restructure
before the ear rules.
