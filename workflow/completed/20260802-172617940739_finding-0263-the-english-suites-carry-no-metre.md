## 2026-08-02 (17:26) — Finding 0263: the English Suites carry no metre

FINDING 0263: 25 of 48 English Suite movements carry no metre.

Analysis of the 2026-08-02 canonical rebuild (certify GREEN, 0 violations). The
build is correct and usable; this is the one gap worth acting on.

WHAT: BWV 806/807/808/809/810/811 have 25 of their 48 movements unbarred, all with
metre_authority = none (the source MIDI states no time signature, so quantise_rebar
withholds bar/beat rather than defaulting to 4/4). Plus BWV 1025 ordinals 3 and 5.
All 27 are 2-actuator keyboard music and all carry a catalogue genre already --
5 allemandes, 5 courantes, 4 gigues, 4 bourrees, 3 gavottes, a passepied, an entree,
a sarabande, two doubles.

WHY IT MATTERS: unbarred means no tKeyArea, no tCadence, no tSection and no
bar-anchored digest, so --genre allemande cannot see five allemandes sitting in the
DB. Of the 92 unbarred preferred movements, 51 are in the composable 2-4 actuator
slice and 27 of those are these suites; the other 24 are Passion and cantata
recitatives that cost this project nothing.

TWO THINGS THAT STOP IT BEING TRIVIAL, both recorded in the finding:
* catalogue-supplied metre currently fails on 8 of 22 movements (36%) against 0.7%
  for MIDI-supplied, so additions need verifying per movement after the rebuild;
* the dance name does not determine the metre and neither do the barred siblings --
  BWV 808/6 Gavotte I is encoded 12/8, BWV 811/8 Gigue 12/16, BWV 810/7 Gigue 3/8.
  Whether those are CORRECT is a separate question; either way they are not
  templates.

The verification gate is bar-anchored self-similarity: a binary dance repeats
material at bar multiples, so piece_digest must report a non-empty RECURRENCE
section. A wrong bar length misaligns the signatures and recurrence collapses --
that check discriminates a right metre from a merely usable one, and needs no score.

A CORRECTION RECORDED IN THE FINDING: an earlier read of this build criticised
#0227's refusal message for pointing repairs at the catalogue when catalogue metre
fails 36% of the time. Wrong for this population and withdrawn -- the 36% is over
the 22 movements that already use it, and for the 138 metre_authority = none
movements the catalogue is the ONLY source.

ALSO ANALYSED AND DELIBERATELY NOT FILED: theme extraction reaches only 73% of
movements, but the hole is UNIFORM across actuator counts (73.0% at 2-4, 73.1% at
5+, 71.4% at 1), so it biases no slice -- an algorithm limit, not a data gap. The 7
junk-excluded works are percussion-carrying cantatas, designed and reported by
certify. The 13 C.P.E./W.F. Bach movements need filtering (vMovement.composer
exists), not fixing. durationDoubt at 26.8% is the ruled D10 deviation. One loose
end left unexplained: 85 preferred movements have no mined cells, only 14 of them
unbarred, spread evenly across actuator counts.
