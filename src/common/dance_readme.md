Verdict: here's the generation-side companion. The key shift from the tempo table is that the identity lives in three columns that tempo can't touch — **metre** (the beat feel), **upbeat** (`\partial`, the anacrusis), and the **rhythmic fingerprint**. I've given the LilyPond `\time` and `\partial` directly so it plugs straight into emission, and written every rhythm in words + duration codes (4=crotchet, 8=quaver, 16=semiquaver, `.`=dotted) since you can't read staff notation.

| Dance | `\time` | Upbeat `\partial` | Rhythmic fingerprint & accent tell |
|---|---|---|---|
| Sarabande | 3/4 | none | Beat 1 short, **beat 2 held/stressed** (`4 2` or `4 4. 8`). The beat-2 weight *is* the dance. |
| Siciliano | 6/8 | none | Lilting "long-short" rock: dotted quaver + semiquaver + quaver (`8. 16 8`). Pastoral, usually minor. |
| Loure | 6/4 | `4` (one beat) | Slow heavy gigue; dotted figures (`4. 8 4`). Dignified, broad. |
| Allemande | 4/4 | `16` (one short note) | Near-continuous running semiquavers (`16 16 16 16…`). Serious; opens the suite. |
| Chaconne | 3/4 | none | Stately variations over a repeating **chord progression** (4- or 8-bar unit); often beat-2 stress like the sarabande. |
| Passacaglia | 3/4 | none | Variations over a repeating **bass line** (4- or 8-bar ground). The near-twin of chaconne. |
| Courante (Fr) | 3/2 | `4` | Metre **flickers 3/2 ↔ 6/4** (hemiola), especially at cadences (`2 2 2` vs `2. 2.`). Noble, ambiguous. |
| Minuet | 3/4 | none (or `4`) | Even, balanced 4-bar phrases; one-in-a-bar lilt; plain crotchet gait. Courtly. |
| Polonaise | 3/4 | none | Triple with displaced accent; phrases **cadence on beat 3** (weak ending). Classic cell `8 16 16 8 8` crystallised later — baroque ones are plainer. |
| Gavotte | 4/4 (or 2/2) | `2` (**half-bar**) | Starts mid-bar, phrases begin/end on the half-bar. The half-bar upbeat is the unmistakable tell. Cheerful. |
| Forlane | 6/4 | `4` | Festive dotted figures (`4. 8 4`); Venetian, gigue-adjacent but lighter. |
| Bourrée | 2/2 | `4` (**one beat**) | Single-beat kick-off then driving even quavers. Told from gavotte purely by the *shorter* upbeat. |
| Passepied | 3/8 | `8` | A quick light minuet; sprightly running quavers. Breton. |
| Rigaudon | 2/2 (or 4/4) | `4` | Vigorous rustic; even drive, close cousin of the bourrée. |
| Hornpipe | 3/2 | varies | Robust, dotted, with hemiola (`2. 4 2` feels). English; baroque hornpipe is triple, not the later duple sailor's tune. |
| Corrente (It) | 3/4 (or 3/8) | `4` (or `8`) | Plain running quavers, fast and straightforward — the opposite of its French namesake. |
| Gigue | 6/8 (or 12/8) | `8` | Skipping compound lilt (`8. 16 8` or `4 8`), frequently **fugal** — voices enter in imitation. Closes the suite. |

Three things to weigh before you code this:

**The metre column is the bridge back to your tempo function.** Recall the earlier gotcha — `planner.tempo.derive_tempo_bpm` assumes bpm is referenced to the quarter note. This table tells you when that's false: anything compound (siciliano, gigue, forlane, loure, passepied) beats on the *dotted* quarter, and the alla-breve dances (bourrée, rigaudon, gavotte in cut time) beat on the half. So this `\time` value is exactly what drives the bpm→quarter-note conversion you need before calling the tempo map. The two tables interlock through metre.

**Gavotte vs bourrée is entirely the `\partial`.** Both are brisk duple. If your generator doesn't emit a distinct anacrusis (`\partial 2` vs `\partial 4`), they're indistinguishable on the page regardless of what else you do. The upbeat isn't decoration here — it's the discriminator.

**Chaconne and passacaglia need a structural generator, not a rhythmic one.** Their identity is "fixed repeating unit + variations on top", which is a *form* constraint, not a rhythmic cell. They sit awkwardly in a rhythm table — you'd generate them by fixing a ground (harmony or bass) and varying the upper voices over it, closer to how you'd handle a theme-and-variations than a dance.

The clean way to hold this is one record per dance carrying `time`, `partial`, `beat_unit` (for the tempo conversion), and a small list of candidate rhythmic cells (or better, a generator?). 