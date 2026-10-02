"""The MEASURED density relationship between Bach's two keyboard voices.

Measured on `corpus/canonical.db` (rebuilt 2026-08-02, chord column re-interpreted 2026-08-04)
for the harmonic grammar campaign, section 5.17, over 10,984 bars of two-actuator clavier
movements -- two independent readings plus an adversarial pass -- and re-derived independently
2026-08-05 over 242 movements / 14,095 two-voice bars, which reproduced all three shares
(0.6037 / 0.2636 / 0.1327 against 0.606 / 0.267 / 0.136). The adversary KILLED the reading's
"the bass sits higher when it is busy" (paired within-movement sign test p = 0.279) and CONFIRMED
the ratio, leaving it with the words *"that is a separate finding and deserves its own session"*.
This is that session.

**The one fact.** In a two-voice bar, which voice carries the more notes:

    upper busier  0.6056        lower busier  0.2673        equal  0.1360

against this engine's 0.404 / 0.342 / 0.254 BEFORE the 2026-08-05 change (12 seeds, 455
figuration bars, section 5.16), and 0.543 / 0.224 / 0.233 after it (section 5.24).
Bob named the inversion blind in all five of his 2026-08-05 reads -- *"the accompanying voice
out-moves the melody"* -- and it is section 8 #7. The fault was TWO things needing two different
levers, which is why both numbers live here; both are now built (section 5.24):

* the **equal** class was nearly twice Bach's, because the peer drew from a fixed 8th grid with
  no reference to the figure's rate, so a bar whose cell ran quarters got an accompaniment of
  equal or greater density. Bounding the grid by the figure's left it at 0.233 (blocked then on
  finding #0278); the peer rhythm is now a per-piece DRAW off the mined density population
  (`realizer.spun_peer.peer_onsets_in_bar`, peer_rhythm_grammar.md), retiring the fixed grid;
* the **upper : lower** ratio was 1.45 : 1 against his 2.27 : 1, because the carrier swap handed
  the figure between the hands in EQUAL turns (`device_isa._trade_specs`), and a symmetric
  exchange cannot produce an asymmetric texture. It now runs 2.42 : 1.

**The "equal" class is deliberately NOT a constant here, and that is a finding.** Measured per
movement over the 242 two-actuator movements with >= 16 two-voice bars (14,095 bars; dedup'd for
BWV 846/846a, 136 movements / 7,676 bars, every figure holds): pooled 0.1327, but per-piece median
0.0938 with p10 0.0000, p25 0.0334, p75 0.1505, p90 0.3199, sd 0.1548 -- and **overdispersion
X2/df = 2735.1 / 241 = 11.35** against the ~1 a single shared rate would give. The pooled 0.1327
is a mean no individual movement takes: a tenth of Bach's two-voice movements never interlock at
all and a tenth do it on a third of their bars. Writing it as a scalar would reproduce the corpus
mean and no individual prelude -- the failure that killed row A4's flagship, and the same shape
section 5.12 found for chromaticism and section 5.17's adversary for the register seat. It is a
PER-PIECE DRAW, and it is now BUILT that way: the peer's density is drawn per piece from the
mined population and its onsets fall on the metre's own weight profile
(`realizer.spun_peer.peer_onsets_in_bar`, `docs/Tier3_Design/peer_rhythm_grammar.md`), so the
equal class emerges on sparse-figure bars at the drawn rate rather than a fixed 8th grid.

These carry NORMATIVE force -- they are the target the two-voice figuration texture is authored
against -- so they live here rather than module-private (L002). They are a CORPUS FACT informing
an AUTHORED design, never a learned model.
"""

# Bach's upper-busy : lower-busy ratio, 0.6056 / 0.2673 (which voice has more onsets, over 242
# two-actuator movements of all genres). The carrier swap's soprano-led turn is ranked by it against
# its bass-led turn (`planner.device_schedule_owner.bass_led_bars`). It is N=2 clock data: the texture
# preset's `clock` REFERENCES it from here (prelude_voices.md RQ2) and restates nothing, and it is a
# different quantity from the turn ratio S0 measured for S2's N=3 clock (1.60, mean lone tenure).
TWO_VOICE_UPPER_LOWER_RATIO: float = 2.27

# The full marginal, kept whole so a sweep can be scored against all three classes at once
# rather than against whichever one a check happened to pick.
TWO_VOICE_BUSY_TARGET: dict[str, float] = {
    "upper": 0.6056,
    "lower": 0.2673,
    "equal": 0.1360,
}

# The carrier-swap coprimality seed. `planner.device_schedule_owner.bass_led_bars` PREFERS a role period coprime
# to this, so the (planned root, led role, bar index) triple does not recur in phase: section
# 5.18 measured 100% of 85 verbatim bar pairs sharing (root, role, bar mod 4) when the swap's
# role period and the peer's shape cycle were BOTH 4. The asymmetric swap period broke that lock
# and coprimality keeps it broken (13 of 65, section 5.24). It was ALSO the peer's shape-cycle
# length, until the peer rhythm became a per-bar draw with no cycle (peer_rhythm_grammar.md);
# the value survives ONLY as this coprimality seed, and 7 -- prime, coprime to every role period
# the swap produces -- still serves. It lives beside the swap ratio, its one reader's neighbour.
CARRIER_SWAP_COPRIME_BARS: int = 7

# Which voice survives a SINGLE-LINE bar -- the share of two-voice prelude movements that let the
# LOWER line carry an unaccompanied passage at all (`D.solo`'s carrier, finding #0359).
#
# Measured 2026-09-05 over the mined preludes slice (`data/mined/preludes/provenance.json`, 96
# movements) with the A007 instrument -- `analysis.io.canonical_reader.load_movement` +
# `analysis.piece.piece_recurrence.bar_streams` -- streams ranked by median pitch, a single-line
# bar being one where exactly one stream sounds. Of the 35 movements with exactly two actuators,
# 21 carry at least one single-line bar and 4 of those let the lower voice take one.
#
# **This is a MOVEMENT share, and that distinction is the measurement.** The per-BAR share is not
# a stable quantity: it reads 12.8% (19/149) over movements with exactly two actuators and 30.1%
# (56/186) over movements that merely never exceed two concurrent streams, because ONE movement
# contributes 37 lower single-line bars and flips it. The MOVEMENT share barely moves across the
# same two selections -- 19.0% (4/21) and 22.7% (5/22) -- because the behaviour is bimodal: a
# movement that gives the lower voice a solo gives it nearly all of them (0/37, 0/9, 1/8) and the
# other seventeen never do it once. Drawing per bar at a pooled bar rate would scatter what the
# corpus concentrates, and reproduce no individual prelude -- the failure this file's header
# records for the "equal" class, for chromaticism (section 5.12) and for the register seat
# (section 5.17's adversary). So it is ONE draw per piece, at this rate.
#
# Finding #0359 published 18.8% (28/149) for the bar share; that reading is NOT reproducible from
# this slice by either two-voice selection (it reports 51 two-voice movements where the slice
# holds 35 with two actuators and 36 never exceeding two concurrent streams). The movement-level
# conclusion is unaffected -- 18.8% sits inside the same band the two bar-share readings straddle,
# and all three cluster near a fifth -- but the number the draw takes is the movement share.
SOLO_LOWER_VOICE_PIECE_SHARE: float = 0.19

# Admission floor for the DENSITY population: a movement must sound BOTH voices together in at
# least this many bars for its per-piece onset ratio to be a rate rather than an accident. It
# is the engine's own minimum piece length (`cell_bar_shapes.MIN_CELL_BARS`). The restatement mine and its
# loader hold a movement to the same floor in consecutive bar pairs (peer_rhythm_grammar.md S7).
MIN_TWO_VOICE_BARS: int = 8
