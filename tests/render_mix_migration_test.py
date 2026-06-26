"""Migration faithfulness for the constants -> data move (render_mix M1/M2, test
matrix row 5). The writer's old `_KS_*` LEAD/accomp constants are now the BFO
instrument mix + the wind-trio ensemble's duck. This pins that the data-driven
`_apply_keyswitch_phrasing` reproduces those exact values for a fixed sequence --
so the move is byte-faithful WITHOUT a humanised-`.mid` golden (which would be
flaky once the sanctioned humanisation RNG lands; the byte-identity guard pins the
deterministic `.note` instead). The end-to-end full-`.mid` identity against master
was verified out-of-band when this landed; this is its falsifiable in-suite form.

Old constants reproduced (inter-onset = 1/4 throughout):
  LEAD:  legato 0.60, staccato 0.20 (+20 vel), else 0.40 (non_legato/tenuto)
  DUCK:  staccato 0.55, else 1.02 (the overlap glide); every note -14 vel
  rest_threshold 0.30 (both): a note already followed by a real rest is kept.
"""
from fractions import Fraction

from exordium.exordium_writer import _Event, _apply_keyswitch_phrasing
from humanisation.target import VoiceCurves, load_target
from mix.ensemble import load_ensemble
from mix.resolve import static_mix_plan

_BFO = load_target("berlin_free_orchestra")
_, _EM = load_ensemble("bfo_wind_trio", voice_count=3)
_MIX = static_mix_plan(_EM, lead_voice=0, total=Fraction(8))

_INTER: Fraction = Fraction(1, 4)


def _tick(onset: Fraction) -> int:
    return int(onset * 1920)


def _run(channel: int, labels_in_order: list[str]) -> list[_Event]:
    """A run of quarter-note onsets in one voice, each carrying a label, plus a
    trailing note so the last labelled note is phrased (the final note is kept)."""
    events: list[_Event] = []
    curve_labels: dict[int, str] = {}
    n: int = len(labels_in_order)
    for i, label in enumerate(labels_in_order + ["non_legato"]):
        onset: Fraction = _INTER * i
        events.append(_Event(onset=onset, duration=_INTER, pitch=72,
                             channel=channel, velocity=80))
        curve_labels[_tick(onset)] = label
    out = _apply_keyswitch_phrasing(
        events=events, target=_BFO,
        curves={channel: VoiceCurves(articulation=curve_labels)}, mix=_MIX)
    return [e for e in out if e.onset < _INTER * n]   # drop the trailing pad


def check_lead_reproduces_old_constants() -> None:
    lead = _run(0, ["legato", "staccato", "non_legato"])
    by_onset = {e.onset: e for e in lead}
    legato = by_onset[Fraction(0)]
    staccato = by_onset[_INTER]
    non_legato = by_onset[_INTER * 2]
    assert legato.duration == _INTER * Fraction(60, 100)
    assert legato.velocity == 80                         # no boost off staccato
    assert staccato.duration == _INTER * Fraction(20, 100)
    assert staccato.velocity == 100                      # 80 + 20 bite
    assert non_legato.duration == _INTER * Fraction(40, 100)
    assert non_legato.velocity == 80


def check_duck_reproduces_old_accompaniment_fills() -> None:
    duck = _run(1, ["legato", "staccato", "non_legato"])
    by_onset = {e.onset: e for e in duck}
    # the duck FILLS are unchanged from the approved BFO accomp (the constants->data
    # move): the duck table REPLACES the lead's -- legato/non_legato take the 1.02
    # overlap-glide default, staccato a gentler 0.55.
    assert by_onset[Fraction(0)].duration == _INTER * Fraction(102, 100)
    assert by_onset[_INTER * 2].duration == _INTER * Fraction(102, 100)
    assert by_onset[_INTER].duration == _INTER * Fraction(55, 100)
    # the attack BITE is the ensemble's velocity_trim (M3 re-apportions it from the
    # old 14 down to a small bite, the loudness moving to the level ride -- so this
    # reads the live value rather than pinning the historical 14; the ownership
    # rule, spec section 4.4).
    trim: int = _EM.balance.duck.velocity_trim
    for e in duck:
        assert e.velocity == 80 - trim


def check_rest_threshold_keeps_a_note_before_a_real_rest() -> None:
    # a 1/8 note then a 1/4 gap to the next onset: gap_after = 1/8 > 0.30 * (3/8)
    events = [_Event(onset=Fraction(0), duration=Fraction(1, 8), pitch=72,
                     channel=0, velocity=80),
              _Event(onset=Fraction(3, 8), duration=Fraction(1, 4), pitch=72,
                     channel=0, velocity=80)]
    out = _apply_keyswitch_phrasing(
        events=events, target=_BFO,
        curves={0: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato",
                                             _tick(Fraction(3, 8)): "non_legato"})},
        mix=_MIX)
    assert out[0].duration == Fraction(1, 8), "a rest-followed note keeps its length"
