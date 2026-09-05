# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Measure a composed canon's `.note` against the corpus bands (design section 11.7/11.9, #0349).

    python tools/canon_measure.py <piece.note> --pair 0,1 --leader 1 [--bass 2] \
        --key C --metre 4/4 --body-bars 16

Prints the two families `canon.canon_metrics` defines -- the leader's non-periodic repetition, and
the strict pair's harmonic content per bar / half-bar / beat -- each beside the `canonical.db`
band it is judged against, so a run says whether a number is in or out of band rather than leaving
that to memory. The BODY window (`--body-bars`) excludes the appended close, which is composed
outside the canon and would otherwise dominate the repetition statistics (#0352).

Exit code 0 always: this is a measurement, not a gate. The gates are the piece checker (E010) and
the operator's ear.
"""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path

from canon import canon_metrics as cm
from canon import canon_metrics_rhythm as cr
from checker.note_stream_reader import NoteRow, read_voices

# The corpus bands, measured 2026-09-04 over canonical.db's nine Goldberg and four Art of Fugue
# canons (design section 2.1 identifies the movements; section 11.9 records the measurement).
_BAND_COVERAGE: str = "Bach 0-6% (AoF), 25% (Goldberg 27)"
_BAND_LONGEST: str = "Bach 1-12 notes"
_BAND_RECUR: str = "Bach 2-3x"
_BAND_BAR_PCS: str = "Bach accompanied 5.8 pcs/bar, 40% of bars at 7 (up to 93%)"
_BAND_BEAT_PCS: str = "Bach 3.0-4.5 pcs/beat, ~1% of beats at 7"
# The NCT bands were measured with the TWELVE-ROOT chord reader that `canon_metrics.best_triad`
# replaced (it scored all twelve roots by three qualities). The reader is now the diatonic one the
# inferred grid is built with (theory.harmony_infer, L017 -- a printed number and a planned grid
# must read chords the same way), and a diatonic-only candidate set explains less of a window, so it
# reads a HIGHER non-chord-tone fraction on identical notes. These two bands are therefore NOT
# commensurable with the numbers printed beside them until they are re-measured with the new reader;
# they are kept, labelled, so the report cannot quietly mislead. Re-measuring them is finding #0353.
_BAND_NCT_BEAT: str = ("Bach on-beat 0.18-0.20, off-beat 0.37-0.46 -- MEASURED WITH THE OLD "
                       "12-ROOT READER, not comparable (#0353)")
_BAND_NCT_BAR: str = ("Bach on-beat 0.38, all 0.44 -- MEASURED WITH THE OLD 12-ROOT READER, "
                      "not comparable (#0353)")
_BAND_CHROM: str = "Bach pair 0.12-2.07 chromatic pcs/bar"
# The FREE BASS bands, from the same pass over the eight ACCOMPANIED Goldberg canons (16-bar
# windows from the comes' entry, so they compare against a 16-bar body).
_BAND_BASS_DISTINCT: str = "Bach 12-25 distinct pitches (mean 18)"
_BAND_BASS_SPAN: str = "Bach 20-36 semitones (mean 27)"
_BAND_BASS_TOP3: str = "Bach 0.26-0.51 of notes in its 3 commonest pitches"
_BAND_BASS_CHROM: str = "Bach 0.156-1.50 chromatic pcs/bar (pooled 0.466); NONE reads zero"
# The BREATHING bands (design canon_breathing_solution.md section 2.1, the same thirteen
# movements): how long the canonic voices HOLD, how much of the time they REST, and how often only
# one of the pair attacks. Bob's "fourteen bars without a rest, without a long note" is these three
# numbers at their floor.
_BAND_REST: str = "Bach pair 0.04-0.20 (Goldberg), 0.02-0.09 (AoF)"
_BAND_LONGEST_IOI: str = ">= 1/2 in every canonic voice"
_BAND_GE_QUARTER: str = "0.08-0.18 (Goldberg 18: 0.55)"
_BAND_GE_MINIM: str = "0.00-0.09 (Goldberg 18: 0.43)"
_BAND_BASE: str = "a 16th in 8 of 13 movements; an 8th in the rest"
_BAND_STAGGER: str = "0.75-0.79"
_BAND_DISSONANT: str = "Bach pair ~0.12 (12th) to ~0.27 (10th)"


def _voices(arg: str) -> tuple[int, ...]:
    return tuple(int(v) for v in arg.split(","))


def _metre(arg: str) -> tuple[int, int]:
    num, den = arg.split("/")
    return int(num), int(den)


def _body(rows: tuple[NoteRow, ...], end: Fraction) -> tuple[NoteRow, ...]:
    return tuple(r for r in rows if r.onset < end)


def _report_repetition(*, leader: tuple[NoteRow, ...]) -> None:
    print(f"  notes                        {len(leader)}")
    print(f"  repeated-{cm.FIGURE_NOTES}-figure coverage   "
          f"{cm.figure_coverage(leader):.3f}      [{_BAND_COVERAGE}]")
    print(f"  longest verbatim self-repeat {cm.longest_self_repeat(leader):>3}        "
          f"[{_BAND_LONGEST}]")
    figures, most = cm.figure_recurrence(leader)
    print(f"  repeated figures / max recur {figures:>3} / {most:<3}  [{_BAND_RECUR}]")
    for width in cm.CELL_NOTES:
        print(f"  shapes at >1 level, w={width}      {cm.sequenced_shapes(leader, width):>3}        "
              f"[Fortspinnung, asked at CELL width -- a sequenced cell is invisible at w=8]")


def _report_breathing(*, voice: int, rows: tuple[NoteRow, ...]) -> None:
    """One voice's BREATH: its base value, how much of it is long, its longest held inter-onset
    interval, and how much of its elapsed time is silence -- each beside its corpus band."""
    ge_quarter, ge_minim, ge_fast, longest, base = cr.value_shares(rows)
    print(f"BREATHING (voice {voice})")
    print(f"  base value / <= 1/16 share    {str(base):<6} / {ge_fast:.3f}   [{_BAND_BASE}]")
    print(f"  IOI >= 1/4 share             {ge_quarter:.3f}        [{_BAND_GE_QUARTER}]")
    print(f"  IOI >= 1/2 share             {ge_minim:.3f}        [{_BAND_GE_MINIM}]")
    print(f"  longest IOI                  {str(longest):<6}       [{_BAND_LONGEST_IOI}]")
    print(f"  rest share of time           {cr.rest_time_share(rows):.3f}        [{_BAND_REST}]")


def _report_pair_texture(
    *, voices: tuple[int, ...], a: tuple[NoteRow, ...], b: tuple[NoteRow, ...],
) -> None:
    """The two strict voices AGAINST each other: how often only one attacks (the oblique motion a
    held note makes) and how dissonant the sounding dyad is at those attacks."""
    print(f"PAIR TEXTURE (voices {voices[0]},{voices[1]})")
    print(f"  staggered attacks            {cr.staggered_attack_share(a, b):.3f}        "
          f"[{_BAND_STAGGER}]")
    print(f"  dissonant dyads at attacks   {cr.dissonant_dyad_share(a, b):.3f}        "
          f"[{_BAND_DISSONANT}]")


def _report_windows(
    *, name: str, pair: tuple[NoteRow, ...], unit: Fraction, beat: Fraction, end: Fraction,
    key: str, pcs_band: str, nct_band: str, chrom: bool,
) -> None:
    buckets = cm.windows(pair, unit=unit, end=end)
    mean_pcs, saturated = cm.saturation(buckets)
    nct_all, nct_on, nct_off = cm.nct_split(buckets=buckets, unit=unit, beat=beat, key=key)
    print(f"  per {name:<9} pcs {mean_pcs:.2f}  at-7 {saturated:.3f}      [{pcs_band}]")
    print(f"  per {name:<9} NCT all {nct_all:.3f} on {nct_on:.3f} off {nct_off:.3f}  "
          f"[{nct_band}]")
    if chrom:
        print(f"  per {name:<9} chromatic pcs {cm.chromatic_per_window(buckets, key):.2f}"
              f"           [{_BAND_CHROM}]")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("note", type=Path)
    ap.add_argument("--pair", type=_voices, required=True, help="the strict image voices, e.g. 0,1")
    ap.add_argument("--leader", type=int, required=True, help="the delay-0 image voice (the dux)")
    ap.add_argument("--bass", type=int, default=None, help="the free bass voice, if any")
    ap.add_argument("--key", required=True, help="home key, e.g. C or Am")
    ap.add_argument("--metre", type=_metre, default=(4, 4))
    ap.add_argument("--body-bars", type=int, required=True, help="strict body length (no close)")
    args = ap.parse_args()

    voices = read_voices(args.note)
    missing = [v for v in (*args.pair, args.leader) if v not in voices]
    assert not missing, (
        f"{args.note} has no voice(s) {missing}; it carries {sorted(voices)} -- pass the right "
        f"--pair/--leader for this genre (voice 1 is the dux in every canon preset)")
    bar: Fraction = Fraction(args.metre[0], args.metre[1])
    beat: Fraction = Fraction(1, args.metre[1])
    end: Fraction = args.body_bars * bar

    leader = _body(voices[args.leader], end)
    pair: tuple[NoteRow, ...] = tuple(
        sorted((r for v in args.pair for r in _body(voices[v], end)), key=lambda r: r.onset))

    print(f"{args.note.name}  body {args.body_bars} bars, key {args.key}, "
          f"metre {args.metre[0]}/{args.metre[1]}")
    print(f"LEADER (voice {args.leader}) -- repetition")
    _report_repetition(leader=leader)
    for voice in args.pair:
        _report_breathing(voice=voice, rows=_body(voices[voice], end))
    assert len(args.pair) == 2, (
        f"--pair names {len(args.pair)} voices; the breathing pair statistics are between the TWO "
        f"strict image voices of a canon (a wider canon is measured pair by pair)")
    _report_pair_texture(
        voices=args.pair, a=_body(voices[args.pair[0]], end), b=_body(voices[args.pair[1]], end))
    print(f"PAIR (voices {','.join(str(v) for v in args.pair)}) -- harmonic content")
    _report_windows(name="bar", pair=pair, unit=bar, beat=beat, end=end, key=args.key,
                    pcs_band=_BAND_BAR_PCS, nct_band=_BAND_NCT_BAR, chrom=True)
    _report_windows(name="half-bar", pair=pair, unit=bar / 2, beat=beat, end=end, key=args.key,
                    pcs_band="(intermediate)", nct_band="(intermediate)", chrom=False)
    _report_windows(name="beat", pair=pair, unit=beat, beat=beat, end=end, key=args.key,
                    pcs_band=_BAND_BEAT_PCS, nct_band=_BAND_NCT_BEAT, chrom=False)
    if args.bass is not None and args.bass in voices:
        _report_bass(bass=_body(voices[args.bass], end), leader=leader, voice=args.bass,
                     bar=bar, end=end, key=args.key)


def _report_bass(
    *, bass: tuple[NoteRow, ...], leader: tuple[NoteRow, ...], voice: int, bar: Fraction,
    end: Fraction, key: str,
) -> None:
    """The FREE BASS, which in an accompanied canon is the only voice that can carry a
    time-varying accidental -- a strict pair cannot (canon_engine.md 11.9) -- so its chromatic
    content and its range are where the piece's harmonic travel has to show up."""
    counts = Counter(r.midi for r in bass)
    print(f"BASS (voice {voice})")
    print(f"  notes / distinct pitches     {len(bass)} / {len(counts)}"
          f"            [{_BAND_BASS_DISTINCT}]")
    print(f"  span (semitones)             {max(counts) - min(counts):<3}"
          f"           [{_BAND_BASS_SPAN}]")
    print(f"  top-3 pitch concentration    "
          f"{sum(n for _, n in counts.most_common(3)) / len(bass):.2f}"
          f"           [{_BAND_BASS_TOP3}]")
    print(f"  chromatic pcs per bar        "
          f"{cm.chromatic_per_window(cm.windows(bass, unit=bar, end=end), key):.3f}"
          f"          [{_BAND_BASS_CHROM}]")
    print(f"  struck compound 2nds vs dux  {cm.struck_compound_seconds(leader, bass)}")


if __name__ == "__main__":
    main()
