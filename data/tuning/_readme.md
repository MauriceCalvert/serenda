# tuning

**The temperament, as data.** One file, `werck3.scl`: Andreas Werckmeister's Temperament III
(1681) expressed as a Scala scale file. This is the audition/publish tuning — every rendered
`.flac` is Werckmeister III at A4=415 (audition condition; MEMORY, `publisher/publish.py`).
It is a standard **Scala `.scl`** file, not YAML.

## The `.scl` format

Scala (http://www.huygens-fokker.org/scala/scl_format.html) describes one octave of a scale:

- Lines beginning `!` are comments. `werck3.scl` carries its description in the comment block
  rather than as the description line.
- The first non-comment line is a free-text description (may be absent); the next non-comment
  line is the note count `N`; then `N` pitch lines follow.
- Each pitch is EITHER **cents** (the token contains a `.`, e.g. `192.18000`) OR a **ratio**
  (`a/b`, e.g. `256/243`, or a bare integer `n` meaning `n/1`). `werck3.scl` mixes both:
  Pythagorean ratios for the pure degrees, cents for the tempered ones.
- The implicit first degree is `1/1` (0 cents) and is NOT listed. The listed degrees are the
  12 intervals above it; the last is the octave `2/1`.

## How the engine uses it

The temperament is **applied inside the REAPER render project** (each fx_source `.rpp`
carries the Werckmeister/415 tuning), not in Python — `publisher/render.py` states the tuning
and SFZ patch live in the project files, not the Python render step. So this file is the
canonical DATA statement of that tuning rather than a runtime input to compose.

A Scala parser exists at **`src/publisher/scala.py`** (`parse_scala`) — it reads exactly this
format into a list of degree cents, defensively (a malformed line throws, naming the offending
token; the last degree must close on the octave within 0.5 cents). It has no live caller in
the shipped compose/render path today. Note a sibling copy lives at `src/publisher/werck3.scl`,
which `publisher/_readme.md` documents as the publisher's temperament file; this
`data/tuning/` copy is the temperament kept alongside the rest of the project's data.
