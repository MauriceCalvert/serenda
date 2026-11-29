"""The calibration of a GENERATED sample patch: the rules that turn its measurements into the
values every region carries.

A patch built from single-note recordings sets three things per region -- where it starts
(``offset``), how loud it plays (``volume``) and how it is tuned (``tune``) -- and each one is a
MEASUREMENT, never a voicing. They used to live only inside the generated patch on the sample
drive, where nobody could review them; the operator's ruling on the organ's trims (2026-09-25,
*"commit the trims as data too"*) applies to level, tune and start alike. So the measurements are
a committed record (``publisher.patch_calibration_io``, ``data/tuning/calibration/``) and these
rules derive every value from it; ``tools/build_philharmonia_cello_patch.py`` measures and writes.

**Placement.** One region for every articulation x key x dynamic SLOT, the same slots on every
key, so one controller value means one dynamic across the instrument. A slot takes the key's own
recording of that dynamic, at the first of the articulation's recorded lengths that exists;
failing that the nearest dynamic the key did record at that articulation (a tie goes to the
quieter) -- a substitute of the right length and the wrong shade, never a hole in the ladder.

**Level.** Every region is levelled to its OWN slot's level: the median loudness of that slot's
regions, lifted to the slot below plus ``slot_step_db`` where the recorded ladder does not
ascend. Until 2026-09-29 the level was keyed by the SAMPLE, so a sample filling two slots sat at
the later slot's level in both: 18 pianissimo-slot regions played at the mezzo-piano level
(+4.16 dB) and one forte-slot region at the fortissimo level (+4.26 dB). The trim is bounded at
``max_trim_db``: past it a sample is a different recording (a note played as a swell), not a level
outlier, and the builder names it.

**Pitch.** Every region's ``tune`` cancels its sample's pitch AS PLAYED: read through the render,
region by region, by ``tools/research/probe_patch_intonation.py`` (the record's ``played``) -- a closed
loop, since the render is what the ear hears. The loop needs a patch to render before it has a
reading, so a freshly measured record carries none, and its patch is tuned by the pitch the
samples were prepared with (``cents``, read over the take's body). That is the loop's STARTING
estimate, never a finished patch: it is not what the ear gets of a note that sounds the first
fraction of a second of a take (read 2026-09-28 as a render 7.25 cents off its temperament), and
a committed record is always probed (``tests/patch_calibration_io_test.py``).
"""
import statistics
from collections.abc import Collection
from dataclasses import dataclass


@dataclass(frozen=True)
class Articulation:
    """One switch layer: its name, its switch key, and the recorded lengths that serve it,
    best first."""
    name: str
    switch: int
    lengths: tuple[str, ...]


@dataclass(frozen=True)
class SampleReading:
    """One sample as measured: its pitch over the take's body (cents from its key in equal
    temperament at A4 = 440), the frame its region starts at, its level over the played window
    from there (RMS dB) and the SHA-256 of the file measured."""
    cents: float
    offset: int
    loudness_db: float
    sha256: str


@dataclass(frozen=True)
class RegionPlace:
    """Where one region sits: its articulation's switch, its key, its dynamic slot, its sample."""
    switch: int
    key: int
    slot: str
    sample: str


@dataclass(frozen=True)
class RegionTrim:
    """What a region carries: its place, its volume (dB) and its tune (whole cents)."""
    place: RegionPlace
    volume_db: float
    tune_cents: int


@dataclass(frozen=True)
class PatchCalibration:
    """A generated patch's measurements and what they were taken under. ``played`` is each
    sample's pitch as the render plays it, from its key at the declared temperament and reference
    (empty until the patch is probed)."""
    patch: str
    sample_name: str             # the sample file name, with {key}, {length} and {dynamic}
    low: int
    high: int
    window_s: float
    pre_roll_s: float
    slot_step_db: float
    max_trim_db: float
    slots: tuple[str, ...]       # quietest first
    articulations: tuple[Articulation, ...]
    samples: dict[str, SampleReading]
    played: dict[str, float]
    regions: tuple[RegionPlace, ...]

    def __post_init__(self) -> None:
        assert not self.played or set(self.played) == set(self.samples), (
            f"{self.patch}: `played` must read every measured sample or none; it reads "
            f"{len(self.played)} of {len(self.samples)}. Re-probe the patch whole")


def _fill(names: Collection[str], template: str, lengths: tuple[str, ...], key: int, slot: str,
          slots: tuple[str, ...]) -> str:
    """This key's sample for one slot of one articulation: see the module docstring."""
    nearest: list[str] = sorted(slots, key=lambda s: abs(slots.index(s) - slots.index(slot)))
    found: list[str] = [name for dynamic in nearest for length in lengths
                        if (name := template.format(key=key, length=length, dynamic=dynamic))
                        in names]
    assert found, f"no sample at all for MIDI {key} at lengths {lengths}"
    return found[0]


def placement(names: Collection[str], *, template: str, articulations: tuple[Articulation, ...],
              slots: tuple[str, ...], low: int, high: int) -> tuple[RegionPlace, ...]:
    """Every region's place, in patch order (articulation, key, slot), chosen from *names*."""
    return tuple(RegionPlace(switch=a.switch, key=key, slot=slot,
                             sample=_fill(names, template, a.lengths, key, slot, slots))
                 for a in articulations for key in range(low, high + 1) for slot in slots)


def slot_median(cal: PatchCalibration, slot: str) -> float:
    """The median loudness of *slot*'s regions, as recorded."""
    population: list[float] = [cal.samples[r.sample].loudness_db
                               for r in cal.regions if r.slot == slot]
    assert population, f"slot {slot!r} has no regions to take a level from"
    return statistics.median(population)


def slot_levels(cal: PatchCalibration) -> dict[str, float]:
    """The level every slot's regions are brought to, quietest first, the ladder ascending."""
    levels: dict[str, float] = {}
    below: float | None = None
    for slot in cal.slots:
        middle: float = slot_median(cal, slot)
        below = middle if below is None else max(middle, below + cal.slot_step_db)
        levels[slot] = below
    return levels


def played_pitch(cal: PatchCalibration, sample: str) -> float:
    """The pitch a region of *sample* cancels: as the render played it once the patch has been
    probed, and before that the loop's starting estimate, as prepared."""
    return cal.played[sample] if cal.played else cal.samples[sample].cents


def region_trims(cal: PatchCalibration) -> tuple[RegionTrim, ...]:
    """Every region's volume and tune, in patch order."""
    levels: dict[str, float] = slot_levels(cal)
    bound: float = cal.max_trim_db
    return tuple(RegionTrim(place=r, tune_cents=round(-played_pitch(cal, r.sample)),
                            volume_db=round(max(-bound, min(bound, levels[r.slot] - (
                                cal.samples[r.sample].loudness_db))), 2))
                 for r in cal.regions)


def clamped(cal: PatchCalibration) -> list[tuple[RegionPlace, float]]:
    """The regions whose trim the bound bites into, with the trim each wanted."""
    levels: dict[str, float] = slot_levels(cal)
    wanted: list[tuple[RegionPlace, float]] = [
        (r, levels[r.slot] - cal.samples[r.sample].loudness_db) for r in cal.regions]
    return [(r, trim) for r, trim in wanted if abs(trim) > cal.max_trim_db]
