"""Where a sweep's audition files live and what they are called (operator ruling 2026-11-28).

Every audition of a run sits in ONE first-level folder of the run, `auditions/`, named so the folder sorts by what a
subject can do:

    MQRSTUDV      for example  AB8023L1

each field one base-36 digit (0-9, A-Z) with no separator, except the sequence V, which comes last and counts
on as far as it must (the seven fixed digits tell where it starts):
M the mode (C major, A minor); Q, R, S the number of notes in the subject, the countersubject and the second
countersubject (0 when absent); T the certified strettos, direct plus mirror; U the certified invertible distances;
D the distinct clean devices (`--devices`); V a sequence number that tells two subjects with the same fields apart.
A device-specific audition ends `_<device>` (a dash inside the device's name becomes an underscore)."""
from itertools import count
from pathlib import Path

AUDITIONS_DIR: str = "auditions"
_DIGITS: str = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_MODES: dict[str, str] = {"major": "C", "minor": "A"}


def base36(value: int) -> str:
    assert value >= 0, f"a base-36 count is not negative, got {value}"
    digits = ""
    while True:
        value, remainder = divmod(value, len(_DIGITS))
        digits = _DIGITS[remainder] + digits
        if value == 0:
            return digits


def digit(value: int, *, what: str) -> str:
    assert 0 <= value < len(_DIGITS), f"{what} is {value}; one base-36 digit holds 0 to {len(_DIGITS) - 1}"
    return _DIGITS[value]


def counts_prefix(*, mode: str, subject_notes: int, cs_notes: int, cs2_notes: int, strettos: int,
                  invertible: int) -> str:
    """The six fields of an audition's name that a row's own material fixes: everything but the device count."""
    assert mode in _MODES, f"mode {mode!r} is neither major nor minor"
    fields = (_MODES[mode], digit(subject_notes, what="the subject's note count"),
              digit(cs_notes, what="the countersubject's note count"),
              digit(cs2_notes, what="the second countersubject's note count"),
              digit(strettos, what="the stretto count"), digit(invertible, what="the invertible-distance count"))
    return "".join(fields)


def audition_prefix(*, mode: str, subject_notes: int, cs_notes: int, cs2_notes: int, strettos: int,
                    invertible: int, devices: int) -> str:
    """The fixed fields of an audition's name, everything before the sequence."""
    return counts_prefix(mode=mode, subject_notes=subject_notes, cs_notes=cs_notes, cs2_notes=cs2_notes,
                         strettos=strettos, invertible=invertible) + digit(devices, what="the device count")


def row_counts_prefix(row: dict) -> str:
    """The six material fields of the name a combination row earns, for a row whose device count is not certified."""
    return counts_prefix(
        mode=row["home_mode"], subject_notes=len(row["subject_degrees"]),
        cs_notes=len(row.get("cs_degrees") or ()), cs2_notes=len(row.get("cs2_degrees") or ()),
        strettos=len(row.get("stretto_offsets") or ()) + len(row.get("inversion_stretto_offsets") or ()),
        invertible=len(row.get("invertible_at") or ()))


def row_prefix(row: dict, *, devices: int) -> str:
    """The prefix of the audition a combination row earns, *devices* the clean devices it certified."""
    return row_counts_prefix(row) + digit(devices, what="the device count")


def device_tail(device: str | None) -> str:
    """The end of a device-specific audition's name: `_<device>` with any dash made an underscore, none otherwise."""
    return "" if device is None else "_" + device.replace("-", "_")


def has_prefix(name: str, *, prefix: str, tail: str) -> bool:
    """Whether *name* is `<prefix><V><tail>.mid` for some sequence V of base-36 digits."""
    sequence = name[len(prefix):len(name) - len(f"{tail}.mid")]
    return name.startswith(prefix) and name.endswith(f"{tail}.mid") and bool(sequence) and all(
        digit in _DIGITS for digit in sequence)


def reserve(folder: Path, *, prefix: str, tail: str = "") -> Path:
    """Claim the next free `<prefix><V><tail>.mid` in *folder*. The claim is an exclusive create, so watchers in
    other processes cannot take the same name; the caller replaces the empty claim with the audition."""
    folder.mkdir(parents=True, exist_ok=True)
    for sequence in count(1):
        path = folder / f"{prefix}{base36(sequence)}{tail}.mid"
        try:  # lawcheck: L001 an exclusive create is the cross-process claim on a name
            with path.open("xb"):
                return path
        except FileExistsError:
            continue
    raise AssertionError("unreachable: the sequence is unbounded")
