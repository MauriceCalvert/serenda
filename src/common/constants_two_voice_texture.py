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
  equal or greater density (`figuration_spun_peer.peer_onsets_in_bar`). Bounding the grid by the
  figure's leaves it at 0.233 -- the residual is blocked on finding #0278, not on this file;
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
PER-PIECE DRAW, and it is not built: see `figuration_spun_peer.peer_onsets_in_bar` for the
capability gap that blocks it.

These carry NORMATIVE force -- they are the target the two-voice figuration texture is authored
against -- so they live here rather than module-private (L002). They are a CORPUS FACT informing
an AUTHORED design, never a learned model.
"""

# Bach's upper-busy : lower-busy ratio, 0.6056 / 0.2673. The carrier swap's soprano-led turn is
# this many times longer than its bass-led turn, which is the only lever the engine has on the
# ratio: every other spun span runs soprano-led throughout.
TWO_VOICE_UPPER_LOWER_RATIO: float = 2.27

# The full marginal, kept whole so a sweep can be scored against all three classes at once
# rather than against whichever one a check happened to pick.
TWO_VOICE_BUSY_TARGET: dict[str, float] = {
    "upper": 0.6056,
    "lower": 0.2673,
    "equal": 0.1360,
}

# How many bars the peer's rhythm-shape schedule runs before it repeats
# (`figuration_spun_peer._PEER_SHAPE_CYCLE`). It lives HERE, beside the swap ratio, because the
# two numbers are only meaningful against each other: section 5.18 measured that 100% of this
# engine's 85 verbatim bar pairs shared (planned root, led role, bar index mod 4) -- every
# distance a multiple of 4, ZERO residue -- because the shape cycle was 4 long and the carrier
# swap's role period was ALSO 4. With the swap asymmetric it is 13 of 65 (section 5.24). Two periods that share a factor lock; two that are coprime do
# not. Naming them in one file is what lets `device_isa._bass_led_bars` PREFER a role period
# coprime to the schedule rather than leave the coincidence to be re-discovered in the notes.
PEER_RHYTHM_CYCLE_BARS: int = 7
