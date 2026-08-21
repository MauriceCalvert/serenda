```
AssertionError: Episode bar 17 (rep 2): the developed subject could not be
realised as a clean two-voice texture against its pinned leader -- the joint pair
solve was infeasible for every rhythm transform, even with the follower's
structural tones free to move a full diatonic octave. The subject fragment
developed at this bar is not two-voice-developable at its seated register. The
episode is NOT rendered as a degraded organum shadow: a degrade-and-continue is
forbidden (L030), so the piece is REJECTED. Fix the co-design at source: draw a
two-voice-developable subject (the S12 intricacy ladder), or re-seat the register
counterpoint-aware (episode_planner_build._compute_octaves seats blind today,
#0054) -- and re-audition.
```

---

**Q. What is this?**
The episode renderer telling you that bar 17 could not be written as two independent voices, so it **rejected the whole piece** rather than render it degraded. This seed produces no `.note` and no audio; the compose exits with a failure status (a seed sweep isolates it and carries on with the other seeds).

**Q. Why does it REJECT now — didn't it used to still give me audio?**
It used to. When no clean two-voice placement existed, the old renderer fell back to **organum** — a shadow line tracking the leader's shape — so the piece still played, with the parallel baked in. Operator ruling 2026-08-21 (law **L030**) forbids that: a degrade-and-continue path (rendering knowingly-degraded output to avoid failing) is not allowed. A piece that cannot be realised cleanly is rejected, never fabricated in a degraded mode. So you get a loud, explained failure instead of quietly-degraded audio.

**Q. "Clean two-voice texture" — meaning?**
Two lines (an upper "leader" and a lower "follower") that sound independent and obey the counterpoint rules. "Not clean" means the renderer couldn't keep them independent here without breaking a hard rule (a parallel-perfect or an unprepared strong-beat dissonance).

**Q. "The joint pair solve was infeasible for every rhythm transform … even with the follower's structural tones free to move a full diatonic octave" — what was tried?**
The renderer didn't give up on the first attempt. It tried each rhythmic variant of the subject, and it let the follower's anchor notes slide up or down by as much as a whole octave to find a fit. Every attempt still broke a hard rule. This isn't "it didn't try hard enough" — the sanctioned options were genuinely exhausted, so the developed subject is not two-voice-developable at this register.

**Q. The "Root cause" — what's it actually telling me?**
That the problem is *not* in the renderer. A subject is certified two-voice-clean at its home register when it is generated, but the episode DEPLOYS it at a *developed* configuration (a fragment, a rhythm transform, a transposition, a re-seated register) it was never certified at. The register re-seat (`episode_planner_build._compute_octaves`) is counterpoint-blind today (#0054), so the re-seated structural notes can form an illegal vertical no fill repairs. The renderer is downstream; it can only place notes, not redesign or re-seat the theme.

**Q. "Fix at source" — where do I look?**
Upstream, at either (1) how the subject is drawn — pick a two-voice-developable subject (the S12 intricacy ladder), or (2) the register it's seated in — re-seat it counterpoint-aware. The message names both so the next fix goes to the real cause instead of patching the renderer.

**Q. A seed sweep now yields fewer pieces. Is that a bug?**
No — that is L030 working as intended. A seed whose only prior realisation was degraded organum now rejects; a genuinely clean seed still composes. Fewer, honestly-clean pieces is the point.

**Q. Bottom line — what do I do with it?**
Treat it as a pointer, not a patch site: this subject can't develop cleanly at this bar/register, so the fix belongs upstream (redraw/reshape the subject, or re-seat its register), and the renderer refuses to pretend everything was fine.
