---
id: 421
slug: harp-cannot-be-certified-its-undamped-strings-pile-up-under-the-probe
severity: low
disposition: wontfix
scope: publisher.temperament_probe, publisher.probe_reading
rules: [L021]
blocked_by: []
---

# The harp consort cannot be certified: its undamped strings pile up under the probe's repeated plucks

## Problem

`tools/certify_temperament.py --consort harp` aborts before writing a certificate:

```
AssertionError: voice 1, key 36: 2 of 40 probe notes could not be read -- silent in a render, or
moved further than a declared bend can ...
```

so every `--consort harp` render refuses ("no temperament certificate"), and the command the
refusal names fails the same way. No genre binds `harp`; the 16 other consorts certify (#0412).

## Root: a probe-design assumption the harp breaks

The #0412 probe plays each key 40 times back to back, 0.5 s apart, so that any tail still sounding
when a note is read belongs to the same key and carries the same bend. That assumes a released
note fades. The VCSL `Concert Harp.sfz` sets `ampeg_release=30`: its strings ring on undamped. By a
key's tenth pluck, dozens of voices of the SAME string ring together, and how they sum depends on
the exact frequency -- the bent and unbent renders no longer differ by a translation of the
spectrum, which is what the paired log-spectral shift reads (`publisher.probe_shift`).

Measured on the two renders the command above writes to `output\temperament_probe\harp\`, by
reading each key's per-pass shifts back through `publisher.probe_reading` (no second render):

| key (declared offset) | first pluck | later plucks | window RMS at the 40th pluck, declared / equal |
|---|---|---|---|
| 31 G1 (+7.82) | +7.82 | +4.46 .. +8.43 | 0.0089 / 0.0084 |
| 36 C2 (+11.73) | +12.17 | +10.05, and passes 4-5 at the +100-cent search edge (NaN) | 0.0099 / 0.0045 |
| 60 C4 (+11.73) | +11.82 | +10.0 .. +10.7 | 0.0198 / 0.0224 |
| 88 E6 (+1.96) | +1.95 | +1.87 .. +1.94 | 0.0049 / 0.0048 (the top strings decay fast) |

Each key's first pluck, on a quiet string, reads its bend exactly: the bends reach the harp. The
readings go wrong only as the same string's voices accumulate -- at key 36 the pile-up sums to
twice the level in one render as in the other.

## Why its own session

Any cure changes the probe's design, which the drain's hard-stop rule forbids iterating on in the
#0412 session, and each option has a cost the operator should weigh against a consort no genre uses:

- **(a) Read an undamped patch on fresh strings only** -- one pluck per key per pass, the key's
  passes separated by silence long enough for the string to die (seconds at the bass). The harp
  declares no random detune, so a few passes suffice; the probe would size passes and spacing
  from the patch (its `pitch_random`, its release), a rule rather than a harp special case.
- **(b) Interleave the band's keys** so a string is re-plucked only every 6 s -- sound only if
  Sforzando retunes a released note's tail with the channel's new bend, which is unmeasured.
- **(c) Leave `harp` uncertified**, and so unrenderable, until a genre wants it.

## Resolution

**Operator ruling, 2026-09-16: "Leave it uncertified."** Option (c). No probe change: `harp` has no
temperament certificate, so every render through it keeps refusing loudly ("consort 'harp' has no
temperament certificate") -- and running the command that refusal names fails as described
above, rather than writing a certificate nobody measured.

**Reopen this finding when a genre binds `harp`** (a `consort: harp` in `data/genres/`, or a brief
that needs it): the probe design for an undamped patch -- option (a) or (b) above -- is then this
finding's work. Until then no genre renders through the harp, so nothing is lost.
