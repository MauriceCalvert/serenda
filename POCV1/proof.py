"""
proof.py — End-to-end proof that the brava design is data-complete.

Generates a 26-bar 2-voice invention from subject09 in C major.
Each function is labelled with the spec it implements.
Simplifications are marked SIMPLIFIED with a reason.

Run: python proof.py
Writes: output/freude.note, output/freude.mid
"""

import math
import yaml
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Optional
import mido

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BRAVA          = Path("/home/claude")
DATA           = BRAVA / "data"
SUBJECT_PATH   = DATA / "subjects" / "subject09.yaml"
TEMPLATES_PATH = DATA / "cadences" / "templates.yaml"
DIMINS_PATH    = DATA / "figuration" / "diminutions"
OUTPUT_PATH    = BRAVA / "output"

# ---------------------------------------------------------------------------
# Domain types  (domain.md)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Note:
    pitch:    int
    onset:    Fraction
    duration: Fraction
    voice:    int
    degree:   int

@dataclass
class SubjectPair:
    subject_degrees:        list
    subject_durations:      list
    cs_degrees:             list
    cs_durations:           list
    bar_length:             Fraction
    inversion_interval:     int
    answer_type:            str
    stretto_offsets:        list   # [(Fraction, float)]
    tonal_answer_mutations: list   # [(int, int)]
    skeleton:               list   # [(Fraction, int)]

@dataclass
class SectionSlot:
    """skeleton_planner.SectionSlot"""
    section_type: str         # "entry" | "episode" | "cadence"
    start_bar:    int
    bars:         int
    local_key:    str
    treatment:    Optional[str]
    lead_voice:   int
    is_climax:    bool

# ---------------------------------------------------------------------------
# music_math.py
# ---------------------------------------------------------------------------

MAJOR_STEPS = [0, 2, 4, 5, 7, 9, 11]   # semitone offsets from root, degrees 1-7
MINOR_STEPS = [0, 2, 3, 5, 7, 8, 10]   # natural minor

NOTE_NAME_TO_PC = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
    "C#": 1, "D#": 3, "F#": 6, "G#": 8, "A#": 10,
    "Cb": 11, "Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10,
}

NOTE_NAMES_SHARP = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]

def parse_key(key: str) -> tuple:
    """music_math.parse_key → (root_pitch_class, mode)"""
    if key.endswith("m"):
        root_str, mode = key[:-1], "minor"
    else:
        root_str, mode = key, "major"
    assert root_str in NOTE_NAME_TO_PC, f"Unknown key root: {root_str!r}"
    return NOTE_NAME_TO_PC[root_str], mode

def degree_to_pitch_class(degree: int, key: str, raise_degree_7: bool) -> int:
    """music_math.degree_to_pitch_class"""
    assert 1 <= degree <= 7, f"degree {degree} outside [1,7]"
    root_pc, mode = parse_key(key)
    steps = MAJOR_STEPS if mode == "major" else MINOR_STEPS
    pc = (root_pc + steps[degree - 1]) % 12
    if raise_degree_7 and mode == "minor" and degree == 7:
        pc = (pc + 1) % 12
    return pc

def degree_and_octave_to_midi(degree: int, octave: int, key: str, raise_degree_7: bool) -> int:
    """music_math.degree_and_octave_to_midi — all precondition asserts per spec"""
    assert isinstance(degree, int),       f"degree must be int, got {type(degree)}"
    assert degree != 0,                   "degree is 0: degrees are 1-based (1=tonic)"
    assert 1 <= degree <= 7,              f"degree {degree} outside [1,7]"
    assert isinstance(octave, int),       f"octave must be int, got {type(octave)}"
    assert -1 <= octave <= 9,             f"octave {octave} outside [-1,9]"
    assert isinstance(key, str) and key,  f"key must be non-empty str, got {key!r}"
    assert isinstance(raise_degree_7, bool), \
        f"raise_degree_7 must be bool, not {type(raise_degree_7)}"
    pc   = degree_to_pitch_class(degree, key, raise_degree_7)
    midi = (octave + 1) * 12 + pc
    assert 0 <= midi <= 127, \
        f"MIDI pitch {midi} out of range: degree={degree}, octave={octave}, key={key}"
    return midi

def bar_onset(bar: int, bar_length: Fraction) -> Fraction:
    """music_math.bar_onset — 1-based"""
    assert bar >= 1
    return (bar - 1) * bar_length

def pitch_to_notename(pitch: int) -> str:
    return NOTE_NAMES_SHARP[pitch % 12] + str(pitch // 12 - 1)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_subject(path: Path) -> SubjectPair:
    data = yaml.safe_load(path.read_text())
    return SubjectPair(
        subject_degrees        = data["subject_degrees"],
        subject_durations      = [Fraction(d) for d in data["subject_durations"]],
        cs_degrees             = data["cs_degrees"],
        cs_durations           = [Fraction(d) for d in data["cs_durations"]],
        bar_length             = Fraction(1),            # 4/4 → 1 whole note per bar
        inversion_interval     = data["inversion_interval"],
        answer_type            = data["answer_type"],
        stretto_offsets        = [(Fraction(o[0]), float(o[1]))
                                  for o in data.get("stretto_offsets", [])],
        tonal_answer_mutations = data.get("tonal_answer_mutations", []),
        skeleton               = [(Fraction(s[0]), s[1])
                                  for s in data.get("skeleton", [])],
    )

def load_templates(path: Path) -> dict:
    return yaml.safe_load(path.read_text())

# ---------------------------------------------------------------------------
# Arc — simplified arc_planner
# ---------------------------------------------------------------------------

# arch curve: (normalised_position, tension)
ARCH_CURVE = [(0.00, 0.3), (0.25, 0.5), (0.50, 0.7), (0.75, 0.9), (1.00, 0.4)]

def tension_at_bar(bar: int, total_bars: int) -> float:
    """arc_planner — piecewise-linear interpolation of arch curve.
    SIMPLIFIED: always uses 'arch' regardless of genre/affect."""
    pos = (bar - 1) / max(total_bars - 1, 1)
    for i in range(len(ARCH_CURVE) - 1):
        p0, t0 = ARCH_CURVE[i]
        p1, t1 = ARCH_CURVE[i + 1]
        if p0 <= pos <= p1:
            frac = (pos - p0) / (p1 - p0) if p1 > p0 else 0.0
            return t0 + frac * (t1 - t0)
    return ARCH_CURVE[-1][1]

def register_target(voice: int, bar: int, total_bars: int) -> tuple:
    """arc_planner.register_target — returns (lo_midi, hi_midi).
    SIMPLIFIED: linear scaling of fixed zones by tension; ignores Scoring."""
    t = tension_at_bar(bar, total_bars)
    if voice == 0:
        # Soprano: C4(60) at rest, peak E5(76) at climax
        centre = int(60 + t * 12)
    else:
        # Bass: C3(48) at rest, peak G3(55) at climax
        centre = int(45 + t * 9)
    return (centre - 7, centre + 7)

# ---------------------------------------------------------------------------
# entry_planner.assign_octaves
# ---------------------------------------------------------------------------

def assign_octaves(degrees: list, key: str, register: tuple) -> list:
    """entry_planner.assign_octaves — greedy nearest-octave, first note range-checked."""
    lo, hi     = register
    centre     = (lo + hi) // 2
    raise_lt   = (parse_key(key)[1] == "minor")
    octaves    = []
    for i, d in enumerate(degrees):
        if i == 0:
            # First degree: must land within [lo, hi]; pick nearest to centre
            best_oct, best_dist = None, float("inf")
            for o in range(-1, 10):
                try:
                    midi = degree_and_octave_to_midi(d, o, key, raise_lt)
                except AssertionError:
                    continue
                if lo <= midi <= hi:
                    dist = abs(midi - centre)
                    if dist < best_dist:
                        best_dist, best_oct = dist, o
            assert best_oct is not None, \
                f"assign_octaves: no octave for degree {d} key {key} in register {register}"
        else:
            # Subsequent degrees: no range constraint; nearest to previous pitch
            prev_midi  = degree_and_octave_to_midi(degrees[i-1], octaves[i-1], key, raise_lt)
            best_oct, best_dist = None, float("inf")
            for o in range(-1, 10):
                try:
                    midi = degree_and_octave_to_midi(d, o, key, raise_lt)
                except AssertionError:
                    continue
                dist = abs(midi - prev_midi)
                if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                    best_dist, best_oct = dist, o
            assert best_oct is not None, f"assign_octaves: no octave for degree {d}"
        octaves.append(best_oct)
    return octaves

# ---------------------------------------------------------------------------
# Key utilities
# ---------------------------------------------------------------------------

def key_at_bar(bar: int, key_journey: list) -> str:
    """Return key active at bar (1-based); key_journey is [(start_bar, key)]."""
    current = key_journey[0][1]
    for journey_bar, key in key_journey:
        if journey_bar <= bar:
            current = key
    return current

# ---------------------------------------------------------------------------
# skeleton_planner — hardcoded 26-bar 2-voice C-major invention
# ---------------------------------------------------------------------------

def build_skeleton(pair: SubjectPair) -> tuple:
    """skeleton_planner.build_skeleton
    Returns (total_bars, key_journey, slots).
    SIMPLIFIED: hardcoded; production code derives this algorithmically.

    Design rationale:
      entry_bars = ceil(sum(subject_durations) / bar_length) = 2
      total_bars = 26 (genre lookup: invention + 2-bar subject)
      key_journey: C → G (bar 5) → Am (bar 9) → C (bar 13)
      tension at stretto entry bar 15: pos=14/25=0.56 → t=0.748 ≥ 0.7 (stretto threshold)
      treatment arc: statement → inversion → stretto (climax) → statement
    """
    subject_beats = sum(pair.subject_durations)
    entry_bars    = math.ceil(subject_beats / pair.bar_length)
    assert entry_bars == 2, f"Expected 2-bar entries for subject09, got {entry_bars}"

    TOTAL_BARS  = 24
    KEY_JOURNEY = [(1, "C"), (5, "G"), (9, "Am"), (13, "C")]

    slots = [
        # --- Exposition (home key, statement) --------------------------------
        SectionSlot("entry",   1,  2, "C",  "statement", lead_voice=0, is_climax=False),
        SectionSlot("entry",   3,  2, "C",  "statement", lead_voice=1, is_climax=False),
        # --- Development ------------------------------------------------------
        SectionSlot("episode", 5,  2, "C",  None,        lead_voice=0, is_climax=False),
        SectionSlot("entry",   7,  2, "G",  "inversion", lead_voice=0, is_climax=False),
        SectionSlot("episode", 9,  2, "G",  None,        lead_voice=0, is_climax=False),
        SectionSlot("entry",  11,  2, "Am", "inversion", lead_voice=1, is_climax=False),
        SectionSlot("episode",13,  2, "Am", None,        lead_voice=0, is_climax=False),
        SectionSlot("entry",  15,  2, "C",  "stretto",   lead_voice=0, is_climax=True),
        SectionSlot("episode",17,  4, "C",  None,        lead_voice=0, is_climax=False),
        # --- Peroration -------------------------------------------------------
        SectionSlot("entry",  21,  2, "C",  "statement", lead_voice=1, is_climax=False),
        # Final cadence: resolution bar = 23, consumes bars 22-23
        SectionSlot("cadence",23,  2, "C",  None,        lead_voice=0, is_climax=False),
    ]

    # Invariant: no gaps, no overlaps (skeleton_planner responsibility)
    covered = set()
    for s in slots:
        for b in range(s.start_bar, s.start_bar + s.bars):
            assert b not in covered, f"Skeleton overlap at bar {b}"
            covered.add(b)
    missing = set(range(1, TOTAL_BARS + 1)) - covered
    assert not missing, f"Skeleton gap: bars {sorted(missing)}"

    return TOTAL_BARS, KEY_JOURNEY, slots

# ---------------------------------------------------------------------------
# entry_renderer.render_entry
# ---------------------------------------------------------------------------

def render_entry(slot: SectionSlot, pair: SubjectPair,
                 total_bars: int, is_answer: bool) -> list:
    """entry_renderer.render_entry — statement, inversion, stretto.
    SIMPLIFIED: no verify_consonance call (data-flow proof, not musical checker)."""
    assert slot.section_type == "entry"
    key      = slot.local_key
    raise_lt = parse_key(key)[1] == "minor"
    lead     = slot.lead_voice
    cs_voice = 1 - lead

    reg_lead = register_target(lead,     slot.start_bar, total_bars)
    reg_cs   = register_target(cs_voice, slot.start_bar, total_bars)

    entry_onset = bar_onset(slot.start_bar, pair.bar_length)
    end_offset  = entry_onset + slot.bars * pair.bar_length
    notes       = []

    if slot.treatment == "stretto":
        # entry_renderer step 5: stretto special case
        # Lead voice plays subject; imitating voice plays subject shifted by best offset
        best_delay = max(pair.stretto_offsets, key=lambda t: t[1])[0]
        oct_lead   = assign_octaves(pair.subject_degrees, key, reg_lead)
        oct_cs     = assign_octaves(pair.subject_degrees, key, reg_cs)

        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(d, oct_lead[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, lead, d))
            t += dur

        # Imitating voice: subject degrees re-placed in CS register, onset + delay
        t = entry_onset + best_delay
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            on = entry_onset + best_delay + sum(pair.subject_durations[:i])
            if on >= end_offset:
                break
            pitch    = degree_and_octave_to_midi(d, oct_cs[i], key, raise_lt)
            eff_dur  = min(dur, end_offset - on)
            notes.append(Note(pitch, on, eff_dur, cs_voice, d))

    elif slot.treatment == "inversion":
        # entry_planner: inversion — diatonic reflection around anchor degree
        # apply_treatment formula: inv_d = ((2*anchor - d - 1) % 7) + 1
        anchor     = pair.subject_degrees[0]
        inv_degs   = [((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees]
        oct_lead   = assign_octaves(inv_degs,         key, reg_lead)
        oct_cs     = assign_octaves(pair.cs_degrees,  key, reg_cs)

        t = entry_onset
        for i, (d_inv, dur) in enumerate(zip(inv_degs, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(d_inv, oct_lead[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, lead, d_inv))
            t += dur

        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.cs_degrees, pair.cs_durations)):
            pitch = degree_and_octave_to_midi(d, oct_cs[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, cs_voice, d))
            t += dur

    else:
        # statement
        oct_lead = assign_octaves(pair.subject_degrees, key, reg_lead)
        oct_cs   = assign_octaves(pair.cs_degrees,      key, reg_cs)

        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(d, oct_lead[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, lead, d))
            t += dur

        # entry_renderer.apply_tonal_mutations for answer entries
        # delta_diatonic -1 = -2 semitones (whole-step approximation per spec)
        if is_answer:
            for note_idx, delta in pair.tonal_answer_mutations:
                lead_notes = [n for n in notes if n.voice == lead]
                if note_idx < len(lead_notes):
                    n = lead_notes[note_idx]
                    new_pitch = n.pitch + delta * 2
                    notes[notes.index(n)] = Note(new_pitch, n.onset, n.duration, n.voice, n.degree)

        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.cs_degrees, pair.cs_durations)):
            pitch = degree_and_octave_to_midi(d, oct_cs[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, cs_voice, d))
            t += dur

    # R016 time-window: trim notes that exceed entry boundary
    trimmed = []
    for n in notes:
        if n.onset >= end_offset:
            continue
        if n.onset + n.duration > end_offset:
            trimmed.append(Note(n.pitch, n.onset, end_offset - n.onset, n.voice, n.degree))
        else:
            trimmed.append(n)
    return trimmed

# ---------------------------------------------------------------------------
# episode_planner.fragment_from
# ---------------------------------------------------------------------------

def fragment_from(pair: SubjectPair, source: str) -> tuple:
    """episode_planner.fragment_from → (degrees, durations)"""
    assert source in {"subject_head", "cs_tail"}, f"Unknown source {source!r}"
    threshold = pair.bar_length / 2   # minim in 4/4

    if source == "subject_head":
        degs, durs = [], []
        for d, dur in zip(pair.subject_degrees, pair.subject_durations):
            degs.append(d)
            durs.append(dur)
            if dur >= threshold or len(degs) >= 4:
                break
        return degs, durs

    else:  # cs_tail: last 2-4 notes in final crotchet beat
        beat_dur   = pair.bar_length / 4
        total_cs   = sum(pair.cs_durations)
        beat_start = total_cs - beat_dur
        degs, durs = [], []
        acc = Fraction(0)
        for d, dur in zip(pair.cs_degrees, pair.cs_durations):
            if acc >= beat_start:
                degs.append(d)
                durs.append(dur)
            acc += dur
        degs, durs = degs[-4:], durs[-4:]
        if len(degs) < 2:
            degs, durs = list(pair.cs_degrees[-2:]), list(pair.cs_durations[-2:])
        return degs, durs

# ---------------------------------------------------------------------------
# episode_renderer.transpose_fragment
# ---------------------------------------------------------------------------

def transpose_fragment(degrees: list, diatonic_steps: int) -> list:
    """episode_renderer.transpose_fragment → [(degree, octave_offset)]"""
    result = []
    for d in degrees:
        shifted    = d + diatonic_steps
        oct_offset = 0
        while shifted > 7:
            shifted    -= 7
            oct_offset += 1
        while shifted < 1:
            shifted    += 7
            oct_offset -= 1
        result.append((shifted, oct_offset))
    return result

# ---------------------------------------------------------------------------
# episode_renderer.render_episode
# ---------------------------------------------------------------------------

# Approximate diatonic distance between key pairs for transposition_for
KEY_DISTANCES = {"C→G": 4, "G→Am": -3, "Am→C": 3, "C→C": 1, "G→G": 1, "Am→Am": 1}

def transposition_per_bar(from_key: str, to_key: str, bars: int) -> int:
    """episode_planner.transposition_for — SIMPLIFIED: uses KEY_DISTANCES lookup."""
    d   = KEY_DISTANCES.get(f"{from_key}→{to_key}", 1)
    raw = round(d / bars) if bars > 0 else 1
    if raw == 0:
        return 1 if d >= 0 else -1
    if abs(raw) in {4, 5}:
        return -4                  # descending fifth sequence
    return raw

def render_episode(slot: SectionSlot, pair: SubjectPair, key_journey: list,
                   total_bars: int, frag_source: str) -> list:
    """episode_renderer.render_episode
    SIMPLIFIED: places fragment on beat 1 of each bar; no weak-beat filling.
    Imitation offset = 1 bar (4/4 spec: imitation_offset_for returns bar_length)."""
    assert slot.section_type == "episode"

    frag_degs, frag_durs = fragment_from(pair, frag_source)
    from_key = key_at_bar(slot.start_bar,                  key_journey)
    to_key   = key_at_bar(slot.start_bar + slot.bars - 1,  key_journey)
    trans    = transposition_per_bar(from_key, to_key, slot.bars)

    lead     = slot.lead_voice
    cs_voice = 1 - lead
    ep_onset = bar_onset(slot.start_bar, pair.bar_length)
    end_off  = ep_onset + slot.bars * pair.bar_length

    # Base octaves for the unshifted fragment — assigned once per voice
    reg_lead0 = register_target(lead,     slot.start_bar, total_bars)
    reg_cs0   = register_target(cs_voice, slot.start_bar, total_bars)
    oct_lead0 = assign_octaves(frag_degs, from_key, reg_lead0)
    oct_cs0   = assign_octaves(frag_degs, from_key, reg_cs0)

    notes = []

    for bar_idx in range(slot.bars):
        bar_start   = ep_onset + bar_idx * pair.bar_length
        key_bar     = key_at_bar(slot.start_bar + bar_idx, key_journey)
        raise_lt    = parse_key(key_bar)[1] == "minor"

        # Lead voice: fragment transposed by bar_idx * trans diatonic steps
        lead_tf = transpose_fragment(frag_degs, bar_idx * trans)
        t = bar_start
        for j, ((td, oct_off), dur) in enumerate(zip(lead_tf, frag_durs)):
            on = bar_start + sum(frag_durs[:j])
            if on >= end_off:
                break
            final_oct = max(-1, min(9, oct_lead0[j] + oct_off))
            try:
                pitch = degree_and_octave_to_midi(td, final_oct, key_bar, raise_lt)
                notes.append(Note(pitch, on, min(dur, end_off - on), lead, td))
            except AssertionError:
                pass    # octave out of range after transposition — skip note

        # CS voice (imitating): 1 bar behind lead
        lag_idx = bar_idx - 1          # imitation_offset = 1 bar
        if lag_idx >= 0:
            cs_key    = key_at_bar(slot.start_bar + lag_idx, key_journey)
            cs_raiselt = parse_key(cs_key)[1] == "minor"
            cs_tf     = transpose_fragment(frag_degs, lag_idx * trans)
            for j, ((td, oct_off), dur) in enumerate(zip(cs_tf, frag_durs)):
                on = bar_start + sum(frag_durs[:j])
                if on >= end_off:
                    break
                final_oct = max(-1, min(9, oct_cs0[j] + oct_off))
                try:
                    pitch = degree_and_octave_to_midi(td, final_oct, cs_key, cs_raiselt)
                    notes.append(Note(pitch, on, min(dur, end_off - on), cs_voice, td))
                except AssertionError:
                    pass

    # R016: trim
    return [n for n in notes if n.onset < end_off and n.duration > Fraction(0)]

# ---------------------------------------------------------------------------
# cadence_planner + cadence_renderer
# ---------------------------------------------------------------------------

CADENCE_TEMPLATE_MAP = {
    "PAC": "cadenza_composta",
    "HC":  "cadenza_semplice",
    "IAC": "cadenza_semplice",
    "DC":  "cadenza_semplice",
}

def suspension_for(tension: float) -> Optional[str]:
    """cadence_planner.suspension_for"""
    if tension >= 0.7:   return "4-3"
    if tension >= 0.4:   return "7-6"
    return None

def render_cadence(slot: SectionSlot, pair: SubjectPair,
                   templates: dict, total_bars: int) -> list:
    """cadence_planner + cadence_renderer.render_cadence
    SIMPLIFIED: always PAC (final cadence only in this skeleton)."""
    assert slot.section_type == "cadence"
    cadence_type  = "PAC"
    key           = slot.local_key
    raise_lt      = parse_key(key)[1] == "minor"
    tension       = tension_at_bar(slot.start_bar, total_bars)
    suspension    = suspension_for(tension)

    # Cadence occupies bars (start_bar - bars + 1) through start_bar
    cad_start_bar = slot.start_bar
    cad_onset     = bar_onset(cad_start_bar, pair.bar_length)

    template_name = CADENCE_TEMPLATE_MAP[cadence_type]
    tmpl          = templates[template_name]["4/4"]

    # Voice layout: soprano = lower voice index of the pair; bass = higher
    # In 2-voice: soprano = voice 0, bass = voice 1
    voice_map = {"soprano": 0, "bass": 1}
    notes = []

    for part, v_idx in voice_map.items():
        if part not in tmpl:
            continue
        vdata = tmpl[part]
        degs  = vdata["degrees"]
        # cadence_renderer: duration_wn = Fraction(template_string) * bar_length
        durs  = [Fraction(d) * pair.bar_length for d in vdata["durations"]]
        reg   = register_target(v_idx, cad_start_bar, total_bars)
        octs  = assign_octaves(degs, key, reg)
        t     = cad_onset
        for i, (d, dur) in enumerate(zip(degs, durs)):
            pitch = degree_and_octave_to_midi(d, octs[i], key, raise_lt)
            notes.append(Note(pitch, t, dur, v_idx, d))
            t += dur

    # cadence_renderer.insert_suspension: 4-3 splits soprano in resolution bar
    if suspension == "4-3":
        res_bar   = slot.start_bar + slot.bars - 1
        res_onset = bar_onset(res_bar, pair.bar_length)
        new_notes = []
        for n in notes:
            if n.voice == 0 and n.onset == res_onset:
                # preparation = resolution degree + 1 diatonic; duration split in half
                prep_deg   = (n.degree % 7) + 1    # +1 diatonic
                prep_dur   = pair.bar_length / 2
                res_dur    = pair.bar_length / 2
                # find nearest octave for preparation to the resolution pitch
                prep_pc    = degree_to_pitch_class(prep_deg, key, raise_lt)
                prep_oct   = min(range(-1, 10),
                    key=lambda o: abs((o + 1) * 12 + prep_pc - n.pitch))
                prep_pitch = (prep_oct + 1) * 12 + prep_pc
                new_notes.append(Note(prep_pitch, res_onset,           prep_dur, 0, prep_deg))
                new_notes.append(Note(n.pitch,    res_onset + prep_dur, res_dur,  0, n.degree))
            else:
                new_notes.append(n)
        notes = new_notes

    return notes

# ---------------------------------------------------------------------------
# note_writer.write_note  (extended format)
# ---------------------------------------------------------------------------

def write_note(notes: list, total_bars: int, key_journey: list,
               slots: list, pair: SubjectPair, path: Path) -> None:
    """note_writer.write_note — extended=True format per spec."""
    path.parent.mkdir(parents=True, exist_ok=True)
    sorted_notes = sorted(notes, key=lambda n: (n.onset, -n.pitch))

    # Build (onset → section_label) map — first note per section onset only
    section_onset_label: dict = {}
    for s in slots:
        if s.section_type == "entry":
            on  = bar_onset(s.start_bar, pair.bar_length)
            lbl = f"entry [{s.local_key}]"
        elif s.section_type == "episode":
            on  = bar_onset(s.start_bar, pair.bar_length)
            fk  = key_at_bar(s.start_bar, key_journey)
            tk  = key_at_bar(s.start_bar + s.bars - 1, key_journey)
            lbl = f"episode [{fk} -> {tk}]"
        else:  # cadence
            on  = bar_onset(s.start_bar, pair.bar_length)
            lbl = f"cadence [{s.local_key}]"
        section_onset_label[on] = lbl

    # Track which onsets have had their first note labelled
    labelled: set = set()

    lines = [
        "## key: C major",
        "## time: 4/4",
        "## genre: invention",
        "## voices: 2",
        "offset,midinote,duration,track,bar,beat,notename,degree,phrase",
    ]

    for n in sorted_notes:
        bar     = int(n.onset // pair.bar_length) + 1
        beat    = float(n.onset % pair.bar_length) * 4 + 1.0
        name    = pitch_to_notename(n.pitch)
        dur_str = f"{n.duration.numerator}/{n.duration.denominator}"
        phrase  = ""
        if n.onset in section_onset_label and n.onset not in labelled:
            phrase = section_onset_label[n.onset]
            labelled.add(n.onset)
        lines.append(
            f"{float(n.onset):.4f},{n.pitch},{dur_str},{n.voice},"
            f"{bar},{beat:.1f},{name},{n.degree},{phrase}"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  note file : {path}  ({len(sorted_notes)} notes)")

# ---------------------------------------------------------------------------
# midi_writer.write_midi
# ---------------------------------------------------------------------------

TICKS_PER_QUARTER = 480

def beats_to_ticks(beats: Fraction) -> int:
    """midi_writer.beats_to_ticks — whole-note units × 4 × tpq"""
    return round(float(beats) * 4 * TICKS_PER_QUARTER)

def write_midi(notes: list, tempo_bpm: int, path: Path) -> None:
    """midi_writer.write_midi — type-1 MIDI, one track per voice + tempo track."""
    path.parent.mkdir(parents=True, exist_ok=True)
    assert notes, "write_midi: notes list is empty"

    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)

    # Tempo track
    tempo_track = mido.MidiTrack()
    mid.tracks.append(tempo_track)
    tempo_track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    tempo_track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(tempo_bpm), time=0))

    voice_count = max(n.voice for n in notes) + 1
    for v in range(voice_count):
        track      = mido.MidiTrack()
        mid.tracks.append(track)
        v_notes    = sorted([n for n in notes if n.voice == v], key=lambda n: n.onset)

        events = []
        for n in v_notes:
            on_tick  = beats_to_ticks(n.onset)
            off_tick = beats_to_ticks(n.onset + n.duration)
            events.append((on_tick,  "on",  n.pitch))
            events.append((off_tick, "off", n.pitch))

        # note-off before note-on at same tick
        events.sort(key=lambda e: (e[0], 0 if e[1] == "off" else 1))
        cur_tick = 0
        for tick, etype, pitch in events:
            delta    = tick - cur_tick
            velocity = 64 if etype == "on" else 0
            track.append(mido.Message("note_on", note=pitch, velocity=velocity,
                                      time=delta, channel=v))
            cur_tick = tick

    mid.save(str(path))
    print(f"  MIDI file : {path}")

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    print("Loading data…")
    pair      = load_subject(SUBJECT_PATH)
    templates = load_templates(TEMPLATES_PATH)

    print("Building skeleton…")
    total_bars, key_journey, slots = build_skeleton(pair)
    print(f"  {total_bars} bars, {len(slots)} slots")
    for s in slots:
        t = f"  bar {s.start_bar:2d}-{s.start_bar+s.bars-1:2d}  {s.section_type:<8}"
        t += f"  key={s.local_key:<4}  treatment={s.treatment or '—':<12}"
        t += f"  lead={s.lead_voice}  climax={s.is_climax}"
        print(t)

    print("\nRendering sections…")
    all_notes  = []
    ep_idx     = 0
    entry_idx  = 0
    FRAG_SOURCES = ["subject_head", "cs_tail"]

    for slot in slots:
        if slot.section_type == "entry":
            is_answer = (entry_idx % 2 == 1)   # alternating per entry_planner spec
            notes     = render_entry(slot, pair, total_bars, is_answer)
            entry_idx += 1
        elif slot.section_type == "episode":
            src   = FRAG_SOURCES[ep_idx % 2]
            notes = render_episode(slot, pair, key_journey, total_bars, src)
            ep_idx += 1
        else:
            notes = render_cadence(slot, pair, templates, total_bars)

        all_notes.extend(notes)
        print(f"  {slot.section_type:<8} bar {slot.start_bar:2d}  → {len(notes):3d} notes")

    # Validate: all pitches in range, all durations positive
    for n in all_notes:
        assert 0 <= n.pitch <= 127,   f"Pitch out of range: {n}"
        assert n.duration > Fraction(0), f"Non-positive duration: {n}"
        assert n.onset   >= Fraction(0), f"Negative onset: {n}"

    print(f"\nTotal notes: {len(all_notes)}")

    print("\nWriting output…")
    note_path = OUTPUT_PATH / "freude.note"
    midi_path = OUTPUT_PATH / "freude.mid"
    write_note(all_notes, total_bars, key_journey, slots, pair, note_path)
    write_midi(all_notes, tempo_bpm=120, path=midi_path)
    print("\nDone.")

if __name__ == "__main__":
    main()
