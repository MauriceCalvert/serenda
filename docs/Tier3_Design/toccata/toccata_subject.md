# The toccata subject + countersubject composer, and its variation operator (2026-10-08)

The operator, 2026-10-08: *"we need a subject+cs generator for this specific case"* and *"a function that can
generate variations on the subject/cs. i get the impression that the pitches can vary but the rhythm can't"*. The
case is BWV 911's fugue as he read it: *"the first 8 notes are the subject. the cs starts with g4 in bar 4 to the
end of bar 5. from then on, it's eternal weaving of those 2 ideas"* (toccata_fragments.md S3.1).

**Built:** `src/paired_ideas/` (six modules, additive, no other package touched), its rules
`data/mined/manualiter_toccata/fugue_ideas.yaml` mined by `tools/research/mine_toccata_ideas.py`, the demo `tools/paired_ideas_demo.py`,
the tests `tests/paired_ideas_test.py`. **R10 holds:** the composer reads only the mined file, never a Bach piece.

**Now (since toccata_implement.md S4b-S4c, 2026-10-08):** the package holds eight modules (`paired_idea.py` and
`paired_slices.py` added), and the capriccio fugue's plan reads it: `planner.entry_variation`, `entry_pairs`,
`episode_variation`, `key_arrivals` and `link_rules` draw their varied statements and slices through it.

## 1. The corpus facts it stands on

All from `toccata_fragments.md` and the mined file, over the nine toccata fugues.

1. **Two ideas in one voice** (911, the operator's reading): the subject, then at once the subject again a bar later
   at pitch, then the countersubject, which opens with a half-bar cell sequenced down by step and closes with a bar of
   16ths onto the tonic (S3.1).
2. **A head is short and mixes values:** the 4/4 heads on the binary grid that fit inside a bar are 911's and
   913/2's (eighth, eighth, two 16ths, three eighths: one rhythm) and 915/2's (eighths with 16th pairs, 11 notes).
   Six of the nine heads begin on degree 5 and three on 1, each fugue read in its own key; four end on the tonic triad.
3. **Intervals depend on what they join.** Inside those heads, a 16th is entered and left mostly by step, and the
   leaps (thirds, the odd fourth) sit between eighths; the joins table is counted from the heads themselves.
4. **The rhythm of a restatement is fixed, the pitches move at the leaps** (S6.4): inner values change 1% of the time,
   the first value 7%, the last 8%; steps are kept 81%, leaps changed 65%.

## 2. The composer (`paired_compose.compose_paired_subject`)

1. **Head** (`paired_head`): draw one mined head's RHYTHM and place in the bar among the heads of the metre on the
   binary grid, with two values or more, inside a bar. Draw the first degree from every head's first degrees and the
   last from their tonic-triad endings. Draw each interval from the joins table (counted from those same heads) by
   what it joins, SHORT (the head's shortest value) or LONG, the last note counting long. Redraw until the line lands
   on the drawn last degree and passes the subject composers' single-line legality (`counterpoint.gesture_legal`:
   six notes, two values, compass, a twelfth at most, no leap past the octave, no augmented second, no oscillation).
2. **Restatement:** the head again one bar later at pitch, its last note held up to it.
3. **Countersubject** (`paired_cs`): a mined sequenced cell on the same grid, of four notes or more, whose statement
   divides the bar; it starts on the first cell-grid point after the second head's last note (which is held up to
   it), a long-long interval from that note. Its own intervals are drawn fresh, it is stated and sequenced by its
   mined step, and its mined run follows, landing on the run's mined degree. The whole line is legal or redrawn.
4. **Refusal:** 400 draws per part, 50 attempts per seed, then an assertion naming the seed. Nothing is patched.

**Why the filters (a surprise at the first run, understood, not tuned).** The first demo drew from all nine fugues'
heads and cells and failed three ways: 915/3's triplet head (the corpus stores that 12/16 fugue as 4/4) overran the
bar; 915/3's triplet oscillation cell followed a duple head; and the joins table, pooled with 910/3's and 915/3's
repeated-note subjects, filled heads with repeated notes. One cause: pooling fugues of different idioms. One rule
fixes it: **a line keeps one subdivision and one metre**, so heads and cells are drawn on the head's grid and the
intervals from those heads alone.

## 3. The variation operator (`paired_vary.vary`)

Keeps every inner value. Halves the first value at the measured odds (18 in 275), moving the half into a lead so the
rest of the rhythm stays where it was; the last value is the close's and is left to the caller. Redraws each
interval at the measured odds: a step changes at 60 in 318, a leap at 151 in 233. A changed interval takes a class
drawn from the measured class changes out of its own class: the SAME class turns it over (the commonest change of a
third, 39 times), another class keeps its direction at a size drawn from that class's measured diatonic sizes. A
variation identical to its source, or illegal, is redrawn up to 200 times, then refused (None).

## 4. Prediction, and what the run did

**Written before the build:** in 4/4 a line of about 4.5 bars; an eight-note head of eighths with one 16th pair,
off the beat, stated twice a bar apart; a half-bar cell stated twice a step lower; a bar of 16ths onto the tonic.
Heads begin on 5 or 1 and end on the tonic triad. Variations keep every inner value, change about one step in five
and two leaps in three, halve the first value about one time in fifteen. Never: an augmented second, a leap past the
octave, a span past a twelfth.

**After the filters, six seeds in C minor (`paired_ideas_demo.py --key Cm --seeds 1 2 3 4 5 6`):** all six
composed. Heads of 8 notes (911/913's rhythm, seeds 1 and 5) or 11 (915/2's, seeds 2, 3, 4, 6), beginning on degree
5 (five seeds) or 1 (seed 4) and ending on the tonic triad, stated twice; the countersubject at bar 3 beat 3, the
dotted cell twice, the second statement a step lower, then a bar of 16ths onto degree 1. As predicted. (The run was
redone after toccata_keys.md found 915/2 in B♭ major: the miner now reads each fugue in its own key, which moved
915/2's head to first degree 1, last 6, and so changed the draws.)

## 5. Limits and what is left open

- **"This specific case" is narrow by construction.** On the binary 4/4 grid the countersubject cell pool holds one
  cell (911's) and the head pool three rhythms; the rhythms are Bach's, the pitches fresh. A wider pool needs more
  fugues' cuts, ideally found automatically (S6).
- **The countersubject follows the subject; it is not checked against an answer.** In this case the two ideas are
  sequential in one voice, so the pair standard of the DCP library (`counterpoint.certify`) does not apply as it
  stands. Sounding the countersubject against an answer (the double fugues 913/4 and 915/2) is the next step and
  would reuse that certifier.
- **Not yet heard.** The demos are for the operator's ear (Bob reads whole pieces, not subjects).

## 6. Papers the operator supplied (2026-10-08), and what they change

- **Giraud, Groult & Levé, CMMR 2012 (subject and countersubject detection).** Confirms S1.4 independently (strict
  lengths except the first and last note, diatonic pitch similarity). Its subject-end search, which tests ends from
  8 notes before the second entry to 6 after and keeps the one whose occurrences match most intervals over the
  fugue, could replace the hand cuts of toccata_fragments.md S6.2 on our outer lines (the first voice sounds alone
  until the second entry, so the outer lines carry it).
- **Giraud, Groult & Levé, ISMIR 2012 (episodes as harmonic sequences).** A pattern of a quarter, half bar, bar or
  two bars repeated two to four times in at least two voices at once, up/down interval classes, the same length
  rule. Handed to the filler study (`toccata_filler.md`), whose two outer lines are exactly two voices.
- **Forth & Wiggins 2009 (SIATEC set covers).** Point-set pattern discovery over (onset, pitch) needs no voice
  separation, so it sees the inner-voice entries the outer-line read misses; its translations are exact in rhythm,
  which is S1.4's invariant, and a diatonic pitch axis makes them diatonic transpositions. The number of PRIMARY
  patterns in a cover is a direct test of the "two ideas" reading.
