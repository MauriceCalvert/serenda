## 2026-10-03 (11:09) — fugue4 minor wrong-key close: root = tonicless subject row; draw rule hits a wall

Lane D2, for the summary session's unit: Bob says the D-minor fugue4 pieces "end in the wrong key" (3 of 5 Dm reads).

**Root cause: the subject row.** The plan and the cadence are not at fault.
- The plan's final key is Dm, and the close is a valid Dm cadence with a Picardy third (Bob: "a valid cadence").
- The row prize_Am_1502_336 has degrees 5 6 7 6 5 4 3 2 4 3. It never sounds degree 1, and it uses the natural seventh, so it closes as III. The opening therefore defines F major as home.
- Rows of this kind (minor, never sounding the tonic):

  | Frame | Tonicless minor rows |
  |---|---|
  | 1-bar 3v | 10 of 169 |
  | 1-bar 2v | 20 of 269 |
  | 1-bar 2v line | 18 of 253 |
  | 2-bar 2v | 2 of 251 |
  | 2-bar 2v line | 2 of 252 |
  | 2-bar 3v | 0 of 83 |

**Attempt MT-1.** A minor draw in `subject_source_dcp_select` walks past any row whose subject never sounds its tonic. It is the same substitute-on-refuse walk as answer-clean, so no library rows are touched. Guards were written, including the reject cases. Lawcheck is clean.

**Result: STRUCTURAL WALL.** fugue4 Dm 3, 4 and 5 all refuse: "no subject in the frame's pool admits the itinerary ... within 256 substitutions".
- The N=4 weave admits exactly ONE minor grail row of the 3v frame, and it is this tonicless one. Every other minor row is refused.
- Dm 1 and Am 1 already refused before the rule.
- So the rule is correct but leaves minor fugue4 with no subject.

**STOPPED, not landed.**
- Patch: `serenda-wt\organ-trio\output\n4\mt\mt1.patch`.
- The real fix needs minor rows that the four-part weave admits AND that sound their tonic. Either the library (lane C) or the weave's admission of minor rows has to widen first. Then MT-1 can land on top.
