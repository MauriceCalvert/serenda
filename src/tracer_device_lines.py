"""The trace's DEVICE USE block: every contrapuntal device the plan placed and where, one line each, like the
`Optional ornament:` lines that follow the render.

A device is a treatment an entry carries beyond a plain statement (inversion, stretto, mirror stretto, ...), the
device an episode is built on (a sequence, a trade, a link, ...), a voice exchange inside an episode, an implied
polyphony, and a transform a repetition applies to its leader or follower (inversion, augmentation, ...). Pure
line-builder over the `FormalPlan`; the driver writes the lines.
"""
from common.domain import FormalPlan
from tracer import Tracer

_PLAIN_TREATMENT: str = "statement"
_PLAIN_TRANSFORM: str = "original"


def device_lines(*, plan: FormalPlan) -> list[str]:
    """`Devices: N placed`, then one `Device: <name>, ...` line per placement, in bar order."""
    placed: list[tuple[int, str]] = []
    for e in plan.entries:
        if e.treatment == _PLAIN_TREATMENT:
            continue
        delay: str = "" if e.delay is None else f", delay {e.delay}"
        placed.append((e.bar, f"Device: {e.treatment}, entry, part {e.lead_voice}, bar {e.bar}{delay}"))
    for ep in plan.episodes:
        last: int = ep.start_bar + ep.bars - 1
        where: str = f"bars {ep.start_bar}-{last}"
        if ep.device:
            placed.append((ep.start_bar, f"Device: {ep.device}, episode, parts {ep.lead_voice}+{ep.follower_voice}, {where}"))
        if ep.exchange_at is not None:
            placed.append((ep.start_bar, f"Device: exchange, episode, parts {ep.lead_voice}+{ep.follower_voice}, "
                                         f"{where}, at repetition {ep.exchange_at + 1}"))
        if ep.implied_polyphony:
            placed.append((ep.start_bar, f"Device: implied polyphony, episode, part {ep.lead_voice}, {where}"))
        applied: dict[tuple[str, str], list[int]] = {}
        for voice, schedule in ((ep.lead_voice, ep.transform_schedule), (ep.follower_voice, ep.follower_transform_schedule)):
            for name in sorted({t for t in schedule if t != _PLAIN_TRANSFORM}):
                reps: str = ",".join(str(i + 1) for i, t in enumerate(schedule) if t == name)
                applied.setdefault((name, reps), []).append(voice)
        for (name, reps), voices in applied.items():
            parts: str = "+".join(str(v) for v in sorted(voices))
            placed.append((ep.start_bar, f"Device: {name}, episode, part{'s' if len(voices) > 1 else ''} {parts}, {where}, repetitions {reps}"))
    return [f"Devices: {len(placed)} placed", *(text for _bar, text in sorted(placed, key=lambda p: p[0]))]


def trace_devices(*, plan: FormalPlan, tracer: Tracer) -> None:
    """Write the device-use block to *tracer*, beside the ornament lines."""
    for line in device_lines(plan=plan):
        tracer.trace_decision(line)
