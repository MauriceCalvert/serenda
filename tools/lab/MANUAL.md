# The Sérenda Lab — Complete Knob Reference

*Every control, in plain musical terms: what it changes about the music,
which way to turn it, and when you'd reach for it.*

Most of these controls work by **leaning the music one way or another** —
toward more suspensions, away from big leaps, toward voices that move
apart. Turn a control up and you strengthen that leaning; Sérenda usually
follows, though a strong musical reason elsewhere can still overrule it.
The number in parentheses is simply where each control sits when you open
the lab.

---

## Panel: solver · melody

*The shape of each single voice's line in the episodes — the passages
between theme statements. Pure melodic manners, no side effects. The best
panel to learn on.*

<!-- knob: data/episode/solver_config.yaml::leap_no_recovery -->
**leap without recovery `(20)`** — After a leap, a well-behaved line turns
back by step, the way a singer steadies themselves after reaching for a
high note. This controls how strongly Sérenda insists on that turn-back.
High, and every leap is answered by stepwise motion in the opposite
direction — smooth, vocal, well-mannered. Low, and the line is free to
leap and keep going the same way — wilder, more instrumental, occasionally
reckless.

<!-- knob: data/episode/solver_config.yaml::zigzag_cost -->
**zigzag cost `(1.0)`** — How much Sérenda dislikes a line that keeps
changing direction every note — up, down, up, down. A little of that is
lively; a lot sounds like aimless noodling. Turn it up and the line
commits to longer climbs and descents — more shapely and purposeful,
sometimes a touch stiff. Leave it low for restless, fidgety motion.

<!-- knob: data/episode/solver_config.yaml::pitch_return_cost -->
**pitch return cost `(4.0)`** — How firmly Sérenda avoids stepping away
from a note and immediately bouncing back to it — that A–B–A wobble that
sounds like a trill losing its nerve. Turn it up for cleaner, more
decisive contours; turn it down if you actually want neighbour-note
fluttering in the line.

<!-- knob: data/episode/solver_config.yaml::run_penalty_per_step -->
**run penalty / step `(5.0)`** — A run is a scale marching steadily in one
direction. Runs are lovely up to a point; past that point (set by the next
control) this decides how reluctant Sérenda becomes to add yet another
step in the same direction. Turn it up to break long scales into shorter
gestures; turn it down to let the lines pour up and down the keyboard.

<!-- knob: data/episode/solver_config.yaml::run_penalty_threshold -->
**run threshold `(4)`** — How many steps a scale may run freely before
Sérenda starts resisting more. At four, a five-note scale is already
pushing its luck; at eight, a full octave run goes unremarked. This sets
*when* scales become hard to extend; the control above sets *how hard*.

<!-- knob: data/episode/solver_config.yaml::max_run -->
**max run (hard) `(6)`** — The outright limit: a scale is never allowed
more than this many steps in one direction, however well it's going. Keep
it comfortably above the run threshold or scales vanish altogether. Lower
it for chopped, gesture-based melody; raise it to permit long, sweeping
runs.

<!-- knob: data/episode/solver_config.yaml::contour_cost_per_step -->
**contour deviation `(1.5)`** — Before writing an episode line, Sérenda
sketches the rise and fall it wants — where the line should climb to a
peak, where it should ease off. This sets how closely the finished line
hugs that intended shape. High, and the line faithfully traces the planned
arc, serving the larger drama; low, and it follows whatever sounds best
note to note — often prettier in the moment, less shapely over the whole
episode.

<!-- knob: data/episode/solver_config.yaml::melodic_tritone_penalty -->
**melodic tritone (exposed) `(0.0)`** — How much Sérenda minds a bare
tritone *inside one voice* — an exposed augmented-fourth or
diminished-fifth leap (F up to B) that the line then walks away from by
another leap rather than resolving by step. This is the angular clang the
ear catches on a weak beat; it is a different thing from the tritone
surcharge in the dissonance panel, which is about the two voices clashing
together. A tritone that gets filled in or steps to resolve pays nothing.
At zero Sérenda ignores melodic tritones (the default); turn it up to
smooth out spiky leap-and-run lines — but over-raising it stiffens lively
figuration, since Bach's melodic tritones always go somewhere.

---

## Panel: solver · dissonance

*How clashes between the two voices are handled. These settings are
carefully judged; this is the panel most likely to make pieces sound*
wrong *rather than* daring *if you shove them. Think of it as seasoning.*

<!-- knob: data/episode/solver_config.yaml::suspension_reward -->
**suspension reward `(-18)`** — The suspension is *the* expressive baroque
clash: a note held over from the previous chord so it grates on a strong
beat, then resolves down by step. This sets how eagerly Sérenda seeks them
out. Turn it toward zero and suspensions become incidental; turn it the
other way and the music hunts for them almost greedily. More suspensions
means more of that held-over ache that resolves into sweetness.

<!-- knob: data/episode/solver_config.yaml::unprepared_strong_dissonance -->
**unprepared strong diss. `(120)`** — A clash on a strong beat is only
convincing if the grating note was already sounding before the beat
(prepared); one that lands out of nowhere sounds like a mistake. This sets
how strongly Sérenda refuses such unprepared clashes on strong beats. It's
high for good reason — ease it off and naked clashes start landing on
downbeats, and the music quickly stops sounding expressive and starts
sounding like wrong notes.

<!-- knob: data/episode/solver_config.yaml::unresolved_dissonance_cost -->
**unresolved dissonance `(50)`** — Baroque grammar insists a clash must
resolve, normally down by step. This sets how strongly Sérenda refuses to
let a voice simply walk away from a clash and never resolve it. Ease it
off and abandoned clashes creep in, which sounds modern and careless in
this style — there's rarely a musical reason to touch it.

<!-- knob: data/episode/solver_config.yaml::half_resolved_cost -->
**half-resolved dissonance `(15)`** — The gentler relative of the one
above: the clash *does* resolve, but late, or by a leap instead of cleanly
down by step. Turn it up to demand textbook resolutions every time; turn
it down to allow the occasional graceful shortcut. A middle setting
tolerates a little casualness.

<!-- knob: data/episode/solver_config.yaml::tritone_surcharge -->
**tritone surcharge `(80)`** — How strongly Sérenda steers the two voices
away from forming a tritone — the restless three-whole-tone interval, F
against B, the old "devil in music." High keeps the texture sweet; low
lets the spikiest interval of the style appear freely. Worth knowing: Bach
uses tritones constantly, but always with purpose (in dominant sevenths) —
this control can't tell purposeful from gratuitous, so it discourages both
equally.

<!-- knob: data/episode/solver_config.yaml::passing_tone_cost -->
**passing tone cost `(1.0)`** — A passing note is the mildest clash there
is: a note stepping between two chord notes on a weak beat. By default
these are essentially free, as they should be in this style. Turn it up
and even these gentle in-between notes become scarce, pushing the lines
toward pure chord notes — stiffer, more skeletal melody with less stepwise
connective tissue.

<!-- knob: data/episode/solver_config.yaml::accented_passing_cost -->
**accented passing cost `(6.0)`** — Like a passing note, but landing on
the *stronger* part of the beat — a small, deliberate sting. Turn it down
for more of these tangy in-between notes; turn it up to keep passing
motion politely on the weak beats only.

---

## Panel: solver · motion & spacing

*How the two voices move in relation to each other and how far apart they
sit. This panel's "show all" also hides every less-common voice-leading
control, listed after the main eight.*

<!-- knob: data/episode/solver_config.yaml::contrary_bonus -->
**contrary bonus `(-4.0)`** — The crown jewel of two-part writing. This
sets how hard Sérenda works to make the voices move in opposite directions
— one rising as the other falls — which is what keeps a duet sounding like
two independent people rather than one person and their echo. Turn it up
and you'll hear lines that genuinely breathe apart. The most musically
rewarding control in the panel.

<!-- knob: data/episode/solver_config.yaml::similar_penalty -->
**similar penalty `(2.5)`** — The other side of that coin: how much
Sérenda dislikes both voices moving the same direction at once. Too much
of that and the duet collapses into a tune dragging a shadow. Turn it up
for stricter independence; turn it down to allow the voices to sweep
together when the gesture calls for it.

<!-- knob: data/episode/solver_config.yaml::direct_perfect_cost -->
**direct perfect `(60)`** — How firmly Sérenda avoids sliding into a
perfect fifth or octave with both voices moving the same way. The ear
half-hears forbidden parallel fifths in that approach even when none
literally occur, which is why the textbooks forbid it between the outer
voices. The high default keeps the texture clean.

<!-- knob: data/episode/solver_config.yaml::voice_crossing_base -->
**crossing base `(15)`** — How reluctant Sérenda is to let the lower voice
climb above the upper (or the reverse). Brief crossings are legitimate
spice; sustained ones genuinely muddle which line is which. Turn it up to
keep each voice in its own register; turn it down to permit more
adventurous interweaving.

<!-- knob: data/episode/solver_config.yaml::ideal_spacing_low -->
**ideal spacing low `(7)`** — The voices have a comfortable gap between
them; inside it, the spacing feels natural. This is the close end of that
comfort zone (a fifth apart). Set it wider and the voices keep more
daylight between them by default; set it narrower and they're allowed to
sit cosily close.

<!-- knob: data/episode/solver_config.yaml::ideal_spacing_high -->
**ideal spacing high `(14)`** — The open end of the comfort zone (about a
ninth). Beyond it the texture starts to feel stretched. Wide spacing
sounds airy and open at first, then disconnected — like two unrelated
solos in different rooms. Raise it to license a more spacious sound; lower
it to keep the voices in conversational range.

<!-- knob: data/episode/solver_config.yaml::cost_spacing_tight -->
**tight spacing cost `(10)`** — How strongly Sérenda resists letting the
voices crowd closer than about a fourth. Crowded voices blur together and
invite collisions. Turn it up to guarantee breathing room between the
lines; turn it down to permit intimate, close-harmony moments.

<!-- knob: data/episode/solver_config.yaml::cadence_bonus -->
**cadence bonus `(-2.5)`** — How much more freely Sérenda lets the voices
behave as an episode drives into its cadence. Turn it up and the approach
to each close becomes looser, more headlong and energetic; large settings
just make endings a little scrappier, which is often exactly what you
want.

### …and under "show all" (same panel)

*Less-common controls. The interval list and the safety limits rarely want
touching; a couple are genuinely useful.*

<!-- knob: data/episode/solver_config.yaml::step_costs.0 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.1 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.2 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.3 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.4 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.5 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.6 -->
<!-- knob: data/episode/solver_config.yaml::step_costs.7 -->
**step costs `[15, 0, 1.5, 5, 8, 12, 20, 25]`** — How freely Sérenda uses
each size of melodic move, from a repeated note up to the octave. Repeated
notes are discouraged so the voices keep moving; steps are free, the
natural currency of melody; thirds are cheap and friendly; and each wider
leap — fourth, fifth, sixth, seventh, octave — is treated as progressively
more precious, so big leaps stay rare and meaningful. Make one size easier
to hear more of that leap; flatten the whole list for leapier, more
instrumental lines, or steepen it to glue the melody to steps and thirds.

<!-- knob: data/episode/solver_config.yaml::step_beyond_octave_base -->
**step beyond octave base `(25)`** — How reluctant Sérenda is to leap
further than an octave at all. Such leaps barely exist in two-part baroque
writing, so it's high. Lower it only as a deliberate experiment in
extravagance.

<!-- knob: data/episode/solver_config.yaml::step_beyond_octave_per -->
**step beyond octave per `(5.0)`** — Of those very wide leaps, how much
more reluctant Sérenda grows with each extra step beyond the octave — so a
tenth is harder to come by than a ninth, an eleventh harder still.
Together with the setting above, it makes enormous leaps all but
unthinkable.

<!-- knob: data/episode/solver_config.yaml::oblique_bonus -->
**oblique bonus `(0.0)`** — How much Sérenda favours one voice holding
still while the other moves — the third kind of motion alongside contrary
and similar. At zero it's treated as neither good nor bad. Turn it up to
encourage one voice to sustain under the other's movement, a calmer, more
pedal-like texture.

<!-- knob: data/episode/solver_config.yaml::moderate_beat_multiplier -->
**moderate beat multiplier `(3.0)`** — How strictly the middle-strength
beats (such as beat three in common time) are policed for clashes,
compared with the downbeat. Turn it up and those middle beats are kept
almost as sweet as the downbeat; turn it down and they're allowed to get
away with more.

<!-- knob: data/episode/solver_config.yaml::suspension_zone_onset -->
**suspension zone onset `(0.5)`** — Where in a phrase suspensions are
allowed to begin, since they belong to the gathering tension before a
cadence. At a half, they're permitted from the midpoint on. Allow them
earlier and they appear throughout, which can make the middle of a phrase
feel restless and syncopated; allow them later and they're saved for just
before the close.

<!-- knob: data/episode/solver_config.yaml::suspension_chain_reward -->
**suspension chain reward `(-12)`** — How much Sérenda favours linking one
suspension straight into the next — each resolution becoming the
preparation for another, the chained sequences that make baroque writing
truly ache. Turn it up and suspensions arrive in linked chains rather than
singly. One of the most gratifying controls hiding in here.

<!-- knob: data/episode/solver_config.yaml::max_stasis -->
**max stasis `(1)`** — How long a voice may sit frozen on one repeated
note during an episode. At one, it may never freeze at all. Raise it only
if you want a voice allowed to dwell in place — useful for pedal-like
effects, otherwise best left alone.

<!-- knob: data/episode/solver_config.yaml::spacing_critical -->
<!-- knob: data/episode/solver_config.yaml::spacing_tight -->
<!-- knob: data/episode/solver_config.yaml::spacing_wide -->
**spacing critical `(4)` / spacing tight `(6)` / spacing wide `(16)`** —
These mark the boundaries of the voices' comfort zone: *critical* is
alarmingly crowded (within a major third), *tight* is crowded but
bearable, and *wide* is where airiness sets in. They decide *where*
crowding and over-spreading begin to bother Sérenda; the three settings
below decide *how much*. Usually it's easier to adjust the two
ideal-spacing controls instead.

<!-- knob: data/episode/solver_config.yaml::cost_spacing_critical -->
<!-- knob: data/episode/solver_config.yaml::cost_spacing_wide -->
<!-- knob: data/episode/solver_config.yaml::cost_spacing_extreme -->
**cost spacing critical `(25)` / cost spacing wide `(3.0)` / cost spacing
extreme `(6.0)`** — How strongly Sérenda resists, in turn, voices almost
on top of each other (firmly — collisions hurt the ear), voices merely
spread wide (gently — air hurts less than collision), and voices spreading
toward the absolute limit. Turn the first up to forbid crowding outright;
turn the wide ones up to keep the texture closer-knit.

<!-- knob: data/episode/solver_config.yaml::max_spacing -->
**max spacing `(21)`** — The widest the two voices are ever allowed to sit
apart (an octave and a fifth). A safety limit so the texture never splits
into two unrelated registers — not a matter of taste.

<!-- knob: data/episode/solver_config.yaml::perfect_on_strong_cost -->
**perfect on strong cost `(1.5)`** — How much Sérenda avoids landing a
bare fifth or octave on a strong beat. These perfect intervals sound
hollow and medieval if they punctuate every downbeat; this nudges the
strong beats toward warmer thirds and sixths. Gentle by design.

<!-- knob: data/episode/solver_config.yaml::non_chord_tone_cost -->
**non chord tone cost `(5.0)`** — How strongly Sérenda keeps each note
inside the harmony the moment calls for. Turn it up for plainer, strictly
chordal lines; turn it down for freer melodic decoration that colours
outside the chord.

<!-- knob: data/episode/solver_config.yaml::voice_crossing_per_step -->
**voice crossing per step `(3.0)`** — When the voices do cross, how much
Sérenda minds how *deeply* they cross — a brushing cross is shrugged off,
a deep plunge resisted. Works alongside the crossing control above to keep
any crossings shallow and brief.

<!-- knob: data/episode/solver_config.yaml::cadence_onset -->
**cadence onset `(0.65)`** — Where the relaxed approach to a cadence
begins, as a fraction of the episode (here, the final third). Move it
earlier to let the voices loosen up sooner before a close, later to keep
them strict until the last moment.

<!-- knob: data/episode/solver_config.yaml::beam_width -->
**beam width `(500)`** — How hard Sérenda searches for the best line.
Higher gives finer lines but slower writing; lower is quicker and rougher.
This isn't a matter of taste — leave it unless composing feels sluggish or
you suspect good lines are slipping through.

<!-- knob: data/episode/solver_config.yaml::leading_tone_bonus -->
**leading tone bonus `(0.0)`** — When the harmony underneath is a dominant
— the chord that yearns to resolve home — this leans the moving voice
toward actually sounding the leading tone, the seventh degree that aches
upward to the tonic. At zero it does nothing. Turn it up if your
approaches to cadences sound limp and you want that pull-home tension
restored.

<!-- knob: data/episode/solver_config.yaml::figure_target_cost -->
**figure target cost `(5.0)`** — When an episode decorates a line with a
stock ornament — a turn, a little run, a broken chord — this sets how
closely the line follows that ornament's natural shape rather than
wandering off it. Turn it up for episodes that wear their ornaments
crisply; turn it down to let the ornaments be loose suggestions. It never
overrides the rules of consonance and voice-leading — an ornament guides
the line, it doesn't govern it.

---

## Panel: countersubject

*Everything shaping the countersubject — the line written against the
subject.*

<!-- knob: data/rules/cs_weights.yaml::suspension_chain_bonus -->
<!-- knob: data/rules/sg_tunables.yaml::suspension_chain_bonus -->
**suspension chain (gate) `(60)` & CS suspension chain weight `(40)`** —
These two work as a pair, and both must be up to hear the effect: think of
the first as switching the idea on and the second as setting how strongly.
Together they decide how much the countersubject weaves *chained*
suspensions against the subject — each clash resolving straight into
preparing the next, the engine of those aching sequences. Turn both up for
a countersubject that leans hard into linked expressive clashes; bring
either to zero and the chains disappear.

<!-- knob: data/rules/cs_weights.yaml::suspension_individual_bonus -->
<!-- knob: data/rules/sg_tunables.yaml::suspension_individual_bonus -->
**suspension each (gate) `(40)` & CS suspension each weight `(20)`** — The
same switch-and-strength pair, but for *single*, unchained suspensions in
the countersubject. Raise both for a countersubject that reaches for
individual clashes against the subject even when it can't link them; zero
either for a plainer, more consonant line.

<!-- knob: data/rules/cs_weights.yaml::strong_beat_dissonance_penalty -->
**strong-beat dissonance price `(0)`** — How much the countersubject
avoids grating against the subject on a strong beat at the moment the
subject re-enters — the characteristic clang you hear as a new voice comes
in over a sustained one. At zero those clangs are allowed; turn it up and
the countersubject works to keep those strong beats clean, minding harsher
clashes (seconds and sevenths) more than milder ones (fourths), and never
fighting a genuine suspension that's resolving properly. It only governs
the countersubject's behaviour, so it can't smooth clashes between two
statements of the subject themselves.

<!-- knob: data/rules/sg_tunables.yaml::contrary_motion_bonus -->
**CS contrary motion `(30)`** — How strongly the countersubject is steered
to move opposite to the subject — rising as the subject falls and vice
versa. Turn it up for a countersubject that visibly balances and mirrors
the subject, the two lines see-sawing against each other; turn it down and
it's freer to shadow the subject's direction.

<!-- knob: data/rules/sg_tunables.yaml::stepwise_bonus -->
**CS stepwise motion `(40)`** — How smoothly the countersubject moves.
Turn it up for a flowing, mostly-stepwise line gliding beneath an angular
subject; turn it down to let the countersubject be as jumpy as the subject
itself.

<!-- knob: data/rules/sg_tunables.yaml::oblique_motion_bonus -->
**CS oblique motion `(20)`** — How much the countersubject favours holding
a note while the subject moves (or the reverse) — the calm middle path
between mirroring and shadowing. Turn it up for a more sustained,
pedal-leaning countersubject; lower it and the line stays busier.

<!-- knob: data/rules/sg_tunables.yaml::cs_max_descent_diatonic -->
**CS max descent `(3)`** — How far the countersubject is allowed to sink,
overall, below where it started (about a third). It keeps the line from
quietly burrowing down beneath the texture and muddying the bottom. Allow
more to let it roam lower; allow less to pin it up near the subject.

---

## Panel: affect · {affect}

*The raw melodic character of the themes Sérenda invents for the current
affect (Freude, Klage, Zorn…). Each affect carries its own set; changing
the Affekt at the top swaps them all. The values shown are Freude's.*

<!-- knob: data/rhetoric/affects/{affect}.yaml::interval_vocabulary.step_bias -->
**step bias `(0.70)`** — How much the theme prefers to move by step rather
than leap. High gives smooth, singable themes with the occasional leap for
relief; lower gives craggier, more restless, more instrumental melody
(Klage walks a touch more than Freude). The single most defining trait of
an affect's character.

<!-- knob: data/rhetoric/affects/{affect}.yaml::interval_vocabulary.ascending_bias -->
**ascending bias `(0.60)`** — Whether the theme tends to rise or fall. At
a half it's directionless; above, it climbs with a gentle optimism
(Freude's joy); below, it sinks, which is the territory of lament. Flip it
to invert an affect's basic emotional gravity.

<!-- knob: data/rhetoric/affects/{affect}.yaml::interval_vocabulary.max_leap_semitones -->
**max leap (st) `(7)`** — The widest leap the theme may contain — a fifth
here, up to an octave if you open it fully. Small keeps the theme
contained and vocal; wide lets it reach dramatically (anger throws the
door open to the octave). A firm limit on character, not a mere leaning.

<!-- knob: data/rhetoric/affects/{affect}.yaml::sequenceability_weight -->
**sequenceability `(0.90)`** — How much the theme is shaped so it can be
repeated a step higher or lower without trouble — the raw material of the
sequences that drive the episodes. High builds themes purpose-made for
sequencing; low gives freer, more idiosyncratic themes that the episodes
then have to handle with more care. Raise it if your episodes sound
awkward.

<!-- knob: data/rhetoric/affects/{affect}.yaml::notes_per_bar.0 -->
**notes/bar min `(4)`** — The fewest notes a bar of the theme may carry.
With the next control it sets the basic energy: four-to-seven is
running-quaver joy, three-to-five the broader pace of lament. Raise the
floor for a guaranteed busier theme.

<!-- knob: data/rhetoric/affects/{affect}.yaml::notes_per_bar.1 -->
**notes/bar max `(7)`** — The most notes a bar of the theme may carry.
Raise both this and the floor for busier, more virtuosic themes; lower
both for broad, singing ones. The gap between the two is how much rhythmic
variety each new theme is allowed.

<!-- knob: data/rhetoric/affects/{affect}.yaml::interval_vocabulary.min_characteristic_leap_semitones -->
**min characteristic leap (st) `(4)`** *(show all)* — The smallest leap
that counts as the memorable jump giving a theme its profile — a major
third here. (The opening gesture is required to contain at least one such
leap.) Raise it and only bolder jumps qualify as characterful, pushing
themes toward more dramatic profiles; lower it and a gentle skip will do.

---

## Panel: subject · kopfmotiv

*The kopfmotiv is the subject's opening gesture — the first few notes, the
part you'd whistle. These controls choose it, bound its range, and fix its
character.*

<!-- knob: data/rules/sg_tunables.yaml::gesture_pool_bias -->
**gesture pool bias `(0.5)`** — How readily Sérenda opens a theme with one
of the ready-made head gestures drawn from real repertoire — hammer
strokes, leap-and-fill arpeggios, dance openings — instead of an opening
of its own invention. At zero it never uses them; turn it up and a fitting
ready-made gesture increasingly wins the spot, until at the top one always
does. Themes that open with a ready-made gesture show its name on their
card.

<!-- knob: data/rules/sg_tunables.yaml::km_leap_floor_diatonic -->
**kopfmotiv leap floor `(3)`** — The smallest jump that counts as a real
leap *in the opening gesture* — a fourth here. Raise it and only bigger
jumps satisfy the requirement below, forcing bolder openings; lower it and
a gentler skip qualifies.

<!-- knob: data/rules/sg_tunables.yaml::km_min_characteristic_leaps -->
**kopfmotiv min leaps `(1)`** — How many real leaps the opening gesture
must contain. At one, every theme opens with at least one memorable jump;
at zero, purely stepwise openings become allowed (gentler, more scalar
themes); at two or three, openings turn conspicuously angular.

<!-- knob: data/rules/sg_tunables.yaml::kopfmotiv_min_pool -->
**kopfmotiv min pool `(20)`** — How wide a spread of opening ideas Sérenda
keeps in hand before choosing. Keep it higher and it weighs a broader
range of possible openings, so one piece opens quite differently from the
next; keep it lower and it works from a narrower set, so openings start to
resemble one another across pieces.

<!-- knob: data/rules/sg_tunables.yaml::kopfmotiv_quality_threshold -->
**kopfmotiv quality min `(0.80)`** — How choosy Sérenda is about an
opening gesture before it will use one. Set it high and only its most
polished openings pass, so themes begin with real poise; set it low and
rougher, more surprising openings get through. Set it very high and it may
struggle to find any opening it considers good enough.

<!-- knob: data/rules/sg_tunables.yaml::kopfmotiv_span_fugue -->
**kopfmotiv span fugue `(5)`** — The widest range a *fugue* theme's
opening may cover — about a sixth. Fugue openings are kept deliberately
tighter than invention openings, because a fugue subject must overlap
cleanly with itself in stretto. Widen it for rangier fugue openings, at
some risk to that overlap.

<!-- knob: data/rules/sg_tunables.yaml::kopfmotiv_span_inv -->
**kopfmotiv span inv `(9)`** — The same limit for *invention* themes —
about a tenth. Inventions never face stretto, so they can afford roomier,
more sweeping openings. Widen it for bolder invention themes; narrow it to
rein them in.

<!-- knob: data/rules/sg_tunables.yaml::km_tonic_max_count -->
**kopfmotiv tonic max `(1)`** — How many times the home note may appear
*within the opening gesture itself*. Hammering the tonic at the very start
makes a theme sound static and obvious before it's begun. Allow more for
grounded, fanfare-like openings; keep it at one for openings that get
moving straight away.

<!-- knob: data/rules/sg_tunables.yaml::kopfmotiv_top_k -->
**kopfmotiv top-k `(5)`** — How many of its favourite openings Sérenda
carries forward to develop into full themes. Few means it commits to its
top one or two ideas; many means it explores a wider range of openings for
each piece (and takes a little longer to do it).

<!-- knob: data/rules/sg_tunables.yaml::km_max_notes_offset -->
**kopfmotiv head-note ceiling `(3)`** — How many notes the opening gesture
may run to, beyond the theme's basic length. Raise it to admit longer,
denser openings — six-note scale runs, hammered repeated-note figures —
that otherwise wouldn't fit; lower it for terser openings. A longer theme
already grants a roomier opening.

---

## Panel: subject · line

*Once the opening is set, Sérenda writes the rest of the subject. These
controls shape that continuation.*

<!-- knob: data/rules/sg_tunables.yaml::ascending_bonus -->
**ascending bonus `(10)`** — A gentle lean toward upward motion in the
body of the theme, in keeping with the affect's own tendency to rise. Turn
it up to push themes toward climbing, aspirational shapes whatever the
affect. One of the quieter influences here.

<!-- knob: data/rules/sg_tunables.yaml::figure_weight -->
**figure regularity `(100)`** — The loudest control in the panel. These
are the stock baroque shapes — turns, scale runs, broken chords — and this
sets how much the theme is built from them. High (its default towers over
the others) gives themes assembled almost entirely from classic shapes:
idiomatic and safe, but capable of sounding generic. Low frees the line
into stranger, more personal contours. The single biggest lever on whether
a theme sounds "correct" or "characterful."

<!-- knob: data/rules/sg_tunables.yaml::leap_bonus -->
**leap bonus `(10)`** — How much the body of the theme reaches for the
characteristic leaps that give it a memorable profile. Turn it up for
jumpier, more angular themes; turn it down for themes that mostly live by
step. It pulls against the stepwise control below — leaning heavily on
steps with leaps held in reserve keeps themes predominantly smooth.

<!-- knob: data/rules/sg_tunables.yaml::span_bonus -->
**span bonus `(30)`** — How much Sérenda favours a theme that uses a wide
range, up to the comfortable limit below. Wide themes feel bold and
instrumental; narrow ones feel contained and vocal. Turn it up for
sweeping themes.

<!-- knob: data/rules/sg_tunables.yaml::span_excess_penalty -->
**span excess penalty `(40)`** — How firmly Sérenda holds the theme within
that comfortable range. The counterweight to the control above — together
they say "be bold, but don't sprawl." Turn it up to clamp themes tightly
within the limit; turn it down to let an ambitious theme spill past it when
the music wants to.

<!-- knob: data/rules/sg_tunables.yaml::span_soft_limit -->
**span soft limit `(10)`** — The range a theme is encouraged to stay
within — about a tenth. Below it, width is welcomed; beyond it, Sérenda
starts to resist. This is the hinge the two controls above pivot around.
Raise it (and the hard ceiling below) to breed genuinely rangy, sweeping
themes.

<!-- knob: data/rules/sg_tunables.yaml::subject_max_span_diatonic -->
**subject max span `(14)`** — The widest a theme is ever allowed to range
— two octaves. A theme broader than this is refused outright. A safety
limit; you'll rarely need to lower it.

<!-- knob: data/rules/sg_tunables.yaml::subject_step_weight -->
**subject stepwise weight `(40)`** — How strongly the theme is steered to
move by step, taking its cue from the affect's own preference for stepwise
motion (lament walks more than joy). Turn it up for smoother, more singable
themes; turn it down to let the theme leap more freely. The natural
partner to the leap control above.

<!-- knob: data/rules/sg_tunables.yaml::tonic_max_recurrence -->
**tonic recurrence max `(2)`** — How often the theme may return to the
home note across its length. Hammering the tonic makes a theme feel static
and harmonically obvious. Allow more for grounded, tonic-anchored themes;
allow less to force the theme to keep moving away from home.

---

## Panel: subject · pair scoring

*How Sérenda chooses between finished theme-and-countersubject pairings,
and a few important controls hidden under "show all."*

<!-- knob: data/rules/sg_tunables.yaml::complementarity_min -->
**complementarity min `(0.3)`** — How strictly the theme and its
countersubject must take turns — one moving while the other holds. Turn it
up and the two lines interlock like gears, each filling the other's
silences; leave it low and they may move in lock-step, which sounds dull.
Raise it for livelier interplay.

<!-- knob: data/rules/sg_tunables.yaml::phase3_subject_cap -->
**subjects per kopfmotiv `(30)`** — How many complete themes Sérenda
writes from each opening before keeping the best one. More gives a
better-chosen theme but takes longer; fewer is quicker but less considered.

<!-- knob: data/rules/sg_tunables.yaml::reject_crossed_minor_second -->
**reject crossed minor second `(1)`** *(show all — the on-screen note for
this one is wrong; this is its real meaning)* — When on, Sérenda throws
out any pairing where the lower voice rises to sound a *semitone above* the
upper — a particular grinding half-step clash the ear catches at once.
Tellingly, a crossed whole-step and an ordinary uncrossed semitone are
both left alone; only this crossed half-step offends. Leave it on unless
you specifically want to hear that clash.

<!-- knob: data/rules/sg_tunables.yaml::line_span_soft_target -->
**line span soft target `(13)`** *(show all — on-screen note also wrong)*
— How wide a combined stretch the two voices are encouraged to stay within
during a statement. Keep it narrow for pairings that sit comfortably under
the hands; allow more and the two lines may spread further apart.

<!-- knob: data/rules/sg_tunables.yaml::line_span_excess_penalty -->
**line span excess penalty `(25)`** *(show all — on-screen note also
wrong)* — How firmly Sérenda holds the two voices within that comfortable
stretch. Turn it up and they rarely spread beyond it; turn it down and
they wander wider when the music tempts them.

<!-- knob: data/rules/sg_tunables.yaml::line_span_safety_ceiling -->
**line span safety ceiling `(16)`** *(show all — on-screen note also
wrong)* — The widest the two voices together are ever allowed to spread;
anything wider is refused, so both lines stay playable. A safety limit, not
a matter of taste.

<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.0 -->
<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.1 -->
<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.2 -->
<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.3 -->
<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.4 -->
<!-- knob: data/rules/sg_tunables.yaml::fugue_weights.5 -->
**fugue weights `[0.30, 0.25, 0.20, 0.12, 0.08, 0.05]`** *(show all — six
values)* — Which qualities matter most when Sérenda chooses a *fugue*
theme. The six, in order, are: how well the opening overlaps with itself
(stretto — the heaviest for a fugue); whether the pairing still sounds good
with the voices swapped top to bottom; how gracefully the theme survives
being answered at the fifth; whether the theme's two halves are distinct
enough to develop separately; how well-shaped the line simply is; and how
well the material survives being repeated at other pitches. They share a
fixed budget of emphasis, so favouring one eases another — push the first
up for a stretto-obsessed fugue, the fifth up to prize sheer melodic
beauty.

<!-- knob: data/rules/sg_tunables.yaml::invention_weights.0 -->
<!-- knob: data/rules/sg_tunables.yaml::invention_weights.1 -->
<!-- knob: data/rules/sg_tunables.yaml::invention_weights.2 -->
<!-- knob: data/rules/sg_tunables.yaml::invention_weights.3 -->
<!-- knob: data/rules/sg_tunables.yaml::invention_weights.4 -->
<!-- knob: data/rules/sg_tunables.yaml::invention_weights.5 -->
**invention weights `[0.30, 0.25, 0.18, 0.12, 0.10, 0.05]`** *(show all —
six values)* — The same six qualities, but ranked for an *invention*:
here, surviving repetition at other pitches leads (inventions live on
sequences), with self-overlap dropping to last (inventions don't need it).
Same trade-off — favouring one quality eases the rest. This is how you tell
Sérenda what an invention should be good at, as distinct from a fugue.

<!-- knob: data/rules/sg_tunables.yaml::gesture_mode_congruence_weight -->
**gesture mode congruence weight `(0.0)`** *(show all)* — Only matters when
ready-made head gestures are in play (gesture pool bias above zero). Each
borrowed gesture remembers the mode — bright major or shadowed minor — it
was mined from; this leans Sérenda toward gestures whose remembered mood
matches the current piece's. At zero it leans not at all and any fitting
gesture is as welcome as any other. Turn it up for openings whose character
chimes with the affect; it only nudges the ranking, and never overrides the
rules of consonance and voice-leading.

---

## Panel: episode rhythm transforms

*Episodes restate the theme in altered rhythm — quickened, broadened, or
dotted. Each setting is how often that treatment comes up. Set one to zero
to banish it; double it to hear it roughly twice as often.*

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.0.weight -->
**original `(1.0)`** — The theme in its plain rhythm, unchanged. The most
frequent by default, so you hear the theme straight most often. Lower it to
make rhythmic variation the rule rather than the exception.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.1.weight -->
**diminish one `(0.8)`** — A light quickening: one note of the theme split
in two, the rest left alone — a single flicker of faster motion. The most
common variation after the plain form. Raise it for frequent gentle
quickening.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.2.weight -->
**diminish two `(0.6)`** — A slightly busier quickening, two notes split.
More motion than the light version, still restrained. Raise it for episodes
that bustle a little more.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.3.weight -->
**diminish dotted `(0.5)`** — A quickening with a dotted, long-short lilt
rather than even notes — that characteristic baroque swing. Raise it for
more dotted, dancing episodes; zero it if you want only even subdivisions.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.4.weight -->
**diminish aggressive `(0.4)`** — The busiest quickening, several notes
split at once for a real flurry. Lowest by default because a little goes a
long way. Raise it for virtuosic, scurrying episodes — the showiest of the
bunch.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.5.weight -->
**augment `(0.5)`** — The theme broadened, its notes stretched longer — a
weightier, grander statement. Raise it for spacious episodes where the
theme looms large and slow; handy for building gravity before a close.

<!-- knob: data/episode/rhythm_transforms.yaml::transforms.6.weight -->
**augment head `(0.4)`** — Just the *opening* of the theme broadened while
the rest carries on at pace — a subtler way to spotlight the theme's
signature first notes without slowing everything. Raise it to give the
opening gesture a moment of grandeur.

---

## Panel: tension curves *(the draggable graph)*

*Not sliders but a shape you draw. Each named curve is the dramatic arc
across the whole piece — how much intensity (range, busyness, appetite for
clashes) Sérenda aims for from the opening (left) to the final bar
(right). Drag the dots to reshape it. One catch: only the curve named in
your Arc menu actually steers the piece; the rest are just on display.*

<!-- knob: data/rhetoric/tension_curves.yaml::arch.points -->
**arch** — A single climax about three-quarters through, then a gentle
release into the close. The classic, satisfying shape. Drag the peak
earlier or later to move the climax; lift the final dot for a less restful
ending.

<!-- knob: data/rhetoric/tension_curves.yaml::cumulative.points -->
**cumulative** — Intensity building steadily to the very last bar, with no
release. For pieces that should end at full stretch rather than winding
down. Flatten the early dots for a slow burn; steepen the end for a more
headlong finish.

<!-- knob: data/rhetoric/tension_curves.yaml::dramatic.points -->
**dramatic** — Already charged at the start, peaking early, then a long
descent. A front-loaded, theatrical shape — tension declared at once
rather than earned. Good for stormier affects.

<!-- knob: data/rhetoric/tension_curves.yaml::calm.points -->
**calm** — A low, gentle rise and fall that never gets very intense. For
serene, contained pieces. Lift the middle dot for a touch more shape
without drama.

<!-- knob: data/rhetoric/tension_curves.yaml::dance.points -->
**dance** — Light and buoyant throughout, with only a small lift in the
middle. Keeps a piece unweighted and on its toes rather than dramatic.

<!-- knob: data/rhetoric/tension_curves.yaml::episodic.points -->
**episodic** — Two waves of intensity with a dip between, instead of one
master climax. For pieces with two distinct dramatic surges. Drag the two
peaks to decide which wave dominates.

---

## Panel: genre · {genre}

*The structural frame handed to* every *piece of this kind — changing it
reshapes them all at once, so move it deliberately and listen afterward.*

<!-- knob: data/genres/{genre}.genre.yaml::subject_length_bars -->
**subject length (bars) `(3)`** — How many bars long the theme is — the
tune stated at the outset, answered in the other voice, then quoted at
every later entry. Two bars gives the compact original invention theme;
three gives a roomier theme and a more generous opening. Lengthening it
stretches every piece of this genre and changes all of its output — a real
structural decision, not a tweak.

---

## The gesture pool panel

*Chooses which ready-made opening gestures, gathered from real repertoire,
are available to the kopfmotiv — only relevant when "gesture pool bias" is
above zero.*

**min gestures `(3)`** — How widely a composer must have used an opening
figure before it's considered characteristic enough to offer. Low admits
rare, idiosyncratic openings; high keeps only a composer's signature,
oft-used gestures. The count beside each name updates as you move it.

**head window `(4)`** — How many opening notes count as "the opening" when
gathering these gestures. A longer window captures longer opening figures;
a shorter one focuses on terse, punchy openings. The counts shown are for
openings of exactly this length.

**composer checkboxes (+ all / none)** — Which composers' opening gestures
are on offer (Bach alone by default). Tick more to widen the stylistic
range of openings Sérenda can borrow; "all" and "none" toggle every box at
once. Each row shows how many of that composer's openings qualify at the
current settings.
