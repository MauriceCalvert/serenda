Right. There's no single "sounds_nice" function in the literature, but there are well-established computable components that, combined, get you most of the way. The research clusters into three tiers, from most concrete/implementable to most speculative.

**Tier 1: Hard rules (binary pass/fail, well-defined)**

These come from centuries of codified counterpoint pedagogy (Fux onwards) and are already implemented in tools like music21's `VoiceLeadingQuartet`. Each is a straightforward pairwise check on consecutive note-pairs between voice-pairs:

No parallel perfect fifths or octaves (same interval, same direction). No hidden/direct fifths or octaves (both voices move to a perfect interval in the same direction, upper voice by leap). Leading tone must resolve up by step. Chordal seventh must resolve down by step. No voice crossing or voice overlap. No augmented melodic intervals. Keep voices within range (soprano roughly C4–G5, bass roughly E2–D4, etc.). No unisons on weak beats in inner voices.

These are cheap boolean checks. Counting violations gives you a penalty score. McIntyre's 1994 "Bach in a Box" paper used exactly this approach as a GA fitness function for four-part baroque harmony and got passable results.

**Tier 2: Soft preferences (continuous scoring, grounded in perception)**

This is where Huron's work is the gold standard. His 2001 paper "Tone and Voice" (which won the Society for Music Theory's Outstanding Publication Award) derives voice-leading rules from auditory scene analysis — how the ear parses polyphonic streams. The core idea is that the brain rewards itself for successfully parsing auditory scenes, and the evoked pleasure is proportional to the scene's complexity. His principles boil down to computable preferences:

*Pitch proximity*: prefer small melodic intervals (penalise by interval size in semitones, roughly linearly). *Pitch co-modulation avoidance*: voices moving in parallel, especially by the same interval, fuse perceptually — penalise similar motion proportional to interval similarity. *Onset synchrony*: simultaneous attacks promote fusion; offsetting attacks promotes independence. For baroque this is mostly handled by different rhythmic species. *Tonal fusion avoidance*: in Bach's polyphonic writing, tonally fused intervals (unisons, octaves, perfect fifths) are avoided in proportion to the strength with which each interval promotes fusion — unisons less frequent than octaves, octaves less frequent than fifths. You can score harmonic intervals by fusion strength (inverse of desirability for polyphony). *Pitch range*: voices near the limits of their range score lower.

Each of these produces a continuous penalty you can sum across all voice-pairs and all beat positions.

**Temperley's Bayesian approach** adds another computable dimension: the probability of each note given the established key and the preceding notes. His "Music and Probability" (2007) provides actual code and trained parameters. The model infers the key of a note pattern and judges its probability, providing a model of expectation — how likely each note is given what came before. Cross-entropy against a trained model of baroque melody gives you a continuous "how surprising is this?" score. Too surprising = wrong notes. Too predictable = boring. You want the middle ground.

**Harmonic rhythm and progression quality**: Tymoczko's "A Geometry of Music" (2011) formalises the idea that good common-practice harmony uses short voice-leading distances between chords. You can compute the total semitone displacement between successive chord voicings — lower is generally better in this style.

**Tier 3: Aggregate/distributional metrics (reference-based)**

These compare your generated material to a reference corpus statistically:

*Pitch-class distribution KL divergence*: how closely does your piece's distribution of pitch classes (relative to the key) match that of, say, Bach chorales or Haydn sonatas? Krumhansl's key profiles give you the target distribution. *Interval distribution*: compare your melodic interval histogram against corpus statistics. *Rhythmic regularity*: compare the distribution of note durations and metric positions. *Phrase length distribution*: do your phrases fall in the 4–8 bar range typical of classical/baroque phrasing?

**Practical recommendation for your situation**

Given that Bravi operates at the cell/phrase level and you're assembling material into N-bar segments, I'd suggest a weighted sum of:

1. **Hard penalty count** (parallel 5ths/8ves, voice crossing, bad resolutions) — each violation gets a large negative weight. These are dealbreakers.
2. **Voice-leading smoothness** — sum of absolute melodic intervals across all voices, normalised by number of notes. Lower is better (Huron's pitch proximity).
3. **Harmonic interval quality** — score each simultaneous interval by consonance (imperfect consonances > perfect consonances > dissonances for this style), weighted by metric position (dissonances must be on weak beats and properly prepared/resolved).
4. **Key-profile correlation** — Pearson correlation of your pitch-class histogram against Krumhansl's major/minor profiles. This is dirt-cheap to compute.
5. **Melodic expectation** — cross-entropy from a simple Markov model of scale-degree transitions, trained on your existing corpus. This catches "wrong-sounding" notes that don't violate any single rule but just don't fit.
6. **Variety/repetition balance** — something like compression ratio (Normalised Compression Distance, used by several GA papers) to check that material is neither random noise nor endless repetition.

Items 1–4 are straightforward to implement, well-grounded, and together cover most of what a trained musician means by "sounds nice" at the pedagogical level. Items 5–6 add refinement. None requires a neural network — they're all classical signal-processing or counting operations on MIDI data.

The key references if you want to dig deeper: Huron's "Voice Leading: The Science behind a Musical Art" (MIT Press, 2016) for the perceptual grounding; Temperley's "Music and Probability" (MIT Press, 2007) for the Bayesian expectation models; and McIntyre's "Bach in a Box" (1994) for a worked example of a GA fitness function doing exactly this for four-part baroque harmony.