## 2026-09-23 (11:15) — W6 3.4: a same-key link closes on its key's dominant

Bob named, in three blind reads, entries that simply appear ("it gets there from IV, not V";
"arrives off a C chord, not a D"). The root: a link's half-bar harmony was an OPEN grammar walk
(close=()), so it stopped wherever the walk stopped.

The fix: a `link` whose next bar keeps its key (read from key_journey) closes on the key's
dominant, using the grammar's own delivering close=(5,)
(progression_planner.assign_episode_progressions / _delivers_its_key). A link into a new key keeps
its open walk, because that approach is the arrival's (W3). Panels, the dominant-prep and
D.modulate are unchanged.

The census is unchanged at 18/18, 20/21 and 21/21. Every same-key link in duetto G/1001 ends on V.
Blind Bob on the approaches: RELEASE ("Every entry outside a stretto has a dominant or a
leading-tone run in the half-bar before it, so nothing drops in cold").

Named next, the link texture: a repeated-pitch support and a per-bar hand swap ("harmony filled
in, not a melody", duetto bars 26-33).
