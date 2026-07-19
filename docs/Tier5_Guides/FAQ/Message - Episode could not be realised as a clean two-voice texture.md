```
ERROR episode.render_repetition_solve: Episode bar 23: could not be realised as
a clean two-voice texture. No rhythmic transform of the subject -- even with the
follower's structural tones free to move a full diatonic octave -- could seat the
follower against the pinned leader without a parallel-perfect or an unprepared
strong-beat dissonance. Root cause: the subject fragment developed at this bar is
not two-voice-developable against its own leader at this register; fix at source
(subject generation / register seat), not in the episode renderer. The follower
was rendered as a leader-shadowing organum line so the piece still renders for
audition (D015); any residual parallel is reported separately by the checker
(#0069/#0054).
```

---

**Q. What is this?**
It's the episode renderer telling you that bar 23 could not be written as two independent voices. One line prints per degraded bar.

**Q. "Clean two-voice texture" — meaning?**
Two lines (an upper "leader" and a lower "follower") that sound independent and obey the counterpoint rules. "Not clean" means the renderer couldn't keep them independent here without breaking a rule.

**Q. "No rhythmic transform … even with the follower's structural tones free to move a full diatonic octave" — what was tried?**
The renderer didn't give up on the first attempt. It tried each rhythmic variant of the subject, and it let the follower's anchor notes slide up or down by as much as a whole octave to find a fit. Every one of those attempts still broke a rule. So this isn't "it didn't try hard enough" — the options were genuinely exhausted.

**Q. "Seat the follower against the pinned leader"?**
The leader line is fixed first ("pinned"). "Seating the follower" is placing the second voice underneath it. The complaint is that no placement of the second voice worked.

**Q. "Parallel-perfect or unprepared strong-beat dissonance" — the two things it couldn't avoid?**
- *Parallel-perfect*: both voices moving in lockstep an octave (or fifth) apart — they briefly collapse into sounding like one voice, which is what you'll hear at bar 23.
- *Unprepared strong-beat dissonance*: a harsh clash landing on a strong beat without being eased in — a jarring bump.

Every candidate placement forced one or the other.

**Q. The "Root cause" line — what's it actually telling me?**
That the problem is *not* in the renderer. The subject (the little theme) simply cannot be developed against a copy of itself at this pitch height. The renderer is downstream; it can only place notes, not redesign the theme.

**Q. So "fix at source (subject generation / register seat)" — where do I look?**
Upstream, at either (1) how the subject is generated, or (2) the register it's placed in. The message names those two so the next fix goes to the real cause instead of patching the renderer. That's the whole point of making it loud and explained.

**Q. If it failed, why did I still get audio?**
Because a hard crash gives you nothing to listen to. Instead the follower was rendered as **organum** — a shadow line tracking the leader's shape — so the piece still plays and you can audition it. That fallback is *why* the parallel exists; it's honest, not hidden.

**Q. "Residual parallel reported separately by the checker (#0069/#0054)"?**
The renderer flags *why* the bar degraded (this ERROR); the checker separately flags the *audible consequence* (the parallel octave) as its own counted error. Two different jobs — the checker stays the single authority on what's actually wrong in the notes. The tags are the internal issue references.

**Q. Bottom line — what do I do with it?**
Treat it as a pointer, not a patch site: a degraded bar means that subject can't develop cleanly here, so the fix belongs upstream (regenerate/reshape the subject, or re-seat its register), and the renderer stops pretending everything was fine.