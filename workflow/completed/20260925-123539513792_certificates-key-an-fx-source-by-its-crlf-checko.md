## 2026-09-25 (12:35) — Certificates key an fx_source by its CRLF checkout form; *.rpp pinned CRLF

Operator: "do it" (the line-ending trap behind the stale organ certificate).

Every temperament certificate hashed its fx_source's bytes as checked out, CRLF on this Windows machine; on 2026-09-21 a tool rewrote organ.rpp with LF and it was certified at once, so the committed certificate matched no checkout and every organ render from master was refused until re-certified. Two halves: .gitattributes pins *.rpp to text eol=crlf (every checkout on any machine is the form the certificates hash; git ls-files --eol: 24 of 24 i/lf w/crlf), and publisher.certificate_key hashes an fx_source in that CRLF form whatever the file on disk holds, so a tool writing LF cannot certify a form no checkout has. All 42 voice keys across the 19 committed certificates still match; test: an fx_source keys identically with LF or CRLF line endings. certificates/_readme updated.
