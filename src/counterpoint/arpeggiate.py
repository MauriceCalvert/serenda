# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Chord-outlining ARPEGGIO carrier + sequenced subject-fragment support for a static two-voice
episode (finding 0314).

A running scale subject moving by seconds cannot state a half-bar-moving triad from one voice, so a
static two-voice episode leaves each slot's third silent (`chord_not_stated`). Bach's device (BWV
779 b12-14) is DIVISION OF LABOUR: one voice arpeggiates the local chord as a broken triad while
the other develops a line, the roles trading each bar. This module builds both:
  * the CARRIER -- a broken-triad figure voicing every half-bar grid slot's chord INSIDE ONE FIXED
    OCTAVE BAND (the voice's register frame), so it states that slot's root+third+fifth BY
    CONSTRUCTION and never leaves its band; and
  * the SUPPORT -- the subject's head contour re-rooted onto each slot, in register, at a SPARSE
    rhythm, so the lower voice sequences a fragment of the subject along the chain and breathes
    under the carrier instead of holding or looping a cell (Bob's two-read prescription).
`arpeggio_dovetail_candidates` pairs them and the episode renderer seat-certifies the pairs. The
stepwise-diminution sibling is `counterpoint.diminish`; the two share `_draw_fill` (rhythm).

REGISTER MODEL (bar23_register, 2026-09-02). Pitch level 0 is the carrying voice's REGISTER FRAME
for the rep -- the (octave, degree) the caller derives from where the voice arrives and where it
must depart (`render_carrier_frame.register_frame`) -- and the band is the seven pitch levels
[-3, +3] around it, one per scale degree. The CARRIER voices each chord member at a pitch level
within the band's reach (the band plus one step), choosing the figure's levels by the smallest
leaps -- from the voice's previous close into the figure and between its members -- with every
level beyond the band costing its excess (`_carrier_pls`). So the VOICING follows the register: a
root that sits high in the band takes its fifth below (BWV 784 b1-2: i = E4-A4-C5 then V =
E4-B4-D5, both inside E4-E5, the dominant's fifth E4 held as the common tone), while a member at
the band's edge continues the line (an ascending figure keeps ascending one step past the edge)
instead of flipping an octave when the frame drifts a step (Bob 2026-09-02, bar 8 C#5->C#4). The
SUPPORT centres its whole cell (root + contour) on the band -- the cell's midpoint nearest the
frame, its ends free to overshoot by half its span. The former model
re-rooted an ASCENDING figure at the root's fixed-octave ladder position, so the register jumped
by the interval between successive roots -- a V -> i seam dropped the whole tonic figure a fifth
(invention seed 1000 bar 23, F#5-A#5-C#6 then B4-D5-F#5). The frame
is pinned by the caller, never by the previous figure, so the placement is drift-free by
construction (a "nearest the previous root" walk ratchets an octave per I-iii-V-I cycle): both
lines read the voice's previous close only to choose between candidates that all lie within the
band's reach (`_carrier_pls`, `_cell_root_pl`). The
register TRAVELS only as the caller moves the frame between reps. The former within-rep
"descending fonte" re-root is retired: a descent inside a fixed band is the band voicing (the
cell follows the slot roots, so a descending root chain still descends).
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from counterpoint.carrier_rhythm import cell_fill
from counterpoint.certify_slice import SliceVoice
from counterpoint.arpeggio_alteration import AlterationAt, altered_slice
from counterpoint.arpeggio_anchor import figure_member, slot_shift, third_first
from counterpoint.diminish import _draw_fill
from counterpoint.duration_window import DurationWindow

# Broken-triad arpeggio shapes, as chord MEMBERS in diatonic-step offsets from the slot root
# (0=root, 2=third, 4=fifth) -- the ORDER the carrier visits the members in; each member sounds at
# its own pitch level inside the voice's band, so the same shape is root-position or an inversion
# by register. 1-3-1-5-1 is the BWV 779 b12-14 model; the others give the seat/objective
# alternatives to rank. Deterministic per rep.
_ARPEGGIO_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 2, 0, 4, 0),   # 1-3-1-5-1  (BWV 779)
    (0, 2, 4, 2),      # 1-3-5-3
    (0, 4, 2, 0),      # 1-5-3-1
    (0, 2, 4, 2, 0),   # 1-3-5-3-1
    (0, 1, 2, 3, 4),   # scale run up through the chord (stepwise: Bach 62%, the triad figures alone 40%)
    (4, 3, 2, 1, 0),   # the same, down
)

# Two-band COMPOUND-MELODY shapes (Device E, duetto_genre.md S3.3b): a LOW chord-tone axis
# alternating with a chord tone a FIFTH-or-more away (offsets 4=fifth), so the single line splits
# into two register bands the ear separates into an implied voice -- Bach's "one line implies
# several" (D5), the running/bariolage flavor A (leaps >= a 5th). Both bands are chord tones, so the
# carrier still STATES each slot's chord by construction (finding 0314 stays closed). Wider leaps
# than the compact arpeggio above -- that width is the compound signature.
_COMPOUND_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 4, 2, 4),      # root, 5th, 3rd, 5th
    (2, 4, 0, 4),      # 3rd, 5th, root, 5th
    (0, 4, 2, 0),      # root, 5th, 3rd, root
    (4, 0, 4, 2),      # 5th, root, 5th, 3rd
)  # each visits root(0)+third(2)+fifth(4) so the slot's chord is STATED; the root<->fifth swing (a
# 5th, ~7 st) is the two-band compound signature, and the span stays within a fifth so the wide
# figure seats in a hand's compass (the octave band overflowed `range` -- operator-canonical width
# without an out-of-compass leap)

# The SEQUENCED support states a fragment of the SUBJECT itself (Bob's twice-stated prescription,
# finding 0314: "sequence a fragment of the subject", "thin the texture so it can breathe") rather
# than a generic cell or a held note. Two constants shape it:
#   * how many of the subject's head pitch-levels form the sequenced motif (a recognizable fragment,
#     not the whole subject); and
#   * a SPARSE rhythm mix -- quavers and crotchets, NOT the carrier's sixteenths -- so the lower
#     voice breathes under the running carrier instead of adding to the perpetual-sixteenth chatter.
_HEAD_NOTES: int = 4
_SUPPORT_SPARSE_MIX: dict[Fraction, float] = {Fraction(1, 8): 0.6, Fraction(1, 4): 0.4}

# Half the diatonic octave: the band [-3, +3] around the register frame holds exactly one pitch
# level per degree, so every chord member of every slot has ONE place in the voice's band -- the
# carrier is born in register and cannot leave it at a half-bar seam.
_HALF_LADDER: int = 3
# One diatonic step of reach past the band for a line that continues from a previous close: the
# seam-interpolated frame moves at most a step or so per rep, so a note seated at the band's edge
# would otherwise flip an octave each time the edge crossed it. Shared by the carrier's member
# voicing and the support cell's octave choice.
_EDGE_HYSTERESIS: int = 1


def _pl_for_degree(target_deg: int, base_degree: int, near: int) -> int:
    """The pitch level whose derived degree is *target_deg* (given *base_degree* sits at pl 0),
    in the octave nearest *near*. +1 pl == +1 diatonic degree, so pl == (target_deg - base_degree)
    mod 7, shifted by whole diatonic octaves (7) into the compact band around *near*."""
    pl: int = (target_deg - base_degree) % 7  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
    while pl < near - _HALF_LADDER:
        pl += 7
    while pl > near + _HALF_LADDER:
        pl -= 7
    return pl


def _cell_root_pl(
    root_deg: int, frame_deg: int, cell: tuple[int, ...], near: int | None,
) -> int:
    """The pitch level of a CELL's root that seats the whole cell (root plus its *cell* offsets)
    in the register band, among the root's octave candidates: the support's melodic fragment is
    voiced in register as a whole, not by its root alone -- a head that leaps down a sixth sits its
    root high so the leap lands in the band. A candidate whose midpoint lies inside the band
    [-3, +3] is in register; among in-register candidates the one whose first note is nearest
    *near* -- the voice's previous close, in the frame's pitch levels -- is taken, so the cell does
    not hop an octave when the frame drifts a step; with no previous close the in-band root stands.
    With a previous close the register reach is widened by one step of hysteresis: the frame
    moves at most a step or so per rep, so without it a cell sitting at the band's edge flaps an
    octave each time the edge crosses it (seed 1000 bar 22 bass: B3-C#4 then B2-C#3 over the same
    chord). The band still anchors the choice -- a candidate beyond the widened reach never wins on
    continuity -- so nothing drifts. The bound is on the cell's MIDPOINT: a wide cell's ends may
    overshoot the band by half its span, and the seat's `range` gate judges them."""
    mid2: int = min(cell) + max(cell)   # twice the cell's midpoint offset from its root
    p: int = _pl_for_degree(root_deg, frame_deg, near=0)
    reach2: int = 2 * _HALF_LADDER + 1 + (0 if near is None else 2 * _EDGE_HYSTERESIS)
    return min(
        (
            max(0, abs(2 * (p + 7 * k) + mid2) - reach2),
            0 if near is None else abs(p + 7 * k + cell[0] - near),
            abs(k),
            p + 7 * k,
        )
        for k in (-1, 0, 1)
    )[3]


def _carrier_pls(members: list[int], frame_deg: int, near: int | None) -> list[int]:
    """The pitch levels of a carrier figure's chord *members* (scale degrees, in order) within the
    band's reach [-(3+1), +(3+1)] around the frame, chosen to minimise the figure's leaps -- from
    *near* (the voice's previous close in frame pitch levels, None when it has none) into the first
    member and between consecutive members -- plus the excess of every level beyond the band
    [-3, +3]. Ties seat nearest the frame, then lower. A member at the band's edge therefore
    continues the line one step past the edge rather than flipping an octave (the bar-8 C#5->C#4
    hop), and a figure with no continuity to serve sits inside the band. The reach is a hard bound,
    so nothing drifts past the frame's neighbourhood. An exact pass over the figure (a few members,
    at most three octave candidates each), forward over the members keeping the best path per
    candidate level."""
    options: list[list[int]] = [_reachable_pls(m, frame_deg) for m in members]
    # best path ending at each candidate level of the current member: (cost, nearness, path)
    paths: dict[int, tuple[int, int, list[int]]] = {
        pl: ((0 if near is None else abs(pl - near)) + max(0, abs(pl) - _HALF_LADDER), abs(pl), [pl])
        for pl in options[0]
    }
    for opts in options[1:]:
        paths = {
            pl: min(
                (cost + abs(pl - prev) + max(0, abs(pl) - _HALF_LADDER), nearness + abs(pl), path + [pl])
                for prev, (cost, nearness, path) in paths.items()
            )
            for pl in opts
        }
    return min(paths.values())[2]


def _reachable_pls(degree: int, frame_deg: int) -> list[int]:
    """The pitch levels a carrier may seat *degree* at: its octave candidates within the band's
    reach [-(3+1), +(3+1)] around the frame -- one for most degrees, two at the band's edges."""
    p: int = _pl_for_degree(degree, frame_deg, near=0)
    return [pl for pl in (p - 7, p, p + 7) if abs(pl) <= _HALF_LADDER + _EDGE_HYSTERESIS]


def _member_degree(root_deg: int, offset: int) -> int:
    """The scale degree of the chord member *offset* diatonic steps above *root_deg*."""
    assert 0 <= offset < 7, f"chord-member offset {offset} is not within one octave of the root"
    return (root_deg - 1 + offset) % 7 + 1  # lawcheck: L028 diatonic-degree wrap, an identity not a clock


def _frame_slice(
    frame: tuple[int, int], durs: list[Fraction], pls: list[int],
) -> SliceVoice:
    """The SliceVoice for pitch levels measured from the (octave, degree) *frame*, re-anchored on
    its own FIRST note -- the SliceVoice contract every realiser reads (`anchor` is the first note's
    octave, `pls[0] == 0`, each degree the one its position sounds)."""
    frame_oct, frame_deg = frame
    base: int = frame_oct * 7 + (frame_deg - 1)
    positions: list[int] = [base + pl for pl in pls]
    first: int = positions[0]
    degrees: list[int] = [p % 7 + 1 for p in positions]  # lawcheck: L028 diatonic position -> 1-based degree, an identity
    return (degrees, durs, [p - first for p in positions], first // 7)  # lawcheck: L028 diatonic position -> octave (x7 positions), a frame conversion


def _arpeggio_line(
    frame: tuple[int, int], span: Fraction, window: DurationWindow, mix: dict[Fraction, float],
    token: str, *, chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    pattern: tuple[int, ...], cell: bool = False, near: int | None = None,
    alteration_at: "AlterationAt | None" = None,
    root_owed: Callable[[Fraction], bool] | None = None, rhythm_token: str | None = None,
    third_open: bool = False,
) -> SliceVoice:
    """A grid-driven line filling *span*: rhythm drawn from the corpus mix (deterministic), pitch
    driven by the moving grid rather than the subject. At each onset the slot's root degree comes
    from *chord_at* (abs onset -> (root_degree, slot_start)). *frame* is the carrying voice's
    register frame, the (octave, degree) at pitch level 0. Two mappings into the band [-3, +3]:
      * the CARRIER (*cell* False): *pattern* names chord MEMBERS (offsets from the slot root);
        the members' pitch levels are chosen within the band's reach by the smallest leaps from
        *near* and between members (`_carrier_pls`), so the figure voices each slot's chord in
        register (root-position or inverted as the band dictates), continues the line across the
        band's edge, and states root+third+fifth by construction (finding 0314; module doc);
      * the SUPPORT (*cell* True): *pattern* is a melodic cell (offsets from its root); at each slot
        the cell is re-rooted in the band (`_cell_root_pl`), continuous with *near* -- the voice's
        previous close in this frame's pitch levels, None when it has none -- at the rep's first slot
        and with its own previous note after, so the subject fragment is sequenced across the chain
        in register without an octave hop at a rep seam.
    *root_owed* (carrier only; the onset where the line meets a slot -> bool) names the slots whose
    ROOT the plan pins on this voice and whose opening this line sounds: such a slot opens on its
    root, outranking the #0414 joint anchor (`arpeggio_anchor`)."""
    frame_deg: int = frame[1]
    # The CARRIER tiles one rhythmic cell (`counterpoint.carrier_rhythm`), the support draws from the mix.
    durs: list[Fraction] = (cell_fill(span, window, rhythm_token) if rhythm_token is not None
                            else _draw_fill(span, window, mix, token))
    pls: list[int] = []
    members: list[int] = []
    cur_slot: Fraction | None = None
    root_deg: int = frame_deg
    root_pl: int = 0
    pat_i: int = 0
    shift: int = 0
    rel: Fraction = Fraction(0)
    onsets: list[Fraction] = []
    for d in durs:
        slot_root, slot_start = chord_at(start_onset + rel)
        if slot_start != cur_slot:
            prev: int | None = pls[-1] if pls else near
            root_pl = _cell_root_pl(slot_root, frame_deg, pattern, prev) if cell else 0
            # #0414: the carrier's FIRST slot is the rep joint -- anchor it on the chord member
            # nearest the voice's previous close (`counterpoint.arpeggio_anchor`); later slots as drawn.
            # A slot whose root the plan pins on this voice opens on the root instead (2026-09-28).
            # *third_open*: a variant that opens EVERY unpinned slot on its third, joint included, so the pair
            # may meet in thirds and sixths where the anchored variant (continuity, #0414) would sound the root
            # over the other voice's root; the seat objective (imperfect consonance, strong beats doubled) picks.
            shift = 0 if cell else third_first(pattern[0]) if third_open and not (root_owed is not None and root_owed(start_onset + rel)) else slot_shift(
                first_offset=pattern[0], root_deg=slot_root, near=None if pls else near,
                reachable_pls=lambda deg: _reachable_pls(deg, frame_deg),
                root_owed=root_owed is not None and root_owed(start_onset + rel),
                inside=start_onset + rel != slot_start)
            cur_slot, root_deg, pat_i = slot_start, slot_root, 0
        offset: int = figure_member(pattern, pat_i, shift)
        pls.append(root_pl + offset)
        members.append(root_deg if cell else _member_degree(root_deg, offset))
        onsets.append(rel)
        pat_i += 1
        rel += d
    if not cell:
        pls = _carrier_pls(members, frame_deg, near)
    # #0504: the line is built in DEGREES, and a slot that raises a natural sounds one semitone
    # above them. Carrying that delta is what lets the seat gate judge the notes the renderer
    # will write; a diatonic line takes no alteration and is byte-identical.
    return altered_slice(sliced=_frame_slice(frame, durs, pls), onsets=onsets,
                         start_onset=start_onset, alteration_at=alteration_at)


def arpeggio_dovetail_candidates(
    subject: SliceVoice, span: Fraction, window: DurationWindow,
    sub_mix: dict[Fraction, float], token: str, count: int, *,
    chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    lead_frame: tuple[int, int], foll_frame: tuple[int, int], arpeggiate_leader: bool,
    rep_index: int, carrier_patterns: tuple[tuple[int, ...], ...] = _ARPEGGIO_PATTERNS,
    carrier_near: int | None = None, support_near: int | None = None,
    alteration_at: "AlterationAt | None" = None,
    carrier_root_owed: Callable[[Fraction], bool] | None = None,
) -> tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]]:
    """Division-of-labour (carrier, support) pairs for a static two-voice episode (finding 0314,
    BWV 779 model): the CARRIER voice arpeggiates the moving grid chord (states each half-bar's
    root+third+fifth) while the SUPPORT voice fills the other seat. *lead_frame* / *foll_frame* are
    the two voices' register frames (the (octave, degree) at pitch level 0 -- each voice's seam-
    interpolated register for this rep, `render_carrier_frame.register_frame`);
    *arpeggiate_leader* fixes which physical voice carries this
    bar (the per-bar role EXCHANGE, from bar parity, not the objective); *rep_index* rotates the
    arpeggio shape per repetition, so consecutive reps over the SAME chord differ (no carrier
    `literal_repeat`); *carrier_near* / *support_near* are each voice's previous close in its own
    frame's pitch levels (None when it has none), the continuity the carrier's member voicing and
    the support cell's octave choice read; *carrier_root_owed* names the slots whose root the plan
    pins on the CARRIER (None when the carrier owes none -- a support already opens each slot on its
    root). The seated pair is (leader_line, follower_line).

    Returns TWO TIERS the caller seats in order (`(primary, fallback)`), because the shared seat
    objective is not development-aware -- offering both supports in one pool lets it pick the wrong one:
      * PRIMARY -- a SEQUENCED SUBJECT-FRAGMENT support (Bob's two-read prescription): the subject's
        head contour re-rooted onto each slot, in register, at a SPARSE (quaver/crotchet) rhythm, so
        the lower voice DEVELOPS -- it sequences a fragment of the subject along the chain and
        breathes under the carrier instead of looping a cell. Preferred wherever it seats clean (Bob blind,
        seq-preferred: 8/10 formerly-inert episodes become developing/functional).
      * FALLBACK -- a bare-ROOT support (one re-rooted root per slot, sparse). Where the leaping
        sequence would cross/clash/parallel the carrier, this consonant root still lets the ARPEGGIO
        seat, so the CARRIER states the chord by construction -- instead of the rep dropping to the
        joint path, which does not guarantee chord statement (the family-2 `chord_not_stated`).
    A rep where NEITHER tier seats falls through to the joint path (the additive net), never a degrade
    (L030)."""
    arp_frame: tuple[int, int] = lead_frame if arpeggiate_leader else foll_frame
    supp_frame: tuple[int, int] = foll_frame if arpeggiate_leader else lead_frame
    # The sequenced motif is the SUBJECT's head contour (its first pitch-levels, as offsets from the
    # head's opening), re-rooted onto each slot -- a recognizable fragment of the subject, sequenced,
    # not a generic cell. Falls back to a bare root when the subject is too short to have a head.
    subject_pls: list[int] = subject[2]
    head_contour: tuple[int, ...] = tuple(
        p - subject_pls[0] for p in subject_pls[:_HEAD_NOTES]
    ) or (0,)
    primary: list[tuple[SliceVoice, SliceVoice]] = []
    fallback: list[tuple[SliceVoice, SliceVoice]] = []
    for j in range(count):
        # rep_index rotates the arpeggio shape so same-chord consecutive reps take a different
        # broken-triad figure (no carrier literal_repeat); j spreads the variants within a rep.
        pattern: tuple[int, ...] = carrier_patterns[(rep_index + j) % len(carrier_patterns)]  # lawcheck: L028 plain indices selecting a figure shape, not a musical quantity
        arps: list[SliceVoice] = [_arpeggio_line(
            arp_frame, span, window, sub_mix, f"{token}|arp{j}",
            chord_at=chord_at, start_onset=start_onset, pattern=pattern, near=carrier_near,
            alteration_at=alteration_at, root_owed=carrier_root_owed,
            rhythm_token=f"carrier-rhythm|{j}", third_open=third) for third in (False, True)]
        seq: SliceVoice = _arpeggio_line(
            supp_frame, span, window, _SUPPORT_SPARSE_MIX, f"{token}|seq{j}",
            chord_at=chord_at, start_onset=start_onset, pattern=head_contour, cell=True,
            near=support_near, alteration_at=alteration_at)
        root: SliceVoice = _arpeggio_line(
            supp_frame, span, window, _SUPPORT_SPARSE_MIX, f"{token}|root{j}",
            chord_at=chord_at, start_onset=start_onset, pattern=(0,), cell=True,
            near=support_near, alteration_at=alteration_at)
        primary += [(c, seq) if arpeggiate_leader else (seq, c) for c in arps]
        fallback += [(c, root) if arpeggiate_leader else (root, c) for c in arps]
    return primary, fallback
