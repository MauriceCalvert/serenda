"""Draw a real Bach final from the corpus vocabulary (operator ruling 2026-08-21).

The cadence writer no longer stamps a hand-written clausula for a running final;
it draws one of Bach's actual finals (`data/cadences/bach_finals.json`, built by
tools/extract_bach_finals.py; where a slice's natives cannot vary, also the compound closes re-barred into
the piece's metre, `bach_finals_rebarred.json`, `cadence_line_walks.widens`), filtered to the ones APPROPRIATE for the piece's
last bars and seed-selected among the survivors -- seed demoted to a tiebreak
over an already-fitting set, never the selector over the whole heavy menu.

The draw is VOICE-COUNT-GENERAL (docs/Tier3_Design/unified_close.md). A TWO-voice draw takes the
two LANDING voices of any appropriate final (#0394, `finals_geometry.landing_voice_lines`): the
voice that sounds the top of the final sonority and the voice that sounds its bottom, each read whole.
It used to take the outer STRATA -- the top and bottom sounding pitch at each attack -- which jump to
another voice wherever the soprano rests or an inner voice crosses above it; wherever they never do,
the two readings are identical. A THREE-or-more-voice draw takes the true per-actuator VOICES of a
final with at least that many monophonic voices, reducing Bach's richer four- and five-part closes to
the essential N by register (soprano, bass, and the inner voice(s) nearest the middle) -- coherent
lines that fit a consort. A four-voice draw is the same machinery over four-voice sources.

Appropriateness, in order (the filters the operator agreed 2026-08-21):
  * mode           -- major vs minor, hard: a minor close on a major piece is wrong;
  * metre          -- the gesture has to fit the bar;
  * surface        -- a close Bach wrote for a body in the piece's running currency (the source
                      movement's, stored), or the close ruptures the running texture (the
                      cadenza_grande failure); its stamped motion is judged in the walk (RUNNING);
  * rooted close   -- the bass lands on the tonic; a two-voice close is the bare OCTAVE (soprano
                      on the tonic too), an N-voice close a FULL tonic triad with every voice
                      sounding at the resolution (no voice dropping out -- a thin close);
  * distinctness   -- a genuine multi-line clausula, not a monophonic slice;
  * soprano ambit  -- the top voice stays in a soprano range, not a reduction of a
                      thick texture whose HI line plunges onto inner voices.

STAMPABILITY (separate from appropriateness). render_retrieved stamps the gesture
verbatim, and output.score_source._validate asserts every onset and duration on the
1/32 legal note-carry grid (D008/L006, never quantised downstream). A final carrying a
sub-grid ornament note -- a written-out trill or a finer run, a 4.6% minority of the
vocabulary -- is a real, appropriate Bach final but not COMPOSABLE here: its ornament
detail is a sign / humanisation-layer value, not composed notes (constants_duration).
So the seeded draw walks from its index to the first STAMPABLE survivor, passing over
the unstampable ones. This is a representation constraint, not a musical filter, and
kept OUT of `_appropriate` deliberately: it leaves the seed->final map stable, so a
piece that already drew a stampable final is unchanged and only a would-be off-grid
draw is redirected (the Am seed-1004 crash: movement 1643's 1/64 leading-tone trill).

LANDING (also draw-time, alongside STAMPABILITY). The vocabulary carries a minority of
finals that do not ARRIVE: the resolving tonic octave is held no longer than the running
surface, so the figuration runs straight through the barline and the close halts rather
than lands (Bob: 'no held/broadened tonic'; BWV 988/592 ends on a single sixteenth). A
landed final BROADENS -- Bach's own overwhelmingly hold the resolving sonority longer than
the running note (corpus: 80% >= 2x the surface, the mode is a half note). `_lands` rejects
a non-arrival at the draw and the walk redirects to the next landing final. Like
STAMPABILITY it is kept OUT of `_appropriate` deliberately, so the seed->final map stays
stable and only a would-be non-arrival draw is redirected -- a piece that already drew a
landing final is unchanged.

RUNNING (also draw-time). The lines the piece will stamp must still run at least as fast as its
surface (`finals_surface.keeps_running`): read off the drawn lines, because Bach's window can run
16ths in the voices a reduction drops while the kept soprano and bass move in quarters. The ARRIVAL
may broaden as Bach's do -- the filter judges the motion's currency, never the window's median note
(`finals_surface` holds the corpus measurement).

A TWO-VOICE PAIR (also draw-time). The stored descriptors `_appropriate` reads were measured on
the outer strata and on every voice's verticals, so they cannot see the drawn pair: the walk passes
over a window whose final sonority is sounded by ONE voice (no pair to read), and applies the
distinctness contract to the two lines it actually draws (`finals_geometry.pair_distinctness`) --
a landing voice silent for most of the window leaves a monophonic slice the verticals hide. For a
final the strata never splice both equal what `_appropriate` already judged, so its verdict and the
seed->final map cannot move.

AUTHENTIC FRAME (also draw-time, asked by the Form: `authentic_frame`). The pair is a cadence only
if the cadence did not live in the voices the reduction drops; a Form whose two-voice close must be
a root-position V-I in its own two lines (the imitative Form's, operator ruling 2026-09-29) walks
past a frame whose bass never steps from the dominant root to the tonic
(`finals_clausula.states_authentic_bass`: BWV 604's chorale-prelude close, the organ tonic pedals),
and past a pair that never sounds the leading tone (`finals_clausula.states_leading_tone`: BWV 1002's
frame, a bare-fifth dominant heard "modal" in the Scarborough partite), or whose bass is not on the
tonic when the top arrives (`finals_clausula.arrives_together`: BWV 839, whose bass rests on the final
downbeat in Bach and is held over it in the frame). Like LANDING it leaves the seed->final map stable:
only a would-be non-cadence draw is redirected.

No fallback (L030): the skip chooses a different real, appropriate final, never a
degrade; if NO survivor is stampable and landing (a gap in the vocabulary or the brief),
that is surfaced by a throw -- never a silent quantise or a stamped-clausula fallback.

PREVENTED, not only detected (D010). Each walk is a generator (`outer_frame_finals`, and
`cadence_retrieval_voices.voice_finals`) read by the draw AND by `final_coverage.final_drawable`,
the predicate the brief resolver filters its metre draw through: a piece is only ever given a
metre its close can be drawn in, for its mode, surface and voice count. The throw here stays as
the guard for a caller that bypasses the resolver.
"""

import json
from collections.abc import Iterator
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from common.constants import (
    CLOSE_ROW_LANDING_FRAME,
    CLOSE_SEAT_SHARED,
    CADENCE_BACH_FINALS_PATH,
    CADENCE_BACH_FINALS_REBARRED_PATH,
    CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES,
    CADENCE_RETRIEVAL_MIN_DISTINCTNESS,
)
from common.constants_duration import LEGAL_GRID
from common.domain import RetrievedFinal
from playability.playability_reach_model import InstrumentReach
from cadence.cadence_line_sources import line_source, row_source
from cadence.finals_clausula import arrives_together, states_authentic_bass, states_leading_tone, tonic_triad_pcs
from cadence.finals_geometry import landing_voice_lines, pair_distinctness
from cadence.final_hold import holdable
from cadence.final_seat import is_seatable
from cadence.finals_surface import closes_a_matching_body, keeps_running
from theory.grid_harmony_warrant import key_contract_licit
from theory.metre import bar_length

# The onset/duration grid the stored floats round to: musical durations are
# multiples of a 192nd of a whole note (covers 32nds and triplet subdivisions),
# so this recovers the exact Fraction from the JSON's rounded decimal.
_DURATION_GRID: int = 192


@lru_cache(maxsize=1)
def _natives(path: Path = CADENCE_BACH_FINALS_PATH) -> tuple[dict, ...]:
    """Bach's own closing windows, loaded and cached once (A005: read-only data)."""
    finals = tuple(json.loads(path.read_text(encoding="ascii"))["finals"])
    assert finals, f"empty final-cadence vocabulary at {path}"
    return finals


@lru_cache(maxsize=1)
def _library(path: Path = CADENCE_BACH_FINALS_PATH,
             rebarred: Path = CADENCE_BACH_FINALS_REBARRED_PATH) -> tuple[dict, ...]:
    """The WIDENED vocabulary: the natives and the compound closes RE-BARRED into their sibling metres (his ruling
    (a1), 2026-10-02). A walk reads it only where its natives cannot vary (`cadence_line_walks.widens`); the brief's
    metre filter (`final_coverage`) reads it whole, since a widened walk is what such a slice draws."""
    views = tuple(json.loads(rebarred.read_text(encoding="ascii"))["finals"])
    assert views and all(tuple(e["rebarred_from"]) != tuple(e["metre"]) for e in views), (
        f"{rebarred}: the re-barred closes must be non-empty, each in a metre other than its movement's own -- "
        f"re-mine with tools/extract_bach_finals_rebarred.py")
    return _natives(path) + views


def vocabulary(*, widened: bool) -> tuple[dict, ...]:
    """The finals a walk reads: the natives, or the widened vocabulary (`_library`)."""
    return _library() if widened else _natives()


def _frac(x: float) -> Fraction:
    """Recover the exact musical Fraction from a stored rounded decimal."""
    return Fraction(x).limit_denominator(_DURATION_GRID)


def _voices_frac(entry: dict) -> tuple:
    """The entry's true per-actuator voices as exact-Fraction (onset, dur, midi) lines, top ->
    bottom (`finals_geometry.voice_lines`, stored by the miner) -- the source of every draw."""
    return tuple(
        tuple((_frac(o), _frac(d), int(m)) for o, d, m in line) for line in entry["voices"])


def _two_voice_lines(entry: dict) -> tuple | None:
    """The entry's two-voice close, (soprano, bass) exact-Fraction (onset, dur, midi) lines, or None
    where one voice sounds the whole final sonority -- read from the true ``voices``, never the stored
    ``verticals``: a vertical is a per-attack pitch SAMPLE that cannot say whether a pitch is held or
    struck again (#0352), nor which voice sounds it (#0394). See `finals_geometry.landing_voice_lines`.
    """
    return landing_voice_lines(_voices_frac(entry))


def _pair_is_distinct(entry: dict, lines: tuple) -> bool:
    """The distinctness contract on the pair actually drawn (module docstring, A TWO-VOICE PAIR)."""
    return pair_distinctness(_voices_frac(entry), lines) >= CADENCE_RETRIEVAL_MIN_DISTINCTNESS


def _composable_on_grid(lines: tuple) -> bool:
    """True when every onset AND duration of EVERY line lands on the 1/32 legal note-carry grid
    (LEGAL_GRID). render_retrieved stamps the gesture verbatim, and output.score_source._validate
    asserts both onset and duration on that grid (D008/L006), so a final with a sub-grid ornament
    note (a written-out trill or a finer run) is not STAMPABLE and is passed over at the draw --
    never quantised downstream. A representation constraint, kept out of `_appropriate` (see the
    module docstring, STAMPABILITY)."""
    return all(
        (onset / LEGAL_GRID).denominator == 1 and (dur / LEGAL_GRID).denominator == 1
        for line in lines for onset, dur, _midi in line
    )


def _appropriate(
    entry: dict, *, mode: str, metre: tuple[int, int], subdivision: Fraction,
) -> bool:
    """Every appropriateness filter, ANDed. See the module docstring.

    Reads the stored OUTER-frame descriptors (`final_pc_hi/lo`, `distinctness`, `hi_range`),
    measured by the miner on the outer strata and the verticals: the top and bottom of the final
    sonority are the notes every reduction ends on, so these characterise the close for every voice
    count. The drawn lines (a two-voice pair's own distinctness, the inner voices' triad landing,
    FIT) are judged later, on the chosen final.

    The BASS roots the close on the tonic, and the SOPRANO lands on it too: the landing frame's close
    is the bare tonic OCTAVE (14/15 of Bach's inventions). This is the landing-frame row's filter alone
    (`cadence_line_sources`); a three-or-more-line close is the actuator-voices row's, whose soprano may
    take any tonic-triad pc (`cadence_retrieval_voices._n_voice_appropriate`), so the voice-count branch
    this filter carried for it was dead and went at S1.0 C15."""
    hi_rel: int = (entry["final_pc_hi"] - entry["tonic_pc"]) % 12  # lawcheck: L028 pc relative to tonic
    return (
        entry["mode"] == mode
        and tuple(entry["metre"]) == metre
        and closes_a_matching_body(entry, subdivision=subdivision)
        and entry["final_pc_lo"] == entry["tonic_pc"]   # the bass roots the close
        and hi_rel == 0                                 # the soprano lands on the tonic: the octave
        and entry["distinctness"] >= CADENCE_RETRIEVAL_MIN_DISTINCTNESS
        and entry["hi_range"] <= CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES
    )


# A retrieved final is only a proper gesture if its lines stay distinct and singable.
# `_appropriate`'s `distinctness` is an aggregate and misses two local defects the mining left in a
# few finals: a run of simultaneous UNISONS where two neighbouring lines collapse to the same trill
# (-> a parallel_perfect run of unisons -- distinct from the idiomatic tonic OCTAVE close), and an
# unsingably wide internal leap once the gesture is floor-seated (a low pedal jumping up to that
# unison trill). Both are rejected at the draw; a fit final is drawn instead, or the draw throws
# (no fallback, L030).
_MAX_GESTURE_INTERNAL_LEAP: int = 24   # semitones -- unsingable internal gesture-leap ceiling
_MIN_UNISON_RUN_REJECTED: int = 2      # two consecutive simultaneous unisons already read as parallel


def _lines_fit(lines: tuple) -> bool:
    """False for a degenerate retrieved gesture: any line with an unplayable internal leap, or any
    pair of ADJACENT lines that collapses to a simultaneous-unison RUN. See
    `_MAX_GESTURE_INTERNAL_LEAP`.

    Generalises the two-voice fit to N strata: the unison-run test runs between NEIGHBOURS
    (top/inner, inner/bass), which is exactly the hi/lo pair when there are two lines. A long run
    (a voice resting near the cadence, its strata doubling the neighbour) is correctly rejected --
    a doubled inner voice is not a clean three-voice close, so the draw walks on to a final whose
    voices all sound through the cadence."""
    for line in lines:
        for (_o0, _d0, a), (_o1, _d1, b) in zip(line, line[1:]):
            if abs(b - a) > _MAX_GESTURE_INTERNAL_LEAP:
                return False
    for upper, lower in zip(lines, lines[1:]):
        lower_at: dict[Fraction, int] = {onset: m for onset, _d, m in lower}
        run: int = 0
        for onset, _d, m in upper:
            run = run + 1 if lower_at.get(onset) == m else 0
            if run >= _MIN_UNISON_RUN_REJECTED:
                return False
    return True


def _no_unwarranted_chromatic(lines: tuple, *, mode: str, tonic_pc: int) -> bool:
    """False when a line carries a tone outside the final's OWN key contract
    (`grid_harmony_warrant.key_contract_licit`: a tone of the key's own scale forms -- a minor
    final's raised 6/7 are its own -- or a chromatic resolving by semitone within its line). Applied
    only to the TWO-VOICE (bare-octave) draw: a three-or-more-voice close is a real Bach full-triad
    cadence whose cadential chromatics (a Picardy third, a raised 4 to the dominant) this contract does
    not name. The deployment gate holds the stamped gesture to the SAME contract again (L010's
    retrieved-gesture clause, `piece_checker_chromatic`), because the grid over a retrieved final is a
    half-bar annotation that does not follow the gesture's harmony; `chord_not_stated` and
    `unrooted_arrival` are scoped out of the span altogether (driver_pipeline `retrieved_spans`)."""
    return all(
        key_contract_licit(pitch=m, next_pitch=line[i + 1][2] if i + 1 < len(line) else None,
                           tonic_pc=tonic_pc, mode=mode)
        for line in lines for i, (_o, _d, m) in enumerate(line))


def _closes_on_triad(lines: tuple, *, mode: str, tonic_pc: int) -> bool:
    """True iff EVERY line's final note lands on a tonic-triad pitch class -- the full-triad close.
    `_appropriate` already gates the bass (root) and soprano from the stored outer frame; this adds
    the INNER voices, whose finals are known only once the strata are drawn. A no-op for a two-voice
    draw (its two lines are the gated outer frame, both already on the tonic)."""
    triad: frozenset[int] = tonic_triad_pcs(mode)
    return all((line[-1][2] - tonic_pc) % 12 in triad for line in lines)  # lawcheck: L028 pc rel tonic


def _lands(lines: tuple, *, metre: tuple[int, int], subdivision: Fraction, bars: int) -> bool:
    """False for a retrieved final that does not ARRIVE -- its resolving tonic sonority is held no
    longer than the piece's own running motion, so the surface runs straight through the barline and
    the close halts rather than lands (Bob: 'no held/broadened tonic', a non-arrival). A landed final
    BROADENS: Bach's own finals overwhelmingly hold the resolving sonority longer than the running
    note (corpus: 80% hold >= 2x the surface, the mode is a half note), and the minority that merely
    run through are the ones the ear rejects (BWV 988/592: a Goldberg variation whose final G-octave
    is a single sixteenth, the last note of the run).

    The resolving sonority is held to the barline by render_retrieved, so its rendered length is
    `bl*bars - arrival_onset` (all lines resolved -> the LATEST last onset). It must exceed the
    piece's running_subdivision: a final held one surface note is the figuration continuing, not a
    cadence.

    A draw-time musical reject kept OUT of `_appropriate` deliberately (like STAMPABILITY and
    `_lines_fit`): it leaves the seed->final map stable, so a piece that already drew a landing final
    is unchanged and only a would-be non-arrival draw is redirected to the next appropriate, landing
    final (module docstring, LANDING)."""
    end: Fraction = bar_length(metre=metre) * bars
    held: Fraction = end - max(line[-1][0] for line in lines)
    return held > subdivision


def _sounds_through(lines: tuple, *, metre: tuple[int, int], bars: int) -> bool:
    """False for a drawn close whose voice is SILENT until its last downbeat: every line must sound before the
    window's final bar, as `_lines_fit` asks a close's voices to sound through the cadence. A many-actuator
    final reduced by register can hand a voice that only strikes the closing chord -- BWV 207/6's ritornello
    gave fugue4 C/1 and capriccio C/1002 three treble notes over one held bass for an ending (dcml_programme.md
    S6). A one-bar window has no earlier bar, and passes. A draw-time reject like `_lands`."""
    last_downbeat: Fraction = bar_length(metre=metre) * (bars - 1)
    return all(line and line[0][0] < last_downbeat for line in lines) if bars > 1 else True


def draw_retrieved_final(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int, voice_count: int,
    tonic_pc: int, compasses: tuple[tuple[int, int], ...], authentic_frame: bool, one_body: InstrumentReach | None,
    close_one_body: bool = False,
) -> RetrievedFinal:
    """The appropriate Bach final for a running piece at ``voice_count`` voices, seed-picked among
    the fit.

    The close's line-source row picks the walk (`cadence_line_sources`, S1.0 C15). A TWO-voice draw, the
    landing frame, takes the two landing voices of any appropriate final (#0394). A three- or four-voice
    draw, the actuator voices, takes the true per-actuator VOICES of a final, reducing Bach's richer
    closes to the essential N by register (`cadence_retrieval_voices`, a split for M008). Both start at the seeded
    index and walk to the first STAMPABLE, FIT, LANDING, SEATABLE survivor (no fallback, L030).
    ``authentic_frame`` is the Form's (`CompositionModel.final_frame_authentic`): the landing frame then
    also walks past a pair that is no V-I in its own two lines (AUTHENTIC FRAME, module docstring).

    SEATABLE is the piece-dependent one (#0481): the gesture moves by whole octaves only, so one
    narrower than the compass can still have no placement that fits, and the renderer then has no
    move left -- `invention G/1002` closed on G6 over an F6 ceiling because dropping an octave would
    have put its bass under the keyboard. `tonic_pc` and `compasses` (in close order, the compass the
    CHECKER gates on) are what make that decidable here, where another final can still be walked to,
    rather than at the render where it cannot.

    The close is ONE body (its one-body row, Bach's spacing) where ``one_body`` gives its hands or ``close_one_body``
    says its separate players share one keyboard (toccata_implement.md S4h.3); only the hands are held to a reach."""
    from cadence.cadence_line_walks import draw_row_final  # function-level: breaks the import cycle
    return draw_row_final(source=line_source(voice_count=voice_count, one_body=one_body is not None or close_one_body),
                          mode=mode,
                          metre=metre, subdivision=subdivision, reach=one_body,
                      variant=variant, voice_count=voice_count, tonic_pc=tonic_pc, compasses=compasses,
                      authentic_frame=authentic_frame)


def seatable_in(
    *, final: RetrievedFinal, tonic_pc: int, compasses: tuple[tuple[int, int], ...],
    reach: InstrumentReach | None = None,
) -> bool:
    """Whether this final has a legal whole-octave seat in a piece whose tonic is ``tonic_pc``
    (#0481), by its own row's seat convention (`RetrievedFinal.line_source`, S1.0 C16). The key delta
    is the draw's own: a final is transposed by pitch class, so WHICH key the piece is in decides
    where the gesture lands and therefore whether it fits at all."""
    return is_seatable(
        lines=final.lines,
        delta_pc=(tonic_pc - final.source_tonic_pc) % 12,  # lawcheck: L028 pc minus pc, mod 12 = the transposing pc delta
        compasses=compasses, shared=row_source(row=final.line_source).seat == CLOSE_SEAT_SHARED) and (
        reach is None or holdable(lines=final.lines, reach=reach))


def draw_outer_frame(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
    tonic_pc: int, compasses: tuple[tuple[int, int], ...], authentic_frame: bool, widened: bool,
) -> RetrievedFinal:
    """The two-voice outer-frame draw: the first SEATABLE final of the seeded walk
    (`outer_frame_finals`, over the *widened* vocabulary or the natives). The frame moves as ONE body, so its two
    lines must fit their compasses under a SHARED shift (#0481)."""
    drawn: RetrievedFinal | None = next(
        (f for f in outer_frame_finals(
            mode=mode, metre=metre, subdivision=subdivision, variant=variant, authentic_frame=authentic_frame,
            widened=widened)
         if seatable_in(final=f, tonic_pc=tonic_pc, compasses=compasses)), None)
    assert drawn is not None, (
        f"no appropriate, STAMPABLE, FIT, LANDING two-voice Bach final for mode={mode} "
        f"metre={metre[0]}/{metre[1]} at a running {subdivision} surface"
        f"{' whose own two lines state a V-I (authentic_frame)' if authentic_frame else ''}: none closes a body in that "
        f"currency with the motion reaching its close, or every one carries sub-1/32 ornament detail, "
        f"collapses to a unison run / an unplayable leap, runs through the barline, or has no distinct "
        f"landing pair. The brief resolver offers only metres final_coverage.final_drawable admits, so "
        f"a caller bypassed it -- widen the vocabulary or the brief (no fallback, L030). It may also "
        f"be that every fit final is UNSEATABLE in compasses {compasses} for tonic pc {tonic_pc} "
        f"(#0481): the gesture shifts by WHOLE OCTAVES, so a narrow compass can admit none even "
        f"where each line alone would fit -- widen the compass or the finals vocabulary"
    )
    return drawn


@lru_cache(maxsize=None)
def _outer_frame_pool(*, mode: str, metre: tuple[int, int], subdivision: Fraction,
                      widened: bool) -> tuple[dict, ...]:
    """The appropriate two-voice finals in walk order (movement id) -- a pure function of the request."""
    return tuple(sorted(
        (e for e in vocabulary(widened=widened)
         if _appropriate(e, mode=mode, metre=metre, subdivision=subdivision)),
        key=lambda e: e["movement_id"]))


def outer_frame_finals(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int, authentic_frame: bool, widened: bool,
) -> Iterator[RetrievedFinal]:
    """Every STAMPABLE, FIT, LANDING two-voice final -- the landing voices (soprano, bass) of an
    appropriate final (#0394) -- in the seeded walk order: from the pool index ``variant`` selects,
    round the whole pool once. The walk passes over a final with no two-voice pair to read (A
    TWO-VOICE PAIR, module docstring) and, when ``authentic_frame``, over a pair whose bass never
    steps from the dominant root to the tonic, never sounds the leading tone, or does not arrive together
    (AUTHENTIC FRAME). Empty when nothing survives; since
    the walk visits every member from any start, whether it is empty does not depend on ``variant``."""
    pool: tuple[dict, ...] = _outer_frame_pool(mode=mode, metre=metre, subdivision=subdivision, widened=widened)
    count: int = len(pool)
    for step in range(count):
        cand: dict = pool[(variant + step) % count]  # lawcheck: L028 pool index, not a musical quantity
        lines: tuple | None = _two_voice_lines(cand)
        if lines is None or not _pair_is_distinct(cand, lines):
            continue
        if (_composable_on_grid(lines)
                and _closes_on_triad(lines, mode=cand["mode"], tonic_pc=cand["tonic_pc"])
                and _lines_fit(lines)
                and _no_unwarranted_chromatic(lines, mode=cand["mode"], tonic_pc=cand["tonic_pc"])
                and _lands(lines, metre=metre, subdivision=subdivision, bars=cand["bars"])
                and keeps_running(lines, subdivision=subdivision)
                and (not authentic_frame
                     or (states_authentic_bass(lines[1], tonic_pc=cand["tonic_pc"], mode=cand["mode"])
                         and states_leading_tone(lines, tonic_pc=cand["tonic_pc"])
                         and arrives_together(lines, tonic_pc=cand["tonic_pc"])))):
            yield RetrievedFinal(bwv=cand["bwv"], source_tonic_pc=cand["tonic_pc"], bars=cand["bars"], lines=lines,
                                 rebarred_from=tuple(cand["rebarred_from"]) if "rebarred_from" in cand else None,
                                 line_source=CLOSE_ROW_LANDING_FRAME)


