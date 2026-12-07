```
AssertionError: Episode bar 17 (rep 2): no rhythm transform yields a clean two-voice
texture -- no certified path seated, and for every transform the leader solo solve was
infeasible or the joint pair solve failed at every soft-knot window (the follower free to
move a full diatonic octave). The developed subject is not two-voice-developable at this
seated configuration. It is NOT rendered as a degraded organum shadow: a
degrade-and-continue is forbidden (L030), so the piece is REJECTED. Fix at source: draw a
two-voice-developable subject (the S12 intricacy ladder), or re-examine the developed
configuration (fragment x transform x transposition x register) -- and re-audition.
Why each path declined, in the order tried:
  certified exchange: declined (its gates are not tallied)
  plain certified arpeggio: declined -- ... candidate pair(s), none seated; refused by ...
  transform original/original (scheduled): joint pair solve: infeasible
    leader knots: ...
    follower knots: ...
    follower knot window 0: search emptied at ... vetoed by ...
  ...
```

(The message text is `src/episode/render_refusal.py` `reject_infeasible_rep`; the indented
list after it is built per refused repetition, so its lines vary.)

---

**Q. What is this?**
The episode renderer telling you that bar 17 could not be written as two independent voices, so it **rejected the whole piece** rather than render it degraded. This seed produces no `.note` and no audio; the compose exits with a failure status (a seed sweep isolates it and carries on with the other seeds). The refused compose's `.trace` carries the same message.

**Q. Why does it REJECT now — didn't it used to still give me audio?**
It used to. When no clean two-voice placement existed, the old renderer fell back to **organum** — a shadow line tracking the leader's shape — so the piece still played, with the parallel baked in. Operator ruling 2026-08-21 (law **L030**) forbids that: a degrade-and-continue path (rendering knowingly-degraded output to avoid failing) is not allowed. A piece that cannot be realised cleanly is rejected, never fabricated in a degraded mode. So you get a loud, explained failure instead of quietly-degraded audio.

**Q. "Clean two-voice texture" — meaning?**
Two lines (an upper "leader" and a lower "follower") that sound independent and obey the counterpoint rules. "Not clean" means the renderer couldn't keep them independent here without breaking a hard rule (a parallel-perfect or an unprepared strong-beat dissonance).

**Q. "No certified path seated ... for every transform the leader solo solve was infeasible or the joint pair solve failed at every soft-knot window" — what was tried?**
The renderer tries its paths in a fixed order and lists each one's refusal under "Why each path declined": first the certified paths (the certified exchange, the compound two-band carrier, the plain certified arpeggio), each with the number of candidate pairs it built and the gates that refused them; then, for each rhythm transform pair (the one the planner scheduled, then original/original), the leader's strict solo solve and the joint pair solve. The joint solve lets the follower's anchor notes slide in widening windows, up to a whole diatonic octave. For a solve the list names the pinned knots and, per attempt, the column where the search emptied and the hard constraints that emptied it. Every path still broke a hard rule; this isn't "it didn't try hard enough" — the sanctioned options were genuinely exhausted, so the developed subject is not two-voice-developable in this configuration.

**Q. The "Fix at source" — what's it actually telling me?**
That the problem is *not* in the renderer. A subject is certified two-voice-clean at its home register when it is generated, but the episode DEPLOYS it in a *developed* configuration (a fragment, a rhythm transform, a transposition, a re-seated register) it was never certified at. The renderer is downstream; it can only place notes, not redesign or re-seat the theme. One input worth knowing: the episode's register seat (`_compute_octaves`, `src/episode/episode_planner_octaves.py`) places each voice's skeleton degrees in its own register, nearest the previous note, without reference to the other voice — so a re-seated pair can meet in a vertical no fill repairs.

**Q. "Fix at source" — where do I look?**
Upstream, at either (1) how the subject is drawn — pick a two-voice-developable subject (the S12 intricacy ladder), or (2) the developed configuration — the fragment, transform, transposition and register the episode planner chose for this repetition. The decline list tells you which constraint emptied each search, which points at the part of the configuration to change. The message names the source so the next fix goes to the real cause instead of patching the renderer.

**Q. A seed sweep now yields fewer pieces. Is that a bug?**
No — that is L030 working as intended. A seed whose only prior realisation was degraded organum now rejects; a genuinely clean seed still composes. Fewer, honestly-clean pieces is the point.

**Q. Bottom line — what do I do with it?**
Treat it as a pointer, not a patch site: this subject can't develop cleanly at this bar in this configuration, so the fix belongs upstream (redraw/reshape the subject, or change the developed configuration), and the renderer refuses to pretend everything was fine.
