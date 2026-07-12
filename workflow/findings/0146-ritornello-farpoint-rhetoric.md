---
id: 0146
slug: ritornello-farpoint-rhetoric
severity: low
disposition: implemented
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

## Resolution

Took the bounded thin (not a restructure): `render_far.station_bar` now renders
each B7 station as a SUSTAINED HARMONIC PILLAR instead of the one-beat
quarter-note canon. Both hands hold the station triad in re-struck halves (the
engine's sustain idiom; VALID_DURATIONS caps at a half, L006), and the upper
voice settles fifth -> third rather than unfolding the triad UPWARD. The former
root -> third -> fifth climb over a lagging quarter-note answer read in two
voices as a thin *arrival* landing just before B7's four-bar dominant pedal;
held as a pillar it reads as a bar-long harmonic freeze (the witness's
orchestral station is a sustained chord), so the following bariolage pedal
prepares the cadence rather than trailing a false arrival.

Verified on `--genre bwv1054 --home-key G --seed 42`: B7 opens (bars 88-89) with
two pillar bars (RH C#5->A#4 / D5->C#5, all halves; LH F#3 / B2 re-struck)
before the bariolage pedal at bars 90+. Falsifiable tests in
`tests/ritornello_farpoint_test.py` (E004/E007): the pillar predicate accepts
the new station and rejects the old ascending quarter-note arrival fixture;
plus a no-sub-half-strike check and a determinism (A005) check. Render is
byte-deterministic; lawcheck clean.

Scope NOT addressed (deliberate, per the finding): the paragraph ORDER is
untouched -- tonic-among-stations still precedes the pedal. The perceptual thin
is the sanctioned bounded fix; a true reorder (open B7 on the dominant station)
remains the follow-up if the ear still hears inversion after this. Landed on
branch `s/ritornello-close` (uncommitted pending operator audition + approval).
