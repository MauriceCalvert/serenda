# lawcheck: M008 analysis tool -- the S0 N=3 feasibility census: a flat list of single-purpose window builders and admissibility rows over the engine's own seat functions, and the table that stages them
"""census_nvoice_seats -- the S0 feasibility census at N=3 in the engine's own seat geometry (R6 x R7).

Design: docs/Tier3_Design/prelude_voices.md revision 4, sec 4.5 ("S0 feasibility census ... decides R7
and predicts S2") and sec 10 S0 (prediction: "R7(a) with R6(a) needs k=2 in top-runner D.trade windows").
Options, as revision 2's rulings file stated them:
  R6(a) ear-tuned homes: runner home = the runner's seat target (64 / 52) + the develop lift; principal home =
        the principal's seat target, lifted above a bass runner (52 under a top runner, 76 under a bass runner).
        Both are `register.span_frame.seat_target` over the seat targets HEAD's prelude texture preset names,
        resolved on the census formation (nvoice_parts.md S3.3, the parts core's K4).
  R6(b) (a), but the TOP principal over a bass runner takes the rank frame's docked home.
  R6(c) all outer homes from the rank frame: each outer rank's state home in that runner state.
  R7(a) 8 semitones (FIGURATION_SUPPORT_CLEARANCE), runner seat to middle seat.
  R7(b) the mined floor in lane geometry: runner lane extreme (fig_seat_window's reserve) to middle seat
        >= the frame's companion_runner floor (Bach p10, the preludes_3v rank frame), read on the bar set each
        floor's own definition named ('each_floor_own_bars').
  b_all_sounding  R7(b) with that floor RE-READ on one stated bar set, the lone-runner bars in which every rank
        sounds ('all_sounding_bars'), which is the bar set A2's floor is read on. Both R7(b) readings are
        censused side by side: they were staged while R7 was owed, and R7 was then ruled (b) on this one (sec 9
        ruling 1). This tool states the evidence; it does not choose between them.
  a_lane  DIAGNOSTIC ONLY, never a ruled option: 8 semitones measured from the runner's LANE extreme instead of
        its seat. Revision 2's R7 evidence measured the 8 that way (fig_seat_window's 2-step reserve), so this
        row reproduces that reading beside the ruled rows. The prediction below is stated in SEAT geometry and
        is read on R7(a): where it failed, it failed in that seat geometry -- not for want of the lane cushion.

WINDOWS ARE AN ENUMERATION, NOT PLANS. There is no N=3 plan before S2, and revision 4 keeps S0 to HEAD
production functions with no new code in src/, so a window here is one chord in one key: 24 keys x the
seven natural triads + the dominant triad (minor keys) + V7, crossed with the cell pool's (up, down)
reaches, the develop lift, every runner seat the trajectory's leash admits, and each piece's phi and reach
in that runner state (a piece whose phi in the state is unmeasured, under 3 bars, does not enter it). Every seat comes from an engine function, imported and never restated:
  runner seat    register.skeleton.octave_seats over register.seat_window.fig_seat_window, within
                 planner.figure_register_trajectory.REGISTER_LEASH of the home (+ DEVELOP_HOME_LIFT);
                 R6(c)'s frame home is converted to seat space by planner.register_script_costs.voice_candidates.
  principal      HEAD's pick is register.support_seat.support_octave over octave_seats (the render's own set,
                 sec 4.5 "From S1.3"); the R9(a) re-request order is every other seat clearing the runner
                 by 8 on its own side, nearest the home first. A1 (8, hard from S1.3) is required.
  pedal window   runner = voice_base_pos with realize_broken_chord.arpeggio_summit_offset at the runner's
                 seat target (realize_span's own computation); principal = register.skeleton.pedal_midi at the
                 principal's seat target, degree from the D.pedal recipe; no A1 (HEAD's holder has none).
  middle         member seats: pitch class in chord_pcs, raised pcs excluded (A3), strictly between the
                 outer seats, inside the keyboard-union compass (R14(b), Scoring.voice_compass), A2 against
                 the principal (frame companion_companion floor), A4 playability.body_can_hold at the R8(b)
                 hand span (`playability.playability_body_reach.body_reach` at 12, read off `keyboard_3`'s
                 body by `ruled_hand_span`, its one home since KB3.0), and (the design's candidate set) within the middle rank's reach of its phi home:
                 lower active home + phi x (upper - lower), the runner's lane centre and the principal's home
                 being the active outer homes.
THE FRAME is the promoted 3-row artefact, `data/mined/preludes_3v/register_frame.yaml`, read through
production's `planner.register_frame_load` (S2.2; the S0 reader this census was written against retired into
it), so the census and the plan read one frame through one loader. Since the parts core's K7 the frame is keyed
by ROW name, each corpus rank written under its row (`common.constants_rank.ROW_OF_RANK`: top -> upper, mid ->
middle, bass -> lower); the census keeps its rank words in every cell and report key and reads the frame through
that map (`FRAME_ROWS`), refusing a frame whose rows are not the census's ranks in register order. Its S2 RANK
FIELDS -- the runner-state homes, phi, the middle row's reach and the floors -- left the engine's row schema at the
parts core's K8, values unchanged: the census reads them from the staged `data/mined/nvoice/frame_ranks_3v/
register_frame_ranks.yaml` through `register_frame_ranks_load`, which refuses a file that is not the promoted
frame's own (corpus stamp, slice, rows and movements), so every cell still reads one mine.
NOT CENSUSED, written into the output: D.sequence.* (principal idiom unruled, R15), D.solo (tacet), the
pedal WALK holder (its pitch is chosen at render from the previous bar), hold patterns (they need window
sequences: S2's dark reporter), quality ownership (a ranked want the runner can meet, sec 4.8), and HEAD's
state-bar JOINT COST: a window has no previous bar here, so every runner seat is leashed +-7 of its home
(`leashed_seats`, the rule stated once, which S2's dark reporter reads against HEAD's joint cost), which is
HEAD's rule for a MARCHING bar only (`figure_register_trajectory.seated_root`). The deviation is measured, not
argued: `leash_sensitivity` re-runs every `state` cell with the leash removed and reports every share that moves.

PRIVATE CROSS-MODULE READ, into src/ (promotion owed, with the exact site):
`composition_model.device_schedule_cells._load_vocab`. `planner.figure_register_trajectory.REGISTER_LEASH` and
`.DEVELOP_HOME_LIFT` were promoted at S2.2, and `register.support_seat.support_octave` and
`register.skeleton.root_degree_in_frame` at S1.0 C10.
It IS the engine's own reading of the cell pool, and the census exists to read HEAD's seat rules rather than
restate them, so restating it here would be the worse defect. Promote it where it lives (one rename, plus its
callers) in a commit that may touch src/.

PREDICTION, stated before the census ran: over top-runner spun root-seat windows (D.trade / D.imitate /
D.modulate share this seat geometry) with develop 'state', under R7(a) + R6(a) and the design's candidate
set, "needs k=2" HOLDS iff the pool-weighted median outer seat span (runner seat minus the first admissible
principal candidate in R9(a) order) is >= 24.

  .venv\\Scripts\\python.exe tools\\research\\census_nvoice_seats.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import bisect
import dataclasses
import functools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Iterator, Mapping, Sequence

import yaml

from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from common.constants import FIGURATION_SUPPORT_CLEARANCE, PITCH_CLASS_NAMES_MIXED
from common.constants_formation import SIDE_BELOW
from common.constants_rank import RANK_NAMES, ROW_OF_RANK
from common.domain import HarmonicSlot, Instrument, Scoring
from common.domain_seat_targets import SeatTargets
from common.seat_targets_load import piece_seat_targets
from composition_model.device_schedule_cells import _load_vocab
from composition_model.device_schedule_geometry import GRAMMARS_DIR, recipes
from driver_scoring import GENRES_DIR, scoring_from_formation
from mix.consort_loader import load_consort_binding
from planner.figure_register_trajectory import DEVELOP_HOME_LIFT, REGISTER_LEASH
from planner.register_frame_load import REGISTER_FRAME_FILE, RegisterArtefact, load_register_frame
from planner.register_rank_rows import RegisterMovement
from planner.register_script_costs import voice_candidates
from planner.texture_preset_load import load_texture_preset
from playability.playability_reach_model import InstrumentReach
from playability.playability_body_reach import body_can_hold, body_reach, ruled_hand_span

R8_HAND_SPAN: int = ruled_hand_span()   # R8(b), read off keyboard_3's body (KB3.0)
from realizer.realize_broken_chord import arpeggio_summit_offset
from register.seat_window import cell_reach, fig_seat_window
from register.skeleton import key_pos_midi, octave_seats, pedal_midi, root_degree_in_frame, voice_base_pos
from register.support_seat import support_octave
from register.span_frame import seat_target
from theory.chord_spelling import identify_quality, quality_pcs
from theory.grid_harmony import alterations_from_chord, dominant_triad_pcs, natural_scale_pcs, triad_pcs

import nvoice_corpus as nc
from mine_register_frame_ranks import SLICE_3V, promoted_artefact
from nvoice_code_state import REPO
# The frame's S2 rank fields, staged beside the census tools since the parts core's K8 (read joined to the frame).
from register_frame_ranks_load import FLOOR_BAR_SETS, FrameRanks, RankFloors, RankMovement, load_frame_ranks

TOPIC = "seat_census_3v"
CENSUS_FILE = "census.yaml"
INSTRUMENT = "harpsichord"
VOICES = 3
CONSORT = "harpsichord"   # the 3-part keyboard consort (formation keyboard_3_rh: the middle on the right hand)
PRELUDE_GENRE_FILE = "prelude.yaml"     # the cell pool HEAD's prelude draws from (its schedule_type)
# The formation whose per-formation genre keys (KB3.4) the census reads: HEAD's TWO-voice keyboard prelude, the reading
# every census measurement was made against before the genre admitted three (named, so a change of the default
# binding never silently changes what the census measures).
REFERENCE_FORMATION = "keyboard_2"
PEDAL_DEVICE = "D.pedal"
DEGREES = range(1, 8)
MINOR_SUFFIX = "m"
DOMINANT_OFFSET = 7                     # the dominant root, semitones above the tonic
DIATONIC_STEPS = 7                      # diatonic positions per octave (octave_seats' pos = octave * 7 + degree - 1)
K2_SPAN = 2 * nc.OCTAVE                    # "k=2 (outer seat span >= 24)"
DOM7 = "dom7"
DECIMALS = 3
SPAN_QUANTILES = (0.10, 0.50, 0.90)
DEVICE_SPUN = "spun_root_seat"
DEVICE_PEDAL = "pedal_drone"
# TWO vocabularies on purpose, and NOT a selector: this list is REPORTED once
# (`devices_sharing_the_spun_root_seat`) and nothing is ever filtered by it. `D.*` are corpus device labels
# (`nvoice_device_labels.DEVICE_PRECEDENCE`); `migration` is an engine BREAK EVENT kind
# (`planner.break_grammar_vocabulary.EVENT_KINDS`), which shares the spun root seat and has no corpus label.
# #0524 read it as a device selector matching nothing; it is not one, and saying so here is the fix.
SPUN_DEVICES = ("D.trade", "D.imitate", "D.modulate", "migration")
DEVELOPS = ("state", "descend", "ascend")
STATE_DEVELOP = DEVELOPS[0]                 # the develop whose HEAD bar has no hard leash (joint cost)
LEAD_TOP, LEAD_BASS = "soprano", "bass"
R6_OPTIONS = ("a", "b", "c")
R6_EAR, R6_EAR_DOCKED_TOP, R6_FRAME = R6_OPTIONS
R7_OPTIONS = ("a", "b")
R7_CLEAR, R7_LANE_FLOOR = R7_OPTIONS
R7_LANE_FLOOR_ALL_SOUNDING = "b_all_sounding"   # R7(b) with its floor re-read on A2's own bar set
R7_LANE_DIAGNOSTIC = "a_lane"               # NOT a ruled option: revision 2's arithmetic, 8 from the lane extreme
R7_CENSUSED = R7_OPTIONS + (R7_LANE_FLOOR_ALL_SOUNDING, R7_LANE_DIAGNOSTIC)
# Which frame floor reading each lane-floor option reads. Both were censused before R7 was ruled (b), on
# all_sounding_bars (sec 9 ruling 1), and both stay censused: the census states the ruling's evidence, not the ruling.
R7_FLOOR_BAR_SET: Mapping[str, str] = {R7_LANE_FLOOR: FLOOR_BAR_SETS[0],
                                       R7_LANE_FLOOR_ALL_SOUNDING: FLOOR_BAR_SETS[1]}
RANK_TOP, MID, RANK_BASS = RANK_NAMES[VOICES]   # the rank vocabulary's production home (common.constants_rank)
# The frame's rows, one per census rank in register order (the parts core's K7: each rank is written under its row,
# `ROW_OF_RANK`). Every frame read goes through these; every cell and report key keeps the rank word.
FRAME_ROWS: tuple[str, ...] = tuple(ROW_OF_RANK[rank] for rank in RANK_NAMES[VOICES])
MID_ROW: str = ROW_OF_RANK[MID]
RANK_OF_FRAME_ROW: Mapping[str, str] = dict(zip(FRAME_ROWS, RANK_NAMES[VOICES]))
LEASH_DEVIATION_KEY = f"HEAD's joint cost on a {STATE_DEVELOP} bar (figure_register_trajectory.py:230-247)"
NOT_CENSUSED = {
    "D.sequence.up / D.sequence.down": "principal idiom unruled (R15): HEAD's shadow is locked to the figure note by "
                                       "note and the suspension leans at render, neither is a root seat",
    "D.solo": "every non-runner is tacet (sec 4.4 presence)",
    "pedal walk holder (walk 93 / drone 7)": "the walker picks a chord tone per bar at render from its previous pitch; "
                                             "its seed pitch is the drone censused here",
    "hold-pattern feasibility": "needs consecutive windows of a plan; S2's dark reporter measures it",
    "quality ownership": "a ranked want the runner can meet in its window notes (sec 4.8), not a seat row",
    LEASH_DEVIATION_KEY:
        f"a window here has no previous bar, so the census cannot minimise |m - home| + |m - prev| and leashes "
        f"every runner seat to +-{REGISTER_LEASH} of its home -- which is HEAD's rule for a MARCHING "
        f"(descend / ascend) bar, not for a {STATE_DEVELOP} one. Measured instead of argued: leash_sensitivity "
        f"re-runs every {STATE_DEVELOP} cell with the leash removed and reports every share that moves"}


RESTAGE_NOTE = ("2026-09-17 verifier-defect re-stage: the prediction's hard_stop now says the failure was in the "
                "census's OWN seat geometry (the a_lane row is revision 2's lane reading, kept as a diagnostic); "
                "R7(b) is censused on both of the frame's floor readings (b = each_floor_own_bars, "
                "b_all_sounding = all_sounding_bars) because those floors were read on different bar sets; the "
                "+-7 runner-seat leash is documented in not_censused and measured in leash_sensitivity, which "
                "found the pre-stated median span LEASH-DEPENDENT (12 leashed, 24 unleashed: reported, not "
                "adopted); the live DB's interpret currency and the frame's corpus stamp are now gates. Every "
                "censused row is read with the same geometry and the same registered A2 / R7(b) floors as before, "
                "and no censused value moved."
                "\n\n"
                "2026-09-18 verifier-defect re-stage, no censused value moved. The ruled hand span was held "
                "TWICE -- here as R8_HAND_SPAN and in nvoice_finals_census as R8_SPAN, one number under two "
                "names, each replacing InstrumentReach's own span -- and is now stated once as "
                "nvoice_corpus.R8_HAND_SPAN, with `inputs.hand_span_source` recording that 12 is the operator's "
                "R8(b) RULING and not a measurement (harpsichord.yaml's own span is 10). `_spun_runner_seats` "
                "also stopped calling the leash-off pass HEAD's geometry for a `state` bar: HEAD costs a state "
                "bar jointly against the previous bar, which a census window does not have, so the leashed and "
                "unleashed readings BRACKET it and neither reproduces it (leash_sensitivity reports the "
                "difference, as before)."
                "\n\n"
                "2026-09-25 S2.2 re-stage on the live corpus, no censused value moved. The frame is the PROMOTED "
                "artefact, data/mined/preludes_3v/register_frame.yaml (re-mined on this corpus, every value "
                "identical by catalogue triple), read through production's planner.register_frame_load, into "
                "which the S0 reader retired; the ruled hand span has its production home, "
                "common.constants_texture.R8_HAND_SPAN, read through playability.playability_body_reach.body_reach."
                "inner_seat_reach (the reach the plan's A4 row reads), which the census's hand_reach retired into "
                "(`inputs.hand_span_source` says so); the +-7 leash rule is one helper, `leashed_seats`. What moved, "
                "all text: `inputs.frame`, `inputs.hand_span_source`, the R7 caveat (R7 is ruled, no longer owed), "
                "the continuity caveat's `support_octave` (its S1.0 C10 promotion, first re-staged here), this note, "
                "and the corpus stamps.")


# --- gates ------------------------------------------------------------------------------------------------------

FRAME_SOURCE = f"{SLICE_3V}/{REGISTER_FRAME_FILE}"   # how a gate names the frame it refuses


def load_frame() -> RegisterArtefact:
    """The promoted 3-row frame through production's loader, refused unless its rows are the census's ranks, each
    under its row and in register order (`FRAME_ROWS`)."""
    frame = load_register_frame(slice_name=SLICE_3V)
    assert frame.rows == FRAME_ROWS, (
        f"{FRAME_SOURCE}: rows {list(frame.rows)} are not the {VOICES}-voice census's ranks "
        f"{list(RANK_NAMES[VOICES])} under their rows, top down: {list(FRAME_ROWS)} (common.constants_rank."
        f"ROW_OF_RANK)")
    return frame


def movement_key(movement: RegisterMovement) -> nc.MovementKey:
    """A frame entry's movement as the S0 tools key one: its catalogue triple, never an id (#0484)."""
    assert movement.movement is not None, (
        f"{FRAME_SOURCE}: an entry of {movement.work} names its movement by id {movement.movement_id}; the 3-row "
        f"frame names every movement by catalogue triple (#0484) -- re-mine it")
    return nc.key_from_triple(movement.movement, source=f"{FRAME_SOURCE} {movement.work}")


def require_frame_corpus(frame: RegisterArtefact, live: Mapping[str, object], *, source: str) -> None:
    """Refuse a frame mined from a different corpus generation than the DB this run stamps itself with.

    The census carries the frame's per-movement homes, phi and floors into its own artefact, so a frame from an
    earlier generation would stamp today's corpus onto yesterday's measurements (#0484's failure mode, one level
    up: the ids are gone, but the MEASUREMENTS are still generation-bound)."""
    stamped = nc.corpus_record(frame.corpus)
    assert stamped == dict(live), (
        f"{source}: mined from corpus {stamped} but this run's DB stamps {dict(live)}. Re-mine the frame against "
        f"this DB (.venv\\Scripts\\python.exe tools\\research\\mine_register_frame_ranks.py --db <db> --voices 3), then "
        f"re-run the census; never census a frame across a rebuild")


def _by_rank(by_row: Mapping[str, float]) -> dict[str, float]:
    """A frame table keyed by row, re-keyed by the census's rank words (the report keeps them), in the same order."""
    return {RANK_OF_FRAME_ROW[row]: value for row, value in by_row.items()}


def require_one_a2_floor(floors: Mapping[str, RankFloors], *, source: str) -> None:
    """A2 is defined on all-sounding bars, so its floor must not differ between the frame's bar-set readings."""
    rows = [dict(floors[bar_set].companion_companion) for bar_set in FLOOR_BAR_SETS]
    assert all(row == rows[0] for row in rows), (
        f"{source}: the A2 floor differs between the bar-set readings {dict(zip(FLOOR_BAR_SETS, rows))}; A2 is "
        f"defined on all-sounding bars, so the census reads ONE A2 floor -- re-mine the frame, or census A2 per "
        f"reading as R7(b) is censused per reading")


# --- fixed context --------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Context:
    scoring: Scoring
    middle_compass: tuple[int, int]      # R14(b): the keyboard union
    middle_rh_compass: tuple[int, int]   # HEAD's right-hand seat for an inner voice (sensitivity)
    reach: InstrumentReach
    pool: Mapping[tuple[int, int], int]  # (up, down) -> cells in HEAD's prelude pool
    pedal_degree: int
    frame: RegisterArtefact
    ranks: FrameRanks                    # the frame's staged rank fields (K8), joined to it: homes, phi, floors
    seats: SeatTargets                   # the prelude Form's seat targets on the census formation (R6(a) homes)


def prelude_genre(key: str, what: str) -> str:
    """HEAD's prelude genre's *key* (text), refused when the file states none. A key the genre writes PER FORMATION
    (KB3.4, `brief.brief_formation_keys`) is read at REFERENCE_FORMATION's entry: the census measures Bach
    against HEAD's two-voice prelude, the genre's only reading before it admitted three (its 3v preset seats on the
    drawn frame instead, KB3.6a)."""
    genre = yaml.safe_load((GENRES_DIR / PRELUDE_GENRE_FILE).read_text(encoding="utf-8"))
    assert isinstance(genre, dict), f"{GENRES_DIR / PRELUDE_GENRE_FILE}: not a mapping"
    value = genre.get(key)
    value = value.get(REFERENCE_FORMATION) if isinstance(value, dict) else value
    assert isinstance(value, str), (
        f"{GENRES_DIR / PRELUDE_GENRE_FILE}: no {key} (at formation {REFERENCE_FORMATION!r} where it is "
        f"written per formation), so the census cannot name HEAD's {what}")
    return value


def cell_pool() -> dict[tuple[int, int], int]:
    cells = _load_vocab(GRAMMARS_DIR / f"{prelude_genre('schedule_type', 'cell pool')}_cells.yaml")
    return dict(Counter(cell_reach(c.intervals) for _source_metre, c in cells))


def census_scoring() -> Scoring:
    """The scoring production gives the 3-part keyboard: the CONSORT's formation binding (nvoice_parts.md S2.3)."""
    return scoring_from_formation(load_consort_binding(CONSORT, voice_count=VOICES))


def build_context(frame: RegisterArtefact) -> Context:
    """The census's fixed context over the promoted *frame* and its staged rank fields (joined to it, K8)."""
    scoring = census_scoring()
    inner = scoring.assignments[1]
    degree = recipes().device(PEDAL_DEVICE).harmony.degree
    assert isinstance(degree, int), f"{PEDAL_DEVICE}: the recipe states no pedal degree"
    ranks = load_frame_ranks(frame=frame)
    require_one_a2_floor(ranks.floors, source=FRAME_SOURCE)
    return Context(scoring=scoring, middle_compass=scoring.voice_compass()[1],
                   middle_rh_compass=(inner.sounding_low, inner.sounding_high),
                   reach=body_reach(instrument=INSTRUMENT, hand_span=R8_HAND_SPAN),
                   pool=cell_pool(), pedal_degree=degree, frame=frame, ranks=ranks,
                   # The preset's TABLE on the census formation, its inner part empty (R6(a)'s ear homes) -- not
                   # `texture_seat_targets`, which seats an un-targeted inner part at the drawn frame home (KB3.6a).
                   seats=piece_seat_targets(name=load_texture_preset(name=prelude_genre("texture", "seat targets"))
                                            .seat_targets, scoring=scoring))


@dataclass(frozen=True)
class CensusRoles:
    """A census window's two outer seats: the part running the figure, its principal beside it, and the side
    between them -- the runner, principal and side `planner.texture_plan` stamps on a span's texture."""
    runner: int           # the part running the figure (the span's lead part)
    principal: int        # the formation's principal beside it (`Formation.principal_of`)
    runner_above: bool    # the runner sits above its principal (`Formation.partner_side`)


def roles_for(lead_role: str, scoring: Scoring) -> CensusRoles:
    """The roles of a span led by the part the census names *lead_role* -- LEAD_TOP the formation's first part,
    LEAD_BASS its foundation (a span names its lead PART, nvoice_parts.md K3) -- read as `planner.texture_plan`
    reads them: the principal the formation's beside that runner, the side between them the formation's
    (`Formation.principal_of`, `Formation.partner_side`, nvoice_parts.md S4.5; the parts core's K5)."""
    formation = scoring.formation
    assert formation is not None, "the census scoring is built from its formation binding, so it carries one"
    parts = {LEAD_TOP: formation.first_in_order(), LEAD_BASS: formation.foundation()}
    assert lead_role in parts, f"the census leads are {sorted(parts)}, got {lead_role!r}"
    runner = parts[lead_role]
    principal = formation.principal_of(runner)
    return CensusRoles(runner=runner, principal=principal,
                       runner_above=formation.partner_side(runner, principal) == SIDE_BELOW)


# --- windows ------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Chord:
    key: str
    label: str            # quality name (theory.chord_spelling), or 'other'
    slot: HarmonicSlot
    members: frozenset[int]   # chord pcs a secondary may take: raised pcs excluded (A3)


def keys() -> tuple[str, ...]:
    return tuple(name + mode for mode in ("", MINOR_SUFFIX) for name in PITCH_CLASS_NAMES_MIXED)


def chords(key: str) -> list[Chord]:
    tonic = natural_scale_pcs(key)[0]
    dominant = (tonic + DOMINANT_OFFSET) % nc.OCTAVE
    stacks: list[tuple[int, frozenset[int]]] = [(natural_scale_pcs(key)[d - 1], triad_pcs(key, d)) for d in DEGREES]
    stacks += [(dominant, dominant_triad_pcs(key)), (dominant, quality_pcs(root_pc=dominant, quality=DOM7))]
    out, seen = [], set()
    for root, pcs in stacks:
        if (root, pcs) in seen:
            continue
        seen.add((root, pcs))
        raised = alterations_from_chord(pcs, key)
        slot = HarmonicSlot(start=Fraction(0), end=Fraction(1), local_key=key, function="T", numeral="", root_pc=root,
                            chord_pcs=pcs, raised_natural_pcs=raised, is_dominant_prep=False)
        sounding_raised = frozenset((n + 1) % nc.OCTAVE for n in raised)
        out.append(Chord(key=key, label=identify_quality(root_pc=root, pcs=pcs) or "other", slot=slot,
                         members=pcs - sounding_raised))
    return out


@dataclass(frozen=True)
class RunnerSeat:
    seat: int         # root MIDI
    lane_low: int     # the seat's reserved floor (fig_seat_window) / the arch base
    lane_high: int    # root + the reserved up reach, through the key's diatonic positions


def spun_runner_seats(chord: Chord, roles: CensusRoles, scoring: Scoring, up: int, down: int, home: int,
                      *, leash: bool = True) -> tuple[RunnerSeat, ...]:
    return _spun_runner_seats(chord, scoring.assignments[roles.runner], up, down, home, leash)


@functools.lru_cache(maxsize=None)
def _spun_runner_seats(chord: Chord, inst: Instrument, up: int, down: int, home: int,
                       leash: bool) -> tuple[RunnerSeat, ...]:
    """Every runner root seat the trajectory admits. `leash` ON is HEAD's MARCHING rule: within REGISTER_LEASH
    of the home, or the nearest seat to it when that empties the set. `leash` OFF keeps the whole compass
    window, and that is NOT HEAD's geometry for a `state` bar either -- HEAD ranks a state bar's seats by the
    joint cost |m - home| + |m - prev|, and a census window has no previous bar to cost against (module
    docstring, NOT CENSUSED). The two readings BRACKET the state bar rather than reproduce it, which is what
    `leash_sensitivity` reports; neither is HEAD's own pick."""
    max_offset, seat_low, seat_high = fig_seat_window(fig_inst=inst, up=up, down=down)
    degree = root_degree_in_frame(slot=chord.slot, frame_key=chord.key)
    seats = octave_seats(degree, chord.key, max_offset, seat_low, seat_high)
    chosen = list(seats) if not leash else leashed_seats(seats, home)
    pos_midi = key_pos_midi(key=chord.key)
    reserve = seat_low - inst.sounding_low
    return tuple(RunnerSeat(seat=m, lane_low=m - reserve, lane_high=pos_midi(o * DIATONIC_STEPS + degree - 1 + max_offset))
                 for o, m in chosen)


def leashed_seats(seats: Sequence[tuple[int, int]], home: int) -> list[tuple[int, int]]:
    """The census's +-REGISTER_LEASH rule, stated once: of the (octave, midi) *seats*, those within REGISTER_LEASH
    of *home*, or the one nearest it (the lower on a tie) when none is. It is the leash HEAD applies to a MARCHING
    bar only (`figure_register_trajectory.seated_root`), and the census applies it to every window, `state` ones
    included, for want of a previous bar (module docstring, NOT CENSUSED); S2's dark reporter reads it against
    HEAD's joint cost on a plan's `state` windows."""
    within_leash = [s for s in seats if abs(s[1] - home) <= REGISTER_LEASH]
    return within_leash or ([min(seats, key=lambda s: (abs(s[1] - home), s[1]))] if seats else [])


def pedal_runner_seat(chord: Chord, roles: CensusRoles, scoring: Scoring, home: int) -> RunnerSeat:
    inst = scoring.assignments[roles.runner]
    offset = arpeggio_summit_offset(slot=chord.slot)
    pos = voice_base_pos(slot=chord.slot, frame_key=chord.key, target_midi=home, max_offset=offset,
                         inst_low=inst.sounding_low, inst_high=inst.sounding_high)
    pos_midi = key_pos_midi(key=chord.key)
    return RunnerSeat(seat=pos_midi(pos), lane_low=pos_midi(pos), lane_high=pos_midi(pos + offset))


def clears(runner: int, seat: int, fig_is_upper: bool) -> bool:
    gap = runner - seat if fig_is_upper else seat - runner
    return gap >= FIGURATION_SUPPORT_CLEARANCE


@dataclass(frozen=True)
class Principal:
    head: int | None               # HEAD's support_octave pick; None where no seat clears A1
    relaxed: bool                  # no seat clears A1: HEAD relaxed to the widest gap here until S1.3 deleted it
    candidates: tuple[int, ...]    # R9(a) order, A1-clearing only


def principal_candidates(chord: Chord, roles: CensusRoles, scoring: Scoring, runner: int, home: int) -> Principal:
    """HEAD's support_octave pick first, then every other seat clearing the runner by 8 on its own side, nearest
    the home first. A candidate failing A1 is dropped (A1 is hard from S1.3)."""
    return _principal(chord, scoring.assignments[roles.principal], roles.runner_above, runner, home)


@functools.lru_cache(maxsize=None)
def _principal(chord: Chord, inst: Instrument, fig_is_upper: bool, runner: int, home: int) -> Principal:
    degree = root_degree_in_frame(slot=chord.slot, frame_key=chord.key)
    seats = octave_seats(degree, chord.key, 0, inst.sounding_low, inst.sounding_high)
    assert seats, f"{chord.key} degree {degree}: no principal root seat in [{inst.sounding_low}, {inst.sounding_high}]"
    if not any(clears(runner, m, fig_is_upper) for _o, m in seats):
        return Principal(head=None, relaxed=True, candidates=())   # support_octave refuses here since S1.3
    head = dict(seats)[support_octave(seats=seats, target_midi=home, fig_root_midi=runner, fig_is_upper=fig_is_upper,
                                      bar=0)]
    rest = sorted((m for _o, m in seats if m != head and clears(runner, m, fig_is_upper)), key=lambda m: (abs(m - home), m))
    return Principal(head=head, relaxed=False, candidates=(head, *rest))


# --- the middle -------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Rows:
    """The admissibility rows the middle must pass, fixed per window and option."""
    fig_is_upper: bool
    r7: str
    r7_floor: float           # the lane floor of this R7(b) reading (unused under R7(a) and the lane diagnostic)
    a2_floor: float
    compass: tuple[int, int]

    def __post_init__(self) -> None:
        assert self.r7 in R7_CENSUSED, f"R7 row {self.r7!r} is not one of {R7_CENSUSED}"
        assert self.compass[0] <= self.compass[1], f"compass {self.compass} is empty"


@functools.lru_cache(maxsize=None)
def admissible_middles(runner: RunnerSeat, principal: int, members: frozenset[int], rows: Rows,
                       reach: InstrumentReach) -> tuple[int, ...]:
    """Every middle seat passing order, R7, A2, compass, A3 (members) and A4, ascending. Pure in its inputs."""
    lo, hi = (principal, runner.seat) if rows.fig_is_upper else (runner.seat, principal)
    out = []
    for m in range(max(lo + 1, rows.compass[0]), min(hi - 1, rows.compass[1]) + 1):
        if m % nc.OCTAVE not in members:
            continue
        if rows.r7 == R7_CLEAR:
            ok = clears(runner.seat, m, rows.fig_is_upper)
        elif rows.r7 == R7_LANE_DIAGNOSTIC:
            ok = clears(runner.lane_low if rows.fig_is_upper else runner.lane_high, m, rows.fig_is_upper)
        else:
            ok = (runner.lane_low - m if rows.fig_is_upper else m - runner.lane_high) >= rows.r7_floor
        a2 = (m - principal if rows.fig_is_upper else principal - m) >= rows.a2_floor
        if ok and a2 and body_can_hold((runner.seat, m, principal), reach):
            out.append(m)
    return tuple(out)


def within(seats: Sequence[int], window: tuple[float, float]) -> list[int]:
    return list(seats[bisect.bisect_left(seats, window[0]):bisect.bisect_right(seats, window[1])])


# --- homes by option --------------------------------------------------------------------------------------------

def runner_rank(roles: CensusRoles) -> str:
    return RANK_TOP if roles.runner_above else RANK_BASS


def principal_rank(roles: CensusRoles) -> str:
    return RANK_BASS if roles.runner_above else RANK_TOP


def runner_row(roles: CensusRoles) -> str:
    """The frame row the runner's rank is written under (K7; the frame's state homes and phi are keyed by it)."""
    return ROW_OF_RANK[runner_rank(roles)]


def principal_row(roles: CensusRoles) -> str:
    return ROW_OF_RANK[principal_rank(roles)]


def principal_home(r6: str, roles: CensusRoles, movement: RankMovement, seats: SeatTargets) -> float | None:
    """R6(a): the principal's seat target, lifted above a bass runner; (b): the docked frame home for a TOP
    principal; (c): frame home (the movement's staged runner-state home, K8)."""
    ear = seat_target(seats=seats, part=roles.principal, above_runner=not roles.runner_above)
    if r6 == R6_EAR or (r6 == R6_EAR_DOCKED_TOP and roles.runner_above):
        return float(ear)
    return movement.state_homes[principal_row(roles)][runner_row(roles)]


def runner_home(r6: str, roles: CensusRoles, movement: RankMovement, chord: Chord, scoring: Scoring,
                up: int, down: int, develop: str, seats: SeatTargets) -> int | None:
    lift = DEVELOP_HOME_LIFT.get(develop, 0)
    if r6 != R6_FRAME:
        return seat_target(seats=seats, part=roles.runner, above_runner=False) + lift
    centre = movement.state_homes[runner_row(roles)][runner_row(roles)]
    if centre is None:
        return None
    degree = root_degree_in_frame(slot=chord.slot, frame_key=chord.key)
    _c, home_seat, _w = voice_candidates(voice=roles.runner, home_centre=centre, reach=(up, down),
                                         frame_key=chord.key, scoring=scoring, root_degree=degree)
    return home_seat + lift


def has_phi(movement: RankMovement, roles: CensusRoles) -> bool:
    """A piece enters a runner state's windows only when its phi in that state is measured (>= 3 bars)."""
    return movement.phi[MID_ROW][runner_row(roles)] is not None


def middle_window(movement: RankMovement, roles: CensusRoles, runner: RunnerSeat, home_p: float) -> tuple[float, float]:
    """The middle's candidate range: its reach about lower + phi x (upper - lower), phi in this runner state (both
    the movement's staged rank fields, K8)."""
    phi = movement.phi[MID_ROW][runner_row(roles)]
    label = nc.key_from_triple(movement.movement, source=FRAME_SOURCE).label
    assert phi is not None, f"{label}: no phi under a {runner_rank(roles)} runner; filter with has_phi"
    centre = (runner.lane_low + runner.lane_high) / 2
    upper, lower = (centre, home_p) if roles.runner_above else (home_p, centre)
    home = lower + phi * (upper - lower)
    lo, hi = movement.rows[MID_ROW].reach
    return home + lo, home + hi


# --- one window, all options ----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Outcome:
    cell: tuple[str, str, int, str, str, str]   # device, runner, down, develop/pedal, R6, R7
    quality: str
    weight: float
    head_relaxed: bool
    head_span: int | None
    k1_design: bool             # an admissible middle with a principal 12 from the runner (design candidate set)
    admissible_design: bool     # any R9(a) principal candidate admits a middle (design candidate set)
    admissible_geometry: bool   # the same without the phi-reach filter
    admissible_rh_seat: bool    # design candidate set with the middle on HEAD's right-hand seat
    admissible_at_head: bool
    span: int | None            # outer seat span at the first admissible candidate (design set)
    lane_gap: int | None        # runner lane extreme to the chosen middle


def solve(runner: RunnerSeat, principal: Principal, members: frozenset[int], rows: Rows, rh_rows: Rows,
          reach: InstrumentReach, window: tuple[float, float]) -> dict[str, object]:
    first: tuple[int, int] | None = None
    geometry = rh = head = k1 = False
    for p in principal.candidates:
        seats = admissible_middles(runner, p, members, rows, reach)
        design = within(seats, window)
        geometry = geometry or bool(seats)
        rh = rh or bool(within(admissible_middles(runner, p, members, rh_rows, reach), window))
        head = head or (p == principal.head and not principal.relaxed and bool(design))
        k1 = k1 or (bool(design) and abs(runner.seat - p) == nc.OCTAVE)
        if design and first is None:
            centre = (window[0] + window[1]) / 2
            first = (p, min(design, key=lambda m: (abs(m - centre), m)))
    lane = None
    if first is not None:
        lane = runner.lane_low - first[1] if rows.fig_is_upper else first[1] - runner.lane_high
    return {"first": first, "geometry": geometry, "rh": rh, "head": head, "k1": k1, "lane": lane}


def spun_outcomes(ctx: Context, *, leash: bool = True, develops: Sequence[str] = DEVELOPS) -> Iterator[Outcome]:
    frame = ctx.frame
    weight_pieces = 1 / len(frame.movements)
    for key in keys():
        for lead in (LEAD_TOP, LEAD_BASS):
            roles = roles_for(lead, ctx.scoring)
            for chord in chords(key):
                for (up, down), count in sorted(ctx.pool.items()):
                    for develop in develops:
                        yield from _spun_options(ctx, roles, chord, up, down, count * weight_pieces, develop, leash)


def r7_floor(ctx: Context, rank: str, r7: str) -> float:
    """The lane floor this R7 row reads. R7(a) and the lane diagnostic read none, so they get the registered
    reading's number and never look at it -- the row itself is what selects the geometry."""
    bar_set = R7_FLOOR_BAR_SET.get(r7, FLOOR_BAR_SETS[0])
    return ctx.ranks.floors[bar_set].companion_runner[ROW_OF_RANK[rank]][MID_ROW]


def _rows(ctx: Context, roles: CensusRoles, r7: str) -> tuple[Rows, Rows]:
    rank = runner_rank(roles)
    base = Rows(fig_is_upper=roles.runner_above, r7=r7, r7_floor=r7_floor(ctx, rank, r7),
                a2_floor=ctx.ranks.floors[FLOOR_BAR_SETS[0]].companion_companion[ROW_OF_RANK[rank]],
                compass=ctx.middle_compass)
    return base, dataclasses.replace(base, compass=ctx.middle_rh_compass)


def _spun_options(ctx: Context, roles: CensusRoles, chord: Chord, up: int, down: int, weight: float,
                  develop: str, leash: bool = True) -> Iterator[Outcome]:
    for movement in (m for m in ctx.ranks.movements if has_phi(m, roles)):
        for r6 in R6_OPTIONS:
            home_r = runner_home(r6, roles, movement, chord, ctx.scoring, up, down, develop, ctx.seats)
            home_p = principal_home(r6, roles, movement, ctx.seats)
            if home_r is None or home_p is None:
                continue
            seats = spun_runner_seats(chord, roles, ctx.scoring, up, down, home_r, leash=leash)
            for runner in seats:
                principal = principal_candidates(chord, roles, ctx.scoring, runner.seat, round(home_p))
                window = middle_window(movement, roles, runner, home_p)
                for r7 in R7_CENSUSED:
                    rows, rh_rows = _rows(ctx, roles, r7)
                    got = solve(runner, principal, chord.members, rows, rh_rows, ctx.reach, window)
                    yield _outcome((DEVICE_SPUN, runner_rank(roles), down, develop, r6, r7), chord, weight / len(seats),
                                   principal, runner, got)


def pedal_outcomes(ctx: Context) -> Iterator[Outcome]:
    frame = ctx.frame
    weight = 1 / len(frame.movements)
    for key in keys():
        roles = roles_for(LEAD_TOP, ctx.scoring)
        holder = ctx.scoring.assignments[roles.principal]
        for chord in chords(key):
            for movement in (m for m in ctx.ranks.movements if has_phi(m, roles)):
                for r6 in R6_OPTIONS:
                    home_r = (seat_target(seats=ctx.seats, part=roles.runner, above_runner=False)
                              if r6 != R6_FRAME else movement.state_homes[runner_row(roles)][runner_row(roles)])
                    home_p = principal_home(r6, roles, movement, ctx.seats)
                    if home_r is None or home_p is None:
                        continue
                    runner = pedal_runner_seat(chord, roles, ctx.scoring, round(home_r))
                    pedal = pedal_midi(key=key, degree=ctx.pedal_degree, target_midi=round(home_p),
                                       inst_low=holder.sounding_low, inst_high=holder.sounding_high)
                    window = middle_window(movement, roles, runner, home_p)
                    held = Principal(head=pedal, relaxed=False, candidates=(pedal,))
                    for r7 in R7_CENSUSED:
                        rows, rh_rows = _rows(ctx, roles, r7)
                        got = solve(runner, held, chord.members, rows, rh_rows, ctx.reach, window)
                        yield _outcome((DEVICE_PEDAL, runner_rank(roles), 0, f"degree {ctx.pedal_degree}", r6, r7), chord,
                                       weight, held, runner, got)


def _outcome(cell: tuple[str, str, int, str, str, str], chord: Chord, weight: float, principal: Principal,
             runner: RunnerSeat, got: Mapping[str, object]) -> Outcome:
    first = got["first"]
    return Outcome(cell=cell, quality=chord.label, weight=weight, head_relaxed=principal.relaxed,
                   head_span=abs(runner.seat - principal.head),
                   k1_design=bool(got["k1"]), admissible_design=first is not None, admissible_geometry=bool(got["geometry"]),
                   admissible_rh_seat=bool(got["rh"]), admissible_at_head=bool(got["head"]),
                   span=None if first is None else abs(runner.seat - first[0]),  # type: ignore[index]
                   lane_gap=got["lane"])  # type: ignore[arg-type]


# --- aggregation ---------------------------------------------------------------------------------------------------

def weighted_quantiles(pairs: Sequence[tuple[float, float]], qs: Sequence[float]) -> list[float] | None:
    """(value, weight) quantiles: the smallest value whose cumulative weight reaches q of the total."""
    if not pairs:
        return None
    ordered = sorted(pairs)
    total = sum(w for _, w in ordered)
    out = []
    for q in qs:
        acc = 0.0
        for value, w in ordered:
            acc += w
            if acc >= q * total - nc.EPS:
                out.append(value)
                break
    return out


def summarise(outcomes: Sequence[Outcome]) -> dict[str, object]:
    total = sum(o.weight for o in outcomes)
    admitted = [o for o in outcomes if o.admissible_design]

    def share(pred: Callable[[Outcome], bool]) -> float | None:
        return None if total == 0 else round(sum(o.weight for o in outcomes if pred(o)) / total, DECIMALS)
    spans = weighted_quantiles([(o.span, o.weight) for o in admitted if o.span is not None], SPAN_QUANTILES)
    head = weighted_quantiles([(o.head_span, o.weight) for o in outcomes if o.head_span is not None], SPAN_QUANTILES)
    return {
        "windows": len(outcomes), "weight": round(total, DECIMALS),
        "share_admissible": share(lambda o: o.admissible_design),
        "share_admissible_at_head_principal": share(lambda o: o.admissible_at_head),
        "share_admissible_with_k1_principal": share(lambda o: o.k1_design),
        "share_admissible_seat_geometry_only": share(lambda o: o.admissible_geometry),
        "share_admissible_middle_on_rh_seat": share(lambda o: o.admissible_rh_seat),
        "share_head_principal_relaxed": share(lambda o: o.head_relaxed),
        "head_outer_seat_span_q": head, "outer_seat_span_q": spans,
        "share_of_admissible_with_span_ge_24": (None if not admitted else round(
            sum(o.weight for o in admitted if o.span is not None and o.span >= K2_SPAN) / sum(o.weight for o in admitted), DECIMALS)),
        "lane_gap_q": weighted_quantiles([(o.lane_gap, o.weight) for o in admitted if o.lane_gap is not None], SPAN_QUANTILES)}


def census_table(outcomes: Sequence[Outcome]) -> dict[str, object]:
    by_cell: dict[tuple[str, ...], list[Outcome]] = defaultdict(list)
    for o in outcomes:
        device, runner, down, develop, r6, r7 = o.cell
        by_cell[(device, runner, str(down), develop, r6, r7)].append(o)
        by_cell[(device, runner, "all", develop, r6, r7)].append(o)
    return {" | ".join(f"{name}={value}" for name, value in zip(("device", "runner", "down", "develop", "R6", "R7"), cell)):
            summarise(rows) for cell, rows in sorted(by_cell.items())}


def by_quality(outcomes: Sequence[Outcome], device: str, runner: str, develop: str, r6: str, r7: str) -> dict[str, object]:
    rows = [o for o in outcomes if o.cell[0] == device and o.cell[1] == runner and o.cell[3] == develop
            and o.cell[4] == r6 and o.cell[5] == r7]
    groups: dict[str, list[Outcome]] = defaultdict(list)
    for o in rows:
        groups[o.quality].append(o)
    return {q: summarise(v) for q, v in sorted(groups.items())}


PREDICTION_CELL_R7 = (R7_CLEAR, R7_LANE_DIAGNOSTIC)   # the ruled row the prediction reads, then its lane diagnostic
GEOMETRY_FAILURE = (
    "The prediction FAILED IN ITS OWN GEOMETRY. Sec 4.5 and this test both state the clearance in SEAT geometry "
    "-- runner SEAT to middle seat -- and read it on R7(a), and in that geometry k=1 is admissible: the chord "
    "third at S-8 or S-9 clears the runner seat by 8 while a principal at S-12 clears the middle by A2's floor "
    "of 3, so the median outer seat span is 12, not 24. Revision 2's R7 evidence had measured the same 8 from "
    "the runner's LANE extreme instead (fig_seat_window's 2-step reserve); that reading is the a_lane row below, "
    "a DIAGNOSTIC and never a ruled option, and the arithmetic it supports is not this prediction's geometry. So "
    "the failure is not attributed to lane geometry: it is the seat-geometry inference that was wrong about A2's "
    "room. Both diagnostics are kept, nothing is tuned, and R7 stays owed (sec 9).")


def _prediction_rows(outcomes: Sequence[Outcome], r7: str) -> list[Outcome]:
    return [o for o in outcomes if o.cell[0] == DEVICE_SPUN and o.cell[1] == RANK_TOP
            and o.cell[3] == STATE_DEVELOP and o.cell[4] == R6_EAR and o.cell[5] == r7]


def prediction(outcomes: Sequence[Outcome]) -> dict[str, object]:
    """The pre-stated test (module docstring): top-runner spun 'state' windows, R7(a) + R6(a), design candidate set."""
    ruled, lane = PREDICTION_CELL_R7
    summary = summarise(_prediction_rows(outcomes, ruled))
    spans = summary["outer_seat_span_q"]
    median = None if spans is None else spans[1]  # type: ignore[index]
    holds = median is not None and median >= K2_SPAN
    out: dict[str, object] = {
        "test": "median outer seat span at the first admissible R9(a) principal >= 24",
        "predicted": "R7(a) with R6(a) needs k=2 (outer seat span >= 24) in top-runner D.trade windows",
        "geometry": "seat (runner seat to middle seat), read on R7(a)",
        "median_outer_seat_span": median, "holds": holds, "cell": summary}
    if not holds:
        out["hard_stop"] = GEOMETRY_FAILURE
        out[f"diagnostic_cell_{lane}"] = summarise(_prediction_rows(outcomes, lane))
    return out


COUNT_MEASURES = ("windows", "weight")      # these MUST move when more seats are enumerated; not shares
ALL_DOWN = "all"                            # census_table's aggregate row over every cell down-reach


def _measures(summary: Mapping[str, object]) -> dict[str, object]:
    return {k: v for k, v in summary.items() if k not in COUNT_MEASURES}


def _delta(before: object, after: object) -> float | None:
    return abs(float(after) - float(before)) if isinstance(before, (int, float)) and isinstance(after, (int, float)) else None


def leash_sensitivity(ctx: Context, leashed_state: Sequence[Outcome]) -> dict[str, object]:
    """Every `state` census cell re-read with the runner-seat leash REMOVED, against the same cell as censused.

    This is a report, not an adoption: the census keeps the leash (NOT_CENSUSED names the deviation), and this
    answers one question -- does removing it move any share? Counts must move (more seats are enumerated), so
    `windows` and `weight` are excluded and every share and quantile is compared."""
    unleashed = list(spun_outcomes(ctx, leash=False, develops=(STATE_DEVELOP,)))
    before, after = census_table(leashed_state), census_table(unleashed)
    assert set(before) == set(after), (
        f"the unleashed pass covers different cells than the censused one: "
        f"{sorted(set(before) ^ set(after))[:3]} -- the two passes must enumerate the same cell keys")
    changed: dict[str, dict[str, object]] = {}
    worst: dict[str, dict[str, object]] = {}
    quantile_rows: dict[str, int] = {}
    for cell in sorted(before):
        leashed_row, unleashed_row = _measures(before[cell]), _measures(after[cell])  # type: ignore[arg-type]
        rows = {name: {"leashed": value, "unleashed": unleashed_row[name]}
                for name, value in leashed_row.items() if value != unleashed_row[name]}
        if not rows:
            continue
        changed[cell] = rows
        for name, row in rows.items():
            delta = _delta(row["leashed"], row["unleashed"])
            if delta is None:
                quantile_rows[name] = quantile_rows.get(name, 0) + 1
                continue
            if delta > float(worst.get(name, {"max_abs_delta": -1.0})["max_abs_delta"]):  # type: ignore[arg-type]
                worst[name] = {"max_abs_delta": round(delta, DECIMALS), "cell": cell, **row}
    ruled = {cell: rows for cell, rows in changed.items() if f"down={ALL_DOWN}" in cell}
    free, held = prediction(unleashed), prediction(list(leashed_state))
    return {
        "deviation": NOT_CENSUSED[LEASH_DEVIATION_KEY],
        "pass": f"every {STATE_DEVELOP} cell, leash removed; the censused rows above are unchanged",
        "windows": {"leashed": len(leashed_state), "unleashed": len(unleashed)},
        "cells_compared": len(before), "cells_with_a_changed_measure": len(changed),
        "any_share_changed": bool(changed), "worst_share_change_per_measure": worst,
        "quantile_rows_that_moved_by_measure": quantile_rows or "none",
        "the_prediction_under_both_passes": {
            "leashed_as_censused": {"median_outer_seat_span": held["median_outer_seat_span"], "holds": held["holds"]},
            "leash_removed": {"median_outer_seat_span": free["median_outer_seat_span"], "holds": free["holds"]},
            "reading": "REPORTED, NOT ADOPTED. The censused verdict is the leashed one and it is unchanged. But the "
                       "same pre-stated median moves with the leash, so the k=2 verdict under R7(a) + R6(a) is "
                       "LEASH-DEPENDENT: the design's reading that the span quantiles show this deviation 'cannot "
                       "flip the result' (sec 4.5, two deviations to document) is REFUTED by this measurement. "
                       "Which geometry is right is not S0's to settle -- HEAD's rule is the joint cost "
                       "|m - home| + |m - prev|, and a previous bar exists only in a plan, so S2's dark reporter "
                       "is where it can be read. Nothing here is tuned and no row is changed."},
        "changed_cells_over_every_down_reach": ruled or "no aggregate cell moved"}


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="The S0 N=3 feasibility census (R6 x R7) in the engine's seat geometry.")
    ap.add_argument("--db", required=True, help="canonical.db: the provenance stamp for the frame this census reads")
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    require_current_interpret(conn, ns.db)
    frame = load_frame()
    require_frame_corpus(frame, to_json(stamp_of(conn, ns.db)), source=FRAME_SOURCE)
    ctx = build_context(frame)
    spun = list(spun_outcomes(ctx))
    outcomes = spun + list(pedal_outcomes(ctx))
    verdict = prediction(outcomes)
    report = {
        "prediction": verdict,
        "by_quality_top_runner_state_R6a_R7a": by_quality(outcomes, DEVICE_SPUN, RANK_TOP, STATE_DEVELOP, R6_EAR, R7_CLEAR),
        "by_quality_top_runner_state_R6a_R7b": by_quality(outcomes, DEVICE_SPUN, RANK_TOP, STATE_DEVELOP, R6_EAR,
                                                          R7_LANE_FLOOR),
        "by_quality_top_runner_state_R6a_R7b_all_sounding_floor":
            by_quality(outcomes, DEVICE_SPUN, RANK_TOP, STATE_DEVELOP, R6_EAR, R7_LANE_FLOOR_ALL_SOUNDING),
        "by_quality_bass_runner_state_R6a_R7a": by_quality(outcomes, DEVICE_SPUN, RANK_BASS, STATE_DEVELOP, R6_EAR,
                                                           R7_CLEAR),
        "census": census_table(outcomes),
        "leash_sensitivity": leash_sensitivity(ctx, [o for o in spun if o.cell[3] == STATE_DEVELOP]),
        "devices_sharing_the_spun_root_seat": list(SPUN_DEVICES), "not_censused": NOT_CENSUSED,
        "inputs": {"frame": promoted_artefact().relative_to(REPO).as_posix(), "frame_population": frame.population,
                   "floors_by_bar_set": {
                       bar_set: {"companion_companion": _by_rank(ctx.ranks.floors[bar_set].companion_companion),
                                 "companion_runner": {RANK_OF_FRAME_ROW[k]: _by_rank(v)
                                                      for k, v in ctx.ranks.floors[bar_set].companion_runner.items()}}
                       for bar_set in FLOOR_BAR_SETS},
                   "r7_floor_bar_set_by_option": dict(R7_FLOOR_BAR_SET),
                   "cell_pool_up_down_counts": {f"{u},{d}": n for (u, d), n in sorted(ctx.pool.items())},
                   "middle_compass_union": list(ctx.middle_compass), "middle_rh_seat": list(ctx.middle_rh_compass),
                   "hand_span": R8_HAND_SPAN,
                   "hand_span_source": ("the operator's R8(b) ruling (sec 9), not a measurement; since the "
                                        "2026-10-09 ruling (G3d) harpsichord.yaml states the same 12 as its "
                                        "general hand span, which the census does not read; stated once, in "
                                        "production, as keyboard_3.yaml's keyboard hand_span (KB3.0), and read through "
                                        "playability.playability_body_reach.body_reach -- the reach "
                                        "the plan's A4 row reads, and the finals census's span too"),
                   "pedal_degree": ctx.pedal_degree, "keys": len(keys()),
                   "leash": REGISTER_LEASH, "develop_lift": dict(DEVELOP_HOME_LIFT),
                   "pieces_with_phi_by_runner": {rank: sum(m.phi[MID_ROW][ROW_OF_RANK[rank]] is not None
                                                           for m in ctx.ranks.movements)
                                                 for rank in (RANK_TOP, RANK_BASS)}},
        "caveats": [
            "windows are an enumeration (keys x diatonic chords x cell reaches x develop x leashed runner seats x pieces), "
            "weighted by the cell pool and uniform elsewhere; S2's plans weight them by what the planner draws",
            "the principal's DP continuity edge is not modelled: HEAD's pick is support_octave at the home",
            "the pedal runner seat ignores the gather's summit headroom (the raised #4)",
            "the R7(b) and A2 floors are Bach bar medians against runner bar extremes; the census reads them against "
            "seats and lane reserves",
            f"every runner seat is leashed +-{REGISTER_LEASH} of its home, which is HEAD's rule for a MARCHING bar "
            f"only: a {STATE_DEVELOP} bar minimises |m - home| + |m - prev| and a window here has no prev "
            f"(figure_register_trajectory.py:230-247). See not_censused and leash_sensitivity",
            f"R7(b) is censused on BOTH of the frame's floor readings ({R7_LANE_FLOOR} on "
            f"{FLOOR_BAR_SETS[0]}, {R7_LANE_FLOOR_ALL_SOUNDING} on {FLOOR_BAR_SETS[1]}), because the A2 and "
            f"R7(b) floors were first read on different bar sets; R7 was ruled (b) on {FLOOR_BAR_SETS[1]} (sec 9 "
            f"ruling 1) after both were censused, and neither reading is chosen here",
            nc.CAVEAT_0471],
        "restaged": RESTAGE_NOTE}
    out = nc.staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    (out / CENSUS_FILE).write_text(yaml.safe_dump(report, sort_keys=False, width=140), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/census_nvoice_seats.py",
                        populations={nc.population("fig13").name: tuple(movement_key(m) for m in frame.movements)},
                        extra={"frame_corpus": nc.corpus_record(frame.corpus), "restaged": RESTAGE_NOTE})
    print(f"prediction holds={verdict['holds']} median outer seat span={verdict['median_outer_seat_span']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
