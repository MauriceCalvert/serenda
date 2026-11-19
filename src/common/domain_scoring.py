# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Voice scoring: per-voice instrument assignment and capability derivation."""

from dataclasses import dataclass
from common.domain_formation import Formation
from common.domain_instrument import Instrument, VoiceCapability

@dataclass(frozen=True)
class Scoring:
    assignments: dict[int, Instrument]  # voice_index -> Instrument
    # The FORMATION the piece was scored from (driver_scoring.scoring_from_formation; nvoice_parts.md S2.3):
    # the one carrier of part facts the Instruments do not hold (a part's function, the formation's order),
    # read by the spun Forms' owner selectors (K2). None only for a scoring a test builds by hand; a reader
    # that needs it refuses by name (planner.owner_clock.owner_parts), never guesses.
    formation: Formation | None = None

    def voice_bodies(self) -> dict[int, str]:
        """Per-voice PERFORMER id (L004; voice_instrument_model.md S3): the key
        that decides whether one player plays two voices. Two voices share a body
        iff this returns the same id -- a keyboard's two hands (one body) versus a
        consort's players (one body each, identical instruments included). The id
        is the formation's `PartSpec.body`, set on each Instrument by
        `driver_scoring.scoring_from_formation` (nvoice_parts.md S2.1), the one
        statement of body identity (A007); `voice_compass()`, `voice_planning_band()`,
        and the crossing check (#0103) all derive their topology from it here and
        nowhere else."""
        return {voice: inst.body for voice, inst in self.assignments.items()}

    def _voices_by_body(self) -> dict[str, list[int]]:
        """Voices grouped by physical body, in assignment order -- the grouping
        `voice_compass()` unions a range across."""
        by_body: dict[str, list[int]] = {}
        for voice, body in self.voice_bodies().items():
            by_body.setdefault(body, []).append(voice)
        return by_body

    def _voices_by_planning_group(self) -> dict[str, list[int]]:
        """Voices grouped for the PLANNING band (#0400): by `Instrument.planning_body`
        when the instrument names one, else by the body. The two differ in exactly one
        case -- a `band: own` part on a body of two or more parts (a hand held for the
        whole piece) plans in that hand's own band while sharing the body's compass; a
        keyboard's `band: body` hands name no planning_body and stay unioned."""
        by_group: dict[str, list[int]] = {}
        for voice, inst in self.assignments.items():
            key: str = inst.planning_body or inst.body
            by_group.setdefault(key, []).append(voice)
        return by_group

    def voice_compass(self) -> dict[int, tuple[int, int]]:
        """Per-voice hard playable compass (#0074, voice_instrument_model.md
        S5): each voice clamps to the full sounding range of the *physical
        instrument* it rides, grouped by `Instrument.body`.

        Voices sharing one body (a keyboard's two hands) share that body's
        UNION compass -- a hand straying into the other's register is
        performance practice (S001), not a fault, so the union is the
        correct degenerate case there. Voices on distinct bodies (a
        consort) each clamp to their own instrument. The old driver
        collapsed EVERY voice to one piece-wide union, which is the
        consort-collapse hole this method closes: on a recorder consort
        the global union widens to [lowest_low, highest_high] and a
        soprano voice handed a bass pitch passed the gate.

        A keyboard (single body) returns the same union for both voices as
        the old code did, so the 2-voice corpus is byte-identical."""
        compass: dict[int, tuple[int, int]] = {}
        for voices in self._voices_by_body().values():
            lo: int = min(self.assignments[v].sounding_low for v in voices)
            hi: int = max(self.assignments[v].sounding_high for v in voices)
            for v in voices:
                compass[v] = (lo, hi)
        return compass

    def voice_planning_band(self) -> dict[int, tuple[int, int]]:
        """Per-voice register-planning band (#0079): the tessitura band
        (planning_low / planning_high) of the group a voice plans in
        (`_voices_by_planning_group`).

        This is the soft register frame generators budget octaves against --
        the planning analogue of `voice_compass()`'s hard gate. Voices sharing
        one body (a keyboard's two hands) share that body's UNION planning
        band, so a keyboard genre keeps the historic piece-wide planning
        frame and stays byte-identical. Voices on distinct bodies (a consort)
        each get their own instrument's planning band, so an octave chosen
        against this band lands a consort voice inside its own instrument
        rather than the consort-wide union (the consort-floor leak, A006).
        A voice bound to ONE keyboard hand plans in THAT hand's band (#0400):
        it names its own `planning_body`, so the union that let the inner line
        roam the whole keyboard no longer reaches it, while its compass stays
        the keyboard's (a hand may still reach the other's keys).

        Single source of truth for the per-voice planning frame (A007/L017):
        the exordium exposition, the entry planner, and the episode planner
        all reach the instrument through this one method instead of each
        re-deriving a union across `assignments`."""
        band: dict[int, tuple[int, int]] = {}
        for voices in self._voices_by_planning_group().values():
            lo: int = min(self.assignments[v].planning_low() for v in voices)
            hi: int = max(self.assignments[v].planning_high() for v in voices)
            for v in voices:
                band[v] = (lo, hi)
        return band

    def voice_open_strings(self) -> dict[int, frozenset[int]]:
        """Per-voice OPEN-STRING pitches (concert MIDI) of the body the voice rides (#0491).

        Empty for every body that declares none -- the keyboards, the winds. The checker's
        repeat-run law reads it to tell a bariolage from a dead repeat: a pitch sounds three
        times running only on an open string, 6 of 6 in the cello-prelude family against 0 of
        2283 onsets on a stopped one. The fact is the INSTRUMENT's (`Instrument.open_strings`,
        off its YAML actuator's own `reach.strings`), so nothing downstream names a string."""
        return {
            voice: frozenset(inst.open_strings)
            for voice, inst in self.assignments.items()
        }

    def voice_capabilities(self) -> dict[int, "VoiceCapability"]:
        """Per-voice `VoiceCapability` -- the capability port the generators
        choose within (#0111). compass / planning_band reuse the body-grouped
        methods above (A007: one source of register topology); playable_pitches
        is the instrument's harmonic-series lock (None for every chromatic body
        and the keyboard, Phase 1); max_simultaneous carries the Phase-3 seam
        from the same instrument object the planners read (A006).
        Pure and deterministic (A005), built once at scoring time."""
        compass: dict[int, tuple[int, int]] = self.voice_compass()
        band: dict[int, tuple[int, int]] = self.voice_planning_band()
        caps: dict[int, VoiceCapability] = {}
        for voice, inst in self.assignments.items():
            caps[voice] = VoiceCapability(
                compass=compass[voice],
                planning_band=band[voice],
                playable_pitches=inst.playable_pitches(),
                max_simultaneous=inst.max_simultaneous,
                requires_rest=inst.requires_rest,
                breath_unit=inst.breath_unit,
                appoggiatura_min_attack_ms=inst.appoggiatura_min_attack_ms,
                turn_min_attack_ms=inst.turn_min_attack_ms,
            )
        return caps

    def voice_capability(self, voice: int) -> "VoiceCapability":
        """The capability of one voice (the per-voice accessor the generators
        reach for)."""
        assert voice in self.assignments, (
            f"voice {voice} not scored; assignments has {sorted(self.assignments)}"
        )
        return self.voice_capabilities()[voice]
