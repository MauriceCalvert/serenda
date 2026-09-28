## 2026-09-28 (20:59) — Consort sinfonia_trio renamed wind_trio; bass recorder +3 dB; send documented

Operator rulings 2026-09-28, three in a row on the stepped wind trio (flute / bass recorder /
bassoon):

1. "rename consort sinfonia_trio as wind_trio" -- git mv of data/consorts/ and of its temperament
   certificate data/tuning/certificates/, every live reference repointed (the sinfonia and
   canon_contrary_accompanied genres, the consort readme and sibling consort comments, Tier3/Tier4
   docs, the three weaver anchor .brief records so they still replay, four tests, certify_temperament
   and reaper_render messages, the composer's guide fragment + digests, rebuilt html). Archived logs
   and findings keep the old name as history. The certificate was MOVED, not re-measured: its key
   (scale, voices, fx_source and patch hashes, compasses) holds no consort name, and read_certificate
   only checks the `consort:` label matches the file, so the label was changed with the file. The
   render gate re-judged it on the confirming render and passed.

2. "make the bass recorder a bit louder" -- voice 1 (recorder_bass) seated level_db +3.0 (a static
   track seat, render_mix S5.3; not keyed by the certificate, so no re-certify). Re-rendered the
   operator's sinfonia Dm/13 (affect seufzer, subject prize_Am_1283_160) through wind_trio: .note
   byte-identical to the render he heard, only the mix moved; delivered over
   d:\downloads\serenda\sinfonia\sinfonia_Dm_13.*. Bob cannot judge balance -- the ear vetoes.

3. "document the send parameters" -- wind_trio.yaml now states what send is (linear feed into the
   ONE shared convolution-reverb bus, reaper.yaml's default St Margaret's room; dry on the track,
   wet only on the bus; higher = further back), that the receive is POST-fader (AUXRECV mode 0, so
   level_db moves a voice's reverb with it: louder, not nearer), each voice's value with its dB
   equivalent and role, and why the spread is small.

Tests: consort/mix/phrasing/weave/guide-path/certificate tests, 179 passed.
