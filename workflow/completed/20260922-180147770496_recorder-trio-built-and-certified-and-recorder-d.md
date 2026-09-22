## 2026-09-22 (18:01) — recorder_trio built and certified, and recorder_duo's half-done rename finished

The operator: *"create consort recorder_trio for bass,alto,soprano recorders from recorder_duo"*, then
*"certify yourself"*, then *"rename baroque_recorder_duo as recorder_duo and recertify"*.

## The trio

`data/consorts/recorder_trio.yaml` -- one FAMILY in three sizes, where `sinfonia_trio` takes the
opposite route (flute / bass recorder / bassoon, three distinct timbres). Index top to bottom:

    voice 0  recorder_soprano [72,95]  send 0.15
    voice 1  recorder_alto    [65,91]  send 0.18
    voice 2  recorder_bass    [53,76]  send 0.22

Adjacent compasses overlap 19 and 11 semitones, both over `_assert_compass_overlap`'s 7-semitone
interweaving floor -- the 11 is the same one `tests/compass_overlap_test.py` already pins as viable
on the duo. Pans DERIVE correctly for three sounding bodies (-0.5 / +0.5 / 0.0, the bass centre).

THREE DECISIONS, each recorded in the file's own header rather than left implicit:

1. **Per-voice `profile`**, not the treble's shared three ways. Per-voice humanisation has existed
   since 2026-09-15 and this consort is new, so there is no existing render to disturb -- the
   reason the older consorts still share one. Legal here because the loader's agreement rule is
   satisfied: all three recorders enable timing and none declares a `rubato_*`.
2. **`default_fill: 1.0`, NOT the duo's 0.62.** 1.0 is the house value for a sustained consort
   since 2026-09-15 and is what `sinfonia_trio` plays. 0.62 detaches 38% off every ducked note,
   which on an edge-blown instrument is the same plucked touch the duo's own header complains
   about in the stale `harpsichord` profile it used to carry.
3. **`level_db` unity everywhere.** The duo seats its bass at -7.0 dB and that is deliberately NOT
   carried over: it balances one line against one other, and a third body between them changes
   what it was tuned against. Ear-tune at audition, as `sinfonia_trio` says of its own.

TWO THINGS THE EAR MUST STILL SETTLE, both consequences of scoring one family and both written
into the file so they are not discovered twice: the three centres are 83.5 / 78.0 / 64.5, so
soprano and alto sit within a fourth of each other; and one family means little timbral contrast,
which is the whole reason `sinfonia_trio` exists (three_voice_texture.md TV-3). The file names the
lever: `recorder_tenor` [60,83] in place of the soprano gives A/T/B centres 78.0 / 71.5 / 64.5,
even 6.5-semitone steps.

**Composed, not just loaded.** `sinfonia G/2004 --consort recorder_trio`: 23 bars, 382 notes,
**0 errors**, 3 warnings, and byte-identical on recompose. Every voice lands inside its own
compass with room to spare -- soprano 74-90 (median 83), alto 66-83 (76), bass 54-71 (64). The
realised medians separate by 7 and 12 semitones, wider than the bare compass centres predicted.

## The duo's rename, which was half done and RED

Commit `c0c0b491d` renamed `data/consorts/baroque_recorder_duo.yaml` -> `recorder_duo.yaml`
(R100, a pure rename) and nothing followed it. Measured, not inferred:

- `tests/consort_mix_test.py` was **red on master** -- `consort 'baroque_recorder_duo' not found at
  ...` -- and three more test files load the same dead name.
- **`recorder_duo` could not render at all.** The gate looks up `data/tuning/certificates/<consort>.yaml`
  and the certificate was still filed under `baroque_recorder_duo`, so every render refused before
  REAPER ran.
- Ten live docs and tool help strings still named it, and the duo's own header carried a stale
  `recorder_alto [65,88]` against the instrument's real `[65,91]`.

RECERTIFIED rather than hand-edited, on the operator's instruction, and the result is the check
that matters: the new certificate's `key` block and every measurement are **identical to the old
one's, field for field** -- same slopes to five decimals, same A4, same patch and fx_source hashes.
The only field that differs is `consort:`. So nothing moved but the name, which is exactly what a
comment-only change to the consort YAML predicts.

    recorder_duo   voice 1 recorder_alto [65,91]  A4 415.41  slopes 1.0076 / 1.0018 / 1.0019
                   voice 2 recorder_bass [53,76]  A4 414.70  slopes 1.0051 / 1.0004
    recorder_trio  voice 1 recorder_soprano       A4 415.85  slopes 1.0019 / 1.0012
                   voice 2 recorder_alto          A4 415.46  slopes 1.0071 / 1.0015 / 1.0017
                   voice 3 recorder_bass          A4 414.70  slopes 1.0052 / 1.0002

Every band's slope sits on 1.0 -- the Werckmeister offsets sound at full size across every
compass -- with fit RMS at or under 0.05 cents over 480 pairs a band. Both then pass
`assert_certified` against a freshly derived key, which is the actual render gate and not the
tool's own print.

The certify path also GENERATED the missing `Baroque Soprano Recorder - Sustain (werck3 on C).sfz`
beside the library's own, as #0469 says it should; no manual step was needed for the new voice.

## The audit this opened, and it closes clean

Every consort was checked against its certificate's declared owner: **19 consorts, 18 certificates,
no mismatch and no orphan.** `harp` is the only uncertified one and that is the standing ruling
(#0421, wontfix, its undamped strings defeat the probe). The duo was the only name that disagreed.

## Gates

`54 passed` on the five consort/compass test files (it was `1 failed, 20 passed` before the
rename was finished); `lawcheck --new-only` exit 0; `validate.py` OK on 490 findings. Two L028
violations in `tools/reaper_render.py:284,559` are PRE-EXISTING -- confirmed by stashing and
re-running -- and `--new-only` is precisely the flag that stops them blocking a docstring edit.

## Outstanding

`data\recorder_duo.yaml` is an untracked, un-ignored byte-identical stray of the consort file in
the MAIN checkout. Nothing loads it -- the loader reads `data/consorts/` only -- but `ship` stages
every non-ignored change including new files, so it would be committed. Left for the operator; it
is his working tree.

Blind Bob has not yet read the trio sinfonia. A consort is mostly timbre and mix balance, which
CLAUDE.md puts outside him, so this did not wait on it -- he vetoes asynchronously. The one thing
he CAN measure is whether soprano and alto fuse, since their realised lines share a 9-semitone
band, and the file already names the fix if they do.
