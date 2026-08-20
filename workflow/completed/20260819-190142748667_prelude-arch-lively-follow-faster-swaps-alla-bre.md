## 2026-08-19 (19:01) — prelude_arch: lively follow, faster swaps, alla-breve tempo, 9/8 retired

Audition-driven refinements to prelude_arch, on top of the seed-picks-metre work (same branch),
all ear-gated by the operator over three rounds.

FOLLOW VOICE (the big one). prelude_arch rendered its spin as `spun_gesture`, whose second voice
is a HELD DRONE (one note a bar) -- the operator heard the follow as "rhythmically completely
dead". The two spun renderers share everything (figure, seating, rotation, carrier-swap) and
differ ONLY in the second voice; `spun_dialogue`'s is the MOVING peer counter-line. Switched the
spin family to `spun_dialogue` and stamped the corpus peer rhythm (the same lively-follow the
shipped `prelude` genre uses) -- lead figure byte-unchanged, follow now alive (4-7 notes/bar where
it held one). The metre always has a peer profile because the palette is gated on exactly that.

CARRIER SWAP. The lone midpoint swap fell ~13 bars in; the operator wanted it "a bit more often,
earlier". The spin now alternates soprano/bass on a SPIN_SWAP_BARS=3 period, remainder pushed
late so the first trade lands ~bar 7. Verdict: 3/8 good, 6/8 very good, 2/2 (D) good.

ALLA-BREVE TEMPO. 2/2 derived quarter=51 (half-note beat 25/min, a dirge). Floored the half-note
beat for /2 metres only (derive_tempo_bpm, _ALLA_BREVE_MIN_HALF_BPM=32 -> 2/2 quarter=64, the
operator's ear value); a /4 metre's slow TERM (4/4 Grave) is untouched. 2/2 now composes at 64
unaided.

9/8 RETIRED from prelude_arch (operator ruling). Its wide bar (nine quavers) turns the tonic/
dominant PEDAL arpeggio into a bare 4-note oscillation looping ~13x -- "nonsense" -- and no
narrower metre does. Encoded as `metre_exclude: [[9,8]]` in the genre YAML (an ear verdict on the
wide-bar pedal, scoped to this Form), honoured by brief_resolver_metre. prelude_arch palette is
now {2/2, 3/4, 3/8, 4/4, 6/8}.

APPROVED SET delivered to d:/downloads/serenda: prelude 2/4/3/4/4/4 (1000/1002/1007), prelude_arch
3/8/6/8 (C_1004/C_1007) + 2/2 (D_1000). 138 targeted tests + lawcheck + validate green.

DEFERRED (own sessions, both surfaced here): (1) the pedal broken-chord arpeggio states only the
3rd+5th over the held root and loops -- richening it (real triad, varied across the bar) would
bring 9/8 back and help every prelude's pedal; (2) whether the alla-breve beat floor should
generalise to other long-beat metres beyond /2. Plus the pre-existing device_schedule 'no spun
span' edge (seeds 1154/1169, ~1%, reproduces on main) from the first log entry.
