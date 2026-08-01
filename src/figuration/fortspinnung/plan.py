"""The prelude planner's compiler (prelude_planner_design.md spans 4d-4g).

A planned prelude is ONE flat stream of per-key engine steps -- the wheel,
the bend (4e), the interior-homecoming refusal (4f), the doorstep lock and
the connectors (4d) are all compilations into that vocabulary, and the
executor (prelude.py) is a thin deterministic loop over it.

The bend needs no chromatic machinery: the applied dominant IS degree 5 (with
its seventh) of the NEXT key -- re-key the tail of the circle and the one new
note (F# for C->G) arrives diatonically. An interior leg truncates its last
spin at the wheel step rooted on the next key's dominant; only the final leg
keeps spinning, and even it drops the circle's closing tonic so the lock's
final V7 makes the single arrival (the held-tonic close the executor appends).
"""

from dataclasses import dataclass, replace

from figuration.fortspinnung.engine_library import Engine, EngineStep
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan_data import Connector
from figuration.fortspinnung.scale import degree_pc
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture, step_marks

# The applied dominant: degree 5 of the NEXT key, seventh for maximum lean
# (it carries the new key's one new note in BOTH directions: the sharp third
# going up the map, the natural seventh coming down).
_BEND: EngineStep = EngineStep(degree=5, bass=None, follow=False, seventh=True)


@dataclass(frozen=True)
class PlanStep:
    """One chord of the planned prelude: the key it is heard in, the engine
    step, and the step's texture -- the second voice's density (follower when
    trading, bass when static), which voice leads (``lead_high`` None = the
    static texture, True/False = the dialogue with that voice leading),
    whether the lead plays alone (the opening flourish / liquidation tail),
    and the chord's figure realisation (note value / rider -- the harmonic
    rhythm follows it, slot_figure.figure_span)."""

    key_pc: int
    mode: str
    step: EngineStep
    intensity: str
    lead_high: bool | None
    solo: bool
    figure: StepFigure
    suspend: str | None    # the chain role: "anchor" / "hold" / None (#0121 Engine 3)


# Stations each successive lap of the wheel drops from its FRONT (#0123). Eliding only the
# seam tonic left laps 2 and 3 note-for-note repeats of lap 1 -- same degrees, same figure,
# same floor -- which an examiner-style review named exactly: "if I removed this bar, would
# the piece lose something necessary, or would it just be shorter?" For a verbatim lap the
# honest answer was "just shorter". One station per lap is fragmentation, the sequence's own
# intensifier: each turn opens deeper into the wheel, so the leg spirals INWARD toward its
# bend instead of restating. It adds no harmonic material inside a leg -- the design's
# rigidity is the point (prelude_planner_design.md section 3) -- it takes some away.
_LAP_SHRINK_STATIONS: int = 1
# ... and a lap shorter than this is a fragment rather than a turn of the wheel, so the
# shrink is bounded by it and a journey asking for more laps than the wheel can shrink
# through is a PLAN error, named at the compile.
_MIN_LAP_STATIONS: int = 3


def _spin(circle: tuple[EngineStep, ...], repeats: int) -> list[EngineStep]:
    """``repeats`` turns of ``circle``, each SHORTER than the last (#0123).

    The first lap is the whole circle. Every later lap drops ``_LAP_SHRINK_STATIONS`` more
    from its FRONT, so the wheel keeps its arrival and tightens its approach -- textbook
    fragmentation, and the reason no two adjacent laps can be byte-identical any more.

    The seam elision is the first station of that same drop: where the circle closes and
    opens on the same degree (the descending-fifths wheel closes and opens on the tonic) a
    plain restatement would re-strike that tonic at every seam, a bar-level repeat that reads
    as the music stalling. Dropping it lets the wheel flow continuously across spins, which
    is what a spinning-out sequence does. A circle that does NOT close on its opening degree
    keeps its first station and shrinks from there."""
    if repeats == 1:
        return list(circle)
    elide: int = 1 if circle[-1].degree == circle[0].degree else 0
    deepest: int = elide + (repeats - 2) * _LAP_SHRINK_STATIONS   # the LAST lap's open index
    assert deepest <= len(circle) - _MIN_LAP_STATIONS, (
        f"a {len(circle)}-station wheel cannot spin {repeats} distinct laps: the last would "
        f"open {deepest} stations in, leaving {len(circle) - deepest} (< {_MIN_LAP_STATIONS}, "
        f"a fragment rather than a turn). Ask for fewer repeats or a longer circle."
    )
    laps: list[list[EngineStep]] = [list(circle)] + [
        list(circle[elide + (k - 1) * _LAP_SHRINK_STATIONS:]) for k in range(1, repeats)
    ]
    return [step for lap in laps for step in lap]


def _leg(key: Key, nxt: Key | None, engine: Engine, repeats: int) -> list[tuple[Key, EngineStep]]:
    """One journey leg: ``repeats`` spins of ``key``'s circle (seams elided, see
    _spin). An interior leg (``nxt`` given) finds the last spin's step rooted on
    ``nxt``'s TONIC (the arrival the next leg's opening chord supplies) and
    replaces the step BEFORE it with the applied dominant (the bend). Aligning
    on the arrival -- not on the dominant root -- is what lets a minor key bend
    to its relative major: the harmonic-minor wheel has no subtonic-rooted
    chord, but ii of E minor (F#-A-C) under the bend becomes D7 (D-F#-A-C), the
    same chord over the subtonic root. The final leg drops the circle's closing
    tonic so the ending lock follows unresolved."""
    spins = _spin(engine.circle, repeats)
    if nxt is None:
        assert spins[-1].degree == 1, (
            f"engine {engine.name!r}: the final leg drops the circle's closing "
            f"tonic, but the circle ends on degree {spins[-1].degree} -- use an "
            f"engine whose circle closes on 1"
        )
        return [(key, s) for s in spins[:-1]]
    aligned = [j for j, s in enumerate(spins)
               if j >= 1 and degree_pc(key.pc, key.mode, s.degree) == nxt.pc]
    assert aligned, (
        f"the {engine.name!r} wheel in key pc {key.pc} {key.mode} has no chord "
        f"rooted on the tonic of pc {nxt.pc} {nxt.mode} -- this hop cannot "
        f"bend; bridge it with a connector (compile_connector, section 4d)"
    )
    return [(key, s) for s in spins[:aligned[-1] - 1]] + [(nxt, _BEND)]


def _weave_applied(keyed: list[tuple[Key, EngineStep]]) -> list[tuple[Key, EngineStep]]:
    """fix C (applied-dominant enrichment, prelude_refactor_plan.md S13): re-key
    each interior SUPERTONIC (a free-bass degree-2 chord) that steps to the
    DOMINANT in the same key into V7/V -- the textbook secondary dominant. The
    re-key (``_BEND`` = degree-5 seventh, in the dominant's MAJOR key) keeps the
    same root (a fifth above the target) but raises its third: a chromatic
    leading tone leaning into the dominant the wheel was already about to reach.
    Locally diatonic (the slot's key is the dominant's), so the leaning tone is
    warranted, not an unwarranted chromatic. Length-preserving (a 1:1
    replacement), so the lock, the leg lengths and the texture marks are
    untouched."""
    out: list[tuple[Key, EngineStep]] = []
    for i, (key, step) in enumerate(keyed):
        nxt = keyed[i + 1] if i + 1 < len(keyed) else None
        if (step.degree == 2 and step.bass is None
                and nxt is not None and nxt[0] == key and nxt[1].degree == 5):
            out.append((Key(degree_pc(key.pc, key.mode, 5), "major"), _BEND))
        else:
            out.append((key, step))
    return out


def compile_prelude(
    *, journey: tuple[Key, ...], engine: Engine, lock: tuple[EngineStep, ...],
    repeats: int = 1, final_repeats: int | None = None, solo_chords: int = 0,
    chords_per_lead: int | None = None, lock_key: Key | None = None,
    textures: tuple[LegTexture, ...] | None = None, applied: bool = False,
    seed: int | None = None, leg_engines: tuple[Engine, ...] | None = None,
) -> tuple[PlanStep, ...]:
    """The whole piece as PlanSteps: each journey leg spun and bent, the
    doorstep lock in ``lock_key``, the per-step texture marks assigned
    (textures.step_marks). The executor appends the held-tonic close (the one
    PAC).

    ``textures`` (finding #0120 Tier 1) gives each journey leg -- plus the
    lock, last -- its own voice relationship (LegTexture): dialogue with a
    LEG-LOCAL swap cadence, or static over a bass density, with an optional
    lead-alone tail (the liquidation). None keeps the uniform texture: ONE
    relationship everywhere from ``chords_per_lead`` (None = static), its
    intensity shaped by the span-4g half-sine arch.

    ``lock_key`` (default = the journey's last key) is the HOME the lock and
    PAC land in. A full-length journey ends on the DOMINANT and passes
    ``lock_key=home`` so home is tonicised only at the PAC: the last (dominant)
    leg's closing tonic is dropped -- it ends on the dominant's own dominant
    (V/V) -- and the lock (V7 of home, rooted on that same dominant) follows,
    so there is no interior V-I onto home anywhere, only the one final arrival.
    When ``lock_key`` is the last key (the short home-ending prelude), the lock
    sits in that key exactly as before.

    ``final_repeats`` (default = ``repeats``) sets the spins of the LAST leg
    alone. A long tour reads as spinning-out middle -> dominant -> cadence, so
    the approach wants a SINGLE wheel into the lock, not a triple one that
    drags: the full-length composer passes ``final_repeats=1`` while the
    interior legs keep the full ``repeats`` that gives the piece its length.

    ``leg_engines`` (default None = ``engine`` everywhere) gives each journey
    leg its OWN harmonic motor (prelude_refactor_plan.md root (i)): one Engine
    per journey key, so a leg may ride the rosalia while its neighbours churn
    the fifths wheel. Legality (section 9.1): a cadential oscillator
    (``spinning=False``) is legal only as the OPENING leg -- later legs would
    manufacture interior closes -- and each leg must still bend to its next
    key (the ``_leg`` assert)."""
    assert journey, "a journey needs at least its home key"
    assert all(a != b for a, b in zip(journey, journey[1:])), (
        f"journey repeats a key back-to-back: {journey} -- drop the duplicate"
    )
    assert repeats >= 1, f"repeats must be >= 1, got {repeats}"
    last_repeats = repeats if final_repeats is None else final_repeats
    assert last_repeats >= 1, f"final_repeats must be >= 1, got {final_repeats}"
    engines = (engine,) * len(journey) if leg_engines is None else leg_engines
    assert len(engines) == len(journey), (
        f"leg_engines needs one engine per journey key: "
        f"{len(journey)} keys, got {len(engines)} engines"
    )
    assert all(e.spinning for e in engines[1:]), (
        f"a cadential oscillator is legal only as the OPENING leg (9.1: it would "
        f"manufacture interior closes); got non-spinning "
        f"{[e.name for e in engines[1:] if not e.spinning]} past leg 0"
    )
    home_lock = journey[-1] if lock_key is None else lock_key
    keyed: list[tuple[Key, EngineStep]] = []
    lens: list[int] = []
    for k, leg_key in enumerate(journey):
        nxt = journey[k + 1] if k + 1 < len(journey) else None
        leg = _leg(leg_key, nxt, engines[k], repeats if nxt is not None else last_repeats)
        keyed.extend(leg)
        lens.append(len(leg))
    if applied:
        keyed = _weave_applied(keyed)   # fix C: V7/V before each interior V
    lock_start = len(keyed)
    assert 0 <= solo_chords < lock_start, (
        f"solo_chords must leave spun chords before the lock: "
        f"need 0 <= solo_chords < {lock_start}, got {solo_chords}"
    )
    keyed.extend((home_lock, s) for s in lock)
    lens.append(len(lock))
    marks = step_marks(lens=lens, lock_start=lock_start, chords_per_lead=chords_per_lead,
                       textures=textures, solo_chords=solo_chords, seed=seed)
    return tuple(
        PlanStep(key_pc=key.pc, mode=key.mode,
                 # a HOLD step sounds the held inner tone as its chord's
                 # SEVENTH -- flag it so the tone is a chord member (the
                 # prepared suspension is real harmony, R015-clean; the
                 # figure's ladder gains the 7th colour with it)
                 step=replace(s, seventh=True) if m[4] == "hold" else s,
                 intensity=m[0], lead_high=m[1], solo=m[2], figure=m[3], suspend=m[4])
        for (key, s), m in zip(keyed, marks)
    )


def compile_vordersatz(
    *, home: Key, engine: Engine, intensity: str, solo: int = 1,
    figure: StepFigure = CLASSIC,
) -> tuple[PlanStep, ...]:
    """The Vordersatz: the home tonic STATED before the wheel spins -- the
    fore-statement the Fortspinnung spins out of (Vordersatz -> Fortspinnung ->
    Epilog). The SOPRANO states the subject ALONE for the first ``solo`` chords
    (the Bach invention/prelude opening -- operator 2026-07-08: "the soprano
    should state the subject solo"), THEN the low voice ENTERS on the tonic and
    the cadential ``engine`` circle (the textbook I-IV-V-I frame, root-pinned in
    engines.yaml) unfolds with the bass planted on each root -- so the
    fore-statement both opens as a solo subject AND lands the professor's
    root-in-the-bass foundation (C-F-G-C) the moment the bass enters. All in the
    home key, rendered STATIC (``lead_high`` None), the Kopfmotiv riding
    ``figure``. Prepended by the planner (full_prelude) ahead of the spun journey.
    ``solo`` 0 opens with both voices (the bass on the downbeat).

    The engine must be cadential (``spinning`` False) and open on the tonic: the
    Vordersatz establishes home, it does not spin onward -- the same 9.1 legality
    that lets an imitation_restate oscillation open a piece but never return
    mid-tour."""
    assert not engine.spinning, (
        f"the vordersatz engine {engine.name!r} must be cadential (spinning: false) "
        f"-- it STATES home, it does not spin onward"
    )
    assert engine.circle[0].degree == 1, (
        f"the vordersatz engine {engine.name!r} must open on the tonic (degree 1) "
        f"-- the soprano states the subject on home and the bass enters there; "
        f"got degree {engine.circle[0].degree}"
    )
    assert not figure.slots or figure.moves is None, (
        "a contour-family figure (moves set) replaces the head; the Vordersatz "
        "states the Kopfmotiv itself, so its figure must ride the head"
    )
    assert solo >= 0, f"vordersatz solo chords must be >= 0, got {solo}"

    def _step(step: EngineStep, is_solo: bool) -> PlanStep:
        return PlanStep(key_pc=home.pc, mode=home.mode, step=step, intensity=intensity,
                        lead_high=None, solo=is_solo, figure=figure, suspend=None)

    # `solo` soprano-alone statements of the tonic subject, then the I-IV-V-I
    # foundation with the bass entering on the tonic (engine.circle[0] is degree 1).
    solo_head = tuple(_step(engine.circle[0], True) for _ in range(solo))
    foundation = tuple(_step(s, False) for s in engine.circle)
    return solo_head + foundation


def compile_connector(*, connector: Connector, to_key: Key) -> tuple[PlanStep, ...]:
    """A bridge (section 4d) as PlanSteps: the connector's leaning cell once
    per mode, keys stepping ``semitones`` per cell, the LAST cell landing on
    ``to_key`` (Monte to G major visits F then G; Fonte to C visits Dm then C).
    Splice between legs when a journey hop is too far for the bend."""
    n = len(connector.modes)
    steps: list[PlanStep] = []
    for r, mode in enumerate(connector.modes):
        pc = (to_key.pc - connector.semitones * (n - 1 - r)) % 12
        steps.extend(PlanStep(key_pc=pc, mode=mode, step=s, intensity="held",
                              lead_high=None, solo=False, figure=CLASSIC, suspend=None)
                     for s in connector.cell)
    return tuple(steps)
