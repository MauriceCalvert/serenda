## 2026-08-19 (22:37) — D3 episode voice-exchange: flowing diminution + own-register seating + cross-rep dedup

D3 workstream (branch s/episode-clash, UNCOMMITTED). Two builds this session; design in
counterpoint_solver_legal_set.md S16 / S16.1.

S16 -- the flow axis. The certified voice-exchange seated the RAW structural fragment, so at a
trade rep the countersubject was a sparse skeleton + rest against a figured surround (operator
ear rejected bars 8/20). Built counterpoint.diminish: the fragment is DIMINISHED to fill the rep
span -- structural pitches on their onsets, gaps/tail filled by a stepwise (passing/neighbour,
finding-0313-safe by construction) then bounded running fill, durations drawn from the corpus
note-value mix via the executor stable-hash (A005, common.hashdraw). Variants ranked by the
realised objective.

S16.1 -- the first compose surfaced two HARD faults the slice-isolated certifier cannot see, both
in the exchange DEPLOYMENT not the fill: (1) leader-voice-0 exchanges lifted the CS above the
subject into the lower slot -> bass at D6 -> seam physical_leap; (2) a densely-fragmented bar
stacked 4 identical exchange sub-reps -> cross-rep literal_repeat. Operator chose "fix the exchange
first". Fixed at source: _seat drops the abstract lift and seats each line at its OWN
opening_octave (the joint-solve contract, render_repetition_store); certify_slice.seat_faults +
episode_exchange.rank_seated certify AT THE SEATED REGISTER (adding range/physical_leap/
literal_repeat, exposed-2nd decided at the true register); _RepetitionOutput.exchange_sig threads a
cross-rep dedup so a duplicate sub-rep falls through to the joint solve.

Confirming compose (seed 1000, prize_C_0_33, BLAS-capped): 22 exchanges, 0 organum; final piece has
NO physical_leap / literal_repeat / parallel_perfect / unprepared_dissonance / exposed_second. The
13 errors are all chord_not_stated / unrooted_arrival (S1 non-issues for two-voice; bar 21 / bar 35
pre-existing). Counterpoint unit tests green. Render:
d:\downloads\serenda\inv_C_1000_exchange_flow.flac (+.mid).

STATE: ear-pending (operator gate), UNCOMMITTED. Committed master/maurice still at 97764c7b.
