"""Engrave a subject DEMONSTRATION (midi.subject_demo.build_demo) to a PDF score.

The score counterpart of the default subject renderer: one labelled section per
capability, the 'what you hear' label riding above the grand staff as a rehearsal mark.
Properly METERED in the demonstration's OWN metre (DemoTimeline.metre -- the subject's,
3/4 as readily as 4/4): reuses the engine's beat-revealing splitter (output.rhythm_split
via subject_demo_spell) and rest-fill, so barlines land right, a delayed stretto entry
splits-and-ties across the barline, and LilyPond auto-beams by beat. The engraved
pitches ARE the demo's seated sounding pitches; voice->staff comes from build_demo's
per-section clefs. Best-effort: when LilyPond is absent the `.ly` is written and None
returned, so a headless batch never fails for want of the engraver.
"""
import math
from fractions import Fraction
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import DemoTimeline, build_demo
from midi.subject_demo_seat import GAP_BARS
from output.bar_geometry import BarGeometry
from output.pdf_compile import compile_pdf, lilypond_path
from output.rest_fill import fill_rests
from output.score_types import NotatedNote
from output.subject_demo_spell import KEY_ROOT, label_parts, ly_dur, ly_pitch, mode_of, split_note
from theory.metre import bar_length as _bar_length

_DOC = '''\\version "2.24.0"
#(set-global-staff-size 15)

\\paper {{
  #(define fonts
    (set-global-fonts #:roman "TeX Gyre Heros" #:sans "TeX Gyre Heros"
     #:typewriter "TeX Gyre Heros" #:factor (/ staff-height pt 20)))
  system-system-spacing.basic-distance = #26
  system-system-spacing.padding = #6
  markup-system-spacing.basic-distance = #24
  markup-system-spacing.padding = #6
  top-markup-spacing.basic-distance = #14
}}

\\header {{ title = "{title}" subtitle = "{subtitle}" tagline = ##f }}

\\score {{
  \\new PianoStaff <<
    \\new Staff = "top" {{
      \\clef treble {lykey} \\time {time}
      \\override Score.RehearsalMark.self-alignment-X = #LEFT
      \\override Score.RehearsalMark.direction = #UP
      \\override Score.NonMusicalPaperColumn.line-break-permission = ##f
    {top}
    }}
    \\new Staff = "bottom" {{ \\clef bass {lykey} \\time {time}
    {bot}
    }}
  >>
  \\layout {{ ragged-last = ##t
    \\context {{ \\Score \\override BarNumber.stencil = ##f }} }}
}}
'''


def _sections(tl: DemoTimeline, gap: Fraction):
    """(idx, start, content_end, {chan:[(on,dur,pitch)]}, label) per demo section."""
    mk = sorted(tl.markers, key=lambda x: x[0])
    bounds = [p for p, _ in mk] + [tl.pos]
    out = []
    for i, (start, lab) in enumerate(mk):
        content_end = (bounds[i + 1] - gap) if i + 1 < len(mk) else (tl.pos - gap)
        by_ch: dict[int, list] = {}
        for ev in tl.events:
            if start <= ev.onset < content_end:
                by_ch.setdefault(ev.channel, []).append((ev.onset, ev.duration, ev.pitch))
        for ch in by_ch:
            by_ch[ch].sort()
        out.append((i + 1, start, content_end, by_ch, lab))
    return out


def _layout(tl: DemoTimeline, gap: Fraction, bar: Fraction, mode: str,
            metre: tuple[int, int]):
    """Lay sections onto consecutive bars: return (notated notes, start/end/label maps,
    total_bars). Each section's higher-median voice -> voice 0 (treble), lower -> 1."""
    raw: list[tuple[Fraction, Fraction, int, int]] = []
    starts: dict[int, int] = {}
    ends: dict[int, int] = {}
    labels: dict[int, str] = {}
    cur: int = 1
    for idx, start, _end, by_ch, lab in _sections(tl, gap):
        content_len = max((e[0] + e[1] for ch in by_ch for e in by_ch[ch]),
                          default=start + bar) - start
        used = max(1, math.ceil(content_len / bar))
        clef = tl.section_clef[idx - 1]
        base = Fraction(cur - 1) * bar
        for c in sorted(by_ch):
            voice = 0 if clef[c] == "treble" else 1
            for onset, dur, midi in by_ch[c]:
                raw.append((base + (onset - start), dur, midi, voice))
        starts[idx], ends[idx], labels[idx] = cur, cur + used - 1, lab
        cur += used
    total: int = cur - 1
    geo = BarGeometry(metre=metre, total_bars=total, anacrusis=Fraction(0))
    notated: list[NotatedNote] = []
    for onset, dur, midi, voice in raw:
        notated.extend(split_note(onset, dur, midi, voice, geo, mode))
    notated += list(fill_rests(notes=tuple(notated), voices=(0, 1), geometry=geo))
    return notated, starts, ends, labels, total


def _emit_voice(notated, voice, *, starts, ends, labels, total, mode, marks) -> str:
    start_bars = {b: i for i, b in starts.items()}
    end_bars = set(ends.values())
    n_sec = len(labels)
    break_bars = {ends[i] for i in (3, 6, n_sec - 1) if 1 <= i < n_sec}
    rows: list[str] = []
    for b in range(1, total + 1):
        toks: list[str] = []
        if marks and b in start_bars:
            head, sub = label_parts(labels[start_bars[b]])
            sub_line = (f" \\vspace #0.35 \\line {{ \\italic \\fontsize #-1 \"{sub}\" }}"
                        if sub else "")
            toks.append(f"\\mark \\markup \\left-column {{ "
                        f"\\line {{ \\bold \"{head}\" }}{sub_line} }}")
        for n in sorted((x for x in notated if x.voice == voice and x.bar == b),
                        key=lambda x: x.onset):
            if n.is_rest:
                toks.append(f"r{ly_dur(n.duration)}")
            else:
                toks.append(ly_pitch(n.midi, mode) + ly_dur(n.duration)
                            + ("~" if n.tie_start else ""))
        bl = "|." if b == total else ("||" if b in end_bars else "|")
        toks.append(f'\\bar "{bl}"' if bl != "|" else "|")
        if marks and b in break_bars:
            toks.append("\\break")
        rows.append("  " + " ".join(toks))
    return "\n    ".join(rows)


def build_ly(tl: DemoTimeline, *, stem: str) -> str:
    """The LilyPond score for the demonstration timeline."""
    mode: str = mode_of(tl.home_key)
    metre: tuple[int, int] = tuple(tl.metre)
    bar: Fraction = _bar_length(metre=metre)
    notated, starts, ends, labels, total = _layout(tl, bar * GAP_BARS, bar, mode, metre)
    kw = dict(starts=starts, ends=ends, labels=labels, total=total, mode=mode)
    return _DOC.format(
        title=f"Double counterpoint on {stem}",
        subtitle="invertible at 8ve / 10th / 12th, direct + mirror stretto",
        lykey=f"\\key {KEY_ROOT[mode]} \\{mode}",
        time=f"{metre[0]}/{metre[1]}",
        top=_emit_voice(notated, 0, marks=True, **kw),
        bot=_emit_voice(notated, 1, marks=False, **kw))


def write_demo_pdf(*, pair: GeneratedSubjectPair, brief: ResolvedBrief,
                   pdf_path: Path, stem: str) -> Path | None:
    """Engrave the subject demonstration to *pdf_path* (writing the `.ly` beside it).
    Returns the PDF, or None (with the `.ly` written) when LilyPond is absent."""
    tl: DemoTimeline = build_demo(pair, brief)
    ly_path: Path = pdf_path.with_suffix(".ly")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    ly_path.write_text(build_ly(tl, stem=stem), encoding="utf-8")
    if lilypond_path() is None:
        return None
    return compile_pdf(ly_path=ly_path, out_pdf=pdf_path)
