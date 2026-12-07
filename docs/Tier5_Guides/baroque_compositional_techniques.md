> **Status (2026-12): historical record, written in early 2026.** The
> musical techniques below are reference. Its statements about "your
> system" describe the engine of that time and are no longer true: the
> Viterbi solver it names was removed; suspensions are live (the episode
> solver's suspension license, `suspension_reward` in
> `data/episode/solver_config.yaml`, the `spun_suspension` figure family
> and the cadence suspension tells); the parallel-sixth episode texture is
> live as the `spun_parallel` family; and the engine writes non-imitative
> textures (dances, solo lines, sectional and ground forms). The
> composer's guide (`composition_guide.html`, sections 12, 17 and 18)
> describes what the engine does now.

Three families, roughly in order of impact on what you're hearing now.

---

## 1. Sequence types — you only know one

You know the stepwise sequence (descend by a diatonic 2nd each bar). Baroque music has three main types:

**Circle of fifths** — the bass descends by a fifth (or rises by a fourth) each bar: I → IV → vii° → iii → vi → ii → V → I. This is probably the most common episode pattern in Bach's inventions. It moves faster harmonically than the stepwise sequence and creates a strong sense of inevitability. The fragment in each voice typically forms parallel tenths or sixths with the other voice.

**Ascending 5-6 sequence** — bass rises by a second each bar, but with alternating 5-3 and 6-3 chords above it (the "5-6 motion"). This avoids parallel fifths on the ascent and produces a rising, energising effect. Often used to build toward a climax before the final cadence.

**Descending thirds sequence** — less common, creates a more lyrical, floating quality. Falls by a third each bar, usually with a passing chord filling the gap.

Each type has a characteristic harmonic rhythm and a characteristic relationship between voices. You cannot choose the sequence type after the fact — it determines what the fragment looks like.

---

## 2. Suspensions — entirely absent from your system

This is the single largest missing piece. A suspension is what baroque counterpoint sounds like at the local level.

The mechanism: a voice holds a note from a consonant beat into the next strong beat where it becomes dissonant (a 7th or a 4th against the bass), then resolves down by one step. The resolution is mandatory and by step. The preparation (the consonant note before the suspension) is also required.

The two standard types:
- **7-6 suspension**: the upper voice sustains a note that forms a 7th against the bass, resolves down to a 6th. Bass moves on the following beat.
- **4-3 suspension**: the upper voice holds a 4th above the bass, resolves to a 3rd. Common at cadences (the 4-3 over a dominant creates enormous tension before the resolution to the tonic).

What you hear without suspensions: voices moving in parallel, smooth but flat. What you hear with them: each strong beat has a "lean" and a "release" — exactly Principle 1 operating at the beat level. The suspension is the primary engine of tension and release in baroque counterpoint. A Viterbi cost function that rewards suspension preparation and penalises its absence would transform the texture immediately.

---

## 3. Parallel 6ths and 10ths — the simplest episode texture

In many Bach episodes, the two voices simply move in parallel 6ths or parallel 10ths, both playing the same rhythmic pattern. This is not a fault — it is idiomatic episode texture. The sequential transposition means the parallel motion cycles through different harmonies even though the interval is fixed.

This is acoustically very different from imitative dialogue (where one voice follows the other). Parallel motion blends the voices; imitative motion separates them. A complete invention typically uses both, in different episodes, for contrast.

Your current system only generates imitative texture. Parallel-6ths texture is architecturally simpler: one voice is derived from the other by a constant diatonic interval of a 6th or 10th at every note. No leader/follower offset, no gap-fill, no consonance check — the interval is correct by construction if chosen from the right scale position.

---

## 4. Compound melody — implies more voices than exist

In a two-voice invention, each voice often implies two harmonic layers by jumping between registers. A line that goes G4–C5–E4–A4–C4–F4 is heard as two implied voices: one in the upper register (G, C, A) and one in the lower (E, C, F). Bach uses this systematically in his solo violin and cello works, and more subtly in the inventions.

This matters for your generator because: if a single voice is heard as implying two voices, then two written voices can imply four — which is the harmonic completeness of a keyboard texture. This is why inventions sound "full" despite having only two lines. Your current voices move independently but do not exploit compound melody — each is generated as a single strand.

---

## 5. Harmonic rhythm as a compositional parameter

Harmonic rhythm — how often the chord changes — is not a consequence of note choice; it is a design parameter that varies by section. In a baroque invention:

- **Subject entries**: one chord per bar or slower (stable, establishing)
- **Development episodes**: one chord per bar (sequential motion)
- **Pre-cadential bars**: acceleration — two chords per bar, then four in the penultimate bar
- **Cadential bar**: the cadence formula itself

Your system has cadential acceleration (HRL-4). But the cadential acceleration is the end of a process that should begin at the episodic level — the episode doesn't just travel between keys, it progressively densifies the harmonic rhythm as it approaches the cadence. A seven-bar episode that maintains one chord per bar throughout and then lands on a cadence template has skipped the build.

---

The immediate practical priorities, in order:

1. **Sequential episodes using one repeated fragment** — fixes the aimlessness you described
2. **Suspension costs in Viterbi** — fixes the flatness of the voice-leading texture
3. **Parallel-6ths episode type** — gives variety between episodes
4. **Harmonic rhythm acceleration within episodes** — gives episodes a sense of arrival