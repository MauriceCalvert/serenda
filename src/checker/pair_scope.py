"""The PAIR INPUT of the piece checker (docs/Tier3_Design/nvoice_parts.md S8.2; S10.6 items 85-87).

`check_piece` takes it by name, never as a silent `voice_bodies=None`: which voice pairs the pair-scoped kinds
(`voice_crossing`, `voice_unison`) visit and which member of each is the UPPER one, the word a report names a voice
by. It holds NO range: every voice `check_piece` judges is bounded by the caller's `voice_ranges` (nvoice_parts.md
S10.6 item 159, restated 2026-09-30: the checker reaches no instrument builder, because the subject sweep imports it
and may not read an instrument, counterpoint_solver_legal_set.md sec 20). Three sources:

- **A formation's** (`formation_scope`), the final gate's: every pair of parts on ONE body (L004: one player keeps
  its order), oriented by the body's order top to bottom (`BodySpec.order`) -- EVERY such pair, not only the
  adjacent ones `Formation.order_pairs()` gives, since a keyboard's top and bottom parts cross too (at keyboard_3_rh
  that is (0, 2)); each part named by its label (`Formation.label_of`); every voice bounded by the scoring's
  compasses.
- **`PAIR_DEFAULT`**, the scoring-free callers' (the DCP pair certification, the episode seat gate, the exchange
  lift, the corpus path, the entry planner, the weave gate, the subject statement gate, and the tools): one body,
  every pair in index orientation, each voice named by its RANK among the voices present
  (`annotation.vocab.voice_full`) -- what `voice_bodies=None` gave them. Each bounds its own voices: the engine's
  from its scoring's compass or unbounded (`FULL_MIDI_RANGE`, a register-free check), a tool, the corpus proof and a
  test from the default binding's body compass (`driver_capability.default_voice_ranges`). Their verdicts decide
  which episodes and exchanges seat, so they stay semantically unchanged; the entry planner subtracts its baseline by
  (kind, onset, voices, detail), so the default keeps today's naming and orientation exactly.
- **An episode's** (`episode_scope`), the episode crossing gates' (`episode.render_finalise`,
  `episode.render_certified_context`; the parts core's K10, S10.6 item 126): the formation's same-body pairs, each
  body in its declared order, as `formation_scope` builds them -- but named by RANK, as the gates' refusals read,
  with no veto bounds (the gates visit no distinct pair) and no `_pair_relations.yaml` read,
  since the gates run once per candidate. Built once per episode.

The two PART kinds (`part_fusion`, `part_collision`; `checker.piece_checker_parts`, the parts core's K9d) visit the
other half: every pair of sounding voices on DIFFERENT bodies (`distinct_pairs`), held to the formation's two veto
bounds, which only `formation_scope` carries (`fusion_max_bars`, `collision_max_beats`; None on the other two:
PAIR_DEFAULT has no distinct pair, and an episode's scope never reaches `check_piece`, whose part kinds refuse a
distinct pair with no bounds). Where it builds a formation's scope it also ties the census's "sustained" fusion to the
formation's veto (`pair_relations_load.assert_fusion_coupled`).
"""
from collections.abc import Iterable
from dataclasses import dataclass

from annotation.vocab import voice_full
from common.domain_formation import Formation
from common.pair_relations_load import assert_fusion_coupled, load_pair_relations

from checker.piece_checker_applicator import _all_voice_pairs


@dataclass(frozen=True)
class VoiceNames:
    """The words a report names voices by (the console line, the .trace, a crossing's detail): each voice's word,
    and the voice count the whole-texture word reads (`piece_checker_render.voices`)."""
    words: tuple[tuple[int, str], ...]
    count: int

    def of(self, voice: int) -> str:
        """The word for *voice*."""
        found = [word for v, word in self.words if v == voice]
        assert found, f"voice {voice} has no name in this report, which names voices {[v for v, _ in self.words]}"
        return found[0]


@dataclass(frozen=True)
class PairScope:
    """One pair input (module docstring). `bodies` lists each body's voices top to bottom (None: ONE body of every
    voice, in index order); `labels` is each voice's word (None: its rank among the voices present);
    `fusion_max_bars` and `collision_max_beats` are the formation's veto bounds on a distinct-body pair (None off a
    formation)."""
    name: str
    bodies: tuple[tuple[int, ...], ...] | None
    labels: tuple[str, ...] | None
    fusion_max_bars: int | None
    collision_max_beats: int | None

    def pairs(self, voices: list[int]) -> list[tuple[int, int]]:
        """The (upper, lower) pairs of the sounding *voices* the crossing and unison checks visit."""
        if self.bodies is None:
            return _all_voice_pairs(voices)
        seated = {v for body in self.bodies for v in body}
        assert set(voices) <= seated, (
            f"pair scope {self.name!r}: voices {sorted(set(voices) - seated)} ride no body of {self.bodies}; the "
            f"crossing check is scoped by body, so every sounding voice must be one of the scoring's parts")
        return [(hi, lo) for body in self.bodies for i, hi in enumerate(body) for lo in body[i + 1:]
                if hi in voices and lo in voices]

    def distinct_pairs(self, voices: list[int]) -> list[tuple[int, int]]:
        """The (lower index, higher index) pairs of the sounding *voices* that ride DIFFERENT bodies: the part kinds'
        pairs. Empty on PAIR_DEFAULT, whose one body holds every voice."""
        if self.bodies is None:
            return []
        body_index = {v: i for i, body in enumerate(self.bodies) for v in body}
        assert set(voices) <= set(body_index), (
            f"pair scope {self.name!r}: voices {sorted(set(voices) - set(body_index))} ride no body of {self.bodies}; "
            f"the part kinds are scoped by body, so every sounding voice must be one of the scoring's parts")
        present = sorted(set(voices))
        return [(a, b) for i, a in enumerate(present) for b in present[i + 1:] if body_index[a] != body_index[b]]

    def names(self, present: Iterable[int]) -> VoiceNames:
        """How a report names the *present* voices."""
        seated = sorted(set(present))
        if self.labels is None:
            present_parts: tuple[int, ...] = tuple(seated)
            assert present_parts, f"pair scope {self.name!r}: a report names at least one voice, got none"
            return VoiceNames(words=tuple((v, voice_full(v, present_parts)) for v in seated), count=len(present_parts))
        assert set(seated) <= set(range(len(self.labels))), (
            f"pair scope {self.name!r} labels parts 0..{len(self.labels) - 1}, but voices {seated} are present")
        return VoiceNames(words=tuple(enumerate(self.labels)), count=len(self.labels))

    def range_of(self, voice: int, voice_ranges: dict[int, tuple[int, int]] | None) -> tuple[int, int]:
        """The (low, high) concert range *voice* is checked against: the caller's, never a default."""
        assert voice_ranges is not None and voice in voice_ranges, (
            f"pair scope {self.name!r}: voice {voice} has no range in {voice_ranges}; the checker holds no instrument "
            f"(nvoice_parts.md S10.6 item 159), so its caller bounds every voice it checks -- a composed piece by its "
            f"scoring's compass (Scoring.voice_compass), a register-free check by FULL_MIDI_RANGE, a tool or a test "
            f"by driver_capability.default_voice_ranges(notes)")
        return voice_ranges[voice]


PAIR_DEFAULT: PairScope = PairScope(name="pair_default", bodies=None, labels=None, fusion_max_bars=None,
                                     collision_max_beats=None)


def formation_scope(formation: Formation | None) -> PairScope:
    """The final gate's pair input: the scoring's formation (module docstring)."""
    assert formation is not None, (
        "the final gate checks a composed piece by its FORMATION (Scoring.formation, set by "
        "driver_scoring.scoring_from_formation), and this scoring carries none; a scoring-free caller passes "
        "checker.pair_scope.PAIR_DEFAULT")
    assert_fusion_coupled(relations=load_pair_relations(), formation=formation)
    return PairScope(
        name=formation.name,
        bodies=_formation_bodies(formation),
        labels=tuple(formation.label_of(i) for i in range(len(formation.parts))),
        fusion_max_bars=formation.fusion_max_bars,
        collision_max_beats=formation.collision_max_beats,
    )


def episode_scope(formation: Formation) -> PairScope:
    """The episode crossing gates' pair input (module docstring): the formation's bodies, each in its declared order,
    rank-named, with no veto bounds and no pair-relations read."""
    return PairScope(name=f"episode:{formation.name}", bodies=_formation_bodies(formation), labels=None,
                     fusion_max_bars=None, collision_max_beats=None)


def _formation_bodies(formation: Formation) -> tuple[tuple[int, ...], ...]:
    """Each body's parts top to bottom by its declared order (`BodySpec.order`), the bodies in formation order."""
    return tuple(tuple(formation.index(part) for part in body.order) for body in formation.bodies)
