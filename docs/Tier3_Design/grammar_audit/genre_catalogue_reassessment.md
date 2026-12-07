# Catalogue reassessment of the saved blind predictions

This is the audit of the saved blind predictions against the Bach catalogue. It keeps work genre, movement title and movement form separate. The scores below are the result of that particular join and review.

The [Bach catalogue](../../Tier6_Reference/bach_catalogue.yaml) distinguishes the genre
of the work, the title of a movement, and the genre of a movement. I joined all 1,264
saved predictions to the YAML by BWV number and movement ordinal, then checked the
catalogue's canonical projection against the database. The projection made zero
genre changes across the 1,318 preferred BWV movements. The 1,264 work genres also
agreed between the catalogue and the database. The reassessment uses the original
predictions and the frozen family map.

## Movement-form scores

| Reference | Movements | Exact | Family |
| --- | ---: | ---: | ---: |
| Published test against the built movement labels | 724 | 257 (35.5%) | 317 (43.8%) |
| Single-form score with documented composite BWV 582/1 set aside | 723 | 257 (35.5%) | 317 (43.8%) |
| Explicit movement genre in the YAML | 562 | 207 (36.8%) | 254 (45.2%) |
| Work genre inherited by the canonical standalone rule, excluding BWV 582/1 | 161 | 50 (31.1%) | 63 (39.1%) |

The catalogue header documents that BWV 582/1 encodes the passacaglia and fugue
together. The measured span runs through bar 293. At the time of this reassessment
the work entry carried `genre: passacaglia` and had no nested movement record, so the
canonical standalone rule supplied `passacaglia` to the whole encoding. The original test
scored the model's `toccata` as a miss. The composite span is separated from the
single-form score here. The November catalogue review then added a title-only movement
record for BWV 582/1, which leaves its movement genre blank; see the
[movement genre review](movement_genre_coverage.md).

The same catalogue header identifies four more composite spans among the rows
with blank movement genres. All five drew the prediction `toccata`.

| BWV | Documented encoded span | Bars | Canonical movement genre | Saved prediction |
| --- | --- | ---: | --- | --- |
| 551/1 | Prelude and fugue | 1–89 | blank | toccata |
| 561/1 | Fantasia and fugue | 1–159 | blank | toccata |
| 565/1 | Toccata and fugue | 1–143 | blank | toccata |
| 582/1 | Passacaglia and fugue | 1–293 | passacaglia (blank since the November review) | toccata |
| 898/1 | Prelude and fugue | 1–106 | blank | toccata |

BWV 565/1 is the whole combined encoding. Its `toccata` prediction names one
component. The separately encoded BWV 565/2 has the catalogue movement genre
`fugue`, and its `toccata` prediction remains a scored miss.

## Work genre as context for blank movement genres

Of the 540 rows with blank movement genres, 504 have an explicit catalogue work
genre and 36 have that field blank as well. Among those 504, **458 work genres were
outside the movement classifier's menu**, including all 126 concertos, all 130
cantatas and all 78 sonatas. For the remaining 46, eight saved choices happen to
have the same label as the parent work. These eight are descriptive label
agreements across levels.

| Parent work type | Blank movement genres | Most frequent saved results |
| --- | ---: | --- |
| Cantata | 130 | 60 abstentions, 15 fantasia, 11 sinfonia, 7 chorale |
| Concerto | 126 | 32 abstentions, 20 sinfonia, 13 fantasia, 12 toccata, 11 prelude |
| Sonata | 78 | 20 sinfonia, 9 prelude, 9 abstentions, 8 fantasia |
| Toccata | 23 | 7 toccata, 6 fugue, 3 fantasia |

Seven of the previously displayed ten examples belong to concertos. The other
three belong to a suite, a cantata and a toccata-and-fugue. All ten work genres
were outside the original model menu. The catalogue explicitly identifies BWV
593 as an organ concerto. The `fugue` proposal for movement 3 was based on
three overlapping opening entries with exact transposed prefixes of 32, 24 and
12 attacks. Those are evidence for a fugal passage within the concerto movement.
For BWV 32/3, the work is catalogued as a cantata and the corpus movement title
identifies a bass aria. The model's `gigue` describes its reading of the movement's
rhythmic and imitative evidence.

The saved classification measured movement form. A work-type prediction requires
a separate candidate menu and reference score. A single compound encoding can
also carry several movement forms in sequence.
