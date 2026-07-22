# Bach works catalogue — consolidated (BWV × bach.db id)

Single-file consolidation of the three `bach_catalogue/` CSVs with the `bach.db` corpus, built to key every catalogued work to its **bach.db `tPiece.ID`(s)** (`DB ids` column). Generated from `bach_catalogue_joined.csv` (the Wikipedia catalogue already merged with the kern per-movement meter data) plus `D:\projects\Barok\barok\db\bach.db`.

## Provenance

- **Catalogue, key, scoring, date** — [List of compositions by J.S. Bach — Wikipedia](https://en.wikipedia.org/wiki/List_of_compositions_by_Johann_Sebastian_Bach) (CC-BY-SA 4.0).
- **Per-movement time signature / meter / score key** — Humdrum **kern** editions (chorales-370/185, WTC, inventions, Brandenburg, Art of the Fugue, Musical Offering). Aggregated over every *digitised* movement of the BWV; see the caveats in `bach_catalogue/README.md`.
- **DB ids** — `tPiece.ID` values in `bach.db` whose filename carries the BWV (matched on the integer BWV, so letter-suffixed variants such as `846a` fold into their parent number). Order a piece's notes by `rawOffset`; read the header via `vPiece` (see `CLAUDE.md` → Musical Analysis).

## Coverage

- Catalogue rows: **1917** (works 1379, movements 271, sections 267).
- bach.db pieces mapped to a BWV: **1783** across **487** distinct BWV numbers.
- Catalogue rows carrying at least one DB id: **719**.
- The remaining bach.db pieces (CPE-Bach `Wq`/`H.`, W.F.-Bach `F.`, `BWV Anh.` items and un-numbered files) carry no plain BWV number and are not represented here.

---

## 1. Cantatas (see also: List of Bach cantatas, Church cantata (Bach) and List of secular cantatas by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | work | 1725-03-25 | Cantata Wie schön leuchtet der Morgenstern (Annunciation) | F major | stbSATB 2Hn 2Odc 2Vl Str Bc |  |  |  |  | 982 |
| 2 | work | 1724-06-18 | Cantata Ach Gott, vom Himmel sieh darein (Trinity II) | G minor | atbSATB 4Tbn 2Ob Str Bc | 4/4 | simple quadruple | G dorian | chorales-370 |  |
| 2/6 | movement | 1724-06-18 | chorale setting "Ach Gott, vom Himmel sieh darein" (s. 6) | G Dorian | SATB | 4/4 | simple quadruple | G dorian | chorales-370 |  |
| 3 | work | 1725-01-14 | Cantata Ach Gott, wie manches Herzeleid (Epiphany II) | A major | satbSATB Hn Tbn 2Oba Str Bc | 4/4 | simple quadruple | A major | chorales-370 |  |
| 3/6 | movement | 1725-01-14 | chorale setting "Ach Gott, wie manches Herzeleid" (s. 18) | A major | SATB | 4/4 | simple quadruple | A major | chorales-370 |  |
| 4.2 | work | 1724-04-09 | Cantata Christ lag in Todes Banden (Easter) | E minor | satbSATB Cnt 3Tbn Str Bc | 4/4 | simple quadruple | D dorian | chorales-370 |  |
| 4/8 | movement | 1724-04-09 | chorale setting "Christ lag in Todes Banden" (s. 7) | E minor / D minor | SATB | 4/4 | simple quadruple | D dorian | chorales-370 |  |
| 4.1 | work | 1707-04-24 | Cantata Christ lag in Todes Banden (Easter; early version, lost) |  | satbSATB 2Vl 2Va Bc | 4/4 | simple quadruple | D dorian | chorales-370 |  |
| 5 | work | 1724-10-15 | Cantata Wo soll ich fliehen hin (Trinity XIX) | G minor | satbSATB Tdt 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 5/7 | movement | 1724-10-15 | chorale setting "Wo soll ich fliehen hin" (s. 11) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 5/7 | movement | 1724-10-15 | chorale setting "Auf meinen lieben Gott" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 6 | work | 1725-04-02 | Cantata Bleib bei uns, denn es will Abend werden (Easter 2) | C minor | satbSATB 2Ob Odc Str Vc Bc | 4/4 | simple quadruple | G minor | chorales-370 | 1039 |
| 6/6 | movement | 1725-04-02 | chorale setting "Erhalt uns, Herr, bei deinem Wort" (s. 2) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 | 1039 |
| 7 | work | 1724-06-24 | Cantata Christ unser Herr zum Jordan kam (24 June: feast of John the Baptist) | E minor | atbSATB 2Oba 2Vl Str Bc |  |  |  |  |  |
| 8.1 | work | 1724-09-24 | Cantata Liebster Gott, wenn werd ich sterben? (Trinity XVI; 1st version) | E major | satbSATB Hn Fl 2Oba Str Bc | 4/4 | simple quadruple | E major | chorales-370 |  |
| 8.2 | work | 1747-09-17 | Cantata Liebster Gott, wenn werd ich sterben? (Trinity XVI; 2nd version) | D major | satbSATB Fl 2Oba Tai 2Vl Str Bc | 4/4 | simple quadruple | E major | chorales-370 |  |
| 9 | work | 1734-08-01 | Cantata Es ist das Heil uns kommen her (Trinity VI) | E major | satbSATB Fl Oba Str Bc |  |  |  |  |  |
| 9/7 | movement | 1734-08-01 | chorale setting "Es ist das Heil uns kommen her" (s. 12) | E major | SATB |  |  |  |  |  |
| 10 | work | 1724-07-02 | Cantata Meine Seel erhebt den Herren a.k.a. German Magnificat (Visitation) | G minor | satbSATB Tr 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 10/7 | movement | 1724-07-02 | chorale setting "Meine Seel erhebt den Herren" (doxology, ss. 10–11) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 12 | work | 1714-04-22 | Cantata Weinen, Klagen, Sorgen, Zagen (Jubilate; two versions) | F Dorian | atbSATB Tr Ob 2Vl 2Va Bas Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 12 | work | 1724-04-30 | Cantata Weinen, Klagen, Sorgen, Zagen (Jubilate; two versions) | G minor | atbSATB Tr Ob 2Vl 2Va Bas Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 13 | work | 1726-01-20 | Cantata Meine Seufzer, meine Tränen (Epiphany II) | D minor | satbSATB 2Fl Odc Str Bc | 4/4 | simple quadruple | Bb major | chorales-370 | 960 |
| 13/6 | movement | 1726-01-20 | chorale setting "In allen meinen Taten" (s. 9) | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 | 960 |
| 13/6 | movement | 1726-01-20 | chorale setting "Nun ruhen alle Wälder" | G major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 | 960 |
| 14 | work | 1735-01-30 | Cantata Wär Gott nicht mit uns diese Zeit (Epiphany IV) | G minor | stbSATB Hn 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 14/5 | movement | 1735-01-30 | chorale setting "Wär Gott nicht mit uns diese Zeit" (s. 3) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 16 | work | 1726-01-01 | Cantata Herr Gott, dich loben wir (New Year/Circumcision) | A minor | atbSATB Hn 2Ob Odc Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 16 | work | 1731-01-01 | Cantata Herr Gott, dich loben wir (New Year/Circumcision) | A minor | atbSATB Hn 2Ob Va Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 16/6 | movement | 1726-01-01 | chorale setting "Helft mir Gotts Güte preisen" (s. 6) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 17 | work | 1726-09-22 | Cantata Wer Dank opfert, der preiset mich (Trinity XIV) | A major | satbSATB 2Ob Str Bc | 3/4 | simple triple | A major | chorales-370 |  |
| 17/7 | movement | 1726-09-22 | chorale setting "Nun lob, mein Seel, den Herren" (s. 3) | A major | SATB | 3/4 | simple triple | A major | chorales-370 |  |
| 18.2 | work | 1724-02-13 | Cantata Gleichwie der Regen und Schnee vom Himmel fällt (Sexagesima) | A minor | stbSATB 2Fl Bas 4Va Vc Bc | 4/4 | simple quadruple | A minor; G minor | chorales-370 |  |
| 18/5 | movement | 1724-02-13 | chorale setting "Durch Adams Fall ist ganz verderbt" (s. 8) | A minor | SATB | 4/4 | simple quadruple | A minor; G minor | chorales-370 |  |
| 18/5 | movement | 1715-02-24 | chorale setting "Ich ruf zu dir, Herr Jesu Christ" | G minor | SATB | 4/4 | simple quadruple | A minor; G minor | chorales-370 |  |
| 18.1 | work | 1715-02-24 | Cantata Gleichwie der Regen und Schnee vom Himmel fällt (Sexagesima) | G minor | stbSATB Bas 4Va Vc Bc | 4/4 | simple quadruple | A minor; G minor | chorales-370 |  |
| 19 | work | 1726-09-29 | Cantata Es erhub sich ein Streit (Michaelmas) | C major | stbSATB 3Tr Tmp 2Ob 2Oba Tai Str Bc | 3/4 | simple triple | C major | chorales-370 |  |
| 19/7 | movement | 1726-09-29 | chorale setting "Freu dich sehr, o meine Seele" (s. 9) | C major | SATB | 3/4 | simple triple | C major | chorales-370 |  |
| 19/7 | movement | 1726-09-29 | chorale setting "Weg, mein Herz, mit den Gedanken" | C major | SATB | 3/4 | simple triple | C major | chorales-370 |  |
| 20 | work | 1724-06-11 | Cantata O Ewigkeit, du Donnerwort (Trinity I) | F major | atbSATB Tdt Tmp 3Ob Str Bc | 4/4 | simple quadruple | F major | chorales-370 |  |
| 20/7 20/11 | movement | 1724-06-11 | chorale setting "O Ewigkeit, du Donnerwort" (ss. 11, 16) | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 |  |
| 21.1 | work | before Dec. 1713 | Cantata Ich hatte viel Bekümmernis (1st version: in ogni tempore; 1714-06-17: Trinity III) | C minor | satbSATB 3Tr Tmp Ob Str Bc |  |  |  |  |  |
| 21.2 | work | c. autumn 1720 | Cantata Ich hatte viel Bekümmernis (2nd version: in ogni tempore) | D minor | satbSATB 3Tr Tmp Ob Str Bas Bc |  |  |  |  |  |
| 21.3 | work | 1723-06-13 | Cantata Ich hatte viel Bekümmernis (3rd version: Trinity III) | C minor | satbSATB 3Tr Tmp 4Tne Ob Str Bas Bc |  |  |  |  |  |
| 22 | work | 1723-02-07 | Cantata Jesus nahm zu sich die Zwölfe (Estomihi) |  | satbSATB Ob Str Bc |  |  |  |  | 1010 |
| 23.1 | work | 1723 | Cantata Du wahrer Gott und Davids Sohn (1st version, 3 movements: Estomihi) | C minor | satbSATB 2Ob Str Bc |  |  |  |  | 1011 |
| 23.2 | work | 1723-02-07 | Cantata Du wahrer Gott und Davids Sohn (2nd version, 4 movements: Estomihi) | B minor | satbSATB Cnt 3Tbn 2Oba Str Bc |  |  |  |  | 1011 |
| 23.3 | work | 1728–1731 | Cantata Du wahrer Gott und Davids Sohn (3rd version, 4 movements: Estomihi) | C minor | satbSATB 2Ob Str Bc |  |  |  |  | 1011 |
| 24 | work | 1723-06-20 | Cantata Ein ungefärbt Gemüte (Trinity IV) | F major | satbSATB Tr 2Ob 2Oba Str Bc | 4/4 | simple quadruple | F major | chorales-370 |  |
| 24/6 | movement | 1723-06-20 | chorale setting "O Gott, du frommer Gott" (s. 1) | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 |  |
| 24/6 | movement | 1723-06-20 | chorale setting "Was frag ich nach der Welt" | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 |  |
| 25 | work | 1723-08-29 | Cantata Es ist nichts Gesundes an meinem Leibe (Trinity XIV) | E minor | stbSATB Cnt 3Tbn 3Fl 2Ob Str Bc | 4/4 | simple quadruple | C major | chorales-370 |  |
| 25/6 | movement | 1723-08-29 | chorale setting "Treuer Gott, ich muss dir klagen" (s. 12) | C major | SATB | 4/4 | simple quadruple | C major | chorales-370 |  |
| 25/6 | movement | 1723-08-29 | chorale setting "Weg, mein Herz, mit den Gedenken" | C major | SATB | 4/4 | simple quadruple | C major | chorales-370 |  |
| 25/6 | movement | 1723-08-29 | chorale setting "Freu dich sehr, o meine Seele" | C major | SATB | 4/4 | simple quadruple | C major | chorales-370 |  |
| 26 | work | 1724-11-19 | Cantata Ach wie flüchtig, ach wie nichtig (Trinity XXIV) | A minor | satbSATB Hn Fl 3Ob Str Bc | 4/4 | simple quadruple | A minor | chorales-370 | 1012, 1013, 1014 |
| 26/6 | movement | 1724-11-19 | chorale setting "Ach wie flüchtig, ach wie nichtig" (s. 8) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 | 1012, 1013, 1014 |
| 27 | work | 1726-10-06 | Cantata Wer weiß, wie nahe mir mein Ende? (Trinity XVI) | C minor | satbSSATB Hn 2Ob Odc Str Org Bc |  |  |  |  | 1015 |
| 28 | work | 1725-12-30 | Cantata Gottlob! nun geht das Jahr zu Ende (Christmas I) | A minor | satbSATB Cnt 3Tbn 2Ob Tai Str Bc | 4/4 | simple quadruple | A minor | chorales-370 | 1016 |
| 28/6 | movement | 1725-12-30 | chorale setting "Helft mir Gotts Güte preisen" (s. 12) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 | 1016 |
| 28/6 | movement | 1725-12-30 | chorale setting "Zeuch ein zu deinen Toren" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 | 1016 |
| 28/2a | movement | 1725? | Motet Sei Lob und Preis mit Ehren | C major | SATB | 4/4 | simple quadruple | A minor | chorales-370 | 1016 |
| 29 | work | 1731-08-27 | Cantata Wir danken dir, Gott, wir danken dir (council election) | D major | satbSATB 3Tr Tmp 2Ob Str Org Bc | 3/4 | simple triple | D major | chorales-370 | 1017 |
| 29/8 | movement | 1731-08-27 | chorale setting "Nun lob, mein Seel, den Herren" (s. 5) | D major | SATB | 3/4 | simple triple | D major | chorales-370 | 1017 |
| 30.2 | work | 1738-06-24 | Cantata Freue dich, erlöste Schar (24 June: feast of John the Baptist) | D major | satbSATB 2Fl 2Ob Oba Vl Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 30.2/6 | movement | 1738-06-24 | chorale setting "Tröstet, tröstet, meine Lieben" (s. 3) | A major | SATB |  |  |  |  |  |
| 30.2/6 | movement | 1738-06-24 | chorale setting "Freu dich sehr, o meine Seele" | G major | SATB |  |  |  |  |  |
| 30.1 | work | 1737-09-28 | Secular cantata Angenehmes Wiederau (for Hennicke [de] at Wiederau [de] manor) | D major | satbSATB 3Tr Tmp 2Fl 2Ob Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 31.2 | work | 1724-04-09 | Cantata Der Himmel lacht! Die Erde jubilieret (Leipzig version: Easter) | C major | stbSSATB 3Tr Tmp Ob 2Oba Bas 2Vl 2Va Bc |  |  |  |  |  |
| 31/9 | movement | 1724-04-09 | chorale setting "Wenn mein Stündlein vorhanden ist" (s. 5) | C major | SATB |  |  |  |  |  |
| 31.1 | work | 1715-04-21 | Cantata Der Himmel lacht! Die Erde jubilieret (Weimar version: Easter) | C major | stbSSATB 3Tr Tmp 3Ob Tai Bas 2Vl 2Va Bc |  |  |  |  |  |
| 32 | work | 1726-01-13 | Cantata Liebster Jesu, mein Verlangen (Epiphany I) | E minor | sbSATB Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 | 1018, 1019, 1020, 1021, 1022, 1023 |
| 32/6 | movement | 1726-01-13 | chorale setting "Weg, mein Herz, mit den Gedenken" (s. 12) | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 | 1018, 1019, 1020, 1021, 1022, 1023 |
| 32/6 | movement | 1726-01-13 | chorale setting "Freu dich sehr, o meine Seele" | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 | 1018, 1019, 1020, 1021, 1022, 1023 |
| 33 | work | 1724-09-03 | Cantata Allein zu dir, Herr Jesu Christ (Trinity XIII) | A minor | atbSATB 2Ob Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 33/6 | movement | 1724-09-03 | chorale setting "Allein zu dir, Herr Jesu Christ" (s. 4) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 34.1 | work | 1727-06-01 | Cantata O ewiges Feuer, o Ursprung der Liebe (Pentecost) | D major | atbSATB 3Tr Tmp 2Fl 2Ob Str Bc |  |  |  |  |  |
| 34.2 | work | after 1727 | Cantata O ewiges Feuer, o Ursprung der Liebe (wedding; incomplete) | D major | satbSATB Vl Va Bc |  |  |  |  |  |
| 35 | work | 1726-09-08 | Cantata Geist und Seele wird verwirret (Trinity XII) | D minor | a 2Ob Tai Str Org Bc |  |  |  |  |  |
| 36.4 | work | c. 1726–1730 | Cantata Schwingt freudig euch empor (Advent I; early version) | D major | stbSATB Oba Str Bc | 4/4 | simple quadruple | B minor; D major | chorales-370 |  |
| 36.4/5 | movement | c. 1726–1730 | chorale setting "Wie schön leuchtet der Morgenstern" (s. 7) | D major | SATB |  |  |  |  |  |
| 36.5 | work | 1731-12-02 | Cantata Schwingt freudig euch empor (Advent I) | D major | satbSATB 2Oba Str Bc | 4/4 | simple quadruple | B minor; D major | chorales-370 |  |
| 36.5/4 | movement | 1731-12-02 | chorale setting "Wie schön leuchtet der Morgenstern" (s. 6) | D major | SATB |  |  |  |  |  |
| 36.5/8 | movement | 1731-12-02 | chorale setting "Nun komm, der Heiden Heiland" (s. 8) | B minor | SATB |  |  |  |  |  |
| 36.2 | work | 1726-11-30 or 1725-11-30 | Secular cantata Steigt freudig in die Luft (birthday of Charlotte Friederike Wilhelmine of Anhalt-Köthen; music lost) |  | stbSATB Oba Va Str Bc (?) | 4/4 | simple quadruple | B minor; D major | chorales-370 |  |
| 36.3 | work | 1735-07-27 | Secular cantata Die Freude reget sich (birthday of Rivinius, J. F. [de]?) | D major | satSATB Fl Oba Str Bc | 4/4 | simple quadruple | B minor; D major | chorales-370 |  |
| 36.1 | work | April–May 1725 | Secular cantata Schwingt freudig euch empor (birthday of Mencke, J. B. [de]?) | D major | stbSATB Oba Str Va Bc | 4/4 | simple quadruple | B minor; D major | chorales-370 |  |
| 37 | work | 1724-05-18 | Cantata Wer da gläubet und getauft wird (Ascension) | A major | satbSATB 2Oba Str Bc | 4/4 | simple quadruple | A major | chorales-370 |  |
| 37/6 | movement | 1724-05-18 | chorale setting "Ich dank dir, lieber Herre" (s. 4) | A major | SATB | 4/4 | simple quadruple | A major | chorales-370 |  |
| 38 | work | 1724-10-29 | Cantata Aus tiefer Not schrei ich zu dir (Trinity XXI) | E minor | satbSATB 2Ob 4Tbn Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 38/6 | movement | 1724-10-29 | chorale setting "Aus tiefer Not schrei ich zu dir" (s. 5) | E minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 39 | work | 1726-06-23 | Cantata Brich dem Hungrigen dein Brot (Trinity I) | G minor | sabSATB 2Fl 2Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 39/7 | movement | 1726-06-23 | chorale setting "Kommt, lasst euch den Herren lehren" (s. 6) | B♭ major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 39/7 | movement | 1726-06-23 | chorale setting "Freu dich sehr, o meine Seele" | B♭ major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 40 | work | 1723-12-26 | Cantata Darzu ist erschienen der Sohn Gottes (Christmas 2) | F major | atbSATB 2Hn 2Ob Str Bc | 4/4 | simple quadruple | D minor; F dorian; G minor | chorales-370 |  |
| 40/3 | movement | 1723-12-26 | chorale setting "Wir Christenleut" (s. 3) | G minor | SATB | 4/4 | simple quadruple | D minor; F dorian; G minor | chorales-370 |  |
| 40/6 | movement | 1723-12-26 | chorale setting "Schwing dich auf zu deinem Gott" (s. 2) | D minor | SATB | 4/4 | simple quadruple | D minor; F dorian; G minor | chorales-370 |  |
| 40/8 | movement | 1723-12-26 | chorale setting "Freuet euch, ihr Christen alle" (s. 4) | F minor | SATB | 4/4 | simple quadruple | D minor; F dorian; G minor | chorales-370 |  |
| 41 | work | 1725-01-01 | Cantata Jesu, nun sei gepreiset (New Year) | C major | satbSATB 3Tr Tmp 3Ob Str Vc Bc | 3/4; 4/4 | simple quadruple | C major | chorales-370 |  |
| 41/6 | movement | 1725-01-01 | chorale setting "Jesu, nun sei gepreiset" (s. 3) | C major | SATB | 3/4; 4/4 | simple quadruple | C major | chorales-370 |  |
| 42 | work | 1725-04-08 | Cantata Am Abend aber desselbigen Sabbats (Quasimodogeniti) | D major | satbSATB 2Ob Bas Str Bc | 4/4 | simple quadruple | F# minor | chorales-370 | 1024, 1025 |
| 42/7 | movement | 1725-04-08 | chorale setting "Verleih uns Frieden gnädiglich" (ss. 1–2) | F♯ minor | SATB | 4/4 | simple quadruple | F# minor | chorales-370 | 1024, 1025 |
| 43 | work | 1726-05-30 | Cantata Gott fähret auf mit Jauchzen (Ascension) | C major | satbSATB 3Tr Tmp 2Ob Str Bc | 3/4 | simple triple | G major | chorales-370 |  |
| 44 | work | 1724-05-21 | Cantata Sie werden euch in den Bann tun (Exaudi) | G minor | satbSATB 2Ob Str Bc | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 44/7 | movement | 1724-05-21 | chorale setting "In allen meinen Taten" (s. 7) | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 44/7 | movement | 1724-05-21 | chorale setting "Nun ruhen alle Wälder" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 45 | work | 1726-08-11 | Cantata Es ist dir gesagt, Mensch, was gut ist (Trinity VIII) | E major | atbSATB 2Fl Ob Oba Str Bc | 4/4 | simple quadruple | E major | chorales-370 |  |
| 45/7 | movement | 1726-08-11 | chorale setting "O Gott, du frommer Gott" (s. 7) | E major | SATB | 4/4 | simple quadruple | E major | chorales-370 |  |
| 46 | work | 1723-08-01 | Cantata Schauet doch und sehet, ob irgend ein Schmerz sei (Trinity X) | D minor | atbSATB Tdt Hn 2Fl 2Odc Str Bc | 4/4 | simple quadruple | G dorian | chorales-370 |  |
| 46/6 | movement | 1723-08-01 | chorale setting "O großer Gott von Macht" (s. 9) | G minor | SATB | 4/4 | simple quadruple | G dorian | chorales-370 |  |
| 47 | work | 1726-10-13 | Cantata Wer sich selbst erhöhet, der soll erniedriget werden (Trinity XVII) | G minor | sbSATB 2Ob Str Org Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 47/5 | movement | 1726-10-13 | chorale setting "Warum betrübst du dich, mein Herz" (s. 11) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 48 | work | 1723-10-03 | Cantata Ich elender Mensch, wer wird mich erlösen (Trinity XIX) | G minor | atSATB Tr 2Ob Str Bc | 4/4 | simple quadruple | Bb major; G minor | chorales-370 |  |
| 48/3 | movement | 1723-10-03 | chorale setting "Ach Gott und Herr" (s. 4) | B♭ major | SATB | 4/4 | simple quadruple | Bb major; G minor | chorales-370 |  |
| 48/7 | movement | 1723-10-03 | chorale setting "Herr Jesu Christ, ich schrei zu dir" (s. 12) | G minor | SATB | 4/4 | simple quadruple | Bb major; G minor | chorales-370 |  |
| 48/7 | movement | 1723-10-03 | chorale setting "Herr Jesu Christ, du höchstes Gut" | G minor | SATB | 4/4 | simple quadruple | Bb major; G minor | chorales-370 |  |
| 49 | work | 1726-11-03 | Cantata Ich geh und suche mit Verlangen (Trinity XX) | G minor | sb Oba Str Vl Org Bc |  |  |  |  |  |
| 50 | work |  | Cantata Nun ist das Heil und die Kraft (single movement; arrangement or fragment of a cantata for Michaelmas?) | D major | 2SATB 3Tr Tmp 3Ob Str Bc |  |  |  |  |  |
| 51 | work | 1730-09-17 | Cantata Jauchzet Gott in allen Landen (Trinity XV) | C major | s (2)Tr (Tmp) Str Bc |  |  |  |  | 1026, 1027, 1028, 1029, 1030 |
| 52 | work | 1726-11-24 | Cantata Falsche Welt, dir trau ich nicht (Trinity XXIII) | F major | sSATB 2Hn 3Ob Bas Str Bc |  |  |  |  |  |
| 54 | work | 1714–1717? | Cantata Widerstehe doch der Sünde (Oculi) | E♭ major | a 2Vl 2Va Bc |  |  |  |  | 1031 |
| 55 | work | 1726-11-17 | Cantata Ich armer Mensch, ich Sündenknecht (Trinity XXII) | G minor | tSATB Fl Oba Str Bc | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 55/5 | movement | 1726-11-17 | chorale setting "Werde munter, mein Gemüte" (s. 6) | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 56 | work | 1726-10-27 | Cantata Ich will den Kreuzstab gerne tragen (Trinity XIX) | G minor | bSATB 2Ob Tai Str Vc Bc | 4/4 | simple quadruple | C dorian | chorales-370 | 1032, 1033, 1034, 1035, 1036 |
| 56/5 | movement | 1726-10-27 | chorale setting "Du, o schönes Weltgebäude" (s. 6) | C Dorian | SATB | 4/4 | simple quadruple | C dorian | chorales-370 | 1032, 1033, 1034, 1035, 1036 |
| 57 | work | 1725-12-26 | Cantata Selig ist der Mann (Christmas 2) | G minor | sbSATB 2Ob Tai Str Bc | 3/4 | simple triple | Bb major | chorales-370 |  |
| 57/8 | movement | 1725-12-26 | chorale setting "Hast du denn, Jesu, dein Angesicht gänzlich figureorgen" (s. 6) | B♭ major | SATB | 3/4 | simple triple | Bb major | chorales-370 |  |
| 58.2 | work | 1733-01-04 or 1734-01-03 | Cantata Ach Gott, wie manches Herzeleid (New Year I) | C major | sb 2Ob Tai Vl Str Bc |  |  |  |  |  |
| 58.1 | work | 1727-01-05 | Cantata Ach Gott, wie manches Herzeleid (New Year I; early version) | C major | sb Vl Str Bc |  |  |  |  |  |
| 59 | work | 1724-05-28 | Cantata Wer mich liebet, der wird mein Wort halten (Pentecost) | C major | sbSATB 2Tr Tmp Str Bc |  |  |  |  |  |
| 60 | work | 1723-11-07 | Cantata O Ewigkeit, du Donnerwort (Trinity XXIV) | D major | atbSATB Hn 2Oba Str Bc | 4/4 | simple quadruple | A major | chorales-370 |  |
| 60/5 | movement | 1723-11-07 | chorale setting "Es ist genug, so nimm" (s. 5) | A major | SATB | 4/4 | simple quadruple | A major | chorales-370 |  |
| 61 | work | 1714-12-02 | Cantata Nun komm, der Heiden Heiland (Advent I – first setting) | A minor | stbSATB Fag 2Vl 2Va Bc |  |  |  |  | 1037 |
| 62 | work | 1724-12-03 | Cantata Nun komm, der Heiden Heiland (Advent I – second setting) | B minor | satbSATB Hn 2Ob Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 62/6 | movement | 1724-12-03 | chorale setting "Nun komm, der Heiden Heiland" (s. 8) | B minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 62/6 | movement | 1724-12-03 | chorale setting "Nun komm, der Heiden Heiland" (s. 8) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 63 | work | 1714-12-25 1723-12-25 | Cantata Christen, ätzet diesen Tag (Christmas; two versions) | C major | satbSATB 4Tr Tmp 3Ob Bas Str Bc |  |  |  |  |  |
| 64 | work | 1723-12-27 | Cantata Sehet, welch eine Liebe hat uns der Vater erzeiget (Christmas 3) | E minor | sabSATB Cnt 3Tbn Oba Str Bc | 4/4 | simple quadruple | D major; E minor; G mixolydian | chorales-370 |  |
| 64/2 | movement | 1723-12-27 | chorale setting "Gelobet seist du, Jesu Christ" (s. 7) | G major | SATB | 4/4 | simple quadruple | D major; E minor; G mixolydian | chorales-370 |  |
| 64/4 | movement | 1723-12-27 | chorale setting "Was frag ich nach der Welt" (s. 1) | D major | SATB | 4/4 | simple quadruple | D major; E minor; G mixolydian | chorales-370 |  |
| 64/8 | movement | 1723-12-27 | chorale setting "Jesu, meine Freude" (s. 5) | E minor | SATB | 4/4 | simple quadruple | D major; E minor; G mixolydian | chorales-370 |  |
| 65 | work | 1724-01-06 | Cantata Sie werden aus Saba alle kommen (Epiphany) | C major | tbSATB 2Hn 2Fl 2Odc Str Bc | 3/4; 4/4 | simple quadruple; simple triple | A minor | chorales-370 |  |
| 65/2 | movement | 1724-01-06 | chorale setting "Ein Kind geboren zu Bethlehem" (s. 4) | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A minor | chorales-370 |  |
| 65/2 | movement | 1724-01-06 | chorale setting "Puer natus in Bethlehem" | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A minor | chorales-370 |  |
| 65/7 | movement | 1724-01-06 | chorale setting "Ich hab in Gottes Herz und Sinn" (s. 10) | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A minor | chorales-370 |  |
| 65/7 | movement | 1724-01-06 | chorale setting "Was mein Gott will, das gscheh allzeit" | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A minor | chorales-370 |  |
| 66.2 | work | 1724-04-10 | Cantata Erfreut euch, ihr Herzen (Easter 2) | D major | atbSATB Tr 2Ob Str Bc |  |  |  |  |  |
| 66.2/6 | movement | 1724-04-10 | chorale setting "Alleluja", s. 3 from "Christ ist erstanden" | F♯ minor | SATB |  |  |  |  |  |
| 66.1 | work | 1718-12-10 | Secular cantata Der Himmel dacht auf Anhalts Ruhm und Glück (birthday of Leopold of Anhalt-Köthen) |  | atbSATB 2Ob Bas Str Bc (?) |  |  |  |  |  |
| 67 | work | 1724-04-16 | Cantata Halt im Gedächtnis Jesum Christ (Quasimodogeniti) | A major | atbSATB Hn Fl 2Oba Str Bc | 4/4 | simple quadruple | A major | chorales-370 |  |
| 67/7 | movement | 1724-04-16 | chorale setting "Du Friedefürst, Herr Jesu Christ" (s. 1) | A major | SATB | 4/4 | simple quadruple | A major | chorales-370 |  |
| 68 | work | 1725-05-21 | Cantata Also hat Gott die Welt geliebt (Pentecost 2) | D minor | sbSATB Hn Cnt 3Tbn 2Ob Tai Str Vc Bc |  |  |  |  | 1038 |
| 69.2 | work | 1748-08-26 | Cantata Lobe den Herrn, meine Seele (council election) | D major | satbSATB 3Tr Tmp 3Ob Oba Bas Str Bc | 4/4 | simple quadruple | D major | chorales-370 |  |
| 69.2/6 | movement | 1748-08-26 | chorale setting "Es woll uns Gott genädig sein" (s. 3) | D major | SATB |  |  |  |  |  |
| 69.1 | work | 1723-08-15 | Cantata Lobe den Herrn, meine Seele (Trinity XII) | D major | satbSATB 3Tr Tmp Fl 3Ob Oba Odc Bas Str Bc | 4/4 | simple quadruple | D major | chorales-370 |  |
| 69.1/6 | movement | 1723-08-15 | chorale setting "Was Gott tut, das ist wohlgetan" (s. 6) | G major | SATB |  |  |  |  |  |
| 70.2 | work | 1723-11-21 | Cantata Wachet! Betet! Betet! Wachet! (Trinity XXVI) | C major | satbSATB Tr Ob Str Vc Bc | 4/4 | simple quadruple | C major | chorales-370 |  |
| 70.2/11 | movement | 1716-12-06 | chorale setting "Meinen Jesum laß ich nicht, weil" (s. 5) | C major | SATB |  |  |  |  |  |
| 70.1 | work | 1716-12-06 | Cantata Wachet! Betet! Betet! Wachet! (Advent II) | C major | satbSATB Tr Ob Str Vc Bc | 4/4 | simple quadruple | C major | chorales-370 |  |
| 71 | work | 1708-02-04 | Cantata Gott ist mein König (council election) | D major | satbSATB 3Tr Tmp 2Fl Vc 2Ob Bas Str Vne Org |  |  |  |  |  |
| 72 | work | 1726-01-27 | Cantata Alles nur nach Gottes Willen (Epiphany III) | A minor | sabSATB 2Ob Str Bc |  |  |  |  | 1040 |
| 73 | work | 1724-01-23 | Cantata Herr, wie du willt, so schicks mit mir (Epiphany III) | G minor | stbSATB Hn 2Ob Str Bc | 4/4 | simple quadruple | A minor | chorales-370 | 1041 |
| 73/5 | movement | 1724-01-23 | chorale setting "Von Gott will ich nicht lassen" (s. 9) | C minor / A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 | 1041 |
| 74 | work | 1725-05-20 | Cantata Wer mich liebet, der wird mein Wort halten (Pentecost) | C major | satbSATB 3Tr Tmp 2Ob Odc Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 74/8 | movement | 1725-05-20 | chorale setting "Gott Vater, sende deinen Geist" (s. 2) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 74/8 | movement | 1725-05-20 | chorale setting "Kommt her zu mir, spricht Gottes Sohn" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 75 | work | 1723-05-30 | Cantata Die Elenden sollen essen (Trinity I) | E minor | satbSATB Tr 2Ob Oba Bas Str Bc |  |  |  |  |  |
| 76 | work | 1723-06-06 | Cantata Die Himmel erzählen die Ehre Gottes (Trinity II) | C major | satbSATB Tr 2Ob Oba Str Vdg Bc |  |  |  |  |  |
| 77 | work | 1723-08-22 | Cantata Du sollt Gott, deinen Herren, lieben (Trinity XIII) | C major | satbSATB Tdt 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 77/6 | movement | 1723-08-22 | chorale setting "Wenn einer alle Ding verstünd" (s. 8)? | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 77/6 | movement | 1723-08-22 | chorale setting "Ach Gott, vom Himmel sieh darein" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 78 | work | 1724-09-10 | Cantata Jesu, der du meine Seele (Trinity XIV) | G minor | satbSATB Hn Fl 2Ob Str Vne Bc | 4/4 | simple quadruple | G minor | chorales-370 | 1042 |
| 78/7 | movement | 1724-09-10 | chorale setting "Jesu, der du meine Seele" (s. 12) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 | 1042 |
| 79 | work | 1725-10-31 | Cantata Gott der Herr ist Sonn und Schild (Reformation Day; two versions: Fl associated with 2nd c.1730) | G major | sabSATB 2Hn Tmp (2Fl) 2Ob Str Bc |  |  |  |  |  |
| 80.3 | work | c. 1735? | Cantata Ein feste Burg ist unser Gott (Reformation Day; 2nd Leipzig v.; Tr & Tmp in BGA likely W. F. Bach's addition) | D major | satbSATB 3Ob 2Oba Odc Str Bc | 4/4 | simple quadruple | D major | chorales-370 | 1043, 1044 |
| 80.1 | work | 1715-03-24 | Cantata Alles, was von Gott geboren (Oculi; music lost) |  | satb(?)SATB Ob Str Bc | 4/4 | simple quadruple | D major | chorales-370 | 1043, 1044 |
| 80.2 | work | c. 1729–1731 | Cantata Ein feste Burg ist unser Gott (Reformation Day; 1st Leipzig version) | D major | sbSATB Ob Str Bc | 4/4 | simple quadruple | D major | chorales-370 | 1043, 1044 |
| 80/8 | movement | c. 1729–1731 | chorale setting "Ein feste Burg ist unser Gott" (s. 4) | D major | SATB | 4/4 | simple quadruple | D major | chorales-370 | 1043, 1044 |
| 81 | work | 1724-01-30 | Cantata Jesus schläft, was soll ich hoffen? (Epiphany IV) | E minor | atbSATB 2Fl 2Oba Str Bc | 4/4 | simple quadruple | E minor | chorales-370 | 1045 |
| 81/7 | movement | 1724-01-30 | chorale setting "Jesu, meine Freude" (s. 2) | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-370 | 1045 |
| 82.1 | work | 1727-02-02 | Cantata Ich habe genug (Purification; 1st version) | C minor | b Ob Str Bc |  |  |  |  | 1046 |
| 82.2 | work | 1731-02-02 | Cantata Ich habe genug (Purification; 2nd version) | E minor | s Fl Str Bc |  |  |  |  | 1046 |
| 82.2/2–/3 | movement | c.1731 (AMB) | Notebook A. M. Bach (1725) No. 34 Recitative "Ich habe genug"; Aria "Schlummert ein, ihr matten Augen" | E minor | s Bc |  |  |  |  | 1046 |
| 82.2/3 | movement | c.1731 (AMB) | Notebook A. M. Bach (1725) No. 38 Aria "Schlummert ein, ihr matten Augen" (incomplete) | E minor | s Bc |  |  |  |  | 1046 |
| 82.3 | work | c.1735 | Cantata Ich habe genug (Purification; 3rd version) | C minor | b or mezzo Ob Str Bc |  |  |  |  | 1046 |
| 82.4 | work | 1746–1748 | Cantata Ich habe genug (Purification; 4th version) | C minor | b (or mezzo) Ob Odc Str Bc |  |  |  |  | 1046 |
| 83 | work | 1724-02-02 | Cantata Erfreute Zeit im neuen Bunde (Purification) | F major | atbSATB 2Hn 2Ob Vl Str Bc | 4/4 | simple quadruple | D dorian | chorales-370 |  |
| 83/5 | movement | 1724-02-02 | chorale setting "Mit Fried und Freud ich fahr dahin" (s. 4) | D minor | SATB | 4/4 | simple quadruple | D dorian | chorales-370 |  |
| 84 | work | 1727-02-09 | Cantata Ich bin vergnügt mit meinem Glücke (Septuagesimae) | E minor | sSATB Ob Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 84/5 | movement | 1727-02-09 | chorale setting "Wer weiß, wie nahe mir mein Ende" (s. 12) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 84/5 | movement | 1727-02-09 | chorale setting "Wer nur den lieben Gott lässt walten" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 85 | work | 1725-04-15 | Cantata Ich bin ein guter Hirt (Misericordias Domini) | C minor | satbSATB 2Ob Str Vc Bc | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 85/6 | movement | 1725-04-15 | chorale setting "Ist Gott mein Schild und Helfersmann" (s. 4) | C minor | SATB | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 86 | work | 1724-05-14 | Cantata Wahrlich, wahrlich, ich sage euch (Rogate) | E major | satbSATB 2Oba Str Bc | 4/4 | simple quadruple | E major | chorales-370 |  |
| 86/6 | movement | 1724-05-14 | chorale setting "Es ist das Heil uns kommen her" (s. 11) | E major | SATB | 4/4 | simple quadruple | E major | chorales-370 |  |
| 87 | work | 1725-05-06 | Cantata Bisher habt ihr nichts gebeten in meinem Namen (Rogate) | D minor | atbSATB 2Ob 2Odc Str Bc | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 87/7 | movement | 1725-05-06 | chorale setting "Selig ist die Seele" (s. 9) | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 87/7 | movement | 1725-05-06 | chorale setting "Jesu, meine Freude" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 88 | work | 1726-07-21 | Cantata Siehe, ich will viel Fischer aussenden (Trinity V) | D major | satbSATB 2Hn 2Oba Tai Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 88/7 | movement | 1726-07-21 | chorale setting "Wer nur den lieben Gott lässt walten" (s. 7) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 89 | work | 1723-10-24 | Cantata Was soll ich aus dir machen, Ephraim? (Trinity XXII) | C minor | sabSATB Hn 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 89/6 | movement | 1723-10-24 | chorale setting "Wo soll ich fliehen hin" (s. 7) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 90 | work | 1723-11-14 | Cantata Es reißet euch ein schrecklich Ende (Trinity XXV) | D minor | atbSATB (Tr) Str Bc | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 90/5 | movement | 1723-11-14 | chorale setting "Nimm von uns, Herr, du treuer Gott" (s. 7) | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 90/5 | movement | 1723-11-14 | chorale setting "Vater unser im Himmelreich" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 91.2 | work | 1746–1747 | Cantata Gelobet seist du, Jesu Christ (Christmas; later version) | G major | satbSATB 2Hn Tmp 3Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 91.1 | work | 1724-12-25 | Cantata Gelobet seist du, Jesu Christ (Christmas; early version) | G major | satbSATB 2Hn Tmp 3Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 91/6 | movement | 1724-12-25 | chorale setting "Gelobet seist du, Jesu Christ" (s. 7) | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 92 | work | 1725-01-28 | Cantata Ich hab in Gottes Herz und Sinn (Septuagesimae) | B minor | satbSATB 2Oba Str Bc |  |  |  |  |  |
| 93 | work | 1724-07-09 | Cantata Wer nur den lieben Gott läßt walten (Trinity V) | C minor | satbSATB 2Ob Str Bc |  |  |  |  |  |
| 94 | work | 1724-08-06 | Cantata Was frag ich nach der Welt (Trinity IX) | D major | satbSATB Fl 2Ob 2Oba Str Bc |  |  |  |  |  |
| 94/8 | movement | 1724-08-06 | chorale setting "Was frag ich nach der Welt" (s. 8) | D major | SATB |  |  |  |  |  |
| 95 | work | 1723-09-12 | Cantata Christus, der ist mein Leben (Trinity XVI) | G major | stbSATB Hn or Cnt 2Ob 2Oba Str Bc |  |  |  |  |  |
| 95/7 | movement | 1723-09-12 | chorale setting "Wenn mein Stündlein vorhanden ist" (s. 4) | G major | SATB |  |  |  |  |  |
| 96 | work | 1724-10-08 | Cantata Herr Christ, der einge Gottessohn (Trinity XVIII) | F major | satbSATB Hn or Tbn Fl/Fl or Vl 2Ob Str Bc | 4/4 | simple quadruple | F major | chorales-370 |  |
| 96/6 | movement | 1724-10-08 | chorale setting "Herr Christ, der einge Gottessohn" (s. 5) | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 |  |
| 97 | work | 1734-07-25? after 1735 | Cantata In allen meinen Taten (two versions; Trinity V?) | B♭ major | satbSATB 2Ob Str Bc |  |  |  |  |  |
| 97/9 | movement | 1734-07-25? after 1735 | chorale setting "In allen meinen Taten" (s. 9) | B♭ major | SATB |  |  |  |  |  |
| 97/9 | movement | 1734-07-25? after 1735 | chorale setting "Nun ruhen alle Wälder" | B♭ major | SATB |  |  |  |  |  |
| 98 | work | 1726-11-10 | Cantata Was Gott tut, das ist wohlgetan (Trinity XXI) | B♭ major | satbSATB 2Ob Str Bc |  |  |  |  |  |
| 99 | work | 1724-09-17 | Cantata Was Gott tut, das ist wohlgetan (Trinity XV) | G major | satbSATB Hn Fl Oba Str Bc |  |  |  |  |  |
| 100 | work | 1734–1735 | Cantata Was Gott tut, das ist wohlgetan | G major | satbSATB 2Hn Tmp Fl Oba Str Bc |  |  |  |  |  |
| 100/6 | movement | 1734–1735 | chorale setting "Was Gott tut, das ist wohlgetan" (s. 6) | G major | SATB |  |  |  |  |  |
| 101 | work | 1724-08-13 | Cantata Nimm von uns, Herr, du treuer Gott (Trinity X) | D minor | satbSATB 2Hn Tmp Fl Oba Str Bc | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 101/7 | movement | 1724-08-13 | chorale setting "Nimm von uns, Herr, du treuer Gott" (s. 7) | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-370 |  |
| 102 | work | 1726-08-25 | Cantata Herr, deine Augen sehen nach dem Glauben (Trinity X) | G minor | atbSATB Fl Vl 2Ob Str Bc | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 102/7 | movement | 1726-08-25 | chorale setting "So wahr ich lebe, spricht dein Gott" (ss. 6–7) | C minor | SATB | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 102/7 | movement | 1726-08-25 | chorale setting "Vater unser im Himmelreich" | C minor | SATB | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 103 | work | 1725-04-22 1731-04-15 | Cantata Ihr werdet weinen und heulen (Jubilate, 2 versions) | B minor | atSATB Tr Fl Fl (or) Vl 2Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 103/6 | movement | 1725-04-22 1731-04-15 | chorale setting "Barmherzger Vater, höchster Gott" (s. 9) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 103/6 | movement | 1725-04-22 1731-04-15 | chorale setting "Ich hab in Gottes Herz und Sinn" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 103/6 | movement | 1725-04-22 1731-04-15 | chorale setting "Was mein Gott will, das gscheh allzeit" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 104 | work | 1724-04-23 | Cantata Du Hirte Israel, höre (Misericordias) | G major | tbSATB 2Ob 2Oba Tai Str Bc | 4/4 | simple quadruple | A major; G major | chorales-370 |  |
| 104/6 | movement | 1724-04-23 | chorale setting "Der Herr ist mein getreuer Hirt" (s. 1) | A major | SATB | 4/4 | simple quadruple | A major; G major | chorales-370 |  |
| 104/6 | movement | 1724-04-23 | chorale setting "Allein Gott in der Höh sei Ehr" | A major | SATB | 4/4 | simple quadruple | A major; G major | chorales-370 |  |
| 104/6 | movement | 1724-04-23 | chorale setting "Allein Gott in der Höh sei Ehr" | G major | SATB | 4/4 | simple quadruple | A major; G major | chorales-370 |  |
| 105 | work | 1723-07-25 | Cantata Herr, gehe nicht ins Gericht mit deinem Knecht (Trinity IX) | G minor | satbSATB Hn 2Ob Str Bc |  |  |  |  |  |
| 105/6 | movement | 1723-07-25 | chorale setting "Jesu, der du meine Seele" (s. 11) | G minor | SATB |  |  |  |  |  |
| 106 | work | 1708-09-16? | Cantata Gottes Zeit ist die allerbeste Zeit (funeral; aka Actus tragicus) | E♭ major | satbSATB 2Fl 2Vdg Bc |  |  |  |  |  |
| 107 | work | 1724-07-23 | Cantata Was willst du dich betrüben (Trinity VII) | B minor | stbSATB Hn 2Fl 2Oba Str Bc |  |  |  |  |  |
| 108 | work | 1725-04-29 | Cantata Es ist euch gut, daß ich hingehe (Cantate) | A major | atbSATB 2Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 108/6 | movement | 1725-04-29 | chorale setting "Gott Vater, sende deinen Geist" (s. 10) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 108/6 | movement | 1725-04-29 | chorale setting "Kommt her zu mir, spricht Gottes Sohn" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 109 | work | 1723-10-17 | Cantata Ich glaube, lieber Herr, hilf meinem Unglauben (Trinity XXI; 2 versions) | D minor | atSATB (Hn) 2Ob Str Bc |  |  |  |  |  |
| 110 | work | 1725-12-25 | Cantata Unser Mund sei voll Lachens (Christmas) | D major | satbSATB 3Tr Tmp 2Fl 3Ob Oba Odc Bas Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 110/7 | movement | 1725-12-25 | chorale setting "Wir Christenleut" (s. 5) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 111 | work | 1725-01-25 | Cantata Was mein Gott will, das g'scheh allzeit (Epiphany III) | A minor | satbSATB 2Ob Str Bc |  |  |  |  |  |
| 112 | work | 1731-04-08 | Cantata Der Herr ist mein getreuer Hirt (Misericordias) | G major | satbSATB 2Hn 2Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 112/5 | movement | 1731-04-08 | chorale setting "Der Herr ist mein getreuer Hirt" (s. 5) | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 112/5 | movement | 1731-04-08 | chorale setting "Allein Gott in der Höh sei Ehr" | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 113 | work | 1724-08-20 | Cantata Herr Jesu Christ, du höchstes Gut (Trinity XI) | B minor | satbSATB Fl 2Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 113/8 | movement | 1724-08-20 | chorale setting "Herr Jesu Christ, du höchstes Gut" (s. 8) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 114 | work | 1724-10-01 | Cantata Ach, lieben Christen, seid getrost (Trinity XVII) | G minor | satbSATB Hn Fl 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 114/7 | movement | 1724-10-01 | chorale setting "Ach, lieben Christen, seid getrost" (s. 6) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 115 | work | 1724-11-05 | Cantata Mache dich, mein Geist, bereit (Trinity XXII) | G major | satbSATB Hn Fl Oba Str Vc Bc | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 115/6 | movement | 1724-11-05 | chorale setting "Mache dich, mein Geist, bereit" (s. 10) | G major | SATB | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 115/6 | movement | 1724-11-05 | chorale setting "Straf mich nicht in deinem Zorn" | G major | SATB | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 116 | work | 1724-11-26 | Cantata Du Friedefürst, Herr Jesu Christ (Trinity XXV) | A major | satbSATB Hn 2Oba Str Bc |  |  |  |  |  |
| 117 | work | 1728–1731 | Cantata Sei Lob und Ehr dem höchsten Gut | G major | atbSATB 2Fl 2Ob 2Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 117/4 117/9 | movement | 1728–1731 | chorale setting "Sei Lob und Ehr dem höchsten Gut" (ss. 4, 9) | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 117/4 117/9 | movement | 1728–1731 | chorale setting "Sei Lob und Ehr dem höchsten Gut" | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 119 | work | 1723-08-30 | Cantata Preise, Jerusalem, den Herrn (council election) | C major | satbSATB 4Tr Tmp 2Fl 3Ob 2Odc Str Bc |  |  |  |  |  |
| 120.1 | work | 1729 or earlier | Cantata Gott, man lobet dich in der Stille (council election) | A major | satbSATB 3Tr 2Ob 2Oba Vl Str Bc |  |  |  |  |  |
| 120.2 | work | 1729? | Cantata Herr Gott, Beherrscher aller Dinge (wedding; incomplete) | D major | satbSATB 3Tr Tmp 2Ob 2Oba Str Org Bc |  |  |  |  |  |
| 120.3 | work | 1730-06-26 | Cantata Gott, man lobet dich in der Stille (200th anniversary of the Augsb. Confess.; music lost, partially reconstructable) |  | saSATB 3Tr Tmp 2Oba Vl Str Bc ? |  |  |  |  |  |
| 121 | work | 1724-12-26 | Cantata Christum wir sollen loben schon (Christmas 2) | E minor | satbSATB Cnt 3Tbn Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 121/6 | movement | 1724-12-26 | chorale setting "Christum wir sollen loben schon" (s. 8) | E minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 122 | work | 1724-12-31 | Cantata Das neugeborne Kindelein (Christmas I) | G minor | satbSATB 3Fl 2Ob Tai Str Bc | 3/4 | simple triple | G minor | chorales-370 |  |
| 122/6 | movement | 1724-12-31 | chorale setting "Das neugeborne Kindelein" (s. 5) | G minor | SATB | 3/4 | simple triple | G minor | chorales-370 |  |
| 123 | work | 1725-01-06 | Cantata Liebster Immanuel, Herzog der Frommen (Epiphany) | B minor | atbSATB 2Fl 2Oba Str Bc | 3/2 | simple triple | B minor | chorales-370 |  |
| 123/6 | movement | 1725-01-06 | chorale setting "Liebster Immanuel, Herzog der Frommen" (s. 6) | B minor | SATB | 3/2 | simple triple | B minor | chorales-370 |  |
| 124 | work | 1725-01-07 | Cantata Meinen Jesum laß ich nicht (Epiphany I) | E major | satbSATB Hn Oba Str Bc |  |  |  |  |  |
| 125 | work | 1725-02-02 | Cantata Mit Fried und Freud ich fahr dahin (Purification) | E minor | atbSATB Hn Fl Ob Oba Str Bc |  |  |  |  |  |
| 126 | work | 1725-02-04 | Cantata Erhalt uns, Herr, bei deinem Wort (Sexagesimae) | A minor | atbSATB Tr 2Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 126/6 | movement | 1725-02-04 | chorale setting "Verleih uns Frieden gnädiglich" (ss. 1–2) | A minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 127 | work | 1725-02-11 | Cantata Herr Jesu Christ, wahr' Mensch und Gott (Estomihi) | F major | stbSATB Tr 2Fl 2Ob Str Bc | 4/4 | simple quadruple | C mixolydian | chorales-370 |  |
| 127/5 | movement | 1725-02-11 | chorale setting "Herr Jesu Christ, wahr' Mensch und Gott" (s. 8) | F major | SATB | 4/4 | simple quadruple | C mixolydian | chorales-370 |  |
| 127/1 (var.) | movement | c.1750 | Chorus "Herr Jesu Christ, wahr' Mensch und Gott" (Passion oratorio movement) | E♭ major | SATB 2Fl 2Ob Str Bc | 4/4 | simple quadruple | C mixolydian | chorales-370 |  |
| 128 | work | 1725-05-10 | Cantata Auf Christi Himmelfahrt allein (Ascension) | G major | atbSATB Tr 2Hn 2Ob 2Oba Odc Str Bc |  |  |  |  |  |
| 129 | work | 1727-06-08 | Cantata Gelobet sei der Herr, mein Gott (Trinity) | D major | sabSATB 3Tr Tmp Fl 2Ob Oba Str Bc |  |  |  |  | 957 |
| 129/5 | movement | 1727-06-08 | chorale setting "Gelobet sei der Herr, mein Gott" (s. 5) | D major | SATB |  |  |  |  | 957 |
| 129/5 | movement | 1727-06-08 | chorale setting "O Gott, du frommer Gott" | D major | SATB |  |  |  |  | 957 |
| 130.1 | work | 1724-09-29 | Cantata Herr Gott, dich loben alle wir (Michaelmas; 1st version) | C major | satbSATB 3Tr Tmp Fl 3Ob Str Bc |  |  |  |  |  |
| 130/6 | movement | 1724-09-29 | chorale setting "Herr Gott, dich loben alle wir" (s. 11) | C major | SATB |  |  |  |  |  |
| 130.2 | work | 1732–1735 | Cantata Herr Gott, dich loben alle wir (Michaelmas; 2nd version) | C major | satbSATB 3Tr Tmp Fl 3Ob Str Bc |  |  |  |  |  |
| 131 | work | 1707 | Cantata Aus der Tiefen rufe ich, Herr, zu dir | G minor | satbSATB Ob Bas Str Bc |  |  |  |  |  |
| 132 | work | 1715-12-22 | Cantata Bereitet die Wege, bereitet die Bahn (Advent IV) | A major | satbSATB Ob Bas Str Vc Bc |  |  |  |  |  |
| 133 | work | 1724-12-27 | Cantata Ich freue mich in dir (Christmas 3) | A major | satbSATB Cnt 2Oba Str Bc | 4/4 | simple quadruple | D major | chorales-370 |  |
| 133/6 | movement | 1724-12-27 | chorale setting "Ich freue mich in dir" (s. 4) | D major | SATB | 4/4 | simple quadruple | D major | chorales-370 |  |
| 134.3 | work | 1731-03-27 1735-04-12 | Cantata Ein Herz, das seinen Jesum lebend weiß (Easter 3; later version) | B♭ major | atSATB 2Ob Str Bc |  |  |  |  |  |
| 134.2 | work | 1724-04-11 | Cantata Ein Herz, das seinen Jesum lebend weiß (Easter 3; early version) | B♭ major | atSATB 2Ob Str Bc |  |  |  |  |  |
| 134.1 | work | 1719-01-01 | Secular cantata Die Zeit, die Tag und Jahre macht (congratulation for New Year) | B♭ major | atSATB 2Ob Str Bc |  |  |  |  |  |
| 135 | work | 1724-06-25 | Cantata Ach Herr, mich armen Sünder (Trinity III) | E minor | atbSATB Cnt Tbn 2Ob Str Bc |  |  |  |  |  |
| 136 | work | 1723-07-18 | Cantata Erforsche mich, Gott, und erfahre mein Herz (Trinity VIII) | A minor | atbSATB Hn 2Ob 2Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 136/6 | movement | 1723-07-18 | chorale setting "Wo soll ich fliehen hin" (s. 9) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 137 | work | 1725-08-19 | Cantata Lobe den Herren, den mächtigen König der Ehren (Trinity XII) | C major | satbSATB 3Tr Tmp 2Ob Str Bc |  |  |  |  | 958, 959 |
| 137/5 | movement | 1725-08-19 | chorale setting "Lobe den Herren, den mächtigen König der Ehren" (s. 5) | C major | SATB |  |  |  |  | 958, 959 |
| 137/5 | movement | 1725-08-19 | chorale setting "Hast du denn, Jesu, dein Angesicht gänzlich figureorgen" | C major | SATB |  |  |  |  | 958, 959 |
| 138 | work | 1723-09-05 | Cantata Warum betrübst du dich, mein Herz (Trinity XV) | B minor | satbSATB 2Oba Str Bc |  |  |  |  |  |
| 139 | work | 1724-11-12 | Cantata Wohl dem, der sich auf seinen Gott (Trinity XXIII) | E major | satbSATB 2Oba Str Bc |  |  |  |  |  |
| 140 | work | 1731-11-25 | Cantata Wachet auf, ruft uns die Stimme (Trinity XXVII) | E♭ major | stbSATB Hn 2Ob Tai Vl Str Bc | 4/4 | simple quadruple | Eb major | chorales-370 | 961, 962 |
| 140/7 | movement | 1731-11-25 | chorale setting "Wachet auf, ruft uns die Stimme" (s. 3) | E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-370 | 961, 962 |
| 143 | work | c. 1709–1711? | Cantata Lobe den Herrn, meine Seele (New Year) | B♭ major | stbSATB 3Hn Tmp Bas Str Bc |  |  |  |  |  |
| 143 | work | c. 1709–1711? | Cantata Lobe den Herrn, meine Seele (New Year) | C major | stbSATB 3Tr Tmp Bas Str Bc |  |  |  |  |  |
| 144 | work | 1724-02-06 | Cantata Nimm, was dein ist, und gehe hin (Septuagesima) | B minor | satSATB 2Ob Oba Str Bc | 4/4 | simple quadruple | B minor; G major | chorales-370 |  |
| 144/3 | movement | 1724-02-06 | chorale setting "Was Gott tut, das ist wohlgetan" (s. 1) | G major | SATB | 4/4 | simple quadruple | B minor; G major | chorales-370 |  |
| 144/6 | movement | 1724-02-06 | chorale setting "Was mein Gott will, das g'scheh allzeit" (s. 1) | B minor | SATB | 4/4 | simple quadruple | B minor; G major | chorales-370 |  |
| 145/1–5 | movement | 1729-04-19 | Cantata Ich lebe, mein Herze, zu deinem Ergötzen (Easter 3) | D major | stbSATB Tr Fl 2Ob Str Bc | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 145/5 | movement | 1729-04-19 | chorale setting "Erschienen ist der herrlich Tag" (s. 14) | F♯ minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 145/5 | movement | 1729-04-19 | chorale setting "Erschienen ist der herrlich Tag" | E minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 145/a | movement |  | chorale setting "Auf, mein Herz, des Herren Tag" (s. 1) | D major | SATB (or) Org | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 145/a | movement |  | chorale setting "Jesus, meine Zuversicht" | D major | SATB (or) Org | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 146 | work | 1726-05-12 or 1727-05-04 | Cantata Wir müssen durch viel Trübsal (Jubilate) | D minor | satbSATB Fl 2Ob 2Oba Tai Str Org Bc |  |  |  |  |  |
| 147.2 | work | 1723-07-02 | Cantata Herz und Mund und Tat und Leben (Visitation) | D major | satbSATB Tr 2Ob Oba 2Odc Str Bc |  |  |  |  | 972 |
| 147.1 | work | 1716-12-20 | Cantata Herz und Mund und Tat und Leben (Advent IV) | D major | satbSATB Tr Ob Str Bc |  |  |  |  | 972 |
| 148 | work | 1723-09-19 | Cantata Bringet dem Herrn Ehre seines Namens (Trinity XVII) | D major | atSATB Tr 2Oba Odc Str Bc | 4/4 | simple quadruple | F dorian | chorales-370 |  |
| 148/6 | movement | 1723-09-19 | chorale setting "Wo soll ich fliehen hin" | F♯ minor / F minor | SATB | 4/4 | simple quadruple | F dorian | chorales-370 |  |
| 149 | work | 1729-09-29 | Cantata Man singet mit Freuden vom Sieg (Michaelmas) | D major | satbSATB 3Tr Tmp 3Ob Bas Str Vne Bc |  |  |  |  |  |
| 149/1a | movement | Fall 1729 | Cantata opening: "Concerto" (incomplete; abandoned alternative start of BWV 149?) | D major | SATB 3Tr Tmp 2Ob Str Bc |  |  |  |  |  |
| 150 | work | 1707-07-10 | Cantata Nach dir, Herr, verlanget mich (Trinity III) | B minor | satbSATB Bas 2Vl Bc |  |  |  |  | 973 |
| 151 | work | 1725-12-27 | Cantata Süßer Trost, mein Jesus kömmt (Christmas 3) | G major | satbSATB Fl Vl Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 | 974 |
| 151/5 | movement | 1725-12-27 | chorale setting "Lobt Gott, ihr Christen allzugleich" (s. 8) | G major | SATB | 4/4 | simple quadruple | G major | chorales-370 | 974 |
| 152 | work | 1714-12-30 | Cantata Tritt auf die Glaubensbahn (Christmas I) | E minor | sb Fl Ob Va Vdg Bc |  |  |  |  | 975 |
| 153 | work | 1724-01-02 | Cantata Schau, lieber Gott, wie meine Feind (Christmas II) | A minor | atbSATB Str Bc | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 153/1 | movement | 1724-01-02 | chorale setting "Schau, lieber Gott, wie meine Feind" (s. 1) | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 153/1 | movement | 1724-01-02 | chorale setting "Ach Gott, vom Himmel sieh darein" | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 153/5 | movement | 1724-01-02 | chorale setting "Befiehl du deine Wege" (s. 5) | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 153/5 | movement | 1724-01-02 | chorale setting "Herzlich tut mich verlangen" | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 153/9 | movement | 1724-01-02 | chorale setting "Ach Gott, wie manches Herzeleid" (ss. 16–18) | C major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A dorian; A minor; C major | chorales-370 |  |
| 154 | work | 1724-01-09 | Cantata Mein liebster Jesus ist verloren (Epiphany I) | B minor | atbSATB 2Oba Str Hc Bc | 4/4 | simple quadruple | A major; D major | chorales-370 |  |
| 154/3 | movement | 1724-01-09 | chorale setting "Jesu, meiner Seelen Wonne" (s. 2) | A major | SATB | 4/4 | simple quadruple | A major; D major | chorales-370 |  |
| 154/3 | movement | 1724-01-09 | chorale setting "Werde munter, mein Gemüte" | A major | SATB | 4/4 | simple quadruple | A major; D major | chorales-370 |  |
| 154/8 | movement | 1724-01-09 | chorale setting "Meinen Jesum lass ich nicht, weil" (s. 6) | D major | SATB | 4/4 | simple quadruple | A major; D major | chorales-370 |  |
| 155 | work | 1716-01-19 1724-01-16 | Cantata Mein Gott, wie lang, ach lange? (Epiphany II) | D minor | satbSATB Bas Str Bc | 4/4 | simple quadruple | F major | chorales-370 |  |
| 155/5 | movement | 1716-01-19 1724-01-16 | chorale setting "Es ist das Heil uns kommen her" (s. 12) | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 |  |
| 156 | work | 1727-01-26 or 1729-01-23 | Cantata Ich steh mit einem Fuß im Grabe (Epiphany III) | F major | satbSATB Ob Str Bc | 4/4 | simple quadruple | C major | chorales-370 | 976 |
| 156/6 | movement | 1727-01-26 or 1729-01-23 | chorale setting "Herr, wie du willt, so schicks mit mir" (s. 1) | C major | SATB | 4/4 | simple quadruple | C major | chorales-370 | 976 |
| 157.2 | work | after 1727-02-06 | Cantata Ich lasse dich nicht, du segnest mich denn (funeral; later: Purification) | B minor | tbSATB Fl Ob Oba Va 2Vl Bc |  |  |  |  |  |
| 157.1 | work | 1727-02-06 | Cantata Ich lasse dich nicht, du segnest mich denn (funeral) |  | tbSATB Fl Oba Va Bc |  |  |  |  |  |
| 158 | work | c. 1725–1735 | Cantata Der Friede sei mit dir (Purification; later: Easter 3) | D major | sbSATB Ob Vl Bc | 4/4 | simple quadruple | E minor | chorales-370 |  |
| 158/4 | movement | c. 1725–1735 | chorale setting "Christ lag in Todes Banden" (s. 5) | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-370 |  |
| 159 | work | 1729-02-27 | Cantata Sehet, wir gehn hinauf gen Jerusalem (Estomihi) | C minor | satbSATB Ob Str Bc | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 159/5 | movement | 1729-02-27 | chorale setting "Jesu Leiden, Pein und Tod" (s. 33) | E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 161 | work | 1716-09-27 | Cantata Komm, du süße Todesstunde (Trinity XVI; 1st version) | C major | atSATB 2Fl Str Org Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 161/6 | movement | 1716-09-27 | chorale setting "Herzlich tut mich verlangen" (s. 4) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 161/6 | movement | 1716-09-27 | chorale setting "Befiehl du deine Wege" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 161, v2 | section |  | Cantata Komm, du süße Todesstunde (Trinity XVI; 2nd version) |  |  |  |  |  |  |  |
| 162.1 | work | 1716-10-25 | Cantata Ach! ich sehe, itzt, da ich zur Hochzeit gehe (Trinity XX) | A minor | satbSATB Str Bc |  |  |  |  |  |
| 162.2 | work | 1723-10-10 | Cantata Ach! ich sehe, itzt, da ich zur Hochzeit gehe (Trinity XX) | B minor | satbSATB Hn Str Bc |  |  |  |  |  |
| 163 | work | 1715-11-24 | Cantata Nur jedem das Seine (Trinity XXIII) | B minor | satbSATB Str 2Vc Bc |  |  |  |  |  |
| 164 | work | 1725-08-26 | Cantata Ihr, die ihr euch von Christo nennet (Trinity XIII) | G minor | satbSATB 2Fl 2Ob Str Bc | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 164/6 | movement | 1725-08-26 | chorale setting "Herr Christ, der einge Gottes Sohn" (s. 5) | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-370 |  |
| 165 | work | 1715-06-16 1724-06-04 | Cantata O heilges Geist- und Wasserbad (Trinity) | G major | satbSATB Fag Str Bc |  |  |  |  |  |
| 166 | work | 1724-05-07 | Cantata Wo gehest du hin? (Cantate) | B♭ major | satbSATB Ob Str Bc | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 166/6 | movement | 1724-05-07 | chorale setting "Wer weiß, wie nahe mir mein Ende" (s. 1) | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-370 |  |
| 167 | work | 1723-06-24 | Cantata Ihr Menschen, rühmet Gottes Liebe (24 June: feast of John the Baptist) | G major | satbSATB Tr Ob Odc Str Bc |  |  |  |  |  |
| 168 | work | 1725-07-29 | Cantata Tue Rechnung! Donnerwort (Trinity IX) | B minor | satbSATB 2Oba Str Bc | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 168/6 | movement | 1725-07-29 | chorale setting "Herr Jesu Christ, du höchstes Gut" (s. 8) | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-370 |  |
| 169 | work | 1726-10-20 | Cantata Gott soll allein mein Herze haben (Trinity XVIII) | D major | aSATB 2Oba Tai Str Org Bc | 4/4 | simple quadruple | A major | chorales-370 | 977 |
| 169/7 | movement | 1726-10-20 | chorale setting "Nun bitten wir den Heiligen Geist" (s. 3) | A major | SATB | 4/4 | simple quadruple | A major | chorales-370 | 977 |
| 170 | work | 1726-07-28 | Cantata Vergnügte Ruh, beliebte Seelenlust (Trinity VI) | D major | a Oba Fl Str Org Bc |  |  |  |  | 978 |
| 171 | work | 1729-01-01 | Cantata Gott, wie dein Name, so ist auch dein Ruhm (New Year) | D major | satbSATB 3Tr Tmp 2Ob Str Bc |  |  |  |  |  |
| 171/6 | movement | 1729-01-01 | chorale setting "Jesu, nun sei gepreiset" (s. 2) | D major | SATB |  |  |  |  |  |
| 172.1 | work | 1714-05-20 | Cantata Erschallet, ihr Lieder, erklinget, ihr Saiten! (Pentecost; 1st version = Weimar version; incomplete) | C major | (SATB) 3Tr Tmp (Fl? Ob 2)Vl 2Va Vc Bas (Bc) | 4/4 | simple quadruple | F major | chorales-370 | 979, 980 |
| 172/6 | movement | 1714-05-20 | chorale setting "Wie schön leuchtet der Morgenstern" (s. 4) | F major | SATB | 4/4 | simple quadruple | F major | chorales-370 | 979, 980 |
| 172.2 | work | 1724-05-28 | Cantata Erschallet, ihr Lieder, erklinget, ihr Saiten! (Pentecost; 2nd version = 1st Leipzig version) | D major | satbSATB 3Tr Tmp Fl Ob Oba Bas 2Vl 2Va Vc Bc | 4/4 | simple quadruple | F major | chorales-370 | 979, 980 |
| 172.3 | work | 1731-05-13 | Cantata Erschallet, ihr Lieder, erklinget, ihr Saiten! (Pentecost; 3rd version = 2nd Leipzig version) | C major | satbSATB 3Tr Tmp Ob Bas 2Vl 2Va Vc Org Bc | 4/4 | simple quadruple | F major | chorales-370 | 979, 980 |
| 173.2 | work | 1727-06-02 1731-05-14 | Cantata Erhöhtes Fleisch und Blut (Pentecost 2) | D major | satbSATB 2Fl Str Bc |  |  |  |  |  |
| 173.1 | work | 1722-12-10 | Secular cantata Durchlauchtster Leopold (birthday of Leopold of Anhalt-Köthen) | D major | satbSATB 2Fl Str Bc |  |  |  |  |  |
| 174 | work | 1729-06-06 | Cantata Ich liebe den Höchsten von ganzem Gemüte (Pentecost 2) | G major | atbSATB 2Cdc 2Ob Tai 3Vl 3Va 3Vc Str Bc | 4/4 | simple quadruple | D major | chorales-370 |  |
| 174/5 | movement | 1729-06-06 | chorale setting "Herzlich lieb hab ich dich, o Herr" (s. 1) | D major | SATB | 4/4 | simple quadruple | D major | chorales-370 |  |
| 175 | work | 1725-05-22 | Cantata Er rufet seinen Schafen mit Namen (Pentecost 3) | G major | atbSATB 2Tr 3Fl Str Vc Bc |  |  |  |  |  |
| 175/7 | movement | 1725-05-22 | chorale setting "O Gottes Geist, mein Trost und Rat" (s. 9) | G major | SATB |  |  |  |  |  |
| 175/7 | movement | 1725-05-22 | chorale setting "Komm, Heiliger Geist, Herre Gott" | G major | SATB |  |  |  |  |  |
| 176 | work | 1725-05-27 | Cantata Es ist ein trotzig und verzagt Ding (Trinity) | C minor | sabSATB 2Ob Odc Str Bc | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 176/6 | movement | 1725-05-27 | chorale setting "Was alle Weisheit in der Welt" (s. 8) | C minor | SATB | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 176/6 | movement | 1725-05-27 | chorale setting "Christ unser Herr zum Jordan kam" | C minor | SATB | 4/4 | simple quadruple | C dorian | chorales-370 |  |
| 177 | work | 1732-07-06 | Cantata Ich ruf zu dir, Herr Jesu Christ (Trinity IV) | G minor | satSATB 2Ob Odc Bas Vl Str Bc | 4/4 | simple quadruple | E minor | chorales-370 |  |
| 177/5 | movement | 1732-07-06 | chorale setting "Ich ruf zu dir, Herr Jesu Christ" (s. 5) | G minor / E min | SATB | 4/4 | simple quadruple | E minor | chorales-370 |  |
| 178 | work | 1724-07-30 | Cantata Wo Gott der Herr nicht bei uns hält (Trinity VIII) | A minor | atbSATB Hn 2Ob 2Oba Str Bc |  |  |  |  |  |
| 179 | work | 1723-08-08 | Cantata Siehe zu, daß deine Gottesfurcht nicht Heuchelei sei (Trinity XI) | G minor | stbSATB 2Ob 2Odc Str Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 179/6 | movement | 1723-08-08 | chorale setting "Ich armer Mensch, ich armer Sünder" (s. 1) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 179/6 | movement | 1723-08-08 | chorale setting "Wer nur den lieben Gott lässt walten | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 180 | work | 1724-10-22 | Cantata Schmücke dich, o liebe Seele (Trinity XX) | F major | satbSATB 2Fl Fl Ob Odc Str Vc Bc | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 180/7 | movement | 1724-10-22 | chorale setting "Schmücke dich, o liebe Seele" (s. 9) | F major / E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-370 |  |
| 181 | work | 1724-02-13 | Cantata Leichtgesinnte Flattergeister (Sexagesima) | E minor | satbSATB Tr Fl Ob Str Bc |  |  |  |  |  |
| 182 | work | 1714-03-25 | Cantata Himmelskönig, sei willkommen (Palm Sunday) | B♭ major | atbSATB Fl (Ob 2)Vl 2Va Bc |  |  |  |  |  |
| 182 | work | 1724-03-25 1728-03-21 | Cantata Himmelskönig, sei willkommen (Palm Sunday) | G major | atbSATB Fl (Ob 2)Vl 2Va Bc |  |  |  |  |  |
| 183 | work | 1725-05-13 | Cantata Sie werden euch in den Bann tun (Exaudi) | A minor | satbSATB 2Oba 2Odc Str Vc Bc | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 183/5 | movement | 1725-05-13 | chorale setting "Zeuch ein zu deinen Toren" (s. 5) | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 183/5 | movement | 1725-05-13 | chorale setting "Helft mir Gotts Güte preisen" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-370 |  |
| 184.2 | work | 1724-05-30 1727-06-03 1731-05-15 | Cantata Erwünschtes Freudenlicht (Pentecost 3) | G major | satSATB 2Fl Str Bc |  |  |  |  |  |
| 184.2/5 | movement | 1724-05-30 1727-06-03 1731-05-15 | chorale setting "O Herre Gott, dein göttlich Wort" (s. 8) | D major / G major | SATB |  |  |  |  |  |
| 184.1 | work | 1721-01-01 | Secular cantata (incomplete) | G major | sb 2Fl Vl Str Bc (?) |  |  |  |  |  |
| 185.1 | work | 1715-07-14 | Cantata Barmherziges Herze der ewigen Liebe (Trinity IV) | F♯ minor | satbSATB Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 185/6 | movement | 1715-07-14 | chorale setting "Ich ruf zu dir, Herr Jesu Christ" (s. 1) | F♯ minor | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 185.2 | work | 1723-06-20 | Cantata Barmherziges Herze der ewigen Liebe (Trinity IV) | G minor | satbSATB Tr Ob Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 186.2 | work | 1723-07-11 | Cantata Ärgre dich, o Seele, nicht (Trinity VII) | G minor | satbSATB 2Ob Tai Bas Str Bc |  |  |  |  |  |
| 186.1 | work | 1716-12-13 | Cantata Ärgre dich, o Seele, nicht (Advent III; incomplete) |  | stbSATB 2Ob Odc Tai Bas Str Bc |  |  |  |  |  |
| 187 | work | 1726-08-04 | Cantata Es wartet alles auf dich (Trinity VII) | G minor | sabSATB 2Ob Str Bc | 3/4 | simple triple | G minor | chorales-370 |  |
| 187/7 | movement | 1726-08-04 | chorale setting "Singen wir aus Herzensgrund" (ss. 4, 6) | G minor | SATB | 3/4 | simple triple | G minor | chorales-370 |  |
| 188 | work | 1728-10-17 | Cantata Ich habe meine Zuversicht (Trinity XXI) | D minor | satbSATB 2Ob Tai Str Org Bc |  |  |  |  |  |
| 190.1 | work | 1724-01-01 | Cantata Singet dem Herrn ein neues Lied (New Year; incomplete) | D major | atbSATB 3Tr Tmp 3Ob Oba Bas Str Bc | 4/4 | simple quadruple | D major | chorales-370 |  |
| 190/7 | movement | 1724-01-01 | chorale setting "Jesu, nun sei gepreiset" (s. 2) | D major | SATB | 4/4 | simple quadruple | D major | chorales-370 |  |
| 190.2 | work | 1730-06-25 | Cantata Singet dem Herrn ein neues Lied (200th anniversary of the Augsb. Confess.; incomplete) |  | atbSATB 3Tr Tmp 3Ob Str Bc (?) | 4/4 | simple quadruple | D major | chorales-370 |  |
| 191 | work | 1743–1746 | Cantata Gloria in excelsis Deo (Christmas) | D major | stSSATB 3Tr Tmp 2Fl 2Ob Str Bc |  |  |  |  |  |
| 192 | work | autumn 1730? | Cantata Nun danket alle Gott (incomplete) | G major | sbSATB 2Fl 2Ob Str Bc |  |  |  |  |  |
| 193.2 | work | 1727-08-25 | Cantata Ihr Tore zu Zion (council election; incomplete) | D major | saSA(TB) 2Ob Str (Bc) |  |  |  |  |  |
| 193.1 | work | 1727-08-03 | Secular cantata Ihr Häuser des Himmels, ihr scheinenden Lichter (name day of Friedrich August II; incomplete) |  | saSA(TB) 2Ob Str (Bc) |  |  |  |  |  |
| 194.3 | work | 1724-06-04 1731-05-20 | Cantata Höchsterwünschtes Freudenfest (Trinity; 1st Leipzig version) | B♭ major | stbSATB 3Ob Bas Str Bc | 3/4; 4/4 | simple quadruple; simple triple | Bb major; G major | chorales-370 |  |
| 194.4 | work | 1726-06-16 | Cantata Nun lasst uns Gott, dem Herren? (Trinity; 2nd Leipzig version) | B♭ major | stbSATB 3Ob Bas Str Bc | 3/4; 4/4 | simple quadruple; simple triple | Bb major; G major | chorales-370 |  |
| 194.2 | work | 1723-11-02 | Cantata Höchsterwünschtes Freudenfest (Störmthal version: consecration of church and organ) | B♭ major | sabSATB 3Ob Bas Str Bc | 3/4; 4/4 | simple quadruple; simple triple | Bb major; G major | chorales-370 |  |
| 194.2/6 | movement | 1723-11-02 | chorale setting "Treuer Gott, ich muß dir klagen" (ss. 6–7) | B♭ major / G major | SATB |  |  |  |  |  |
| 194.2/6 | movement | 1723-11-02 | chorale setting "Jesu, deine tiefen Wunden" | B♭ major / G major | SATB |  |  |  |  |  |
| 194.2/6 | movement | 1723-11-02 | chorale setting "Freu dich sehr, o meine Seele" | B♭ major / G major | SATB |  |  |  |  |  |
| 194.2/12 | movement | 1723-11-02 | chorale setting "Wach auf, mein Herz, und singe" (ss. 9–10) | B♭ major | SATB |  |  |  |  |  |
| 194.2/12 | movement | 1723-11-02 | chorale setting "Nun lasst uns Gott dem Herren" | B♭ major | SATB |  |  |  |  |  |
| 194.1 | work | 1717–1723? | Secular cantata model for church cantata versions of BWV 194 (incomplete) | B♭ major | 3Ob Str &? | 3/4; 4/4 | simple quadruple; simple triple | Bb major; G major | chorales-370 |  |
| 195.3 | work | c.1748–1749 | Cantata Dem Gerechten muß das Licht (wedding; last version) | D major | satbSATB 3Tr Tmp 2Hn 2Fl 2Ob 2Oba Str Bc |  |  |  |  |  |
| 195.1 | work | 1727–1731 | Cantata Dem Gerechten muß das Licht (wedding; 1st version, lost) |  | SATB 3Tr Tmp 2Fl 2Ob Str Bc |  |  |  |  |  |
| 195.2 | work | c. 1742 | Cantata Dem Gerechten muß das Licht (wedding; 2nd version, incomplete) |  | SATB &? |  |  |  |  |  |
| 196 | work | 1708-06-05? | Cantata Der Herr denket an uns (wedding) | C major | stbSATB Str Bc |  |  |  |  | 981 |
| 197.2 | work | 1736–1737 | Cantata Gott ist unsre Zuversicht (wedding) | D major | sabSATB 3Tr Tmp 2Ob 2Oba Bas Str Bc | 4/4 | simple quadruple | A major; B minor | chorales-370 |  |
| 197.2/5 | movement | 1736–1737 | chorale setting "Nun bitten wir den Heiligen Geist" (s. 3) | A major | SATB |  |  |  |  |  |
| 197.2/10 | movement | 1736–1737 | chorale setting "Wer nur den lieben Gott lässt walten" | B minor | SATB |  |  |  |  |  |
| 197.1 | work | 1728-12-25 | Cantata Ehre sei Gott in der Höhe (Christmas; incomplete) | D major | abSATB 2Fl Oba Bas Str Vc Bc | 4/4 | simple quadruple | A major; B minor | chorales-370 |  |
| 197.1/7 | movement | 1728-12-25 | chorale setting "Ich freue mich in dir" (s. 4) | D major | SATB |  |  |  |  |  |
| 197.1/7 | movement | 1728-12-25 | chorale setting "O Gott, du frommer Gott" | D major | SATB |  |  |  |  |  |
| 198 | work | 1727-10-17 | Secular cantata Laß, Fürstin, laß noch einen Strahl a.k.a. Trauer-Ode (funeral ceremony for Christiane Eberhardine) | B minor | satbSATB 2Fl 2Ob 2Oba Str 2Vdg 2Lu Bc |  |  |  |  |  |
| 199.2 | work | 1720–1721 | Cantata Mein Herze schwimmt im Blut (Trinity XI; Köthen version; incomplete) | D minor | s Ob Str Vdg Bc |  |  |  |  |  |
| 199.3 | work | 1723-08-08 | Cantata Mein Herze schwimmt im Blut (Trinity XI; Leipzig version) | D minor | s Ob Str Vc Bc |  |  |  |  |  |
| 199.1 | work | 1714-08-12 | Cantata Mein Herze schwimmt im Blut (Trinity XI; Weimar version) | C minor | s Ob Str Bc |  |  |  |  |  |
| 200 | work | 1742–1743 (JSB) | Aria Bekennen will ich seinen Namen | E major | a (2Vl) Bc |  |  |  |  |  |
| 201 | work | autumn 1729 | Secular cantata Geschwinde, ihr wirbelnden Winde a.k.a. Der Streit zwischen Phoebus und Pan (dramma per musica) | D major | sattbb 3Tr Tmp 2Fl 2Ob Oba Str Bc |  |  |  |  | 983 |
| 202 | work | c.1718? | Secular cantata Weichet nur, betrübte Schatten (wedding) | G major | s Ob Str Bc |  |  |  |  | 984 |
| 203 | work | c.1720? | Secular cantata Amore traditore | A minor | b Hc |  |  |  |  |  |
| 204 | work | 1726–1727 | Secular cantata Ich bin in mir vergnügt a.k.a. Von der Vergnügsamkeit | B♭ major | s Fl 2Ob Str Bc |  |  |  |  | 985 |
| 205.1 | work | 1725-08-03 | Secular cantata Zerreißet, zersprenget, zertrümmert die Gruft a.k.a. Der zufriedengestellte Aeolus (dramma per musica for August Friedrich Müller) | D major | satbSATB 3Tr Tmp 2Hn 2Fl 2Ob Oba Str Va Vdg Bc |  |  |  |  | 986 |
| 205.2 | work | 1734-02-19 | Secular cantata Blast Lärmen, ihr Feinde (dramma per musica; music lost but largely reconstructable; coronation of Augustus III) |  | satbSATB 3Tr Tmp 2Hn 2Fl 2Ob Oba Str Va Vdg Bc |  |  |  |  | 986 |
| 206.1 | work | 1736-10-07 (1734?) | Secular cantata Schleicht, spielende Wellen (dramma per musica; 1st version: birthday of Augustus III) | D major | satbSATB 3Tr Tmp 3Fl 2Oba Str Bc |  |  |  |  |  |
| 206.2 | work | 1740-08-03 | Secular cantata Schleicht, spielende Wellen (dramma per musica; 2nd version: name day of Augustus III) | D major | satbSATB 3Tr Tmp 3Fl 2Ob 2Oba Str Bc |  |  |  |  |  |
| 207.1 | work | 1726-12-11 | Secular cantata Vereinigte Zwietracht der wechselnden Saiten (dramma per musica; appointment of professor Gottlieb Kortte) | D major | satbSATB 3Tr Tmp 2Fl 2Oba Tai Str Bc |  |  |  |  | 888, 987, 988, 989, 990, 991, 992, 993, 994 |
| 207.2 | work | 1735-08-03 | Secular cantata Auf, schmetternde Töne der muntern Trompeten (dramma per musica; name day of Augustus III) | D major | satbSATB 3Tr Tmp 2Fl 2Oba Tai Str Bc |  |  |  |  | 888, 987, 988, 989, 990, 991, 992, 993, 994 |
| 208.1 | work | 1713-02-23 | Secular cantata Was mir behagt, ist nur die muntre Jagd a.k.a. Hunting Cantata (1st version: birthday of Christian of Saxe-Weissenfels) | F major | sstb 2Hn 2Fl 2Ob Tai Bas Str Vc Bc (Vne) |  |  |  |  | 995 |
| 1040 | work | 1713-02-23 | Trio (a.k.a. (Canonic) Trio Sonata; postlude to the Hunting Cantata?) | F major | Vl Ob Bc |  |  |  |  |  |
| 208.2 | work | c.1715 | Secular cantata Was mir behagt, ist nur die muntre Jagd a.k.a. Hunting Cantata (2nd version: for Ernst August I of Saxe-Weimar) | F major | sstb 2Hn 2Fl 2Ob Tai Bas Str Vc Bc (Vne) |  |  |  |  | 995 |
| 208.3 | work | 1742-08-03 | Secular cantata Was mir behagt, ist nur die muntre Jagd (3rd version: name day of Augustus III) | F major | sstb 2Hn 2Fl 2Ob Tai Bas Str Vc Bc (Vne)? |  |  |  |  | 995 |
| 209 | work | 1747? | Secular cantata Non sa che sia dolore (farewell of Lorenz Albrecht Beck?) | B minor | s Fl Str Bc |  |  |  |  |  |
| 210.2 | work | 1741-09-19 | Secular cantata O holder Tag, erwünschte Zeit (wedding) | A major | s Fl Oba Str Hc Vne |  |  |  |  |  |
| 210.1 | work | 1729-01-12 | Secular cantata O angenehme Melodei (incomplete; homage to Christian of Saxe-Weissenfels) | A major | s (Fl Oba Str Bc)? |  |  |  |  |  |
| 211 | work | c.1734 | Secular cantata Schweigt stille, plaudert nicht a.k.a. Coffee Cantata | G major | stb Fl Str Hc Bc |  |  |  |  | 996, 997, 998, 999, 1000, 1001, 1002, 1003, 1004, 1005 |
| 212 | work | 1742-08-30 | Secular cantata Mer hahn en neue Oberkeet a.k.a. Peasant Cantata (Cantate burlesque; homage to Carl Heinrich von Dieskau) | G major | sb Hn Fl Str Bc |  |  |  |  | 1006, 1007, 1008 |
| 213 | work | 1733-09-05 | Secular cantata Laßt uns sorgen, laßt uns wachen a.k.a. Hercules auf dem Scheidewege (dramma per musica; birthday of Frederick Christian of Saxony) | F major | satbSATB 2Hn 2Ob Oba 2Vl 2Va Bc |  |  |  |  | 1009 |
| 214 | work | 1733-12-08 | Secular cantata Tönet, ihr Pauken! Erschallet, Trompeten! (birthday of queen Maria Josepha) | D major | satbSATB 3Tr Tmp 2Fl 2Ob Oba Str Vne Bc |  |  |  |  |  |
| 215 | work | 1734-10-05 | Secular cantata Preise dein Glücke, gesegnetes Sachsen (anniversary of the election of Augustus III as king of Poland) | D major | stb2SATB 3Tr Tmp 2Fl 2Ob Oba Str Va Bc |  |  |  |  |  |
| 216.1 | work | 1728-02-05 | Secular cantata Vergnügte Pleißenstadt (wedding; incomplete) | C major | sa &? |  |  |  |  |  |
| 216.2 | work | 1728–1731 | Secular cantata Erwählte Pleißenstadt a.k.a. Apollo et Mercurius (incomplete) |  | at &? |  |  |  |  |  |

## 2. Motets (see also: List of motets by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 225 | work | 1726–1727 New Year? | Motet Singet dem Herrn ein neues Lied | B♭ major | 2SATB (+colla parte instr.?) |  |  |  |  | 1524, 1525, 1526 |
| 226 | work | 1729-10-20 | Motet Der Geist hilft unser Schwachheit auf (funeral of Ernesti, J. H.) | B♭ major | 2SATB Str Vc 2Ob Tai Bas | 4/4 | simple quadruple | G major | chorales-370 |  |
| 226/2 | movement | 1729-10-20 | chorale setting "Komm, Heiliger Geist, Herre Gott" (s. 3) | B♭ major / G major | SATB | 4/4 | simple quadruple | G major | chorales-370 |  |
| 227 | work | c. 1723–1735 | Motet Jesu, meine Freude | E minor | SSATB (+colla parte instr.?) | 4/4 | simple quadruple | E minor | chorales-370 | 1246, 1247 |
| 227/1 227/11 | movement | c. 1723–1735 | chorale setting "Jesu, meine Freude" (ss. 1, 6) | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-370 | 1246, 1247 |
| 227/3 | movement | c. 1723–1735 | chorale setting "Jesu, meine Freude" (s. 2) | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-370 | 1246, 1247 |
| 227/7 | movement | c. 1723–1735 | chorale setting "Jesu, meine Freude" (s. 4) | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-370 | 1246, 1247 |
| 228 | work | c. 1715 | Motet Fürchte dich nicht | A major | 2SATB (+colla parte instr.?) |  |  |  |  | 1193 |
| 229 | work | before 1731–1732 | Motet Komm, Jesu, komm | G minor | 2SATB (+colla parte instr.) |  |  |  |  | 1271 |
| 230 | work | 1723–1739? | Motet Lobet den Herrn, alle Heiden | C major | SATB Bc (+colla parte instr.?) |  |  |  |  | 1274, 1275, 1276 |
| 231 | work |  |  |  |  |  |  |  |  |  |
| 118.1 | work | 1736–1737 | Motet O Jesu Christ, meins Lebens Licht (funeral) | B♭ major | SATB 2Hn Cnt 3Tbn |  |  |  |  | 1323 |
| 118.2 | work | 1746–1747 | Motet O Jesu Christ, meins Lebens Licht (funeral) | B♭ major | SATB 2Ob Tai Bas 2Hn Str Bc |  |  |  |  | 1323 |

## 3. Masses, Mass movements, Magnificat (see also: List of Masses, Mass movements and Magnificats by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 232 | work | Aug. 1748 – Oct. 1749 (compilation, completion) | Mass a.k.a. Hohe Messe, Mass in B minor | B minor | ssatbSSAATB 3Tr Tmp Hn 2Fl 3Ob 2Oba 2Bas Vl Str Bc |  |  |  |  | 1291, 1292, 1293, 1294, 1295, 1296, 1297, 1298, 1299, 1300, 1301, 1302, 1303, 1304, 1305, 1306, 1307, 1308, 1309, 1310, 1311, 1312, 1313, 1314, 1315 |
| 232I e. v. | section |  | Kyrie–Gloria Mass for the Dresden court (Mass in B Minor, Part I: Missa; early version) |  |  |  |  |  |  |  |
| 233 | work | 1738–1739? | Kyrie–Gloria Mass | F major | sabSATB 2Hn 2Ob Bas Str Bc |  |  |  |  |  |
| 233a | work | 1708-04-06? | Kyrie "Christe, du Lamm Gottes" | F major | SSATB Bc |  |  |  |  |  |
| 234 | work | c.1738 | Kyrie–Gloria Mass | A major | sabSATB 2Fl Str Bc |  |  |  |  |  |
| 235 | work | 1738–1739? | Kyrie–Gloria Mass | G minor | atbSATB 2Ob Str Bc |  |  |  |  |  |
| 236 | work | 1738–1739? | Kyrie–Gloria Mass | G major | satbSATB 2Ob Str Bc |  |  |  |  |  |
| 1081 | work | c.1747 – Aug. 1748 | Credo intonation for Mass No. 5 in F major of G. B. Bassani's Acroama Missale | F major | SATB Bc |  |  |  |  |  |
| 237 | work | 1723-06-24? | Sanctus | C major | SATB 3Tr Tmp 2Ob Str Bc |  |  |  |  |  |
| 238 | work | 1723-12-25 1736–1737 | Sanctus | D major | SATB Cnt Str Bc |  |  |  |  |  |
| 240 | work | 1742 (JSB) | Sanctus | G major | SATB 2Ob Str Bc |  |  |  |  |  |
| 241 | work | Jul. 1747 – Aug. 1748 (JSB) | Sanctus of Missa superba | D major | 2SATB 2Oba 2Vl 3Va Bas Vc Vne Bc |  |  |  |  |  |
| 242 | work | 1727–1732 (JSB) | Christe eleison for a Kyrie-Gloria Mass in C minor by F. Durante | G minor | SA Bc |  |  |  |  |  |
| 243.2 | work | 1733-07-02? 1732–1735 | Magnificat (2nd version: Visitation?) | D major | ssatbSSATB 3Tr Tmp 2Fl 2Ob 2Oba Str Bas Vc Vne Bc |  |  |  |  | 1279, 1280, 1281, 1282, 1283, 1284, 1285, 1286, 1287, 1288, 1289, 1290 |
| 243.1 | work | 1723-07-02 1723-12-25 | Magnificat (1st version:Visitation, and with 4 laudes added: Christmas) | E♭ major | ssatbSSATB 3Tr Tmp 2Fl 2Ob Str Bc |  |  |  |  | 1279, 1280, 1281, 1282, 1283, 1284, 1285, 1286, 1287, 1288, 1289, 1290 |
| 1082 | work | 1740–1742 (JSB) | Suscepit Israel from a Magnificat by A. Caldara | E minor | SATB 2Vl Bc |  |  |  |  |  |
| 1083 | work | 1745–1747 (JSB) | Cantata Tilge, Höchster, meine Sünden |  | sa 2Vl Str Vne Vc Bc |  |  |  |  |  |

## 4. Passions, Oratorios (see also: List of Passions and Oratorios by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 244.2 | work | 1736-03-30 1742 1743–1746 | Passion St Matthew Passion (later versions; Good Friday) | E minor | 2satb2SATB 2Fl 4Fl 4Ob 4Oba 2Odc 2Str 2Vdg 2Bc | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244a | work |  |  |  |  | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244.1 | work | 1727-04-11 | Passion St Matthew Passion (early version; Good Friday) | E minor | satb2SATB 4Fl 4Ob 4Oba 2Odc 2Str Lu Bc | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/3 | movement | 1727-04-11 | chorale setting "Herzliebster Jesu" (s. 1) | B minor | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/10 | movement | 1727-04-11 | chorale setting "O Welt, sieh hier dein Leben" (s. 5) | A♭ major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/10 | movement | 1727-04-11 | chorale setting "Nun ruhen alle Wälder" | A♭ major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/15 | movement | 1727-04-11 | chorale setting "O Haupt voll Blut und Wunden" (s. 5) | E major / D major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/17 | movement | 1727-04-11 | chorale setting "O Haupt voll Blut und Wunden" (s. 6; in BWV 244.1: s. 7?) | E♭ major / D major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/25 | movement | 1727-04-11 | chorale setting "Was mein Gott will, das gscheh allzeit" (s. 1) | B minor | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/32 | movement | 1727-04-11 | chorale setting "In dich hab ich gehoffet, Herr" (s. 5) | B♭ major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/37 | movement | 1727-04-11 | chorale setting "O Welt, sieh hier dein Leben" (s. 3) | F major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/37 | movement | 1727-04-11 | chorale setting "In allen meinen Taten" | F major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/40 | movement | 1727-04-11 | chorale setting "Werde munter, mein Gemüte" (s. 6) | A major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/40 | movement | 1727-04-11 | chorale setting "Jesu, meiner Seelen Wonne" | A major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/44 | movement | 1727-04-11 | chorale setting "Befiehl du deine Wege" (s. 1) | D major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/44 | movement | 1727-04-11 | chorale setting "O Haupt voll Blut und Wunden" | D major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/46 | movement | 1727-04-11 | chorale setting "Herzliebster Jesu" (s. 4) | B minor | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/54 | movement | 1727-04-11 | chorale setting "O Haupt voll Blut und Wunden" (ss. 1–2) | F major | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 244/62 | movement | 1727-04-11 | chorale setting "O Haupt voll Blut und Wunden" (s. 9) | A minor / B minor | SATB | 4/4 | simple quadruple | A major; Ab major; B minor; Bb major; D major; F major | chorales-370 | 1445, 1446, 1447, 1448, 1449, 1450, 1451, 1452, 1453, 1454, 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1462, 1463, 1464, 1465, 1466 |
| 245.1 | work | 1724-04-07 | Passion St John Passion (1st version; Good Friday) | G minor | satbSATB (2Fl?) 2Ob 2Odc Str 2Va Vdg Lu Bc | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.1/3 | movement | 1724-04-07 | chorale setting "Herzliebster Jesu" (s. 7) | G minor | SATB |  |  |  |  | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/3 | movement | c. 1740 | chorale setting "Herzliebster Jesu" (s. 7) | G minor | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.1/5 | movement | 1724-04-07 | chorale setting "Vater unser im Himmelreich" (s. 4) | D minor | SATB |  |  |  |  | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/5 | movement | c. 1740 | chorale setting "Vater unser im Himmelreich" (s. 4) | D minor | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/11 | movement | 1724-04-07 | chorale setting "O Welt, sieh hier dein Leben" (ss. 3–4) | A major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/11 | movement | 1724-04-07 | chorale setting "Nun ruhen alle Wälder" | A major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/14 | movement | 1724-04-07 | chorale setting "Jesu Leiden, Pein und Tod" (s. 10) | A major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/15 | movement | 1724-04-07 | chorale setting "Christus, der uns selig macht" (s. 1) | A minor | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/17 | movement | 1724-04-07 | chorale setting "Herzliebster Jesu" (ss. 8–9) | A minor | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/22 | movement | 1724-04-07 | chorale setting "Durch dein Gefängnis Gottes Sohn" | E major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/22 | movement | 1724-04-07 | chorale setting "Machs mit mir, Gott, nach deiner Güt" | E major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/26 | movement | 1724-04-07 | chorale setting "Valet will ich dir geben" (s. 3) | E♭ major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/28 | movement | 1724-04-07 | chorale setting "Jesu Leiden, Pein und Tod" (s. 20) | A major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/37 | movement | 1724-04-07 | chorale setting "Christus, der uns selig macht" (s. 8) | B♭ minor | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245/40 | movement | 1724-04-07 | chorale setting "Herzlich lieb hab ich dich, o Herr" (s. 3) | E♭ major | SATB | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.2 | work | 1725-03-30 | Passion St John Passion (2nd version; Good Friday) | E♭ major | satbSATB 2Fl 2Ob 2Odc Str Vdg Bc | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.3 | work | 1730-04-07 | Passion St John Passion (3rd version; Good Friday) |  | satbSATB 2Fl 2Ob Str Vdg Org Bc | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.4 | work | 1739 | Passion St John Passion (incomplete revision) |  | satbSATB Fl 2Ob Str Bc | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 245.5 | work | 1749-04-04 | Passion St John Passion (4th version; Good Friday) |  | satbSATB 2Fl 2Ob 2Oba Odc Bas Str Vdg Hc Bc | 4/4 | simple quadruple | A major; A minor; D minor; E major; Eb major; F dorian; G minor | chorales-370 | 1405, 1406, 1407, 1408, 1409, 1410, 1411, 1412, 1413, 1414, 1415, 1416, 1417, 1418, 1419, 1420, 1421, 1422, 1423, 1424, 1425, 1426, 1427, 1428, 1429, 1430, 1431, 1432, 1433, 1434, 1435, 1436, 1437, 1438, 1439, 1440, 1441, 1442, 1443, 1444 |
| 246/40a | movement | 1743–1745 (JSB) | Chorale Aus der Tiefen rufe ich, No. 40 of St Luke Passion |  | t Str Bc (?) |  |  |  |  |  |
| 247 | work | 1731-03-23 1744-04-03 | Passion St Mark Passion (Good Friday; music lost but in part reconstructable) |  | satbSATB 2Fl 2Ob 2Oba 2Vl 2Va (2Vdg 2Lu) Org Bc (?) |  |  |  |  |  |
| 1088 | work | c.1750? | Arioso So heb ich denn mein Auge sehnlich auf, No. 20 in Passion Oratorio Wer ist der, so von Edom kömmt (Good Friday) |  | b 2Bas Bc (?) |  |  |  |  |  |
| 248 | work | 1734-12-25 – 1735-01-06 | Oratorio Christmas Oratorio (Christmastide) | D major | satbSATB 3Tr 2Hn Tmp 2Fl 2Ob 2Oba 2Odc Str Bc | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248I | section |  | Cantata Jauchzet, frohlocket, auf, preiset die Tage (Christmas Oratorio, Part I; Christmas) |  |  |  |  |  |  |  |
| 248/5 | movement | 1734-12-25 | chorale setting "Wie soll ich dich empfangen" (s. 1) | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/5 | movement | 1734-12-25 | chorale setting "O Haupt voll Blut und Wunden" | A minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/9 | movement | 1734-12-25 | chorale setting "Vom Himmel hoch da komm ich her" (s. 13) | D major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248II | section |  | Cantata Und es waren Hirten in derselben Gegend (Christmas Oratorio, Part II; Christmas 2) |  |  |  |  |  |  |  |
| 248/12 | movement | 1734-12-26 | chorale setting "Ermuntre dich, mein schwacher Geist" (s. 9) | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/12 | movement | 1734-12-26 | chorale setting "Du Lebensfürst, Herr Jesu Christ" | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/17 | movement | 1734-12-26 | chorale setting "Schaut, schaut, was ist für Wunder dar" (s. 8) | C major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/17 | movement | 1734-12-26 | chorale setting "Vom Himmel hoch da komm ich her" | C major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/23 | movement | 1734-12-26 | chorale setting "Wir singen dir, Immanuel" (s. 2) | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/23 | movement | 1734-12-26 | chorale setting "Vom Himmel hoch da komm ich her" | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248III | section |  | Cantata Herrscher des Himmels, erhöre das Lallen (Christmas Oratorio, Part III; Christmas 3) |  |  |  |  |  |  |  |
| 248/28 | movement | 1734-12-27 | chorale setting "Gelobet seist du, Jesu Christ" (s. 7) | D major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/33 | movement | 1734-12-27 | chorale setting "Fröhlich soll mein Herze springen" (s. 15) | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/33 | movement | 1734-12-27 | chorale setting "Warum sollt ich mich denn grämen" | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/35 | movement | 1734-12-27 | chorale setting "Laßt Furcht und Pein" (s. 4) | F♯ minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/35 | movement | 1734-12-27 | chorale setting "Wir Christenleut" | F♯ minor | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248IV | section |  | Cantata Fallt mit Danken, fallt mit Loben (Christmas Oratorio, Part IV; New Year) |  |  |  |  |  |  |  |
| 248/42 | movement | 1735-01-01 | chorale setting "Hilf, Herr Jesu, laß gelingen" (s. 15) | F major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/42 | movement | 1735-01-01 | chorale setting "Jesu, meiner Seelen Wonne" | F major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248V | section |  | Cantata Ehre sei dir, Gott, gesungen (Christmas Oratorio, Part V; New Year I) |  |  |  |  |  |  |  |
| 248/46 | movement | 1735-01-02 | chorale setting "Nun, liebe Seel, nun ist es Zeit" (s. 5) | A major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/46 | movement | 1735-01-02 | chorale setting "In dich hab ich gehoffet, Herr" | A major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/53 | movement | 1735-01-02 | chorale setting "Ihr Gestirn, ihr hohlen Lüfte" (s. 9) | A major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/53 | movement | 1735-01-02 | chorale setting "Gott des Himmels und der Erden" | A major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248VI | section |  | Cantata Herr, wenn die stolzen Feinde schnauben (Christmas Oratorio, Part VI; Epiphany) |  |  |  |  |  |  |  |
| 248/59 | movement | 1735-01-06 | chorale setting "Ich steh an deiner Krippen hier" (s. 1) | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/59 | movement | 1735-01-06 | chorale setting "Es ist gewisslich an der Zeit" | G major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/64 | movement | 1735-01-06 | chorale setting "Ihr Christen auserkoren" (s. 4) | D major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248/64 | movement | 1735-01-06 | chorale setting "Ach Herr, mich armen Sünder" | D major | SATB | 3/4; 4/4 | simple quadruple; simple triple | A major; A minor; D major; F major; F# minor; G major | chorales-370 | 1055, 1056, 1057, 1058, 1059 |
| 248VIa | section |  | Cantata model for BWV 248VI |  |  |  |  |  |  |  |
| 249.5 | work | 1743–1746 1749-04-06 1750-03-26 | Oratorio Kommt, eilet und laufet (Easter Oratorio; Easter) |  | satbSATB 3Tr Tmp Fl 2Fl 2Ob Oba Str Bc |  |  |  |  | 1083 |
| 249.4 | work | c. 1738 | Oratorio Kommt, eilet und laufet (Easter Oratorio, middle version; Easter) |  | satbSATB 3Tr Tmp Fl 2Fl 2Ob Oba Str Bc |  |  |  |  | 1083 |
| 249.3 | work | 1725-04-01 c.1738 | Cantata Kommt, fliehet und eilet (Easter Oratorio, early versions: first version as cantata; Easter) |  | satbSATB 3Tr Tmp Fl 2Fl 2Ob Oba Vl Str Bc |  |  |  |  | 1083 |
| 249.1 | work | 1725-02-23 | Secular cantata Entfliehet, verschwindet, entweichet, ihr Sorgen, a.k.a. Shepherd Cantata (birthday of Christian of Saxe-Weissenfels; music lost but in part reconstructable) |  | satbSATB 3Tr Tmp Fl 2Fl 2Ob Str Bc |  |  |  |  | 1083 |
| 249.2 | work | 1726-08-25 | Secular cantata Verjaget, zerstreuet, zerrüttet, ihr Sterne a.k.a. Die Feier des Genius (dramma per musica; birthday of Joachim Friedrich von Flemming [de]; music lost but in part reconstructable) |  |  |  |  |  |  | 1083 |
| 11 | work | 1738-05-15 | Oratorio Lobet Gott in seinen Reichen (Ascension Oratorio; Ascension) | D major | satbSATB 3Tr Tmp 2Fl 2Ob Str Bc | 3/4 | simple triple | D major | chorales-370 | 947, 948, 949, 950, 951, 952, 953, 954, 955, 956 |
| 11/6 | movement | 1738-05-15 | chorale setting "Nun lieget alles unter dir" (= "Du Lebensfürst, Herr Jesu Christ", s. 4) | D major | SATB | 3/4 | simple triple | D major | chorales-370 | 947, 948, 949, 950, 951, 952, 953, 954, 955, 956 |

## 5. Four-part chorales (see also: List of chorale harmonisations by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 250 | work | 1734–1738 | chorale setting "Was Gott tut, das ist wohlgetan" (Three wedding chorales No. 1) |  | SATB 2Hn Ob Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 251 | work | 1734–1738 | chorale setting "Sei Lob und Ehr dem höchsten Gut" (Three wedding chorales No. 2) |  | SATB 2Hn Ob Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 252 | work | 1734–1738 | chorale setting "Nun danket alle Gott" (Three wedding chorales No. 3) |  | SATB 2Hn Ob Oba Str Bc | 4/4 | simple quadruple | G major | chorales-370 |  |
| 253 | work | 1750 or earlier | chorale setting "Ach bleib bei uns, Herr Jesu Christ" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 254 | work | 1750 or earlier | chorale setting "Ach Gott, erhör mein Seufzen" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 255 | work | 1750 or earlier | chorale setting "Ach Gott und Herr" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 256 | work | 1750 or earlier | chorale setting "Ach lieben Christen, seid getrost" | A minor | SATB | 4/4 | simple quadruple | A minor; C major | chorales-185; chorales-370 |  |
| 259 | work | 1750 or earlier | chorale setting "Ach, was soll ich Sünder machen" | E minor | SATB | 4/4 | simple quadruple | E minor; G major | chorales-185; chorales-370 |  |
| 260 | work | c. 1735 or earlier | chorale setting "Allein Gott in der Höh sei Ehr" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 261 | work | 1750 or earlier | chorale setting "Allein zu dir, Herr Jesu Christ" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 |  |
| 262 | work | 1750 or earlier | chorale setting "Alle Menschen müssen sterben" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 263 | work | 1750 or earlier | chorale setting "Alles ist an Gottes Segen" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 264 | work | 1750 or earlier | chorale setting "Als der gütige Gott" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 265 | work | 1750 or earlier | chorale setting "Als Jesus Christus in der Nacht" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 266 | work | 1750 or earlier | chorale setting "Als vierzig Tag nach Ostern warn" | E minor | SATB | 3/4 | simple triple | E minor | chorales-185; chorales-370 |  |
| 267 | work | c. 1735 or earlier | chorale setting "An Wasserflüssen Babylon" | G major | SATB | 4/4 | simple quadruple | Ab major; G major | chorales-185; chorales-370 |  |
| 267 | work | c. 1735 or earlier | chorale setting "An Wasserflüssen Babylon" | A♭ Maj. | SATB | 4/4 | simple quadruple | Ab major; G major | chorales-185; chorales-370 |  |
| 267 | work | c. 1735 or earlier | chorale setting "Ein Lämmlein geht und trägt | G major | SATB | 4/4 | simple quadruple | Ab major; G major | chorales-185; chorales-370 |  |
| 267 | work | c. 1735 or earlier | chorale setting "Ein Lämmlein geht und trägt | A♭ Maj. | SATB | 4/4 | simple quadruple | Ab major; G major | chorales-185; chorales-370 |  |
| 268 | work | 1750 or earlier | chorale setting "Auf, auf, mein Herz" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 269 | work | 1750 or earlier | chorale setting "Aus meines Herzens Grunde" | G major | SATB | 3/4 | simple triple | G major | chorales-185; chorales-370 |  |
| 270 | work | c. 1735 or earlier | chorale setting "Befiehl du deine Wege" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 |  |
| 271 | work | c. 1735 or earlier | chorale setting "Befiehl du deine Wege" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 |  |
| 272 | work | 1730–1761 | chorale setting "Befiehl du deine Wege" | D minor | SATB | 4/4 | simple quadruple | D minor; F major | chorales-185; chorales-370 |  |
| 273 | work | 1750 or earlier | chorale setting "Christ, der du bist der helle Tag" | G minor | SATB | 4/4 | simple quadruple | Bb major; G minor | chorales-185; chorales-370 |  |
| 274 | work | 1750 or earlier | chorale setting "Christe, der du bist Tag und Licht" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 275 | work | 1750 or earlier | chorale setting "Christe, du Beistand" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 276 | work | 1750 or earlier | chorale setting "Christ ist erstanden" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 277 | work | 1750 or earlier | chorale setting "Christ lag in Todesbanden" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 278 | work | c. 1735 or earlier | chorale setting "Christ lag in Todesbanden" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 279 | work | c. 1725–1735 | chorale setting "Christ lag in Todesbanden" | E minor | SATB |  |  |  |  |  |
| 280 | work | 1750 or earlier | chorale setting "Christ unser Herr zum Jordan kam" | D Dorian | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 281 | work | 1750 or earlier | chorale setting "Christus, der ist mein Leben" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 282 | work | 1750 or earlier | chorale setting "Christus, der ist mein Leben" | G major | SATB | 3/4 | simple triple | G major | chorales-185; chorales-370 |  |
| 283 | work | 1750 or earlier | chorale setting "Christus, der uns selig macht" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 284 | work | 1750 or earlier | chorale setting "Christus ist erstanden, hat überwunden" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 285 | work | 1750 or earlier | chorale setting "Da der Herr Christ zu Tische saß" | C minor | SATB | 4/4 | simple quadruple | C minor | chorales-185; chorales-370 |  |
| 286 | work | 1750 or earlier | chorale setting "Danket dem Herrn, denn er ist" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 287 | work | 1750 or earlier | chorale setting "Dank sei Gott in der Höhe" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 288 | work | c. 1735 or earlier | chorale setting "Das alte Jahr vergangen ist" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 289 | work | 1750 or earlier | chorale setting "Das alte Jahr vergangen ist" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 290 | work | 1750 or earlier | chorale setting "Das walt Gott Vater und Gott Sohn" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 291 | work | 1750 or earlier | chorale setting "Das walt mein Gott" | D minor | SATB | 4/4 | simple quadruple | D minor; F major | chorales-185; chorales-370 |  |
| 292 | work | 1750 or earlier | chorale setting "Den Vater dort oben" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 293 | work | 1750 or earlier | chorale setting "Der du bist drei in Einigkeit" | D Dorian | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 294 | work | 1750 or earlier | chorale setting "Der Tag, der ist so freudenreich" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 295 | work | 1750 or earlier | chorale setting "Des Heilgen Geistes reiche Gnad" | D minor | SATB | 3/4 | simple triple | D minor | chorales-185; chorales-370 |  |
| 296 | work | 1750 or earlier | chorale setting "Die Nacht ist kommen" | G Mixolydian | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 297 | work | 1750 or earlier | chorale setting "Die Sonn hat sich mit ihrem Glanz gewendet" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 298 | work | 1750 or earlier | chorale setting "Dies sind die heilgen zehn Gebot" | C major | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 299 [2] | section |  | chorale setting "Dir, dir, Jehova, will ich singen" |  |  |  |  |  |  |  |
| 299 [1] | section |  | Notebook A. M. Bach (1725) No. 39: chorale setting "Dir, dir, Jehova, will ich singen" |  |  |  |  |  |  |  |
| 300 | work | 1750 or earlier | chorale setting "Du großer Schmerzensmann" | E minor | SATB | 4/4 | simple quadruple | E minor; G major | chorales-185; chorales-370 |  |
| 301 | work | 1750 or earlier | chorale setting "Du, o schönes Weltgebäude" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-185; chorales-370 |  |
| 302 | work | c. 1735 or earlier | chorale setting "Ein feste Burg ist unser Gott" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 303 | work | c. 1735 or earlier | chorale setting "Ein feste Burg ist unser Gott" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 304 | work | c. 1735 or earlier | chorale setting "Eins ist not, ach Herr, dies Eine" | D major | SATB | 3/4; 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 305 | work | 1750 or earlier | chorale setting "Erbarm dich mein, o Herre Gott" | A minor | SATB | 4/4 | simple quadruple | C major; E phrygian | chorales-185; chorales-370 |  |
| 306 | work | 1750 or earlier | chorale setting "Erstanden ist der heilig Christ" | F major | SATB | 3/4 | simple triple | F major | chorales-185; chorales-370 |  |
| 307 | work | c. 1735 or earlier | chorale setting "Es ist gewisslich an der Zeit" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 |  |
| 308 | work | 1750 or earlier | chorale setting "Es spricht der Unweisen Mund wohl" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 |  |
| 309 | work | 1750 or earlier | chorale setting "Es stehn vor Gottes Throne" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 310 | work | 1750 or earlier | chorale setting "Es wird schier der letzte Tag herkommen" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 311 | work | 1750 or earlier | chorale setting "Es woll uns Gott gnädig sein" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 | 1114 |
| 312 | work | c. 1735 or earlier | chorale setting "Es woll uns Gott gnädig sein" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 327 | work | 1750 or earlier | chorale setting "Vor deinen Thron tret ich hiermit" | D major | SATB | 3/4 | simple triple | D major | chorales-185; chorales-370 |  |
| 313 | work | 1750 or earlier | chorale setting "Für Freuden lasst uns springen" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 314 | work | c. 1735 or earlier | chorale setting "Gelobt seist du, Jesu Christ" | D major | SATB | 4/4 | simple quadruple | A mixolydian; D major | chorales-185; chorales-370 |  |
| 315 | work | c. 1735 or earlier | chorale setting "Gib dich zufrieden und sei stille" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 316 | work | 1750 or earlier | chorale setting "Gott, der du selber bist das Licht" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 317 | work | 1750 or earlier | chorale setting "Gott der Vater wohn uns bei" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 318 | work | 1750 or earlier | chorale setting "Gottes Sohn ist kommen" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 318 | work | 1750 or earlier | chorale setting "Gottes Sohn ist kommen" | F major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 319 | work | 1750 or earlier | chorale setting "Gott hat das Evangelium" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 320 | work | 1750 or earlier | chorale setting "Gott lebet noch" | F major | SATB | 3/4 | simple triple | F major | chorales-185; chorales-370 |  |
| 321 | work | 1750 or earlier | chorale setting "Gottlob, es geht nunmehr zum Ende" | B♭ major | SATB | 3/4 | simple triple | Bb major | chorales-185; chorales-370 |  |
| 322 | work | 1750 or earlier | chorale setting "Gott sei gelobet und gebenedeiet" | C major | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 323 | work | 1750 or earlier | chorale setting "Gott sei uns gnädig und barmherzig" | F♯ minor | SATB | 4/4 | simple quadruple | F# minor | chorales-185; chorales-370 |  |
| 325 | work | 1750 or earlier | chorale setting "Heilig, heilig, heilig" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 325 | work | 1750 or earlier | chorale setting "Sanctus, Sanctus Dominus Deus" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 326 | work | 1750 or earlier | chorale setting "Herr Gott, dich loben alle wir" | B♭ major | SATB | 3/4 | simple triple | Bb major | chorales-185; chorales-370 |  |
| 328 | work | 1750 or earlier | chorale setting "Herr Gott, dich loben wir" | A minor | SATB | 4/4 | simple quadruple | C major; E phrygian | chorales-185; chorales-370 |  |
| 329 | work | 1750 or earlier | chorale setting "Herr, ich denk an jene Zeit" | B♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-185; chorales-370 |  |
| 330 | work | 1750 or earlier | chorale setting "Herr, ich habe missgehandelt" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 331 | work | c. 1735 or earlier | chorale setting "Herr, ich habe missgehandelt" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 332 | work | 1750 or earlier | chorale setting "Herr Jesu Christ, dich zu uns wend" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 333 | work | 1750 or earlier | chorale setting "Herr Jesu Christ, du hast bereit'" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 334 | work | c. 1735 or earlier | chorale setting "Herr Jesu Christ, ich schrei zu dir" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 334 | work | c. 1735 or earlier | chorale setting "Herr Jesu Christ, du höchstes Gut" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 335 | work | c. 1735 or earlier | chorale setting "Herr Jesu Christ, meins Lebens Licht" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 335 | work | c. 1735 or earlier | chorale setting "O Jesu, du mein Bräutigam" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 336 | work | 1750 or earlier | chorale setting "Herr Jesu Christ, wahr' Mensch und Gott" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 337 | work | 1750 or earlier | chorale setting "Herr, nun lass in Friede" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 338 | work | 1750 or earlier | chorale setting "Herr, straf mich nicht in deinem Zorn, das bitt" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 339 | work | 1750 or earlier | chorale setting "Wer in dem Schutz des Höchsten ist" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 339 | work | 1750 or earlier | chorale setting "Herr, wie du willt, so schicks mit mir" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 340 | work | c. 1735 or earlier | chorale setting "Herzlich lieb hab ich dich, o Herr" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 341 | work | 1750 or earlier | chorale setting "Heut ist, o Mensch, ein großer Trauertag" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 342 | work | 1750 or earlier | chorale setting "Heut triumphieret Gottes Sohn" | A minor | SATB | 3/4 | simple triple | A minor | chorales-185; chorales-370 |  |
| 343 | work | 1750 or earlier | chorale setting "Hilf, Gott, dass mirs gelinge" | G Dorian | SATB | 3/4 | simple triple | D minor; G dorian | chorales-185; chorales-370 |  |
| 344 | work | 1750 or earlier | chorale setting "Hilf, Herr Jesu, lass gelingen" | G Dorian | SATB | 3/4 | simple triple | D minor; G dorian | chorales-185; chorales-370 |  |
| 345 | work | c. 1735 or earlier | chorale setting "Ich bin ja, Herr, in deiner Macht" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 346 | work | 1750 or earlier | chorale setting "Ich dank dir, Gott, für deine Wohltat" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 347 | work | 1750 or earlier | chorale setting "Ich dank dir, lieber Herre" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 348 | work | c. 1735 or earlier | chorale setting "Ich dank dir, lieber Herre" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 |  |
| 349 | work | 1750 or earlier | chorale setting "Ich dank dir schon durch deinen Sohn" | F major | SATB | 3/4 | simple triple | F major | chorales-185; chorales-370 |  |
| 350 | work | 1750 or earlier | chorale setting "Ich danke dir, Herr Gott, in deinem Throne" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 351 | work | 1750 or earlier | chorale setting "Ich hab mein Sach Gott heimgestellt" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 366 | work | 1750 or earlier | chorale setting "Ihr Gestirn, ihr hohlen Lüfte" | D minor | SATB | 3/4 | simple triple | D minor | chorales-185; chorales-370 |  |
| 367 | work | 1750 or earlier | chorale setting "In allen meinen Taten" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 368 | work | 1750 or earlier | chorale setting "In dulci jubilo" | F major | SATB | 3/4 | simple triple | F major | chorales-185; chorales-370 |  |
| 352 | work | 1750 or earlier | chorale setting "Jesu, der du meine Seele" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 | 1245 |
| 353 | work | c. 1735 or earlier | chorale setting "Jesu, der du meine Seele" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 354 | work | c. 1735 or earlier | chorale setting "Jesu, der du meine Seele" | B♭ Dorian | SATB | 4/4 | simple quadruple | Bb dorian; F minor | chorales-185; chorales-370 |  |
| 355 | work | 1750 or earlier | chorale setting "Jesu, der du selbsten wohl" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 356 | work | 1750 or earlier | chorale setting "Jesu, du mein liebstes Leben" | G minor | SATB | 3/4 | simple triple | G minor | chorales-185; chorales-370 |  |
| 357 | work | 1750 or earlier | chorale setting "Jesu, Jesu, du bist mein" | C Dorian | SATB | 4/4 | simple quadruple | C dorian; G minor | chorales-185; chorales-370 |  |
| 358 | work | c. 1735 or earlier | chorale setting "Jesu, meine Freude" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-185; chorales-370 |  |
| 360 | work | c. 1735 or earlier | chorale setting "Jesu, meiner Seelen Wonne" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 |  |
| 359 | work | 1750 or earlier | chorale setting "Jesu, meiner Seelen Wonne" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 361 | work | c. 1735 or earlier | chorale setting "Jesu, meines Herzens Freud" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 | 1242 |
| 362 | work | c. 1735 or earlier | chorale setting "Jesu, nun sei gepreiset" | B♭ major | SATB | 3/4; 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 | 1248 |
| 364 | work | 1750 or earlier | chorale setting "Jesus Christus, unser Heiland, der den Tod überwand" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 363 | work | 1750 or earlier | chorale setting "Jesus Christus, unser Heiland, der von uns den Gottes Zorn wandt" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 365 | work | 1750 or earlier | chorale setting "Jesus, meine Zuversicht" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 369 | work | 1750 or earlier | chorale setting "Keinen hat Gott verlassen" | E minor | SATB | 4/4 | simple quadruple | E minor; G major | chorales-185; chorales-370 |  |
| 370 | work | 1750 or earlier | chorale setting "Komm, Gott Schöpfer, Heiliger Geist" | C major | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 371 | work | 1750 or earlier | chorale setting "Kyrie, Gott Vater in Ewigkeit" | A minor | SATB | 4/4 | simple quadruple | A minor; C major | chorales-185; chorales-370 |  |
| 372 | work | 1750 or earlier | chorale setting "Lass, o Herr, dein Ohr sich neigen" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 373 | work | 1750 or earlier | chorale setting "Liebster Jesu, wir sind hier" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 374 | work | 1750 or earlier | chorale setting "Lobet den Herren, denn er ist sehr" | G Dorian | SATB | 4/4 | simple quadruple | D minor | chorales-185; chorales-370 |  |
| 375 | work | c. 1735 or earlier | chorale setting "Lobt Gott, ihr Christen, allzugleich" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 376 | work | 1750 or earlier | chorale setting "Lobt Gott, ihr Christen allzugleich" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 377 | work | 1750 or earlier | chorale setting "Machs mit mir, Gott, nach deiner Güt" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 378 | work | 1750 or earlier | chorale setting "Mein Augen schließ ich jetzt" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 379 | work | 1750 or earlier | chorale setting "Meinen Jesum lass ich nicht, Jesus" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 380 | work | c. 1735 or earlier | chorale setting "Meinen Jesum lass ich nicht, weil" | E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-185; chorales-370 |  |
| 324 | work | 1750 or earlier | chorale setting "Meine Seele erhebet den Herren" | E minor | SATB | 4/4 | simple quadruple | E minor; G major | chorales-185; chorales-370 |  |
| 381 | work | 1750 or earlier | chorale setting "Meines Lebens letzte Zeit" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 382 | work | c. 1735 or earlier | chorale setting "Mit Fried und Freud ich fahr dahin" | G Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 383 | work | 1750 or earlier | chorale setting "Mitten wir im Leben sind" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 384 | work | 1750 or earlier | chorale setting "Nicht so traurig, nicht so sehr" | C minor | SATB | 4/4 | simple quadruple | C minor | chorales-185; chorales-370 |  |
| 385 | work | c. 1735 or earlier | chorale setting "Nun bitten wir den Heiligen Geist" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 386 | work | c. 1735 or earlier | chorale setting "Nun danket alle Gott" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 | 1317 |
| 387 | work | 1750 or earlier | chorale setting "Nun freut euch, Gottes Kinder all" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 388 | work | 1750 or earlier | chorale setting "Nun freut euch, lieben Christen gmein" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 389 | work | c. 1735 or earlier | chorale setting "Nun lob, mein Seel, den Herren" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 390 | work | c. 1735 or earlier | chorale setting "Nun lob, mein Seel, den Herren" | C major | SATB | 3/4 | simple triple | C major | chorales-185; chorales-370 |  |
| 391 | work | 1750 or earlier | chorale setting "Nun preiset alle Gottes Barmherzigkeit" | G major | SATB | 3/4 | simple triple | G major | chorales-185; chorales-370 |  |
| 392 | work | 1734–1750 | chorale setting "Nun ruhen alle Wälder" | B♭ major | SATB | 4/4 | simple quadruple | Bb major | chorales-185; chorales-370 |  |
| 396 | work | 1750 or earlier | chorale setting "Nun sich der Tag geendet hat" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 397 | work | c. 1735 or earlier | chorale setting "O Ewigkeit, du Donnerwort" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 398 | work | c. 1728–1729 | chorale setting "O Gott, du frommer Gott" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 399 | work | 1750 or earlier | chorale setting "O Gott, du frommer Gott" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 400 | work | 1750 or earlier | chorale setting "O Herzensangst" | E♭ major | SATB | 3/4 | simple triple | Eb major | chorales-185; chorales-370 |  |
| 401 | work | 1750 or earlier | chorale setting "O Lamm Gottes, unschuldig" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 402 | work | 1750 or earlier | chorale setting "O Mensch, bewein dein Sünde groß" | E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-185; chorales-370 |  |
| 403 | work | 1750 or earlier | chorale setting "O Mensch, schau Jesum Christum an" | G Dorian | SATB | 3/4 | simple triple | D minor; G dorian | chorales-185; chorales-370 |  |
| 404 | work | 1750 or earlier | chorale setting "O Traurigkeit, o Herzeleid" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 404 | work | 1750 or earlier | chorale setting "O Traurigkeit, o Herzeleid" | F minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 393 | work | c. 1735 or earlier | chorale setting "O Welt, sieh hier dein Leben" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 394 | work | c. 1735 or earlier | chorale setting "O Welt, sieh hier dein Leben" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 395 | work | 1724–1750 | chorale setting "O Welt, sieh hier dein Leben" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 405 | work | 1750 or earlier | chorale setting "O wie selig seid ihr doch, ihr Frommen" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-185; chorales-370 |  |
| 406 | work | 1750 or earlier | chorale setting "O wie selig seid ihr doch, ihr Frommen" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-185; chorales-370 |  |
| 407 | work | 1750 or earlier | chorale setting "O wir armen Sünder" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 408 | work | 1750 or earlier | chorale setting "Schaut, ihr Sünder" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 409 | work | 1750 or earlier | chorale setting "Seelenbräutigam" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 410 | work | 1750 or earlier | chorale setting "Sei gegrüßet, Jesu gütig" | G minor | SATB | 4/4 | simple quadruple | G minor | chorales-185; chorales-370 |  |
| 411 | work | 1750 or earlier | chorale setting "Singt dem Herrn ein neues Lied" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 412 | work | 1750 or earlier | chorale setting "So gibst du nun, mein Jesu, gute Nacht" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 413 | work | 1750 or earlier | chorale setting "Sollt ich meinem Gott nicht singen" | D minor | SATB | 3/4 | simple triple | D minor; F major | chorales-185; chorales-370 |  |
| 414 | work | 1750 or earlier | chorale setting "Uns ist ein Kindlein heut geborn" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 415 | work | 1750 or earlier | chorale setting "Valet will ich dir geben" | D major | SATB | 4/4 | simple quadruple | D major | chorales-185; chorales-370 |  |
| 416 | work | 1724-04-07 | chorale setting "Vater unser im Himmelreich" | D minor | SATB | 4/4 | simple quadruple | D minor | chorales-185 |  |
| 417 | work | c. 1735 or earlier | chorale setting "Von Gott will ich nicht lassen" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 |  |
| 418 | work | 1750 or earlier | chorale setting "Von Gott will ich nicht lassen" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 419 | work | 1726–1761 (CPE) | chorale setting "Helft mir Gotts Güte preisen" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 419 | work | 1726–1761 (CPE) | chorale setting "Von Gott will ich nicht lassen" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 257 | work | c. 1735 or earlier | chorale setting "Wär Gott nicht mit uns diese Zeit" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 420 | work | 1750 or earlier | chorale setting "Warum betrübst du dich, mein Herz" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 421 | work | c. 1735 or earlier | chorale setting "Warum betrübst du dich, mein Herz" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 422 | work | c. 1735 or earlier | chorale setting "Warum sollt ich mich denn grämen" | G Mixolydian | SATB | 4/4 | simple quadruple | C major; G mixolydian | chorales-185; chorales-370 |  |
| 423 | work | 1750 or earlier | chorale setting "Was betrübst du dich, mein Herze" | G Dorian | SATB | 4/4 | simple quadruple | D minor; G dorian | chorales-185; chorales-370 |  |
| 424 | work | 1750 or earlier | chorale setting "Was bist du doch, o Seele, so betrübet" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 425 | work | 1750 or earlier | chorale setting "Was willst du dich, o meine Seele, kränken" | A minor | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 426 | work | 1750 or earlier | chorale setting "Weltlich Ehr und zeitlich Gut" | C major | SATB | 4/4 | simple quadruple | C major | chorales-185; chorales-370 |  |
| 427 | work | 1750 or earlier | chorale setting "Wenn ich in Angst und Not" | E♭ major | SATB | 4/4 | simple quadruple | Eb major | chorales-185; chorales-370 |  |
| 428 | work | 1750 or earlier | chorale setting "Wenn mein Stündlein verhanden ist" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 429 | work | c. 1735 or earlier | chorale setting "Wenn mein Stündlein verhanden ist" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 430 | work | c. 1735 or earlier | chorale setting "Wenn mein Stündlein verhanden ist" | A major | SATB | 4/4 | simple quadruple | A major | chorales-185; chorales-370 |  |
| 431 | work | 1750 or earlier | chorale setting "Wenn wir in höchsten Nöten sein" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 432 | work | 1750 or earlier | chorale setting "Wenn wir in höchsten Nöten sein" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 433 | work | 1750 or earlier | chorale setting "Wer Gott vertraut, hat wohl gebaut" | G major | SATB | 4/4 | simple quadruple | G major | chorales-185; chorales-370 |  |
| 434 | work | c. 1735 or earlier | chorale setting "Wer weiß, wie nahe mir mein Ende" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 434 | work | c. 1735 or earlier | chorale setting "Wer nur den lieben Gott lässt walten" | A minor | SATB | 4/4 | simple quadruple | A minor | chorales-185; chorales-370 |  |
| 435 | work | 1750 or earlier | chorale setting "Wie bist du, Seele, in mir so gar betrübt" | E minor | SATB | 4/4 | simple quadruple | E minor | chorales-185; chorales-370 |  |
| 436 | work | c. 1735 or earlier | chorale setting "Wie schön leuchtet der Morgenstern" | E major | SATB | 4/4 | simple quadruple | E major | chorales-185; chorales-370 |  |
| 437 | work | 1750 or earlier | chorale setting "Wir glauben all an einen Gott" | D Dorian | SATB | 4/4 | simple quadruple | A minor; D dorian | chorales-185; chorales-370 |  |
| 258 | work | 1750 or earlier | chorale setting "Wo Gott der Herr nicht bei uns hält" | B minor | SATB | 4/4 | simple quadruple | B minor | chorales-185; chorales-370 |  |
| 438 | work | 1750 or earlier | chorale setting "Wo Gott zum Haus nicht gibt sein Gunst" | F major | SATB | 4/4 | simple quadruple | F major | chorales-185; chorales-370 |  |
| 500a | work | 1726-04-19 | chorale setting "So gehst du nun, mein Jesu, hin" (in Bach's Leipzig versions of St Mark Passion attributed to Keiser) |  | SATB Str Bc |  |  |  |  |  |
| 1084 | work | 1726-04-19 | chorale setting "O hilf Christe, Gottes Sohn" (in Bach's Leipzig versions of St Mark Passion attributed to Keiser) |  | SATB Str Bc |  |  |  |  |  |
| 1089 | work |  | chorale setting "Da Jesus an dem Kreuze stund" |  | SATB |  |  |  |  |  |
| 1122 | work | c. 1735 or earlier | chorale setting "Denket doch, ihr Menschenkinder" | F major | SATB |  |  |  |  |  |
| 1123 | work | c. 1735 or earlier | chorale setting "Wo Gott zum Haus gibt nicht sein Gunst" | G major | SATB |  |  |  |  |  |
| 1124 | work | c. 1735 or earlier | chorale setting "Ich ruf zu dir, Herr Jesu Christ" | E minor | SATB |  |  |  |  |  |
| 1125 | work | c. 1735 or earlier | chorale setting "O Gott, du frommer Gott" | D major | SATB |  |  |  |  |  |
| 1126 | work |  | chorale setting "Lobet Gott, unsern Herren" |  | SATB |  |  |  |  |  |

## 6. Songs, Arias and Quodlibet (see also: List of songs and arias of Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 439 | work | 1735–1736 or earlier | song "Ach, dass nicht die letzte Stunde" (Schemelli #831; tune #56) |  | V Bc |  |  |  |  |  |
| 440 | work | 1735–1736 or earlier | song "Auf, auf! die rechte Zeit ist hier" (Schemelli #171; tune #11) |  | V Bc |  |  |  |  |  |
| 441 | work | c. 1735 or earlier | chorale setting "Auf, auf, mein Herz, mit Freuden" | F major | SATB |  |  |  |  |  |
| 441 | work | 1735–1736 or earlier | song "Auf, auf, mein Herz, mit Freuden" (Schemelli #320; tune #27) | F major | V Bc |  |  |  |  |  |
| 442 | work | 1735–1736 or earlier | song "Beglückter Stand getreuer Seelen" (Schemelli #570; tune #39) |  | V Bc |  |  |  |  |  |
| 443 | work | 1735–1736 or earlier | song "Beschränkt, ihr Weisen dieser Welt" (Schemelli #689; tune #47) |  | V Bc |  |  |  |  |  |
| 444 | work | 1735–1736 or earlier | song "Brich entzwei, mein armes Herze" (Schemelli #303; tune #24) |  | V Bc |  |  |  |  |  |
| 445 | work | 1735–1736 or earlier | song "Brunnquell aller Güter" (Schemelli #335; tune #29) |  | V Bc |  |  |  |  |  |
| 446 | work | 1735–1736 or earlier | song "Der lieben Sonnen Licht und Pracht" (Schemelli #39; tune #2) |  | V Bc |  |  |  |  |  |
| 447 | work | 1735–1736 or earlier | song "Der Tag ist hin, die Sonne gehet nieder" (Schemelli #40; tune #3) |  | V Bc |  |  |  |  |  |
| 448 | work | 1735–1736 or earlier | song "Der Tag mit seinem Lichte" (Schemelli #43; tune #4) |  | V Bc |  |  |  |  |  |
| 449 | work | 1735–1736 or earlier | song "Dich bet ich an, mein höchster Gott" (Schemelli #396; tune #31) |  | V Bc |  |  |  |  |  |
| 450 | work | 1735–1736 or earlier | song "Die bittre Leidenszeit beginnet abermal" (Schemelli #258; tune #17) |  | V Bc |  |  |  |  |  |
| 451 | work | 1735–1736 or earlier | song "Die güldne Sonne" (Schemelli #13; tune #1) |  | V Bc |  |  |  |  |  |
| 452 | work | 1735–1736 or earlier | song "Dir, dir, Jehova, will ich singen" (Schemelli #397; tune #32) |  | V Bc |  |  |  |  |  |
| 453 | work | 1735–1736 or earlier | song "Eins ist not! ach Herr, dies Eine" (Schemelli #112; tune #7) |  | V Bc |  |  |  |  |  |
| 454 | work | 1735–1736 or earlier | song "Ermuntre dich, mein schwacher Geist" (Schemelli #187; tune #12) |  | V Bc |  |  |  |  |  |
| 455 | work | 1735–1736 or earlier | song "Erwürgtes Lamm, das die verwahrten Siegel" (Schemelli #580; tune #43) |  | V Bc |  |  |  |  |  |
| 456 | work | 1735–1736 or earlier | song "Es glänzet der Christen inwendiges Leben" (Schemelli #572; tune #40) |  | V Bc |  |  |  |  |  |
| 457 | work | 1735–1736 or earlier | song "Es ist nun aus mit meinem Leben" (Schemelli #847; tune #57) |  | V Bc |  |  |  |  |  |
| 458 | work | 1735–1736 or earlier | song "Es ist vollbracht! Vergiss ja nicht dies Wort" (Schemelli #306; tune #25) |  | V Bc |  |  |  |  |  |
| 459 | work | 1735–1736 or earlier | song "Es kostet viel, ein Christ zu sein" (Schemelli #522; tune #38) |  | V Bc |  |  |  |  |  |
| 460 | work | 1735–1736 or earlier | song "Gib dich zufrieden und sei stille" (Schemelli #647; tune #45) |  | V Bc |  |  |  |  |  |
| 461 | work | 1735–1736 or earlier | song "Gott lebet noch" (Schemelli #488; tune #37) |  | V Bc |  |  |  |  |  |
| 462 | work | 1735–1736 or earlier | song "Gott wie groß ist deine Güte" (Schemelli #360; tune #30) |  | V Bc |  |  |  |  |  |
| 463 | work | 1735–1736 or earlier | song "Herr, nicht schicke deine Rache" (Schemelli #78; tune #5) |  | V Bc |  |  |  |  |  |
| 464 | work | 1735–1736 or earlier | song "Ich bin ja, Herr, in deiner Macht" (Schemelli #861; tune #58) |  | V Bc |  |  |  |  |  |
| 465 | work | 1735–1736 or earlier | song "Ich freue mich in dir" (Schemelli #194; tune #13) |  | V Bc |  |  |  |  |  |
| 466 | work | 1735–1736 or earlier | song "Ich halte treulich still" (Schemelli #657; tune #46) |  | V Bc |  |  |  |  |  |
| 467 | work | 1735–1736 or earlier | song "Ich lass dich nicht" (Schemelli #734; tune #51) |  | V Bc |  |  |  |  |  |
| 468 | work | 1735–1736 or earlier | song "Ich liebe Jesum alle Stund" (Schemelli #737; tune #52) |  | V Bc |  |  |  |  |  |
| 469 | work | 1735–1736 or earlier | song "Ich steh an deiner Krippen hier" (Schemelli #195; tune #14) |  | V Bc |  |  |  |  |  |
| 476 | work | 1735–1736 or earlier | song "Ihr Gestirn, ihr hohlen Lüfte" (Schemelli #197; tune #15) |  | V Bc |  |  |  |  |  |
| 471 | work | 1735–1736 or earlier | song "Jesu, deine Liebeswunden" (Schemelli #139; tune #10) |  | V Bc |  |  |  |  |  |
| 470 | work | 1735–1736 or earlier | song "Jesu, Jesu, du bist mein" (Schemelli #741; tune #53) |  | V Bc |  |  |  |  |  |
| 472 | work | 1735–1736 or earlier | song "Jesu, meines Glaubens Zier" (Schemelli #119; tune #8) |  | V Bc |  |  |  |  |  |
| 473 | work | 1735–1736 or earlier | song "Jesu, meines Herzens Freud" (Schemelli #696; tune #48) |  | V Bc |  |  |  |  |  |
| 474 | work | 1735–1736 or earlier | song "Jesus ist das schönste Licht" (Schemelli #463; tune #33) |  | V Bc |  |  |  |  |  |
| 475 | work | 1735–1736 or earlier | song "Jesus, unser Trost und Leben" (Schemelli #333; tune #28) |  | V Bc |  |  |  |  |  |
| 477 | work | 1735–1736 or earlier | song "Kein Stündlein geht dahin" (Schemelli #869; tune #60) |  | V Bc |  |  |  |  |  |
| 478 | work | 1735–1736 or earlier | song "Komm, süßer Tod" (Schemelli #868; tune #59) |  | V Bc |  |  |  |  | 1267 |
| 479 | work | 1735–1736 or earlier | song "Kommt, Seelen, dieser Tag" (Schemelli #936; tune #67) |  | V Bc |  |  |  |  |  |
| 480 | work | 1735–1736 or earlier | song "Kommt wieder aus der finstern Gruft" (Schemelli #938; tune #68) |  | V Bc |  |  |  |  |  |
| 481 | work | 1735–1736 or earlier | song "Lasset uns mit Jesu ziehen" (Schemelli #281; tune #18) |  | V Bc |  |  |  |  |  |
| 482 | work | 1735–1736 or earlier | song "Liebes Herz, bedenke doch" (Schemelli #467; tune #34) |  | V Bc |  |  |  |  |  |
| 483 | work | 1735–1736 or earlier | song "Liebster Gott, wann werd ich sterben" (Schemelli #873; tune #61) | E♭ major | V Bc |  |  |  |  |  |
| 484 | work | 1735–1736 or earlier | song "Liebster Herr Jesu, wo bleibst du so lange" (Schemelli #874; tune #62) |  | V Bc |  |  |  |  |  |
| 485 | work | 1735–1736 or earlier | song "Liebster Immanuel, Herzog der Frommen" (Schemelli #761; tune #54) |  | V Bc |  |  |  |  |  |
| 488 | work | 1735–1736 or earlier | song "Meines Lebens letzte Zeit" (Schemelli #881; tune #63) |  | V Bc |  |  |  |  |  |
| 486 | work | 1735–1736 or earlier | song "Mein Jesu, dem die Seraphinen" (Schemelli #121; tune #9) |  | V Bc |  |  |  |  |  |
| 487 | work | 1735–1736 or earlier | song "Mein Jesu! was vor Seelenweh" (Schemelli #283; tune #19) |  | V Bc |  |  |  |  |  |
| 489 | work | 1735–1736 or earlier | song "Nicht so traurig, nicht so sehr" (Schemelli #574; tune #41) |  | V Bc |  |  |  |  |  |
| 490 | work | 1735–1736 or earlier | song "Nur mein Jesus ist mein Leben" (Schemelli #700; tune #49) |  | V Bc |  |  |  |  |  |
| 491 | work | 1735–1736 or earlier | song "O du Liebe meiner Liebe" (Schemelli #284; tune #20) |  | V Bc |  |  |  |  |  |
| 492 | work | 1735–1736 or earlier | song "O finstre Nacht, wenn wirst du doch vergehen" (Schemelli #891; tune #64) |  | V Bc |  |  |  |  |  |
| 493 | work | 1735–1736 or earlier | song "O Jesulein süß, o Jesulein mild" (Schemelli #203; tune #16) |  | V Bc |  |  |  |  |  |
| 494 | work | 1735–1736 or earlier | song "O liebe Seele, zieh die Sinnen" (Schemelli #575; tune #42) |  | V Bc |  |  |  |  |  |
| 495 | work | 1735–1736 or earlier | song "O wie selig seid ihr doch, ihr Frommen" (Schemelli #894; tune #65) |  | V Bc |  |  |  |  |  |
| 496 | work | 1735–1736 or earlier | song "Seelenbräutigam" (Schemelli #472; tune #35) |  | V Bc |  |  |  |  |  |
| 497 | work | 1735–1736 or earlier | song "Seelenweide" (Schemelli #710; tune #50) |  | V Bc |  |  |  |  |  |
| 499 | work | 1735–1736 or earlier | song "Sei gegrüßet, Jesu gütig" (Schemelli #293; tune #22) |  | V Bc |  |  |  |  |  |
| 498 | work | 1735–1736 or earlier | song "Selig, wer an Jesum denkt" (Schemelli #292; tune #21) |  | V Bc |  |  |  |  |  |
| 500 | work | 1735–1736 or earlier | song "So gehst du nun, mein Jesu hin" (Schemelli #296; tune #23) |  | V Bc |  |  |  |  |  |
| 501 | work | 1735–1736 or earlier | song "So gibst du nun, mein Jesu, gute Nacht" (Schemelli #315; tune #26) |  | V Bc |  |  |  |  |  |
| 502 | work | 1735–1736 or earlier | song "So wünsch ich mir zu guter Letzt" (Schemelli #901; tune #66) |  | V Bc |  |  |  |  |  |
| 503 | work | 1735–1736 or earlier | song "Steh ich bei meinem Gott" (Schemelli #945; tune #69) |  | V Bc |  |  |  |  |  |
| 504 | work | 1735–1736 or earlier | song "Vergiss mein nicht, dass ich dein nicht vergesse" (Schemelli #475; tune #36) |  | V Bc |  |  |  |  |  |
| 505 | work | 1735–1736 or earlier | song "Vergiss mein nicht, ..., Mein allerliebster Gott" (Schemelli #627; tune #44) |  | V Bc |  |  |  |  |  |
| 506 | work | 1735–1736 or earlier | song "Was bist du doch, o Seele, so betrübt" (Schemelli #779; tune #55) | A minor | V Bc |  |  |  |  |  |
| 507 | work | 1735–1736 or earlier | song "Wo ist mein Schäflein, das ich liebe" (Schemelli #108; tune #6) |  | V Bc |  |  |  |  |  |
| 508 | work | 1718-11-16 (GHS) after 1733–1734 (AMB) | Notebook A. M. Bach (1725) No. 25: aria "Bist du bei mir" | E♭ major | V Bc |  |  |  |  | 100, 124 |
| 509 | work | 1725–1733 (AMB) | Notebook A. M. Bach (1725) No. 41: aria "Gedenke doch, mein Geist, zurücke" |  | V Bc |  |  |  |  | 113, 133 |
| 510 | work | 1725–1733 | Notebook A. M. Bach (1725) No. 12: song "Gib dich zufrieden und sei stille" | F major | V Bc |  |  |  |  |  |
| 511 | work | 1725–1733 | Notebook A. M. Bach (1725) No. 13a: song "Gib dich zufrieden und sei stille" | G minor | V Bc |  |  |  |  |  |
| 512 | work | 1725–1733 | Notebook A. M. Bach (1725) No. 13b: song "Gib dich zufrieden und sei stille" | E minor | V Bc |  |  |  |  |  |
| 513 | work | 1725–1733 (AMB) | Notebook A. M. Bach (1725) No. 42: song "O Ewigkeit, du Donnerwort" |  | V Bc |  |  |  |  |  |
| 514 | work | 1725–1733 (AMB) | Notebook A. M. Bach (1725) No. 35: song "Schaffs mit mir, Gott" |  | V Bc |  |  |  |  | 81, 109 |
| 515 | work | after 1733–1734 | Notebook A. M. Bach (1725) No. 20a: aria "So oft ich meine Tobackspfeife" | D minor | V Bc |  |  |  |  | 94, 139 |
| 515a | work | after 1733–1734 | Notebook A. M. Bach (1725) No. 20b: aria "So oft ich meine Tobackspfeife" | G minor | V Bc |  |  |  |  | 94, 139 |
| 516 | work | after 1733–1734 (AMB) | Notebook A. M. Bach (1725) No. 33: aria "Warum betrübst du dich" |  | V Bc |  |  |  |  | 107, 129 |
| 517 | work | after 1733–1734 (AMB) | Notebook A. M. Bach (1725) No. 40: song "Wie wohl ist mir, o Freund der Seelen" |  | V Bc |  |  |  |  | 112, 132 |
| 518 | work | after 1725 | Notebook A. M. Bach (1725) No. 37: aria "Willst du dein Herz mir schenken" a.k.a. "Aria di G(i)ovannini" |  | V Bc |  |  |  |  | 82, 111 |
| 519 | work | c.1736? | Five Hymns from SBB Bach P 802 No. 1: "Hier lieg ich nun, o Vater aller Gnaden" |  | V Bc |  |  |  |  |  |
| 520 | work | c.1736? | Five Hymns from SBB Bach P 802 No. 2: "Das walt mein Gott, Gott Vater, Sohn und heilger Geist" |  | V Bc |  |  |  |  |  |
| 521 | work | c.1736? | Five Hymns from SBB Bach P 802 No. 3: "Gott, mein Herz dir Dank zusendet" |  | V |  |  |  |  |  |
| 522 | work | c.1736? | Five Hymns from SBB Bach P 802 No. 4: "Meine Seele, lass es gehen, wie es in der Welt jetzt geht" |  | V |  |  |  |  |  |
| 523 | work | c.1736? | Five Hymns from SBB Bach P 802 No. 5: "Ich gnüge mich an meinem Stande" |  | V |  |  |  |  |  |
| 524 | work | 1707 – July 1708 | Quodlibet (incomplete; wedding?) |  | SATB (SBBB) Bc |  |  |  |  |  |

## 7. Works for organ (see also: List of organ compositions by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 525 | work | 1727–1731 | Trio Sonata No. 1/6 | E♭ major | Organ |  |  |  |  | 204, 205, 206, 1667, 1668, 1669 |
| 526 | work | 1727–1731 | Trio Sonata No. 2/6 | C minor | Organ |  |  |  |  | 207, 208, 209, 1670 |
| 527 | work | 1727–1731 | Trio Sonata No. 3/6 (+e. v. for /1) | D minor | Organ |  |  |  |  | 210, 211, 212, 1671, 1672, 1673 |
| 528 | work | 1727–1731 | Trio Sonata No. 4/6 (+e. v. for /2, /3) | E minor | Organ |  |  |  |  | 213, 214, 215, 1674, 1675, 1676 |
| 529 | work | 1727–1731 | Trio Sonata No. 5/6 (+e. v. for /2) | C major | Organ |  |  |  |  | 216, 217, 218, 1677, 1678, 1679 |
| 530 | work | 1727–1731 | Trio Sonata No. 6/6 | G major | Organ |  |  |  |  | 219, 220, 221, 1680, 1681, 1682 |
| 531 | work | c. 1703–1706 | Prelude and Fugue | C major | Organ |  |  |  |  | 222, 223, 1485 |
| 532.2 | work | c. 1708–1712 | Prelude and Fugue | D major | Organ |  |  |  |  | 224, 225, 1487 |
| 532.1 | work |  | Fugue (early version) | D major | Organ |  |  |  |  | 224, 225, 1487 |
| 533 | work | c.1704 | Prelude and Fugue ("Cathedral") | E minor | Organ |  |  |  |  | 226, 227, 1491 |
| 533a | work |  | Prelude and Fugue | E minor | Keyboard |  |  |  |  | 226, 227, 1491 |
| 535 | work | after 1717 | Prelude and Fugue | G minor | Organ |  |  |  |  | 230, 231 |
| 535a | work | c.1702–1704 | Prelude and Fugue (incomplete) | G minor | Organ |  |  |  |  | 230, 231 |
| 536 | work | 1708–1717 | Prelude and Fugue | A major | Organ |  |  |  |  | 232, 233, 1478 |
| 537 | work | 1729–1750 | Fantasia and Fugue | C minor | Organ |  |  |  |  | 234, 235, 1118 |
| 538 | work | 1712–1717 | Toccata and Fugue ("Dorian") | D minor | Organ |  |  |  |  | 236, 237, 1644, 1645 |
| 539 | work | 1724–1750? | Prelude and Fugue | D minor | Organ |  |  |  |  | 238, 239 |
| 540 | work | c.1712–1717? | Toccata and Fugue | F major | Organ |  |  |  |  | 240, 241, 1650 |
| 541 528/3 | movement | c.1712–1717? | Toccata and Fugue (Trio BWV 528/3 e. v. as possible middle movement) | G major | Organ |  |  |  |  | 242, 243, 1492 |
| 542 | work | c.1714–1720? | Fantasia and Fugue ("Great"; independent compositions?; fugue also in F minor) | G minor | Organ |  |  |  |  | 244, 245, 1123, 1124, 1125 |
| 543 | work | after c.1730 | Prelude and Fugue | A minor | Organ |  |  |  |  | 246, 247, 1479 |
| 543/1a | movement | bef. c.1725 | Prelude | A minor | Organ |  |  |  |  | 246, 247, 1479 |
| 544 | work | 1727–1731 (JSB) | Prelude and Fugue | B minor | Organ |  |  |  |  | 248, 249, 1484 |
| 545 529/2 | movement | 1708–1717 after 1722 | Prelude and Fugue (middle movement BWV 529/2 e. v. removed after 1722) | C major | Organ |  |  |  |  | 250, 251 |
| 545a | work | 1708–1717 | Prelude and Fugue (early version) | C major | Organ |  |  |  |  | 250, 251 |
| 546 | work | 1708–1750 | Prelude and Fugue | C minor | Organ |  |  |  |  | 252, 253 |
| 547 | work | 1719–1750 | Prelude and Fugue | C major | Organ |  |  |  |  | 254, 255 |
| 548 | work | 1727–1731 (JSB) | Prelude and Fugue ("Wedge") | E minor | Organ |  |  |  |  | 256, 257 |
| 549 | work | 1705–1750 | Prelude and Fugue | C minor | Organ |  |  |  |  | 258, 259, 1486 |
| 549a | work | bef. c.1703 | Prelude (or: Fantasia) and Fugue | D minor | Organ |  |  |  |  | 258, 259, 1486 |
| 550 | work | c.1708–1712 | Prelude and Fugue | G major | Organ |  |  |  |  | 260, 261, 1493 |
| 551 | work | c.1699 | Prelude and Fugue | A minor | Organ |  |  |  |  | 262 |
| 552 | work | 1739 | Prelude and Fugue ("St Anne") from Clavier-Übung III | E♭ major | Organ |  |  |  |  | 263, 264, 1488, 1489, 1490 |
| 562 | work | 1720–c.1748 | Fantasia and Fugue (unfinished fugue added c.1747–1748) | C minor | Organ |  |  |  |  | 282, 283, 1119 |
| 563 | work | c.1704 | Fantasia and Imitatio | C major | Organ |  |  |  |  | 284, 285 |
| 564 | work | 1708–1717 | Toccata, Adagio and Fugue | C major | Organ |  |  |  |  | 286, 287, 288, 1658, 1659, 1660 |
| 565 | work | c.1704? | Toccata and Fugue | D minor | Organ |  |  |  |  | 289, 1646, 1647 |
| 566 | work | 1703–1707 | Prelude and Fugue (earliest manuscripts: C major; /1 as Toccata in BGA) | E major / C major | Organ |  |  |  |  | 290, 291, 292, 293, 1649 |
| 569 | work | 1703–c.1704 | Prelude | A minor | Organ |  |  |  |  | 296 |
| 1121 | work | c.1708–1709 | Fantasia | C minor | Organ |  |  |  |  |  |
| 570 | work | c.1698–1704 | Fantasia | C major | Organ |  |  |  |  | 297 |
| 572 | work | 1708–c.1712 | Fantasia, a.k.a. Pièce d'Orgue (+reworked version) | G major | Organ |  |  |  |  | 301, 1128 |
| 573 | work | c.1723–1724 | Notebook A. M. Bach (1722) No. 6 Fantasia (incomplete?) | C major | Keyboard |  |  |  |  | 302 |
| 574 | work | after c.1708? | Fugue on a theme by Legrenzi | C minor | Organ |  |  |  |  | 303 |
| 574a | work | after c.1708? | Fugue on a theme by Legrenzi (variant) | C minor | Organ |  |  |  |  | 303 |
| 574b | work | c.1707–1713 or earlier | Fugue on a theme by Legrenzi (early version) | C minor | Organ |  |  |  |  | 303 |
| 575 | work | 1708–1717? | Fugue | C minor | Organ |  |  |  |  | 304 |
| 578 | work | c.1713 or earlier | Fugue ("Little") | G minor | Organ |  |  |  |  | 307, 1192 |
| 579 | work | c.1703–1707 | Fugue on a theme by Corelli | B minor | Organ |  |  |  |  | 308, 1187 |
| 582 | work | c.1709–1710 | Passacaglia (and Fugue) | C minor | Organ |  |  |  |  | 311, 1404 |
| 583 | work | c.1708–1717 | Trio | D minor | Organ |  |  |  |  | 312, 1361 |
| 585 | work | c.1726–1727 (JSB) | Trio | C minor | Organ |  |  |  |  | 314, 315, 1360 |
| 586 | work | bef. c.1740 | Trio | G major | Organ |  |  |  |  | 316 |
| 587 | work | c.1714? | Aria | F major | Organ |  |  |  |  | 143, 317 |
| 588 | work | c.1703–1707 | Canzona | D minor | Organ |  |  |  |  | 318, 1047, 1048 |
| 589 | work | bef. c.1742 | Alla breve | D major | Organ |  |  |  |  | 65, 319 |
| 590 | work | c.1723–1727 or later | Pastorella (/1 incomplete?) | F major | Organ |  |  |  |  | 320, 321, 322, 323, 1467 |
| 592 | work | c.1714–1717 | Concerto for solo organ | G major | Organ |  |  |  |  | 327, 328, 329, 1357, 1358, 1359 |
| 592a | work | c.1714–1717 | Concerto for solo harpsichord | G major | Keyboard |  |  |  |  | 327, 328, 329, 1357, 1358, 1359 |
| 593 | work | c.1714–1717 | Concerto for solo organ | A minor | Organ |  |  |  |  | 330, 331, 332, 1352, 1353 |
| 594 | work | c.1714–1717 | Concerto for solo organ | C major | Organ |  |  |  |  | 333, 334, 335 |
| 595 | work | c.1714–1717 | Concerto for solo organ | C major | Organ |  |  |  |  | 336 |
| 596 | work | c.1714–1717 | Concerto for solo organ (arrangement previously attributed to W. F. Bach) | D minor | Organ |  |  |  |  | 337, 338, 339, 340, 341, 1354, 1355, 1356 |
| 599 | work | c.1711–1713 | chorale setting "Nun komm, der Heiden Heiland" (Orgelbüchlein No. 1) | A minor | Organ |  |  |  |  | 1321 |
| 600 | work | c.1711–1713 | chorale setting "Gott durch deine Güte" (Orgelbüchlein No. 2) | F major | Organ |  |  |  |  | 1228 |
| 600 | work | c.1711–1713 | chorale setting "Gottes Sohn ist kommen" (Orgelbüchlein No. 2) | F major | Organ |  |  |  |  | 1228 |
| 601 | work | c.1708–1711 or earlier | chorale setting "Herr Christ, der ein'ge Gottes Sohn" (Orgelbüchlein No. 3; also in Neumeister Collection) | A major | Organ |  |  |  |  | 1235 |
| 601 | work | c.1708–1711 or earlier | chorale setting "Herr Gott, nun sei gepreiset" (Orgelbüchlein No. 3; also in Neumeister Collection) | A major | Organ |  |  |  |  | 1235 |
| 602 | work | c.1711–1713 | chorale setting "Lob sei dem allmächtigen Gott" (Orgelbüchlein No. 4) | D minor | Organ |  |  |  |  | 1273 |
| 603 | work | c.1711–1713 | chorale setting "Puer natus in Bethlehem" (Orgelbüchlein No. 5) | G minor | Organ |  |  |  |  | 1505 |
| 604 | work | c.1711–1713 | chorale setting "Gelobet seist du, Jesu Christ" (Orgelbüchlein No. 6) | G major | Organ |  |  |  |  | 1194 |
| 605 | work | c.1711–1713 | chorale setting "Der Tag, der ist so freudenreich" (Orgelbüchlein No. 7) | G major | Organ |  |  |  |  | 1077 |
| 606 | work | c.1708–1711 or earlier | chorale setting "Vom Himmel hoch, da komm ich her" (Orgelbüchlein No. 8) | D major | Organ |  |  |  |  | 1740 |
| 607 | work | c.1711–1713 | chorale setting "Vom Himmel kam der Engel Schar" (Orgelbüchlein No. 9) | G minor | Organ |  |  |  |  | 1741 |
| 608 | work | c.1711–1713 | chorale setting "In dulci jubilo" (Orgelbüchlein No. 10) | A major | Organ |  |  |  |  | 1238 |
| 609 | work | c.1711–1713 | chorale setting "Lobt Gott, ihr Christen allzugleich" (Orgelbüchlein No. 11) | G major | Organ |  |  |  |  |  |
| 610 | work | c.1711–1713 | chorale setting "Jesu, meine Freude" (Orgelbüchlein No. 12) | C minor | Organ |  |  |  |  |  |
| 611 | work | c.1714–1716 | chorale setting "Christum wir sollen loben schon" (Orgelbüchlein No. 13) | E minor | Organ |  |  |  |  |  |
| 612 | work | c.1711–1713 | chorale setting "Wir Christenleut" (Orgelbüchlein No. 14) | G minor | Organ |  |  |  |  |  |
| 613 | work | c.1740 | chorale setting "Helft mir Gotts Güte preisen" (Orgelbüchlein No. 15) | B minor | Organ |  |  |  |  |  |
| 614 | work | c.1711–1713 | chorale setting "Das alte Jahr vergangen ist" (Orgelbüchlein No. 16) | A minor | Organ |  |  |  |  | 1076 |
| 615 | work | c.1708–1711 | chorale setting "In dir ist Freude" (Orgelbüchlein No. 17) | G major | Organ |  |  |  |  |  |
| 616 | work | c.1714–1716 | chorale setting "Mit Fried und Freud ich fahr dahin" (Orgelbüchlein No. 18) | D minor | Organ |  |  |  |  |  |
| 617 | work | c.1714–1716 | chorale setting "Herr Gott, nun schleuß den Himmel auf" (Orgelbüchlein No. 19) | A minor | Organ |  |  |  |  |  |
| 618 | work | c.1714–1716 | chorale setting "O Lamm Gottes, unschuldig" (Orgelbüchlein No. 20) | F major | Organ |  |  |  |  | 1325 |
| 619 | work | c.1714–1716 | chorale setting "Christe, du Lamm Gottes" (Orgelbüchlein No. 21) | F major | Organ |  |  |  |  | 1054 |
| 620 | work | c.1726 | chorale setting "Christus, der uns selig macht" (Orgelbüchlein No. 22) | A minor | Organ |  |  |  |  |  |
| 620a | work | c.1714–1716 | chorale setting "Christus, der uns selig macht" (Orgelbüchlein No. 22, e. v.) | A minor | Organ |  |  |  |  |  |
| 621 | work | c.1711–1713 | chorale setting "Da Jesus an dem Kreuze stund" (Orgelbüchlein No. 23) | A minor | Organ |  |  |  |  |  |
| 622 | work | c.1711–1713 | chorale setting "O Mensch, bewein dein Sünde groß" (Orgelbüchlein No. 24) | E♭ major | Organ |  |  |  |  | 1327 |
| 622 (var.) | section |  | chorale setting "O Mensch, bewein dein Sünde groß" (variant) |  |  |  |  |  |  |  |
| 623 | work | c.1714–1716 | chorale setting "Wir danken dir, Herr Jesu Christ" (Orgelbüchlein No. 25) | G major | Organ |  |  |  |  |  |
| 624 | work | c.1714–1716 | chorale setting "Hilf Gott, dass mir's gelinge" (Orgelbüchlein No. 26) | G minor | Organ |  |  |  |  |  |
| 625 | work | c.1708–1711 or earlier | chorale setting "Christ lag in Todesbanden" (Orgelbüchlein No. 27) | D minor | Organ |  |  |  |  |  |
| 626 | work | c.1711–1713 | chorale setting "Jesus Christus, unser Heiland, der den Tod überwand" (Orgelbüchlein No. 28) | A minor | Organ |  |  |  |  | 1243 |
| 627 | work | c.1711–1713 | chorale setting "Christ ist erstanden" (Orgelbüchlein No. 29) | D minor | Organ |  |  |  |  |  |
| 628 | work | c.1711–1713 | chorale setting "Erstanden ist der heilge Christ" (Orgelbüchlein No. 30) | D major | Organ |  |  |  |  |  |
| 629 | work | c.1711–1713 | chorale setting "Erschienen ist der herrliche Tag" (Orgelbüchlein No. 31) | D minor | Organ |  |  |  |  |  |
| 630 | work | c.1708–1711 or earlier | chorale setting "Heut triumphieret Gottes Sohn" (Orgelbüchlein No. 32) | D minor | Organ |  |  |  |  |  |
| 630a | work | c.1708–1711 or earlier | chorale setting "Heut triumphieret Gottes Sohn" (Orgelbüchlein No. 32, e. v.) |  | Organ |  |  |  |  |  |
| 631 | work | c.1726 | chorale setting "Komm, Gott Schöpfer, heiliger Geist" (Orgelbüchlein No. 33) | D minor | Organ |  |  |  |  |  |
| 631a | work | c.1711–1713 | chorale setting "Komm, Gott Schöpfer, heiliger Geist" (Orgelbüchlein No. 33, e. v.) | G major | Organ |  |  |  |  |  |
| 632 | work | c.1711–1713 | chorale setting "Herr Jesu Christ, dich zu uns wend" (Orgelbüchlein No. 34) | F major | Organ |  |  |  |  |  |
| 633 | work | c.1711–1713 | chorale setting "Liebster Jesu, wir sind hier" distinctus (Orgelbüchlein No. 36) | A major | Organ |  |  |  |  |  |
| 634 | work | c.1711–1713 | chorale setting "Liebster Jesu, wir sind hier" (Orgelbüchlein No. 35) | A major | Organ |  |  |  |  |  |
| 635 | work | c.1711–1713 | chorale setting "Dies sind die heilgen zehn Gebot" (Orgelbüchlein No. 37) | C major | Organ |  |  |  |  |  |
| 636 | work | c.1711–1713 | chorale setting "Vater unser im Himmelreich" (Orgelbüchlein No. 38) | D minor | Organ |  |  |  |  | 1689 |
| 637 | work | c.1711–1713 | chorale setting "Durch Adams Fall ist ganz verderbt" (Orgelbüchlein No. 39) | A minor | Organ |  |  |  |  | 1082 |
| 638 | work | c.1708–1711 or earlier | chorale setting "Es ist das Heil uns kommen her" (Orgelbüchlein No. 40) | D major | Organ |  |  |  |  |  |
| 638a | work | c.1708–1711 or earlier | chorale setting "Es ist das Heil uns kommen her" (Orgelbüchlein No. 40, e. v.) |  | Organ |  |  |  |  |  |
| 639 | work | c.1708–1711 or earlier | chorale setting "Ich ruf zu dir, Herr Jesu Christ" (Orgelbüchlein No. 41; also in Neumeister Collection) | F minor | Organ |  |  |  |  | 1237 |
| 640 | work | c.1711–1713 | chorale setting "In dich hab ich gehoffet, Herr" (Orgelbüchlein No. 42) | E minor | Organ |  |  |  |  |  |
| 641 | work | c.1711–1713 | chorale setting "Wenn wir in höchsten Nöten sein" (Orgelbüchlein No. 43) | G major | Organ |  |  |  |  |  |
| 642 | work | c.1711–1713 | chorale setting "Wer nur den lieben Gott lässt walten" (Orgelbüchlein No. 44) | A minor | Organ |  |  |  |  |  |
| 643 | work | c.1711–1713 | chorale setting "Alle Menschen müssen sterben" (Orgelbüchlein No. 45) | G major | Organ |  |  |  |  |  |
| 644 | work | c.1711–1713 | chorale setting "Ach wie nichtig, ach wie flüchtig" (Orgelbüchlein No. 46) | G minor | Organ |  |  |  |  |  |
| 645 | work | 1747–1748 | chorale setting "Wachet auf, ruft uns die Stimme" (Schübler Chorales No. 1) | E♭ major | Organ |  |  |  |  | 1743 |
| 646 | work | 1747–1748 | chorale setting "Wo soll ich fliehen hin" (Schübler Chorales No. 2) | E minor | Organ |  |  |  |  | 1883 |
| 646 | work | 1747–1748 | chorale setting "Auf meinen lieben Gott" (Schübler Chorales No. 2) | E minor | Organ |  |  |  |  | 1883 |
| 647 | work | 1747–1748 | chorale setting "Wer nur den lieben Gott lässt walten" (Schübler Chorales No. 3) | C minor | Organ |  |  |  |  | 1881 |
| 648 | work | 1747–1748 | chorale setting "Meine Seele erhebt den Herren" (Schübler Chorales No. 4) | D minor | Organ |  |  |  |  | 1316 |
| 649 | work | 1747–1748 | chorale setting "Ach bleib bei uns, Herr Jesu Christ" (Schübler Chorales No. 5) | B♭ major | Organ |  |  |  |  | 64 |
| 650 | work | 1747–1748 | chorale setting "Kommst du nun, Jesu, vom Himmel herunter" (Schübler Chorales No. 6) | G major | Organ |  |  |  |  | 1268 |
| 651 | work | c.1740 | chorale setting "Komm, heiliger Geist" (Fantasia; Leipzig Chorales 1/18) | F major | Organ |  |  |  |  | 1130 |
| 651a | work | 1708–1714 | chorale setting "Komm, heiliger Geist, Herre Gott" (Fantasia; e. v.: Weimar) |  | Organ |  |  |  |  | 1130 |
| 652 | work | c.1740 | chorale setting "Komm, heiliger Geist, Herre Gott" (alio modo; Leipzig Chorales 2/18) | G major | Organ |  |  |  |  | 1270 |
| 652a | work | 1708–1714 | chorale setting "Komm, heiliger Geist, Herre Gott" (e. v.: Weimar) |  | Organ |  |  |  |  | 1270 |
| 653 | work | c.1740 | chorale setting "An Wasserflüssen Babylon" (Leipzig Chorales 3/18) | G major | Organ |  |  |  |  | 71 |
| 653a | work | 1708–1717 | chorale setting "An Wasserflüssen Babylon" (alio modo; 2nd v.: Weimar) |  | Organ |  |  |  |  | 71 |
| 653b | work | 1708–1714 | chorale setting "An Wasserflüssen Babylon" (à 5; 1st v.: Weimar) |  | Organ |  |  |  |  | 71 |
| 654 | work | c.1740 | chorale setting "Schmücke dich, o liebe Seele" (Leipzig Chorales 4/18) | E♭ major | Organ |  |  |  |  | 1523 |
| 654a | work | 1708–1714 | chorale setting "Schmücke dich, o liebe Seele" (e. v.: Weimar) |  | Organ |  |  |  |  | 1523 |
| 655 | work | c.1740 | chorale setting "Herr Jesu Christ, dich zu uns wend" (Trio; Leipzig Chorales 5/18) | G major | Organ |  |  |  |  | 1684 |
| 655 var. 1 | section |  | chorale setting "Herr Jesu Christ, dich zu uns wend" (variant 1) |  |  |  |  |  |  |  |
| 655 var. 2 | section |  | chorale setting "Herr Jesu Christ, dich zu uns wend" (variant 2) |  |  |  |  |  |  |  |
| 655 var. 3 | section |  | chorale setting "Herr Jesu Christ, dich zu uns wend" (variant 3) |  |  |  |  |  |  |  |
| 655 var. 4 | section |  | chorale setting "Herr Jesu Christ, dich zu uns wend" (variant 4) |  |  |  |  |  |  |  |
| 655a | work | 1708–1714 | chorale setting "Herr Jesu Christ, dich zu uns wend" (Trio; e. v.: Weimar) |  | Organ |  |  |  |  | 1684 |
| 656 | work | c.1740 | chorale setting "O Lamm Gottes, unschuldig" (Leipzig Chorales 6/18) | A major | Organ |  |  |  |  | 1326 |
| 656a | work | 1708–1714 | chorale setting "O Lamm Gottes, unschuldig" (e. v.: Weimar) |  | Organ |  |  |  |  | 1326 |
| 657 | work | 1708–1714 | Chorale prelude Nun danket alle Gott (Leipzig Chorales 7/18) | G major | Organ |  |  |  |  | 1318 |
| 658 | work | c.1740 | chorale setting "Von Gott will ich nicht lassen" (Leipzig Chorales 8/18) | F minor | Organ |  |  |  |  | 1742 |
| 658a | work | 1708–1714 | chorale setting "Von Gott will ich nicht lassen" (Fantasia; e. v.: Weimar) |  | Organ |  |  |  |  | 1742 |
| 659 | work | c.1740 | chorale setting "Nun komm, der Heiden Heiland" (Leipzig Chorales 9/18) | G minor | Organ |  |  |  |  | 1320 |
| 659a | work | 1708–1714 | chorale setting "Nun komm, der Heiden Heiland" (Fantasia; e. v.: Weimar) |  | Organ |  |  |  |  | 1320 |
| 660 | work | c.1740 | chorale setting "Nun komm, der Heiden Heiland" (Trio; Leipzig Chorales 10/18) | G minor | Organ |  |  |  |  | 1685 |
| 660a | work | 1714–1717 | chorale setting "Nun komm, der Heiden Heiland" (Trio; e. v.: Weimar) |  | Organ |  |  |  |  | 1685 |
| 660b | work | 1708–1714 | chorale setting "Nun komm, der Heiden Heiland" (arrangement) |  | Organ |  |  |  |  | 1685 |
| 661 | work | c.1740 | chorale setting "Nun komm, der Heiden Heiland" (Leipzig Chorales 11/18) | G minor | Organ |  |  |  |  | 1322 |
| 661a | work | 1708–1714 | chorale setting "Nun komm, der Heiden Heiland" (e. v.: Weimar) |  | Organ |  |  |  |  | 1322 |
| 662 | work | c.1740 | chorale setting "Allein Gott in der Höh sei Ehr" (Leipzig Chorales 12/18) | A major | Organ |  |  |  |  | 66 |
| 662a | work | 1708–1717 | chorale setting "Allein Gott in der Höh sei Ehr" (e. v.: Weimar) |  | Organ |  |  |  |  | 66 |
| 663 | work | c.1740 | chorale setting "Allein Gott in der Höh sei Ehr" (Leipzig Chorales 13/18) | G major | Organ |  |  |  |  | 67 |
| 663a | work | 1708–1717 | chorale setting "Allein Gott in der Höh sei Ehr" (e. v.: Weimar) |  | Organ |  |  |  |  | 67 |
| 664 | work | 1746–1747 | chorale setting "Allein Gott in der Höh sei Ehr" (Trio; Leipzig Chorales 14/18) | A major | Organ |  |  |  |  | 1683 |
| 664a | work | 1708–1717 | chorale setting "Allein Gott in der Höh sei Ehr" (Trio; e. v.: Weimar; fair copy) |  | Organ |  |  |  |  | 1683 |
| 664b | work | 1708–1717 | chorale setting "Allein Gott in der Höh sei Ehr" (Trio; e. v.: Weimar; sketch) |  | Organ |  |  |  |  | 1683 |
| 665 | work | 1746–1747 | chorale setting "Jesus Christus, unser Heiland" (Leipzig Chorales 15/18) | E minor | Organ |  |  |  |  | 1244 |
| 665a | work | 1708–1714 | chorale setting "Jesus Christus, unser Heiland" (e. v.: Weimar) |  | Organ |  |  |  |  | 1244 |
| 666 | work | 1708–1748 | chorale setting "Jesus Christus, unser Heiland" (alio modo; Leipzig Chorales 16/18) | E minor | Organ |  |  |  |  |  |
| 666a | work | 1708–1714 | chorale setting "Jesus Christus, unser Heiland" (alio modo; e. v.: Weimar) |  | Organ |  |  |  |  |  |
| 667 | work | 1747–1748 | chorale setting "Komm, Gott Schöpfer, heiliger Geist" (Leipzig Chorales 17/18) | C major | Organ |  |  |  |  | 1269 |
| 667a | work | 1708–1717 | chorale setting "Komm, Gott Schöpfer, heiliger Geist" (e. v.: Weimar) |  | Organ |  |  |  |  | 1269 |
| 667b | work | 1708–1717 | chorale setting "Komm, Gott Schöpfer, heiliger Geist" (e. v.: Weimar; sketch) |  | Organ |  |  |  |  | 1269 |
| 668 | work | 1747–1748 | chorale setting "Vor deinen Thron tret ich hiermit" (fragment; Leipzig Chorales 18/18) | G major | Organ |  |  |  |  | 1880 |
| 668a | work | 1708–1748 | chorale setting "Wenn wir in höchsten Nöten" (e. v.) |  | Organ |  |  |  |  | 1880 |
| 669 | work | 1739 | chorale setting "Kyrie, Gott Vater in Ewigkeit" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 670 | work | 1739 | chorale setting "Christe, aller Welt Trost" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 671 | work | 1739 | chorale setting "Kyrie, Gott heiliger Geist" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 672 | work | 1739 | chorale setting "Kyrie, Gott Vater in Ewigkeit" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 673 | work | 1739 | chorale setting "Christe, aller Welt Trost" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 674 | work | 1739 | chorale setting "Kyrie, Gott heiliger Geist" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 675 | work | 1739 | chorale setting "Allein Gott in der Höh sei Ehr" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 676 | work | 1739 | chorale setting "Allein Gott in der Höh sei Ehr" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 677 | work | 1739 | chorale setting "Allein Gott in der Höh sei Ehr" (Fughetta) from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 678 | work | 1739 | chorale setting "Dies sind die heiligen zehen Gebot" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 679 | work | 1739 | chorale setting "Dies sind die heiligen zehen Gebot" (Fughetta) from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 680 | work | 1739 | chorale setting "Wir gläuben all an einen Gott" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 681 | work | 1739 | chorale setting "Wir gläuben all an einen Gott" (Fughetta) from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 682 | work | 1739 | chorale setting "Vater unser im Himmelreich" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 683 | work | 1739 | chorale setting "Vater unser im Himmelreich" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 684 | work | 1739 | chorale setting "Christ unser Herr zum Jordan kam" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 685 | work | 1739 | chorale setting "Christ unser Herr zum Jordan kam" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 686 | work | 1739 | chorale setting "Aus tiefer Not schrei ich zu dir" from Clavier-Übung III |  | Organ |  |  |  |  | 169 |
| 687 | work | 1739 | chorale setting "Aus tiefer Not schrei ich zu dir" from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 688 | work | 1739 | chorale setting "Jesus Christus, unser Heiland, der von uns den Zorn Gottes wandt" from Clavier-Übung III |  | Organ |  |  |  |  |  |
| 689 | work | 1739 | chorale setting "Jesus Christus, unser Heiland, der von uns den Zorn Gottes wandt" (Fugue) from Clavier-Übung III |  | Org/man. |  |  |  |  |  |
| 690 | work | c.1700–1717 | chorale setting "Wer nur den lieben Gott lässt walten" (Kirnberger collection No. 1) |  | Organ |  |  |  |  |  |
| 691 | work | c.1720 or earlier | Notebook A. M. Bach (1725) No. 11 chorale setting "Wer nur den lieben Gott lässt walten" (WFB No. 3; Kirnb. coll. No. 2) |  | Organ |  |  |  |  |  |
| 694 | work | c.1700–1717 | chorale setting "Wo soll ich fliehen hin" (Kirnb. coll. No. 5) |  | Organ |  |  |  |  |  |
| 695 | work | c.1700–1717 | chorale setting "Christ lag in Todesbanden" (Fantasia; Kirnb. coll. No. 6) |  | Organ |  |  |  |  |  |
| 695a | work | 1700–1789 | chorale setting "Christ lag in Todesbanden" (variant) |  | Organ |  |  |  |  |  |
| 696 | work | c.1700–1717 | chorale setting "Christum wir sollen loben schon" (Fughetta; Kirnb. coll. No. 7) |  | Organ |  |  |  |  |  |
| 696 | work | c.1700–1717 | chorale setting "Was fürchtest du Feind, Herodes, sehr" (Fughetta; Kirnb. coll. No. 7) |  | Organ |  |  |  |  |  |
| 697 | work | c.1700–1717 | chorale setting "Gelobet seist du, Jesu Christ" (Fughetta; Kirnb. coll. No. 8) |  | Organ |  |  |  |  |  |
| 698 | work | c.1700–1717 | chorale setting "Herr Christ, der ein'ge Gottes Sohn" (Fughetta; Kirnb. coll. No. 9) |  | Organ |  |  |  |  |  |
| 699 | work | c.1700–1717 | chorale setting "Nun komm, der Heiden Heiland" (Fughetta; Kirnb. coll. No. 10) |  | Organ |  |  |  |  |  |
| 700 | work | c.1699 | chorale setting "Vom Himmel hoch da komm ich her" (Kirnb. coll. No. 11) |  | Organ |  |  |  |  |  |
| 701 | work | c.1700–1717 | chorale setting "Vom Himmel hoch da komm ich her" (Fughetta; Kirnb. coll. No. 12) |  | Organ |  |  |  |  |  |
| 702 | work | c.1700–1717 | chorale setting "Das Jesulein soll doch mein Trost" (Fughetta; Kirnb. coll. No. 13) |  | Organ |  |  |  |  |  |
| 703 | work | c.1700–1717 | chorale setting "Gottes Sohn ist kommen" (Fughetta; Kirnb. coll. No. 14) |  | Organ |  |  |  |  | 1229 |
| 704 | work | c.1700–1717 | chorale setting "Lob sei dem allmächtigen Gott" (Fughetta; Kirnb. coll. No. 15) |  | Organ |  |  |  |  |  |
| 706/1 706/2 | movement | c.1700–1717 | chorale setting "Liebster Jesu, wir sind hier" (/2 = alio modo; Kirnb. coll. No. 17) |  | Organ |  |  |  |  | 1272 |
| 707 | work | c.1700–1717 | chorale setting "Ich hab mein Sach Gott heimgestellt" (Kirnb. coll. No. 18) |  | Organ |  |  |  |  |  |
| 709 | work | c.1700–1717 | chorale setting "Herr Jesu Christ, dich zu uns wend" (Kirnb. coll. No. 20) |  | Organ |  |  |  |  |  |
| 710 | work | c.1700–1717 | chorale setting "Wir Christenleut habn jetzund Freud" (Kirnb. coll. No. 21) |  | Organ |  |  |  |  |  |
| 711 | work | c.1700–1717 | chorale setting "Allein Gott in der Höh sei Ehr" (bicinium; Kirnb. coll. No. 22) |  | Organ |  |  |  |  | 68 |
| 712 | work | c.1708 | chorale setting "In dich hab ich gehoffet, Herr" (Kirnb. coll. No. 23) |  | Organ |  |  |  |  |  |
| 713 | work | c.1700–1717 | chorale setting "Jesu, meine Freude" (Kirnb. coll. No. 24) |  | Org/man. |  |  |  |  |  |
| 713a | work | 1700–1789 | chorale setting "Jesu, meine Freude" (Fantasia; variant) |  | Organ |  |  |  |  |  |
| 714 | work | 1708–1717 | chorale setting "Ach Gott und Herr" (Neumeister Chorales No. 13) |  | Organ |  |  |  |  |  |
| 715 | work | 1703–1717 | chorale setting "Allein Gott in der Höh sei Ehr" |  | Organ |  |  |  |  |  |
| 717 | work | 1708–1717 | chorale setting "Allein Gott in der Höh sei Ehr" |  | Organ |  |  |  |  |  |
| 718 | work | 1703–1708 | chorale setting "Christ lag in Todesbanden" |  | Organ |  |  |  |  |  |
| 719 | work | c.1704 | chorale setting "Der Tag, der ist so freudenreich" (Neumeister Chorales No. 1) |  | Organ |  |  |  |  |  |
| 720 | work | 1709? | chorale setting "Ein feste Burg ist unser Gott" |  | Organ |  |  |  |  |  |
| 721 | work | c.1703–1707 | chorale setting "Erbarm dich mein, o Herre Gott" |  | Organ |  |  |  |  | 1113 |
| 722 | work | 1708–1717 | chorale setting "Gelobet seist du, Jesu Christ" |  | Organ |  |  |  |  |  |
| 722a | work | 1709? | chorale setting "Gelobet seist du, Jesu Christ" (sketch) |  | Organ |  |  |  |  |  |
| 724 | work | c. 1699 | chorale setting "Gott durch deine Güte" |  | Organ |  |  |  |  |  |
| 724 | work | c. 1699 | chorale setting "Gottes Sohn ist kommen" |  | Organ |  |  |  |  |  |
| 725 | work | c.1700–1717 | chorale setting "Herr Gott, dich loben wir" |  | Organ |  |  |  |  |  |
| 727 | work | 1708–1717 | chorale setting "Herzlich tut mich verlangen" |  | Organ |  |  |  |  | 1236 |
| 728 | work | 1722–1723 or earlier | Notebook A. M. Bach (1722) No. 8 chorale setting "Jesus, meine Zuversicht" |  | Organ |  |  |  |  |  |
| 729 | work | 1708–1717 | chorale setting "In dulci jubilo" |  | Organ |  |  |  |  |  |
| 729a | work | 1708–1717 | chorale setting "In dulci jubilo" (sketch) |  | Organ |  |  |  |  |  |
| 730 | work | 1708–1717 | chorale setting "Liebster Jesu, wir sind hier" |  | Organ |  |  |  |  |  |
| 731 | work | 1708–1717 | chorale setting "Liebster Jesu, wir sind hier" |  | Organ |  |  |  |  |  |
| 732 | work | 1708–1717 | chorale setting "Lobt Gott, ihr Christen, allzugleich" |  | Organ |  |  |  |  |  |
| 732a | work | 1708–1717 | chorale setting "Lobt Gott, ihr Christen, allzugleich" (draft) |  | Organ |  |  |  |  |  |
| 733 | work | 1708–1717 | chorale setting "Meine Seele erhebt den Herren" (fugue) |  | Organ |  |  |  |  |  |
| 734 | work | 1708–1717 | chorale setting "Nun freut euch, lieben Christen g'mein" |  | Organ |  |  |  |  | 1319 |
| 734a | work | 1708–1789 | chorale setting "Es ist gewisslich an der Zeit" |  | Organ |  |  |  |  | 1319 |
| 735 | work | c.1700–1717 | chorale setting "Valet will ich dir geben" (Fantasia) |  | Organ |  |  |  |  |  |
| 735a | work | c.1706 | chorale setting "Valet will ich dir geben" (early version) |  | Organ |  |  |  |  |  |
| 736 | work | 1708–1717 or later | chorale setting "Valet will ich dir geben" |  | Org (V Bc) |  |  |  |  |  |
| 737 | work | 1703–1707 | chorale setting "Vater unser im Himmelreich" (Neumeister Chorales No. 18) |  | Organ |  |  |  |  |  |
| 738 | work | 1708–1717 | chorale setting "Vom Himmel hoch, da komm ich her" |  | Organ |  |  |  |  |  |
| 738a | work | 1708–1717 | chorale setting "Vom Himmel hoch, da komm ich her" (sketch) |  | Organ |  |  |  |  |  |
| 739 | work | c.1704 | chorale setting "Wie schön leuchtet der Morgenstern" |  | Organ |  |  |  |  |  |
| 741 | work | c.1701 | chorale setting "Ach Gott, vom Himmel sieh darein" |  | Organ |  |  |  |  |  |
| 742 | work | c.1704 | chorale setting "Ach Herr, mich armen Sünder" [scores] (Neumeister Chorales No. 14) |  | Organ |  |  |  |  |  |
| 747 | work | 1703–1707 or earlier | chorale setting "Christus, der uns selig macht" [scores] |  | Organ |  |  |  |  |  |
| 753 | work | c.1720 | chorale setting "Jesu, meine Freude" (unfinished; WFB No. 5) |  | Organ |  |  |  |  |  |
| 764 | work | c.1704–1705 | chorale setting "Wie schön leuchtet der Morgenstern" |  | Organ |  |  |  |  |  |
| 1085 | work | c.1700–1717 | chorale setting "O Lamm Gottes unschuldig" [scores] |  | Organ |  |  |  |  |  |
| 1090 | work | c.1704 | chorale setting "Wir Christenleut" (Neumeister Chorales No. 2) |  | Organ |  |  |  |  |  |
| 1091 | work | c.1699 | chorale setting "Das alte Jahr vergangen ist" (Neumeister Chorales No. 3) |  | Organ |  |  |  |  |  |
| 1092 | work | c.1701 | chorale setting "Herr Gott, nun schleuß den Himmel auf" (Neumeister Chorales No. 4) |  | Organ |  |  |  |  |  |
| 1093 | work | c.1704 | chorale setting "Herzliebster Jesu, was hast du figurerochen" (Neumeister Chorales No. 5) |  | Organ |  |  |  |  |  |
| 1094 | work | c.1699 | chorale setting "O Jesu, wie ist dein Gestalt" (Neumeister Chorales No. 6) |  | Organ |  |  |  |  | 1324 |
| 1095 | work | c.1704 | chorale setting "O Lamm Gottes unschuldig" (Neumeister Chorales No. 7) |  | Organ |  |  |  |  |  |
| 1097 | work | c.1699 | chorale setting "Ehre sei dir Christe, der du leidest Not" (Neumeister Chorales No. 9) |  | Organ |  |  |  |  |  |
| 1098 | work | c.1704 | chorale setting "Wir glauben all an einen Gott" (Neumeister Chorales No. 10) |  | Organ |  |  |  |  |  |
| 1099 | work | c.1701 | chorale setting "Aus tiefer Not schrei ich zu dir" (Neumeister Chorales No. 11) |  | Organ |  |  |  |  |  |
| 1100 | work | c.1704 | chorale setting "Allein zu dir, Herr Jesu Christ" (Neumeister Chorales No. 12) |  | Organ |  |  |  |  |  |
| 1101 | work | c.1704 | chorale setting "Durch Adams Fall ist ganz verderbt" (Neumeister Chorales No. 15) |  | Organ |  |  |  |  | 1081 |
| 1102 | work | c.1706 | chorale setting "Du Friedefürst, Herr Jesu Christ" (Neumeister Chorales No. 16) |  | Organ |  |  |  |  |  |
| 1103 | work | 1699–1709 | chorale setting "Erhalt uns Herr, bei deinem Wort" (Neumeister Chorales No. 17) |  | Organ |  |  |  |  |  |
| 1104 | work | 1699–1709 | chorale setting "Wenn dich Unglück tut greifen an" (Neumeister Chorales No. 19) |  | Organ |  |  |  |  |  |
| 1105 | work | c.1701 | chorale setting "Jesu, meine Freude" (Neumeister Chorales No. 20) |  | Organ |  |  |  |  |  |
| 1106 | work | c.1704 | chorale setting "Gott ist mein Heil, mein Hilf und Trost" (Neumeister Chorales No. 21) |  | Organ |  |  |  |  |  |
| 1107 | work | c.1704 | chorale setting "Jesu, meines Lebens Leben" (Neumeister Chorales No. 22) |  | Organ |  |  |  |  |  |
| 1108 | work | c.1704 | chorale setting "Als Jesus Christus in der Nacht" (Neumeister Chorales No. 23) |  | Organ |  |  |  |  | 70 |
| 1109 | work | 1699–1709 | chorale setting "Ach Gott, tu dich erbarmen" (Neumeister Chorales No. 24) |  | Organ |  |  |  |  |  |
| 1110 | work | c.1704 | chorale setting "O Herre Gott, dein göttlich Wort" (Neumeister Chorales No. 25) |  | Organ |  |  |  |  |  |
| 1111 | work | c.1701 | chorale setting "Nun lasset uns den Leib begraben" (Neumeister Chorales No. 26) |  | Organ |  |  |  |  |  |
| 1112 | work | c.1699 | chorale setting "Christus, der ist mein Leben" (Neumeister Chorales No. 27) |  | Organ |  |  |  |  |  |
| 1113 | work | c.1699 | chorale setting "Ich hab mein Sach Gott heimgestellt" (Neumeister Chorales No. 28) |  | Organ |  |  |  |  |  |
| 1114 | work | c.1701 | chorale setting "Herr Jesu Christ, du höchstes Gut" (Neumeister Chorales No. 29) |  | Organ |  |  |  |  |  |
| 1115 | work | c.1701 | chorale setting "Herzlich lieb hab ich dich, o Herr" (Neumeister Chorales No. 30) |  | Organ |  |  |  |  |  |
| 1116 | work | c.1701 | chorale setting "Was Gott tut, das ist wohlgetan" (Neumeister Chorales No. 31) |  | Organ |  |  |  |  |  |
| 1117 | work | c.1701 | chorale setting "Alle Menschen müssen sterben" (Neumeister Chorales No. 32) |  | Organ |  |  |  |  |  |
| 1118 | work | c.1701 | chorale setting "Werde munter, mein Gemüte" (Neumeister Chorales No. 34) |  | Organ |  |  |  |  |  |
| 1119 | work | c.1699 | chorale setting "Wie nach einer Wasserquelle" (Neumeister Chorales No. 35) |  | Organ |  |  |  |  |  |
| 1120 | work | c.1704 | chorale setting "Christ, der du bist der helle Tag" (Neumeister Chorales No. 36) |  | Organ |  |  |  |  |  |
| 957 | work | c.1701 | chorale setting "Machs mit mir, Gott, nach deiner Güt" (Neumeister Chorales No. 33; a.k.a. Fugue = first half in later arr.) | G major | Organ |  |  |  |  | 712, 713 |
| 766 | work | c.1706 | chorale setting "Christ, der du bist der helle Tag" |  | Organ |  |  |  |  |  |
| 767 | work | c.1708 | chorale setting "O Gott, du frommer Gott" |  | Organ |  |  |  |  |  |
| 768 | work | 1708–1717 or earlier | chorale setting "Sei gegrüßet, Jesu gütig" |  | Organ |  |  |  |  |  |
| 769 | work | c.1747–1748 | chorale setting "Vom Himmel hoch da komm ich her'" (canonic variations; print version) |  | Organ |  |  |  |  | 946 |
| 769a | work | c.1747–1748 | chorale setting "Vom Himmel hoch da komm ich her" (canonic variations; autograph) |  | Organ |  |  |  |  | 946 |
| 770 | work | c.1704 | chorale setting "Ach, was soll ich Sünder machen" |  | Organ |  |  |  |  |  |

## 8. Keyboard compositions (see also: List of solo keyboard compositions by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 772 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 1 – Invention No. 1 = WFB No. 32: Preamb. 1 | C major | Keyboard | 4/4 | simple quadruple | C major | inventions | 344 |
| 772a | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 1a – Invention No. 1a | C major | Keyboard | 4/4 | simple quadruple | C major | inventions | 344 |
| 773 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 2 – Invention No. 2 = WFB No. 46: Preamb. 15 | C minor | Keyboard | 4/4 | simple quadruple | C minor | inventions | 11, 345 |
| 774 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 3 – Invention No. 3 = WFB No. 45: Preamb. 14 | D major | Keyboard | 3/8 | simple triple | D major | inventions | 12, 346 |
| 775 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 4 – Invention No. 4 = WFB No. 33: Preamb. 2 | D minor | Keyboard | 3/8 | simple triple | D minor | inventions | 13, 347 |
| 776 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 5 – Invention No. 5 = WFB No. 44: Preamb. 13 | E♭ major | Keyboard | 4/4 | simple quadruple | Eb major | inventions | 14, 348 |
| 777 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 6 – Invention No. 6 = WFB No. 43: Preamb. 12 | E major | Keyboard | 3/8 | simple triple | E major | inventions | 15, 349 |
| 778 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 7 – Invention No. 7 = WFB No. 34: Preamb. 3 | E minor | Keyboard | 4/4 | simple quadruple | E minor | inventions | 16, 350 |
| 779 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 8 – Invention No. 8 = WFB No. 35: Preamb. 4 | F major | Keyboard | 3/4 | simple triple | F major | inventions | 17, 351 |
| 780 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 9 – Invention No. 9 = WFB No. 42: Preamb. 11 | F minor | Keyboard | 3/4 | simple triple | F minor | inventions | 18, 352 |
| 781 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 10 – Invention No. 10 = WFB No. 36: Preamb. 5 | G major | Keyboard | 9/8 | compound triple | G major | inventions | 5, 353 |
| 782 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 11 – Invention No. 11 = WFB No. 41: Preamb. 10 | G minor | Keyboard | 4/4 | simple quadruple | G minor | inventions | 6, 354 |
| 783 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 12 – Invention No. 12 = WFB No. 40: Preamb. 9 | A major | Keyboard | 12/8 | compound quadruple | A major | inventions | 7, 355 |
| 784 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 13 – Invention No. 13 = WFB No. 37: Preamb. 6 | A minor | Keyboard | 4/4 | simple quadruple | A minor | inventions | 8, 356 |
| 785 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 14 – Invention No. 14 = WFB No. 39: Preamb. 8 | B♭ major | Keyboard | 4/4 | simple quadruple | Bb major | inventions | 9, 357 |
| 786 | work | 1720-01-22 1725-01-22 | Inventions and Sinfonias No. 15 – Invention No. 15 = WFB No. 38: Preamb. 7 | B minor | Keyboard | 4/4 | simple quadruple | B minor | inventions | 10, 358 |
| 787 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 16 – Sinfonia No. 1 = WFB No. 49: Fantasia 1 | C major | Keyboard | 4/4 | simple quadruple | C major | inventions | 24, 359 |
| 788 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 17 – Sinfonia No. 2 = WFB No. 63: Fantasia 15 | C minor | Keyboard | 12/8 | compound quadruple | C minor | inventions | 31, 360 |
| 789 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 18 – Sinfonia No. 3 = WFB No. 62: Fantasia 14 | D major | Keyboard | 4/4 | simple quadruple | D major | inventions | 32, 361 |
| 790 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 19 – Sinfonia No. 4 = WFB No. 50: Fantasia 2 | D minor | Keyboard | 4/4 | simple quadruple | D minor | inventions | 33, 362 |
| 791 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 20 – Sinfonia No. 5 = WFB No. 61: Fantasia 13 | E♭ major | Keyboard | 3/4 | simple triple | Eb major | inventions | 34, 363 |
| 791a | work | 1723 | Sinfonias and Inventions No. 20a – Sinfonia No. 5a | E♭ major | Keyboard | 3/4 | simple triple | Eb major | inventions | 34, 363 |
| 792 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 21 – Sinfonia No. 6 = WFB No. 60: Fantasia 12 | E major | Keyboard | 9/8 | compound triple | E major | inventions | 35, 364 |
| 793 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 22 – Sinfonia No. 7 = WFB No. 51: Fantasia 3 | E minor | Keyboard | 3/4 | simple triple | E minor | inventions | 36, 365 |
| 794 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 23 – Sinfonia No. 8 = WFB No. 52: Fantasia 4 | F major | Keyboard | 4/4 | simple quadruple | F major | inventions | 37, 366 |
| 795 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 24 – Sinfonia No. 9 = WFB No. 59: Fantasia 11 | F minor | Keyboard | 4/4 | simple quadruple | F minor | inventions | 38, 367 |
| 796 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 25 – Sinfonia No. 10 = WFB No. 53: Fantasia 5 | G major | Keyboard | 3/4 | simple triple | G major | inventions | 25, 368 |
| 797 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 26 – Sinfonia No. 11 = WFB No. 58: Fantasia 10 | G minor | Keyboard | 3/8 | simple triple | G minor | inventions | 26, 369 |
| 798 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 27 – Sinfonia No. 12 = WFB No. 57: Fantasia 9 | A major | Keyboard | 4/4 | simple quadruple | A major | inventions | 27, 370 |
| 799 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 28 – Sinfonia No. 13 = WFB No. 54: Fantasia 6 | A minor | Keyboard | 3/8 | simple triple | A minor | inventions | 28, 371 |
| 800 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 29 – Sinfonia No. 14 = WFB No. 56: Fantasia 8 | B♭ major | Keyboard | 4/4 | simple quadruple | Bb major | inventions | 29, 372 |
| 801 | work | 1720-01-22 1725-01-22 | Sinfonias and Inventions No. 30 – Sinfonia No. 15 = WFB No. 55: Fantasia 7 | B minor | Keyboard | 9/16 | compound triple | B minor | inventions | 30, 373 |
| 802 | work | 1739 | Duet No. 1 from Clavier-Übung III | E minor | Organ |  |  |  |  | 374 |
| 803 | work | 1739 | Duet No. 2 from Clavier-Übung III | F major | Organ |  |  |  |  | 40, 375 |
| 804 | work | 1739 | Duet No. 3 from Clavier-Übung III | G major | Organ |  |  |  |  | 41, 376 |
| 805 | work | 1739 | Duet No. 4 from Clavier-Übung III | A minor | Organ |  |  |  |  | 42, 377 |
| 806 | work | 1714–1723 | English Suites, No. 1 | A major | Keyboard |  |  |  |  | 889, 890, 891, 892, 893, 894, 895, 896, 897, 898, 1084, 1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092, 1093 |
| 806a | work | 1714–1717 | English Suites, No. 1a | A major | Keyboard |  |  |  |  | 889, 890, 891, 892, 893, 894, 895, 896, 897, 898, 1084, 1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092, 1093 |
| 807 | work | 1725 or earlier | English Suites, No. 2 | A minor | Keyboard |  |  |  |  | 899, 900, 901, 902, 903, 904, 905, 906, 1094, 1095, 1096, 1097, 1098, 1099, 1100, 1101 |
| 808 | work | 1725 or earlier | English Suites, No. 3 | G minor | Keyboard |  |  |  |  | 907, 908, 909, 910, 911, 912, 913, 914, 1102, 1103, 1104, 1105, 1106, 1107, 1108, 1109 |
| 809 | work | 1725 or earlier | English Suites, No. 4 | F major | Keyboard |  |  |  |  | 915, 916, 917, 918, 919, 920, 921 |
| 810 | work | 1725 or earlier | English Suites, No. 5 | E minor | Keyboard |  |  |  |  | 922, 923, 924, 925, 926, 927, 928, 1110, 1111 |
| 811 | work | 1725 or earlier | English Suites, No. 6 | D minor | Keyboard |  |  |  |  | 929, 930, 931, 932, 933, 934, 935, 936 |
| 812 | work | 1722 or earlier | Notebook A. M. Bach (1722) No. 1 – French Suites, No. 1 | D minor | Keyboard |  |  |  |  | 103, 126, 378, 379, 380, 381, 382, 1160 |
| 812 | work | 1722 or earlier | Notebook A. M. Bach (1725) No. 30 – French Suites, No. 1 | D minor | Keyboard |  |  |  |  | 103, 126, 378, 379, 380, 381, 382, 1160 |
| 812 | work | 1722 or earlier | French Suites, No. 1 – Version A (Altnickol) | D minor | Keyboard |  |  |  |  | 103, 126, 378, 379, 380, 381, 382, 1160 |
| 812 | work | 1722 or earlier | French Suites, No. 1 – Version B (early version) | D minor | Keyboard |  |  |  |  | 103, 126, 378, 379, 380, 381, 382, 1160 |
| 813 | work | c. 1722–1725 | Notebook A. M. Bach (1722) No. 2 – French Suites, No. 2 | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| 813 | work | c. 1722–1725 | Notebook A. M. Bach (1725) No. 31 – French Suites, No. 2 | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| 813 | work | c. 1722–1725 | French Suites, No. 2 – Version A (Altnickol) | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| 813 | work | c. 1722–1725 | French Suites, No. 2 – Version B (early version) | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| 813 | work | c. 1722–1725 | French Suites, No. 2 – Version B (early version) | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| 814 | work | c. 1722–1725 | Notebook A. M. Bach (1722) No. 3 – French Suites, No. 3 | B minor | Keyboard |  |  |  |  | 389, 390, 391, 392, 393, 394, 1171, 1172 |
| 814 | work | c. 1722–1725 | French Suites, No. 3 – Version A (Altnickol) | B minor | Keyboard |  |  |  |  | 389, 390, 391, 392, 393, 394, 1171, 1172 |
| 814 | work | c. 1722–1725 | French Suites, No. 3 – Version B (early version) | B minor | Keyboard |  |  |  |  | 389, 390, 391, 392, 393, 394, 1171, 1172 |
| 814a | work | c. 1720–1739 | French Suites, No. 3 – Variant | B minor | Keyboard |  |  |  |  | 389, 390, 391, 392, 393, 394, 1171, 1172 |
| 815 | work | c. 1722–1725 | Notebook A. M. Bach (1722) No. 4 French Suites, No. 4 | E♭ major | Keyboard |  |  |  |  | 395, 396, 397, 398, 399, 400, 401, 1173 |
| 815 | work | c. 1722–1725 | French Suites, No. 4 – Version A (Altnickol) | E♭ major | Keyboard |  |  |  |  | 395, 396, 397, 398, 399, 400, 401, 1173 |
| 815 | work | c. 1722–1725 | French Suites, No. 4 – Version B (early version) | E♭ major | Keyboard |  |  |  |  | 395, 396, 397, 398, 399, 400, 401, 1173 |
| 815 | work | c. 1722–1725 | French Suites, No. 4 – Version B (early version) | E♭ major | Keyboard |  |  |  |  | 395, 396, 397, 398, 399, 400, 401, 1173 |
| 815a | work | c. 1722–1725 or later | French Suites, No. 4 – Variant | E♭ major | Keyboard |  |  |  |  | 395, 396, 397, 398, 399, 400, 401, 1173 |
| 816 | work | c. 1724–1725 | Notebook A. M. Bach (1722) No. 5 French Suites, No. 5 | G major | Keyboard |  |  |  |  | 402, 403, 404, 405, 406, 407, 408, 1174, 1175, 1176, 1177, 1178, 1179, 1180, 1181 |
| 816 | work | c. 1724–1725 | French Suites, No. 5 – Version A (Altnickol) | G major | Keyboard |  |  |  |  | 402, 403, 404, 405, 406, 407, 408, 1174, 1175, 1176, 1177, 1178, 1179, 1180, 1181 |
| 816 | work | c. 1724–1725 | French Suites, No. 5 – Version B (early version) | G major | Keyboard |  |  |  |  | 402, 403, 404, 405, 406, 407, 408, 1174, 1175, 1176, 1177, 1178, 1179, 1180, 1181 |
| 817 | work | c.1725 or later | French Suites, No. 6 – Version A (Altnickol) | E major | Keyboard |  |  |  |  | 409, 410, 411, 412, 413, 414, 415, 1182 |
| 817 | work | c.1725 or later | French Suites, No. 6 – Version B (early version) | E major | Keyboard |  |  |  |  | 409, 410, 411, 412, 413, 414, 415, 1182 |
| 818 | work | 1720–1722 | Suite for keyboard (early version) | A minor | Keyboard |  |  |  |  | 416, 417, 418, 419, 420, 421, 1614, 1615, 1616, 1617, 1618, 1619 |
| 818a | work | after 1721 | Suite for keyboard (later version) | A minor | Keyboard |  |  |  |  | 416, 417, 418, 419, 420, 421, 1614, 1615, 1616, 1617, 1618, 1619 |
| 819 | work | before 1726 | Suite for keyboard (early version) | E♭ major | Keyboard |  |  |  |  | 422, 423, 424, 425, 426, 1620, 1621, 1622, 1623, 1624, 1625, 1626, 1627, 1628 |
| 819a | work | 1725–1728 | Suite for keyboard (later version) | E♭ major | Keyboard |  |  |  |  | 422, 423, 424, 425, 426, 1620, 1621, 1622, 1623, 1624, 1625, 1626, 1627, 1628 |
| 820 | work | 1705–1713 | Suite (Ouverture) for keyboard | F major | Keyboard |  |  |  |  | 427, 428, 429, 430, 431, 1368 |
| 822 | work |  | Suite for keyboard | G minor | Keyboard |  |  |  |  | 437, 438, 439, 440, 441, 442 |
| 823 | work | before 1727 | Suite for keyboard | F minor | Keyboard |  |  |  |  | 443, 444, 445, 1629 |
| 825 | work | 1725–1726 | Partita No. 1 from Clavier-Übung I | B♭ major | Keyboard |  |  |  |  | 449, 450, 451, 452, 453, 454, 1381, 1382, 1383, 1384, 1385, 1386 |
| 826 | work | 1725–1727 | Partita No. 2 from Clavier-Übung I | C minor | Keyboard |  |  |  |  | 455, 456, 457, 458, 459, 460, 1392, 1393 |
| 827 | work | 1725–1727 | Notebook A. M. Bach (1725) No. 1 = Partita No. 3 from Clavier-Übung I | A minor | Keyboard |  |  |  |  | 461, 462, 463, 464, 465, 466, 467, 1399 |
| 828 | work | 1725–1728 | Partita No. 4 from Clavier-Übung I | D major | Keyboard |  |  |  |  | 468, 469, 470, 471, 472, 473, 474, 1400 |
| 829 | work | 1725–1730 | Partita No. 5 from Clavier-Übung I | G major | Keyboard |  |  |  |  | 475, 476, 477, 478, 479, 480, 481, 1401, 1402 |
| 830 | work | 1725–1730 | Notebook A. M. Bach (1725) No. 2 = Partita No. 6 from Clavier-Übung I | E minor | Keyboard |  |  |  |  | 482, 483, 484, 485, 486, 487, 488, 1403 |
| 831 | work | 1733–1735 | Overture in the French style (Clavier-Übung II No. 2) | B minor | Harpsichord |  |  |  |  | 489, 490, 491, 492, 493, 494, 495, 496, 1152, 1153, 1154, 1155, 1156, 1157, 1158, 1159 |
| 831a | work | 1727–1733 | Overture in the French style (early version) | C minor | Keyboard |  |  |  |  | 489, 490, 491, 492, 493, 494, 495, 496, 1152, 1153, 1154, 1155, 1156, 1157, 1158, 1159 |
| 832 | work | before 1707 | Suite for keyboard | A major | Keyboard |  |  |  |  | 497, 498, 499, 500, 501, 1609 |
| 833 | work | before 1707 | Prelude and partita for keyboard | F major | Keyboard |  |  |  |  | 502, 503, 504, 505, 506, 1494 |
| 836 | work | 1720–1721 | Allemande, Klavierbüchlein WFB No. 6 | G minor | Keyboard |  |  |  |  | 509 |
| 837 | work | 1720–1721 | Allemande, Klavierbüchlein WFB No. 7 (incomplete) | G minor | Keyboard |  |  |  |  | 510 |
| 841 | work | 1720–1721 | Notebook A. M. Bach (1722) No. 11 Menuet = WFB No. 11: Menuet 1 | G major | Keyboard |  |  |  |  | 21, 515 |
| 842 | work | 1720–1721 | Klavierbüchlein WFB No. 12: Menuet 2 | G minor | Keyboard |  |  |  |  | 22, 516 |
| 843 | work | 1720–1721 | Klavierbüchlein WFB No. 13: Menuet 3 | G major | Keyboard |  |  |  |  | 517 |
| 846 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 1 | C major | Keyboard | 4/4 | simple quadruple | C major | wtc | 102, 140, 521, 522, 1744, 1745, 1746 |
| 846/1 | movement | 1725 (AMB) | Notebook A. M. Bach (1725) No. 29 Prelude (short version of WTC I No. 1/1) | C major | Keyboard | 4/4 | simple quadruple | C major | wtc | 102, 140, 521, 522, 1744, 1745, 1746 |
| 846a | work | 1720 | Klavierbüchlein WFB No. 14: Praeludium 1 (early WTC I No. 1/1) | C major | Keyboard | 4/4 | simple quadruple | C major | wtc | 102, 140, 521, 522, 1744, 1745, 1746 |
| 847 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 2 (/1 = WFB No. 15: Praeludium 2) | C minor | Keyboard | 4/4 | simple quadruple | C minor | wtc | 523, 524, 1777, 1778, 1779 |
| 847a | work |  | Prelude and Fughetta (early WTC I No. 2) | C minor | Keyboard | 4/4 | simple quadruple | C minor | wtc | 523, 524, 1777, 1778, 1779 |
| 848 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 3 (/1 = WFB No. 21: Praeludium [8]) | C♯ major | Keyboard | 3/8; 4/4 | simple quadruple; simple triple | C# major | wtc | 525, 526, 1795, 1796, 1797 |
| 848a | work |  | Prelude and Fughetta (early WTC I No. 3) | C♯ major | Keyboard | 3/8; 4/4 | simple quadruple; simple triple | C# major | wtc | 525, 526, 1795, 1796, 1797 |
| 849 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 4 (/1 = WFB No. 22: Praeludium [9]) | C♯ minor | Keyboard | 2/2; 6/4 | other (6/4); simple duple | C# minor | wtc | 527, 528, 1798, 1799, 1800 |
| 849a | work |  | Prelude and Fughetta (early WTC I No. 4) | C♯ minor | Keyboard | 2/2; 6/4 | other (6/4); simple duple | C# minor | wtc | 527, 528, 1798, 1799, 1800 |
| 850 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 5 (/1 = WFB No. 17: Praeludium 4) | D major | Keyboard | 4/4 | simple quadruple | D major | wtc | 529, 530, 1801, 1802, 1803 |
| 850a | work |  | Prelude and Fughetta (early WTC I No. 5) | D major | Keyboard | 4/4 | simple quadruple | D major | wtc | 529, 530, 1801, 1802, 1803 |
| 851 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 6 (/1 = WFB No. 16: Praeludium 3) | D minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | D minor | wtc | 531, 532, 1804, 1805, 1806 |
| 851a | work |  | Prelude and Fughetta (early WTC I No. 6) | D minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | D minor | wtc | 531, 532, 1804, 1805, 1806 |
| 852 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 7 | E♭ major | Keyboard | 4/4 | simple quadruple | Eb major | wtc | 533, 534, 1807, 1808, 1809 |
| 852a | work |  | Prelude and Fughetta (early WTC I No. 7) | E♭ major | Keyboard | 4/4 | simple quadruple | Eb major | wtc | 533, 534, 1807, 1808, 1809 |
| 853 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 8 (/1 = WFB No. 23: Praeludium [10]) | E♭ minor / D♯ minor | Keyboard | 3/2; 4/4 | simple quadruple; simple triple | D# minor; Eb minor | wtc | 535, 536, 1810, 1811, 1812 |
| 853a | work |  | Prelude and Fughetta (early WTC I No. 8) | E♭ minor / D♯ minor | Keyboard | 3/2; 4/4 | simple quadruple; simple triple | D# minor; Eb minor | wtc | 535, 536, 1810, 1811, 1812 |
| 854 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 9 (/1 = WFB No. 19: Praeludium 6) | E major | Keyboard | 12/8; 4/4 | compound quadruple; simple quadruple | E major | wtc | 537, 538, 1813, 1814, 1815 |
| 854a | work |  | Prelude and Fughetta (early WTC I No. 9) | E major | Keyboard | 12/8; 4/4 | compound quadruple; simple quadruple | E major | wtc | 537, 538, 1813, 1814, 1815 |
| 855 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 10 | E minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | E minor | wtc | 539, 540, 1747, 1748, 1749 |
| 855a | work | c.1720 | Prelude and Fughetta (early WTC I No. 10) (/1 = WFB No. 18: Praeludium 5) | E minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | E minor | wtc | 539, 540, 1747, 1748, 1749 |
| 856 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 11 (/1 = WFB No. 20: Praeludium 7) | F major | Keyboard | 12/8; 3/8 | compound quadruple; simple triple | F major | wtc | 541, 542, 1750, 1751, 1752 |
| 856a | work |  | Prelude and Fughetta (early WTC I No. 11) | F major | Keyboard | 12/8; 3/8 | compound quadruple; simple triple | F major | wtc | 541, 542, 1750, 1751, 1752 |
| 857 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 12 (/1 = WFB No. 24: Praeludium [11]) | F minor | Keyboard | 4/4 | simple quadruple | F minor | wtc | 543, 544, 1753, 1754, 1755 |
| 857a | work |  | Prelude and Fughetta (early WTC I No. 12) | F minor | Keyboard | 4/4 | simple quadruple | F minor | wtc | 543, 544, 1753, 1754, 1755 |
| 858 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 13 | F♯ major | Keyboard | 12/16; 4/4 | compound quadruple; simple quadruple | F# major | wtc | 545, 546, 1756, 1757, 1758 |
| 858a | work |  | Prelude and Fughetta (early WTC I No. 13) | F♯ major | Keyboard | 12/16; 4/4 | compound quadruple; simple quadruple | F# major | wtc | 545, 546, 1756, 1757, 1758 |
| 859 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 14 | F♯ minor | Keyboard | 4/4; 6/4 | compound duple; simple quadruple | F# minor | wtc | 547, 548, 1759, 1760, 1761 |
| 859a | work |  | Prelude and Fughetta (early WTC I No. 14) | F♯ minor | Keyboard | 4/4; 6/4 | compound duple; simple quadruple | F# minor | wtc | 547, 548, 1759, 1760, 1761 |
| 860 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 15 | G major | Keyboard | 24/16; 6/8 | compound duple; other (24/16) | G major | wtc | 549, 550, 1762, 1763, 1764 |
| 860a | work |  | Prelude and Fughetta (early WTC I No. 15) | G major | Keyboard | 24/16; 6/8 | compound duple; other (24/16) | G major | wtc | 549, 550, 1762, 1763, 1764 |
| 861 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 16 | G minor | Keyboard | 4/4 | simple quadruple | G minor | wtc | 551, 552, 1765, 1766, 1767 |
| 861a | work |  | Prelude and Fughetta (early WTC I No. 16) | G minor | Keyboard | 4/4 | simple quadruple | G minor | wtc | 551, 552, 1765, 1766, 1767 |
| 862 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 17 | A♭ major | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | Ab major | wtc | 553, 554, 1768, 1769, 1770 |
| 862a | work |  | Prelude and Fughetta (early WTC I No. 17) | A♭ major | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | Ab major | wtc | 553, 554, 1768, 1769, 1770 |
| 863 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 18 | G♯ minor | Keyboard | 4/4; 6/8 | compound duple; simple quadruple | G# minor | wtc | 555, 556, 1771, 1772, 1773 |
| 863a | work |  | Prelude and Fughetta (early WTC I No. 18) | G♯ minor | Keyboard | 4/4; 6/8 | compound duple; simple quadruple | G# minor | wtc | 555, 556, 1771, 1772, 1773 |
| 864 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 19 | A major | Keyboard | 4/4; 9/8 | compound triple; simple quadruple | A major | wtc | 557, 558, 1774, 1775, 1776 |
| 864a | work |  | Prelude and Fughetta (early WTC I No. 19) | A major | Keyboard | 4/4; 9/8 | compound triple; simple quadruple | A major | wtc | 557, 558, 1774, 1775, 1776 |
| 865 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 20 | A minor | Keyboard | 4/4; 9/8 | compound triple; simple quadruple | A minor | wtc | 559, 560, 1780, 1781, 1782 |
| 865a | work |  | Prelude and Fughetta (early WTC I No. 20) | A minor | Keyboard | 4/4; 9/8 | compound triple; simple quadruple | A minor | wtc | 559, 560, 1780, 1781, 1782 |
| 866 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 21 | B♭ major | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | Bb major | wtc | 561, 562, 1783, 1784, 1785 |
| 866a | work |  | Prelude and Fughetta (early WTC I No. 21) | B♭ major | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | Bb major | wtc | 561, 562, 1783, 1784, 1785 |
| 867 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 22 | B♭ minor | Keyboard | 2/2; 4/4 | simple duple; simple quadruple | Bb minor | wtc | 563, 564, 1786, 1787, 1788 |
| 867a | work |  | Prelude and Fughetta (early WTC I No. 22) | B♭ minor | Keyboard | 2/2; 4/4 | simple duple; simple quadruple | Bb minor | wtc | 563, 564, 1786, 1787, 1788 |
| 868 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 23 | B major | Keyboard | 4/4 | simple quadruple | B major | wtc | 565, 566, 1789, 1790, 1791 |
| 868a | work |  | Prelude and Fughetta (early WTC I No. 23) | B major | Keyboard | 4/4 | simple quadruple | B major | wtc | 565, 566, 1789, 1790, 1791 |
| 869 | work | 1722 | Well-Tempered Clavier I, P. & F. No. 24 | B minor | Keyboard | 4/4 | simple quadruple | B minor | wtc | 567, 568, 1792, 1793, 1794 |
| 869a | work |  | Prelude and Fughetta (early WTC I No. 24) | B minor | Keyboard | 4/4 | simple quadruple | B minor | wtc | 567, 568, 1792, 1793, 1794 |
| 870b 870/2 | movement | 1739–1742 | Well-Tempered Clavier II, P. & F. No. 1 (version A) | C major | Keyboard |  |  |  |  | 569, 570, 1817, 1818, 1819 |
| 871 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 2 | C minor | Keyboard | 4/4 | simple quadruple | C minor | wtc | 571, 572, 1846, 1847, 1848 |
| 872 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 3 | C♯ major | Keyboard | 3/8; 4/4 | simple quadruple | C# major | wtc | 573, 574, 1859, 1860, 1861 |
| 872a/1 | movement | 1739–1740 | Prelude (early WTC II, P. & F. No. 3/1) | C major | Keyboard |  |  |  |  | 573, 574, 1859, 1860, 1861 |
| 872a/2 | movement | 1738 | Fughetta (early WTC II, P. & F. No. 3/2) | C major | Keyboard |  |  |  |  | 573, 574, 1859, 1860, 1861 |
| 873 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 4 | C♯ major | Keyboard | 12/16; 9/8 | compound quadruple; compound triple | C# minor | wtc | 575, 576, 1862, 1863, 1864 |
| 874 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 5 | D major | Keyboard | 2/2 | simple duple | D major | wtc | 577, 578, 1865, 1866, 1867 |
| 875 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 6 | D minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | D minor | wtc | 579, 580, 1868, 1869, 1870 |
| 875a | work | 1739–1740 | Preambulum (early WTC II, P. & F. No. 6/1) | D minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | D minor | wtc | 579, 580, 1868, 1869, 1870 |
| 876 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 7 | E♭ major | Keyboard | 2/2; 9/8 | compound triple; simple duple | Eb major | wtc | 581, 582, 1871, 1872, 1873 |
| 877 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 8 | D♯ minor | Keyboard | 4/4 | simple quadruple | D# minor | wtc | 583, 584, 1874, 1875, 1876 |
| 878 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 9 | E major | Keyboard | 3/4; 4/2 | simple quadruple; simple triple | E major | wtc | 585, 586, 1877, 1878, 1879 |
| 879 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 10 | E minor | Keyboard | 2/2; 3/8 | simple duple; simple triple | E minor | wtc | 587, 588, 1820, 1821, 1822 |
| 880 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 11 | F major | Keyboard | 3/2; 6/16 | compound duple; simple triple | F major | wtc | 589, 590, 1823, 1824, 1825 |
| 881 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 12 | F minor | Keyboard | 2/4 | simple duple | F minor | wtc | 591, 592, 1826, 1827, 1828 |
| 882 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 13 | F♯ major | Keyboard | 2/2; 3/4 | simple duple; simple triple | F# major | wtc | 593, 594, 1829, 1830, 1831 |
| 883 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 14 | F♯ minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | F# minor | wtc | 595, 596, 1832, 1833 |
| 884 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 15 | G major | Keyboard | 3/4; 3/8 | simple triple | G major | wtc | 597, 598, 1834, 1835, 1836 |
| 885 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 16 | G minor | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | G minor | wtc | 599, 600, 1837, 1838, 1839 |
| 886 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 17 | A♭ major | Keyboard | 3/4; 4/4 | simple quadruple; simple triple | Ab major | wtc | 601, 602, 1840, 1841 |
| 887 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 18 | G♯ minor | Keyboard | 4/4; 6/8 | compound duple; simple quadruple | G# minor | wtc | 603, 604, 1842, 1843 |
| 888 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 19 | A major | Keyboard | 12/8; 4/4 | compound quadruple; simple quadruple | A major | wtc | 605, 606, 1844, 1845 |
| 889 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 20 | A minor | Keyboard | 4/4 | simple quadruple | A minor | wtc | 607, 608, 1849, 1850 |
| 890 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 21 | B♭ major | Keyboard | 12/16; 3/4 | compound quadruple; simple triple | Bb major | wtc | 609, 610, 1851, 1852 |
| 891 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 22 | B♭ minor | Keyboard | 3/2; 4/4 | simple quadruple; simple triple | Bb minor | wtc | 611, 612, 1853, 1854 |
| 892 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 23 | B major | Keyboard | 2/2; 4/4 | simple duple; simple quadruple | B major | wtc | 613, 614, 1855, 1856 |
| 893 | work | 1739–1742 1744 | Well-Tempered Clavier II, P. & F. No. 24 | B minor | Keyboard | 3/8; 4/4 | simple quadruple; simple triple | B minor | wtc | 615, 616, 1857, 1858 |
| 870 | work | 1744 | Well-Tempered Clavier II, P. & F. No. 1 (version B) | C major | Keyboard | 2/4; 4/4 | simple duple; simple quadruple | C major | wtc | 569, 570, 1817, 1818, 1819 |
| 894 | work | 1710–1717 (JTK) | Prelude and Fugue | A minor | Keyboard |  |  |  |  | 617, 618, 1480 |
| 895 | work | 1709 (JCB) | Prelude and Fugue | A minor | Keyboard |  |  |  |  | 619, 620, 1481, 1482, 1483 |
| 896 | work | 1704–1707 | Prelude and Fugue | A major | Keyboard |  |  |  |  | 621, 622 |
| 870a | work | before 1727 | Prelude and Fughetta | C major | Keyboard | 2/4; 4/4 | simple duple; simple quadruple | C major | wtc | 569, 570, 1817, 1818, 1819 |
| 899 | work | before 1727 | Prelude and Fughetta | D minor | Keyboard |  |  |  |  | 626, 627, 1472, 1473, 1474 |
| 900 | work | before 1727 | Prelude and Fughetta | E minor | Keyboard |  |  |  |  | 628, 629, 1475 |
| 901 | work | before 1727 | Prelude and Fughetta | F major | Keyboard |  |  |  |  | 630, 631, 1476 |
| 902 | work | c.1729 | Prelude and Fughetta | G major | Keyboard |  |  |  |  | 632, 633, 1477 |
| 902/1a | movement | before 1727 | Prelude (previous Prelude to BWV 902/2) | G major | Keyboard |  |  |  |  | 632, 633, 1477 |
| 903 | work |  | Chromatic Fantasia and Fugue | D minor | Keyboard |  |  |  |  | 634, 635, 1060, 1061 |
| 903a | work |  | Fantasia (early BWV 903/1) | D minor | Keyboard |  |  |  |  | 634, 635, 1060, 1061 |
| 904 | work | before 1727 | Fantasia and Fugue | A minor | Keyboard |  |  |  |  | 636, 637, 1116, 1117 |
| 906 | work | before 1729 c.1738 | Fantasia and Fugue (Fugue incomplete) | C minor | Keyboard |  |  |  |  | 640, 641, 1120, 1121 |
| 910 | work | 1707–1713 | Toccata | F♯ minor | Kb (or) Org |  |  |  |  | 648, 649, 650, 1654 |
| 911 | work | 1707–1713 | Toccata | C minor | Kb (or) Org |  |  |  |  | 651, 652, 1651 |
| 912 | work | 1707–1713 | Toccata | D major | Kb (or) Org |  |  |  |  | 653, 654, 1648 |
| 912a | work | 1704–1707 | Toccata | D major | Kb (or) Org |  |  |  |  | 653, 654, 1648 |
| 913 | work | 1707–1709 | Toccata | D minor | Kb (or) Org |  |  |  |  | 655, 656, 657, 658, 1652 |
| 913a | work |  | Toccata | D minor | Kb (or) Org |  |  |  |  | 655, 656, 657, 658, 1652 |
| 914 | work | 1707–1709 | Toccata | E minor | Kb (or) Org |  |  |  |  | 659, 660, 661, 662, 1653 |
| 915 | work | 1707–1709 | Toccata | G minor | Kb (or) Org |  |  |  |  | 663, 664, 665, 1655, 1656, 1657 |
| 916 | work | 1707–1713 | Toccata | G major | Kb (or) Org |  |  |  |  | 666, 667, 668, 1661 |
| 917 | work | 1704–1707 | Fantasia | G minor | Keyboard | 4/4 | simple quadruple | E major | chorales-370 | 669, 1129 |
| 918 | work |  | Fantasia on a Rondo | C minor | Keyboard |  |  |  |  | 670 |
| 921 | work | 1707–1713 | Prelude | C minor | Keyboard |  |  |  |  | 673 |
| 922 | work | 1710–1714 (JTK) | Prelude (Fantasia) | A minor | Keyboard |  |  |  |  | 674, 1126 |
| 923 | work | c.1723? | Prelude | B minor | Keyboard |  |  |  |  | 675, 676 |
| 924 | work | c.1720 | Twelve Little Preludes No. 1: Preambulum (WFB No. 2) | C major | Keyboard |  |  |  |  | 677, 678, 1469 |
| 924a | work | 1720–1726 | Twelve Little Preludes No. 1a: Preludium ex c♮ (WFB No. 26) | C major | Keyboard |  |  |  |  | 677, 678, 1469 |
| 925 | work | 1720–1726 | Twelve Little Preludes No. 4: Preludium ex d♮ (WFB No. 27) | D major | Keyboard |  |  |  |  | 679, 1496 |
| 926 | work | c.1720 | Twelve Little Preludes No. 5: Preludium (WFB No. 4) | D minor | Keyboard |  |  |  |  | 680, 1497 |
| 927 | work | 1720–1726 | Twelve Little Preludes No. 8: Preambulum (WFB No. 8) | F major | Keyboard |  |  |  |  | 681, 1470 |
| 928 | work | 1720–1726 | Twelve Little Preludes No. 9: Preludium (WFB No. 10) | F major | Keyboard |  |  |  |  | 682, 1499 |
| 929 | work | 1720–1726 | Twelve Little Preludes No. 10: Trio for a Minuet by Stölzel (WFB No. 48e) | G minor | Keyboard |  |  |  |  | 683, 1662 |
| 930 | work | 1720–1726 | Twelve Little Preludes No. 11: Preambulum (WFB No. 9) | G minor | Keyboard |  |  |  |  | 684, 1471 |
| 931 | work | 1720–1726 | Preludium, Klavierbüchlein WFB No. 29 | A minor | Keyboard |  |  |  |  | 685 |
| 932 | work | 1720–1726 | Preludium ex e♭, Klavierbüchlein WFB No. 28 (incomplete) | E minor | Keyboard |  |  |  |  | 686, 1498 |
| 933 | work | 1717–1723? | Six Little Preludes No. 1 | C major | Keyboard |  |  |  |  | 687 |
| 934 | work | 1717–1723? | Six Little Preludes No. 2 | C minor | Keyboard |  |  |  |  | 688 |
| 935 | work | 1717–1723? | Six Little Preludes No. 3 | D minor | Keyboard |  |  |  |  | 689 |
| 936 | work | 1717–1723? | Six Little Preludes No. 4 | D major | Keyboard |  |  |  |  | 690 |
| 937 | work | 1717–1723? | Six Little Preludes No. 5 | E major | Keyboard |  |  |  |  | 691 |
| 938 | work | 1717–1723? | Six Little Preludes No. 6 | E minor | Keyboard |  |  |  |  | 692 |
| 939 | work | 1726–1727 | Five Little Preludes No. 1 (=12 L. P. No. 2) | C major | Keyboard |  |  |  |  | 43, 693 |
| 940 | work | 1726–1727 | Five Little Preludes No. 2 (=12 L. P. No. 6) | D minor | Keyboard |  |  |  |  | 694 |
| 941 | work | 1726–1727 | Five Little Preludes No. 3 (=12 L. P. No. 7) | E minor | Keyboard |  |  |  |  | 44, 695 |
| 942 | work | 1726–1727 | Five Little Preludes No. 4 (=12 L. P. No. 12) | A minor | Keyboard |  |  |  |  | 45, 696 |
| 943 | work | 1725–1727 | Five Little Preludes No. 5 | C major | Org (Kb?) |  |  |  |  | 697 |
| 944 | work | 1707–1713 | Fantasia and Fugue | A minor | Keyboard |  |  |  |  | 698, 699 |
| 946 | work | early work? | Fugue on a theme by Albinoni | C major | Keyboard |  |  |  |  | 701 |
| 947 | work | early work? | Fugue | A minor | Keyboard |  |  |  |  | 702, 1184 |
| 948 | work | early work? | Fugue | D minor | Keyboard |  |  |  |  | 703, 1190 |
| 949 | work | 1707–1713 | Fugue | A major | Keyboard |  |  |  |  | 704 |
| 950 | work | before 1725 | Fugue on a theme by Albinoni | A major / G major | Keyboard |  |  |  |  | 705 |
| 951 | work | 1714–1717 | Fugue on a theme by Albinoni | B minor | Keyboard |  |  |  |  | 706 |
| 951a | work | 1714–1717 | Fugue on a theme by Albinoni (early version) | B minor | Keyboard |  |  |  |  | 706 |
| 952 | work |  | Fugue | C major | Keyboard |  |  |  |  | 707, 1188 |
| 953 | work | 1720–1726 | Fugue a 3, Klavierbüchlein WFB No. 31 | C major | Keyboard |  |  |  |  | 708, 1189 |
| 954 | work | early work? | Fugue on a theme by Reincken | B♭ major | Keyboard |  |  |  |  | 709 |
| 955 | work | early work | Fugue | B♭ major | Keyboard |  |  |  |  | 710 |
| 955a | work | early work | Fugue | B♭ major | Organ |  |  |  |  | 710 |
| 959 | work |  | Fugue | A minor | Keyboard |  |  |  |  | 715, 1186 |
| 961 | work | ? | Fughetta | C minor | Keyboard |  |  |  |  | 717 |
| 963 | work | early work | Sonata for keyboard | D major | Keyboard |  |  |  |  | 719, 720, 721, 722, 723, 1234 |
| 965 | work | c.1714–1717 or earlier | Sonata for keyboard after Reincken | A minor | Keyboard |  |  |  |  | 728, 729, 730, 731, 732, 733, 734, 1231 |
| 966 | work | c.1714–1717 or earlier | Sonata for keyboard after Reincken | A minor | Keyboard |  |  |  |  | 735, 736, 737, 738, 1233 |
| 967 | work | 1704–1707 | Sonata transcription, 1st movement | A minor | Keyboard |  |  |  |  | 739, 1232 |
| 971 | work | 1733–1735 | Italian Concerto (Clavier-Übung II No. 1) | F major | Harpsichord |  |  |  |  | 743, 744, 745, 1239, 1240, 1241 |
| 972 | work | July 1713– July 1714 | Concerto for solo keyboard (1/16) | D major | Keyboard |  |  |  |  | 746, 747, 748, 1527, 1528, 1529, 1530 |
| 972a | work | July 1713– July 1714 | Concerto for solo keyboard (1/16), early version | D major | Keyboard |  |  |  |  | 746, 747, 748, 1527, 1528, 1529, 1530 |
| 973 | work | July 1713– July 1714 | Concerto for solo keyboard (2/16) | G major | Keyboard |  |  |  |  | 749, 750, 751, 1560, 1561, 1562, 1563 |
| 974 | work | July 1713– July 1714 | Concerto for solo keyboard (3/16) | D minor | Keyboard |  |  |  |  | 752, 753, 754, 1564, 1565, 1566, 1567 |
| 975 | work | July 1713– July 1714 | Concerto for solo keyboard (4/16) | G minor | Keyboard |  |  |  |  | 755, 756, 757, 1568, 1569, 1570, 1571 |
| 976 | work | July 1713– July 1714 | Concerto for solo keyboard (5/16) | C major | Keyboard |  |  |  |  | 758, 759, 760, 1572, 1573, 1574, 1575 |
| 977 | work | July 1713– July 1714 | Concerto for solo keyboard (6/16) | C major | Keyboard |  |  |  |  | 761, 762, 763, 1576, 1577, 1578, 1579 |
| 978 | work | July 1713– July 1714 | Concerto for solo keyboard (7/16) | F major | Keyboard |  |  |  |  | 764, 765, 766, 1580, 1581, 1582, 1583 |
| 979 | work | July 1713– July 1714 | Concerto for solo keyboard (8/16) | B minor | Keyboard |  |  |  |  | 767, 768, 769, 770, 771, 772, 1584, 1585, 1586, 1587, 1588, 1589 |
| 980 | work | July 1713– July 1714 | Concerto for solo keyboard (9/16) | G major | Keyboard |  |  |  |  | 773, 774, 775, 1590, 1591, 1592, 1593 |
| 981 | work | July 1713– July 1714 | Concerto for solo keyboard (10/16) | C minor | Keyboard |  |  |  |  | 776, 777, 778, 779, 1531, 1532, 1533, 1534, 1535 |
| 982 | work | July 1713– July 1714 | Concerto for solo keyboard (11/16) | B♭ major | Keyboard |  |  |  |  | 780, 781, 782, 1536, 1537, 1538, 1539 |
| 983 | work | July 1713– July 1714 | Concerto for solo keyboard (12/16) | G minor | Keyboard |  |  |  |  | 783, 784, 785, 1540, 1541, 1542, 1543 |
| 984 | work | July 1713– July 1714 | Concerto for solo keyboard (13/16) | C major | Keyboard |  |  |  |  | 786, 787, 788, 1544, 1545, 1546, 1547 |
| 985 | work | July 1713– July 1714 | Concerto for solo keyboard (14/16) | G minor | Keyboard |  |  |  |  | 789, 790, 791, 1548, 1549, 1550, 1551 |
| 986 | work | July 1713– July 1714 | Concerto for solo keyboard (15/16) | G minor | Keyboard |  |  |  |  | 792, 793, 794, 1552, 1553, 1554, 1555 |
| 987 | work | July 1713– July 1714 | Concerto for solo keyboard (16/16) | D minor | Keyboard |  |  |  |  | 795, 796, 797, 798, 1556, 1557, 1558, 1559 |
| 988 | work | 1741–1742 | Goldberg Variations (Clavier-Übung IV) | G major | Harpsichord |  |  |  |  | 799, 800, 801, 802, 803, 804, 805, 806, 807, 808, 809, 810, 811, 812, 813, 814, 815, 816, 817, 818, 819, 820, 821, 822, 823, 824, 825, 826, 827, 828, 829, 1195, 1196, 1197, 1198, 1199, 1200, 1201, 1202, 1203, 1204, 1205, 1206, 1207, 1208, 1209, 1210, 1211, 1212, 1213, 1214, 1215, 1216, 1217, 1218, 1219, 1220, 1221, 1222, 1223, 1224, 1225, 1226, 1227 |
| 988/1 | movement | c.1740? (AMB) | Notebook A. M. Bach (1725) No. 26 Aria of the Goldberg Variations | G major | Harpsichord |  |  |  |  | 799, 800, 801, 802, 803, 804, 805, 806, 807, 808, 809, 810, 811, 812, 813, 814, 815, 816, 817, 818, 819, 820, 821, 822, 823, 824, 825, 826, 827, 828, 829, 1195, 1196, 1197, 1198, 1199, 1200, 1201, 1202, 1203, 1204, 1205, 1206, 1207, 1208, 1209, 1210, 1211, 1212, 1213, 1214, 1215, 1216, 1217, 1218, 1219, 1220, 1221, 1222, 1223, 1224, 1225, 1226, 1227 |
| 989 | work | 1707–1713 | Aria variata | A minor | Keyboard |  |  |  |  | 144, 830, 831, 832, 833, 834, 835, 836, 837, 838, 839, 840 |
| 991 | work | 1722 | Notebook A. M. Bach (1722) No. 7 Air with variations (incomplete) | C minor | Keyboard |  |  |  |  | 857 |
| 992 | work | 1704–1707 | Capriccio on the departure of a beloved brother | B♭ major | Keyboard |  |  |  |  | 858, 859, 860, 861, 862, 863, 1050, 1051 |
| 993 | work | c.1705 | Capriccio in honorem Johann Christoph Bachii Ohrdrufiensis [scores] | E major | Keyboard |  |  |  |  | 864, 1049 |
| 994 | work | 1720 | Klavierbüchlein WFB No. 1: Applicatio | C major | Keyboard |  |  |  |  | 142, 865 |

## 9. Lute compositions (see also: List of solo lute compositions by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 995 | work | Fall 1727 – Winter 1731 | Suite for lute | G minor | Lu |  |  |  |  | 866, 867, 868, 869, 870, 871 |
| 996 | work | 1710–1717 (JGW) | Suite for lute | E minor | Lu (Lw?) |  |  |  |  | 872, 873, 874, 875, 876, 877, 1610, 1611 |
| 997.1 | work | 1720–1739 | Suite (1st version) | C minor | Lw |  |  |  |  | 878, 879, 880, 881, 882 |
| 997.2 | work | 1720–1739 | Suite (2nd version) | C minor | Lu |  |  |  |  | 878, 879, 880, 881, 882 |
| 998 | work | 1735–1745 | Prelude, Fugue and Allegro | E♭ major | Lu (or) Hc |  |  |  |  | 883, 884, 885, 1501, 1502, 1503, 1504 |
| 999 | work | 1717–1723 | Prelude for lute (Twelve Little Preludes No. 3) | C minor | Lu |  |  |  |  | 886, 1495 |
| 1000 | work | after 1720 | Fugue | G minor | Lu |  |  |  |  | 887, 1183 |
| 1006.2 | work | c.1736–1737 | Suite | E major | Lu? |  |  |  |  | 1394, 1395, 1396, 1397, 1398 |

## 10. Chamber music (see also: List of chamber music works by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1001 | work | 1720 | Sonatas and partitas for solo violin No. 1: Sonata No. 1 | G minor | Vl |  |  |  |  | 1598, 1599, 1600, 1601, 1602 |
| 1002 | work | 1720 | Partitas and sonatas for solo violin No. 2: Partita No. 1 | B minor | Vl |  |  |  |  | 1373, 1374, 1375, 1376, 1377, 1378, 1379, 1380 |
| 1003 | work | 1720 | Sonatas and partitas for solo violin No. 3: Sonata No. 2 | A minor | Vl |  |  |  |  | 1603, 1604 |
| 1004 | work | 1720 | Partitas and sonatas for solo violin No. 4: Partita No. 2 | D minor | Vl |  |  |  |  | 1387, 1388, 1389, 1390, 1391 |
| 1005 | work | 1720 | Sonatas and partitas for solo violin No. 5: Sonata No. 3 | C major | Vl |  |  |  |  | 1605, 1606, 1607, 1608 |
| 1006.1 | work | 1720 | Partitas and sonatas for solo violin No. 6: Partita No. 3 | E major | Vl |  |  |  |  | 1394, 1395, 1396, 1397, 1398 |
| 1007 | work | 1720 (AMB) | Suite for cello No. 1 | G major | Vc |  |  |  |  | 1052, 1053 |
| 1008 | work | 1720 (AMB) | Suite for cello No. 2 | D minor | Vc |  |  |  |  |  |
| 1009 | work | 1720 (AMB) | Suite for cello No. 3 | C major | Vc |  |  |  |  |  |
| 1010 | work | 1720 (AMB) | Suite for cello No. 4 | E♭ major | Vc |  |  |  |  |  |
| 1011 | work | 1720 (AMB) | Suite for cello No. 5 | C minor | Vc |  |  |  |  | 1612, 1613 |
| 1012 | work | 1720 (AMB) | Suite for cello No. 6 | D major | Vc |  |  |  |  |  |
| 1013 | work | 1717–1723? | Partita for flute | A minor | Fl |  |  |  |  | 1369, 1370, 1371, 1372 |
| 1014 | work | 1717–1723? | Sonata for violin and harpsichord No. 1 | B minor | Vl Hc |  |  |  |  | 1709, 1710, 1711, 1712 |
| 1015 | work | 1717–1723? | Sonata for violin and harpsichord No. 2 | A major | Vl Hc |  |  |  |  | 1713, 1714, 1715, 1716 |
| 1016 | work | 1717–1723? | Sonata for violin and harpsichord No. 3 | E major | Vl Hc |  |  |  |  | 1717, 1718, 1719, 1720 |
| 1017 | work | 1717–1723? | Sonata for violin and harpsichord No. 4 | C minor | Vl Hc |  |  |  |  | 1721, 1722, 1723 |
| 1018.2 | work | 1717–1723? | Sonata for violin and harpsichord No. 5 | F minor | Vl Hc |  |  |  |  | 1724, 1725, 1726, 1727 |
| 1018.1 | work | 1717–1723? | Adagio, early version of BWV 1018/3 | F minor | Vl Hc |  |  |  |  | 1724, 1725, 1726, 1727 |
| 1019.3 | work | after 1729? | Sonata for violin and harpsichord No. 6 | G major | Vl Hc |  |  |  |  | 1704, 1705, 1728, 1729, 1730, 1731, 1732 |
| 1019.1 | work | 1725 | Sonata for violin and harpsichord No. 6, early version 1 (partially lost) | G major | Vl Hc |  |  |  |  | 1704, 1705, 1728, 1729, 1730, 1731, 1732 |
| 1019.2 | work | c. 1730–1731 | Sonata for violin and harpsichord No. 6, early version 2 | G major | Vl Hc |  |  |  |  | 1704, 1705, 1728, 1729, 1730, 1731, 1732 |
| 1021 | work | 1732–1733 | Sonata for violin and continuo | G major | Vl Bc |  |  |  |  |  |
| 1023 | work | c.1714–1717? | Sonata for violin and continuo | E minor | Vl Bc |  |  |  |  |  |
| 1025.1 | work | after 1739? | Suite for violin and keyboard | A major | Vl Kb |  |  |  |  | 1733, 1734, 1735, 1736, 1737, 1738, 1739 |
| 1025.2 | work | c. 1746–1747? | Suite for violin and keyboard (incomplete) | A major | Vl Kb |  |  |  |  | 1733, 1734, 1735, 1736, 1737, 1738, 1739 |
| 1026 | work | c.1714–1717 | Fugue for violin and continuo | G minor | Vl Bc |  |  |  |  |  |
| 1027 | work | c.1742 | Sonata for gamba and harpsichord No. 1 | G major | Gam Hc |  |  |  |  | 1690 |
| 1028 | work |  | Sonata for gamba and harpsichord No. 2 | D major | Gam Hc |  |  |  |  | 1691 |
| 1029 | work |  | Sonata for gamba and harpsichord No. 3 | G minor | Gam Hc |  |  |  |  | 1692, 1693, 1694, 1695 |
| 1030.2 | work | 1736–1737 | Sonata for flute and harpsichord | B minor | Fl Hc |  |  |  |  | 1131, 1132, 1133 |
| 1030.1 | work | 1717–1736 | Sonata for unknown instrument and harpsichord | G minor | v Hc |  |  |  |  | 1131, 1132, 1133 |
| 1032 | work | 1736–1737 | Sonata for flute and harpsichord (/1 incomplete) | A major | Fl Hc |  |  |  |  | 1136, 1137, 1138 |
| 1034 | work | after 1723 | Sonata for flute and continuo | E minor | Fl Bc |  |  |  |  | 1144, 1145, 1146, 1147 |
| 1035 | work | 1740s | Sonata for flute and continuo | E major | Fl Bc |  |  |  |  | 1148, 1149, 1150, 1151 |
| 1039 | work | 1708–1726 | Sonata | G major | 2Fl Bc |  |  |  |  | 1663, 1664, 1665, 1666 |

## 11. Works for orchestra (see also: List of orchestral works by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1041 | work | 1730 | Concerto for violin and orchestra No. 1 | A minor | Vl Str Bc |  |  |  |  | 1264, 1265, 1696 |
| 1042 | work |  | Concerto for violin and orchestra No. 2 | E major | Vl Str Bc |  |  |  |  | 1256, 1697, 1698 |
| 1043 | work | 1730–1731 or earlier | Concerto for 2 violins and orchestra – Double Concerto | D minor | 2Vl Str Bc |  |  |  |  | 1079, 1080 |
| 1044 | work | 1727 or later | Concerto for flute, violin, harpsichord and orchestra – Triple Concerto | A minor | Fl Vl Hc Str Bc |  |  |  |  | 1686, 1687, 1688 |
| 1045 | work | 1743–1746 | Cantata opening: "Concerto" (Symphonic movement for violin and orchestra) | D major | Vl 3Tr Tmp 2Ob Str Bc |  |  |  |  |  |
| 1046.2 | work | 1721-03-24 | Brandenburg Concerto No. 1 | F major | 2Nho 3Ob Bas Vlp Str Bc | 2/2; 2/4; 3/4; 3/8; 6/8 | compound duple; simple duple; simple triple | A minor; D minor; F major | brandenburg | 182, 183, 184, 185, 186, 187 |
| 1046.1 | work | c.1712- 1713? | Sinfonia (opening of BWV 208?) | F major | 2Nho 3Ob Str Bas Bc | 2/2; 2/4; 3/4; 3/8; 6/8 | compound duple; simple duple; simple triple | A minor; D minor; F major | brandenburg | 182, 183, 184, 185, 186, 187 |
| 1047 | work | 1721-03-24 | Brandenburg Concerto No. 2 | F major | Tr Fl Ob Vl Str Vne Bc | 2/2; 2/4; 3/4 | simple duple; simple triple | D minor; F major | brandenburg | 188, 189, 190, 191 |
| 1048 | work | 1721-03-24 | Brandenburg Concerto No. 3 | G major | 3Vl 3Vla 3Vc Vne Hc | 12/8; 2/2; 4/4 | compound quadruple; simple duple | G major | brandenburg | 192, 193 |
| 1049 | work | 1721-03-24 | Brandenburg Concerto No. 4 | G major | Vl 2Fl Str Vc Vne Bc | 2/2; 3/4; 3/8 | simple duple; simple triple | E minor; G major | brandenburg | 194, 195, 196 |
| 1050.2 | work | 1721-03-24 | Brandenburg Concerto No. 5 (early version) | D major | Fl Vl Hc Vl Va Vc Vne | 2/2; 2/4; 4/4 | simple duple; simple quadruple | B minor; D major | brandenburg | 197, 198, 199 |
| 1050.1 | work | 1720–1721 | Brandenburg Concerto No. 5 (revised version) | D major | Fl Vl Hc Vl Va Vne | 2/2; 2/4; 4/4 | simple duple; simple quadruple | B minor; D major | brandenburg | 197, 198, 199 |
| 1051 | work | 1721-03-24 | Brandenburg Concerto No. 6 | B♭ major | 2Vla 2Gam Vc Vne Hc | 12/8; 2/2; 3/2 | compound quadruple; simple duple; simple quadruple | Bb major; Eb major | brandenburg | 200, 201, 202, 203 |
| 1052.2 | work | c.1738 | Concerto for harpsichord and orchestra No. 1 (revised version) | D minor | Hc Str Bc |  |  |  |  | 1252, 1253, 1254, 1255 |
| 1052.1 | work | before 1726 | Concerto for harpsichord and orchestra No. 1 (early version) | D minor | Hc Str Bc |  |  |  |  | 1252, 1253, 1254, 1255 |
| 1053 | work | c.1738 | Concerto for harpsichord and orchestra No. 2 | E major | Hc Str Bc |  |  |  |  | 1257, 1258, 1259 |
| 1054 | work | c.1738 | Concerto for harpsichord and orchestra No. 3 | D major | Hc Str Bc |  |  |  |  |  |
| 1055 | work | c.1738 | Concerto for harpsichord and orchestra No. 4 | A major | Hc Str Bc |  |  |  |  | 1249, 1250, 1251 |
| 1056 | work | c.1738 | Concerto for harpsichord and orchestra No. 5 | F minor | Hc Str Bc |  |  |  |  | 1260, 1261, 1262, 1263 |
| 1057 | work | c.1738 | Concerto for harpsichord and orchestra No. 6 | F major | Hc 2Fl Str Bc |  |  |  |  |  |
| 1058 | work | c.1738 | Concerto for harpsichord and orchestra No. 7 | G minor | Hc Str Bc |  |  |  |  |  |
| 1059 | work | c.1738 | Concerto for harpsichord and orchestra No. 8 (abandoned fragment of 1st movement) | D minor | Hc Ob Str Bc |  |  |  |  |  |
| 1060 | work | c.1736 | Concerto for 2 harpsichords and orchestra No. 1 | C minor | 2Hc Str Bc |  |  |  |  | 1070, 1071, 1072, 1073, 1078 |
| 1061.2 | work | after 1732–1733 | Concerto for 2 harpsichords and orchestra No. 2 | C major | 2Hc Str Bc |  |  |  |  | 1065, 1066, 1067, 1068 |
| 1061.1 | work | 1732–1733 or earlier | Concerto for 2 harpsichords (No. 2) | C major | 2Hc |  |  |  |  | 1065, 1066, 1067, 1068 |
| 1062 | work | 1736 | Concerto for 2 harpsichords and orchestra No. 3 | C minor | 2Hc Str Bc |  |  |  |  | 1074 |
| 1063 | work | c.1730 | Concerto for 3 harpsichords and orchestra No. 1 | D minor | 3Hc Str Bc |  |  |  |  | 1075 |
| 1064 | work | c.1730 | Concerto for 3 harpsichords and orchestra No. 2 | C major | 3Hc Str Bc |  |  |  |  | 1069 |
| 1065 | work | c.1730 | Concerto for 4 harpsichords and orchestra | A minor | 4Hc Str Bc |  |  |  |  | 1063, 1064 |
| 1066 | work | May 1724–End 1725 | Orchestral Suite No. 1 | C major | 2Ob Bas Str Bc |  |  |  |  | 1328, 1329, 1330, 1331, 1332, 1333, 1334 |
| 1067 | work | 1738–1739 | Orchestral Suite No. 2 | B minor | Fl Str Bc |  |  |  |  | 1335, 1336, 1337, 1338, 1339, 1340, 1341 |
| 1068 | work | c.1730 | Orchestral Suite No. 3 | D major | 3Tr Tmp 2Ob (Vl) Str Bc |  |  |  |  | 1342, 1343, 1344, 1345, 1346 |
| 1069 | work | before late 1727 | Orchestral Suite No. 4 | D major | 3Tr Tmp 2Ob Bas Str Bc |  |  |  |  | 1347, 1348, 1349, 1350, 1351 |
| 1071 | work |  |  |  |  |  |  |  |  |  |

## 12. Canons (see also: List of canons by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1072 | work |  | Canon trias harmonica a 8 | D major | 8V |  |  |  |  | 943 |
| 1073 | work | 1713-08-02 | Canon â 4. Voc: perpetuus | A minor | 4V |  |  |  |  | 938 |
| 1074 | work | 1727 | Canon a 4 (for Ludwig Friedrich Hudemann [de]) | A minor | 4V |  |  |  |  | 939, 940 |
| 1075 | work | 1734-01-10 | Canon a 2. perpetuus | D major | 2V |  |  |  |  | 937 |
| 1076 | work | 1746 | Canon triplex a 6 | G major | 6V |  |  |  |  | 944 |
| 1077 | work | 1747-10-15 | Canone doppio sopr' il soggetto (dedicated to Johann Fulde [de]) | G major | 4V Bc |  |  |  |  | 945 |
| 1078 | work | 1749-03-01 | Canon Fa Mi, et Mi Fa est Tota Musica, a.k.a. Canon super Fa Mi, a 7. post Tempus Musicum | F major | 7V Bc |  |  |  |  | 942 |
| 1086 | work | 1750? | Canon Concordia discors | D major | 2V |  |  |  |  | 941 |
| 1087 | work | 1747/1748 or earlier | 14 Canons on the first eight notes of the Goldberg ground | G major | 6V |  |  |  |  |  |

## 13. Musical Offering, Art of the Fugue (see also: List of late contrapuntal works by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1079 | work | 1747-07-07 | Musical Offering |  | Kb Fl 2Vl Bc | 2/1; 2/4; 3/4; 4/4; 6/8 | alla breve (cut time); compound duple; simple duple; simple quadruple; simple triple | C minor; Eb major | musical-offering | 1634, 1635, 1636, 1637, 1638, 1639, 1640, 1641, 1642, 1643 |
| 1080.1 | work | 1742–1749 | The Art of Fugue (autograph) |  | Hc (?) | 2/2; 3/2; 4/4; 9/16 | alla breve (cut time); compound triple; simple duple; simple quadruple; simple triple | D minor | art-of-the-fugue | 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168 |
| 1080.2 | work | c. 1747–1748 | The Art of Fugue (print version) |  | Hc (?) | 2/2; 3/2; 4/4; 9/16 | alla breve (cut time); compound triple; simple duple; simple quadruple; simple triple | D minor | art-of-the-fugue | 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168 |

## Later Later additions to the main catalogue (above BWV 1128: BWV3)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1127 | work | 1713-10-30 | aria "Alles mit Gott und nichts ohn' ihn" | C major | s Str Bc |  |  |  |  |  |
| 1128 | work | 1707–1708 | chorale setting "Wo Gott der Herr nicht bei uns hält" | G minor | Organ |  |  |  |  |  |
| 1129 | work | c. 1742–1745 | music theory Theoretische Aufzeichnungen zum fünfstimmigen Satz |  |  |  |  |  |  |  |
| 1130 | work | c. 1742–1743 | music theory Theoretische Aufzeichnungen zum Kontrapunkt |  |  |  |  |  |  |  |
| 1131 | work | c. 1743–1746 | music theory Regeln zum Gebrauch von Synkopen im doppelten Kontrapunkt |  |  |  |  |  |  |  |
| 1132 | work | c. 1736–1739 | Counterpoint studies with W. F. Bach |  |  |  |  |  |  |  |
| 1133 | work | c. 1740–1745 | thorough-bass rules I Einige höchst nöthige Regeln vom General Basse |  |  |  |  |  |  |  |
| 1134 | work | 1738? | thorough-bass rules II Precepts and Principles For Playing the Thorough-Bass or Accompanying in Four Parts |  |  |  |  |  |  |  |
| 1135 | work | 1724-03-25 | Cantata Siehe, eine Jungfrau ist schwanger (25 March: Annunciation) |  |  |  |  |  |  |  |
| 1136 | work | 1708–1717? 1725-09-09? 1727-02-06 | Cantata Liebster Gott, vergißt du mich (1711: libretto for Trin. VII; 1725: Trin. XV?; 1727, with BWV 157.1: funeral in Pomßen) |  |  |  |  |  |  |  |
| 1137 | work | 1729-10-23? | Cantata (sketch: Gott, du Richter der Gedanken for Trinity XIX by Picander?) |  | SATB Vl Str Bc |  |  |  |  |  |
| 1138.1 | work | 1709-02-04 | Cantata for Ratswahl in Mühlhausen No. 2 |  |  |  |  |  |  |  |
| 1138.2 | work | 1710-02-04 | Cantata for Ratswahl in Mühlhausen No. 3 |  |  |  |  |  |  |  |
| 1139.1 | work | 1725-08-27 | Cantata Wünschet Jerusalem Glück (council election) |  |  |  |  |  |  |  |
| 1139.2 | work | 1730-06-27 | Cantata Wünschet Jerusalem Glück (200th anniversary of the Augsburg Confession) |  |  |  |  |  |  |  |
| 1140 | work | 1730-08-25 | Cantata Gott, gib dein Gerichte dem Könige (council election) |  |  |  |  |  |  |  |
| 1141 | work | 1740-08-29 | Cantata Herrscher des Himmels, König der Ehren (council election) |  |  |  |  |  |  |  |
| 1142 | work | 1716-04-02 | Cantata Was ist, das wir Leben nennen (funeral service for Johann Ernst of S.-W.) |  |  |  |  |  |  |  |
| 1143 | work | 1729-03-24 | Cantata Klagt, Kinder, klagt es aller Welt (funeral of Leopold of Anhalt-Köthen; music lost but partially reconstructible) |  |  |  |  |  |  |  |
| 1144 | work | 1725-02-12 | Cantata Sein Segen fließt daher wie ein Strom (wedding) |  |  |  |  |  |  |  |
| 1145 | work | 1729-01-18 | Cantata Der Herr ist freundlich dem, der auf ihn harret (wedding) |  |  |  |  |  |  |  |
| 1146 | work | 1729-07-26 | Cantata Vergnügende Flammen, verdoppelt die Macht (wedding) |  |  |  |  |  |  |  |
| 1147 | work | 1718-12-10 | Cantata Lobet den Herrn, alle seine Heerscharen (birthday of Leopold of A.-K.) |  |  |  |  |  |  |  |
| 1148 | work | 1724-04-27 | Cantata Siehe, der Hüter Israel (doctorate) |  | SATB 3Tr Tmp 2Ob 3Vl Va Bc |  |  |  |  |  |
| 1150 | work | 1721-01-01? 1722-01-01? | Cantata Ihr wallenden Wolken (New Year) |  | b 2Fl Str Vc Hc Bc |  |  |  |  |  |
| 1151 | work | 1720-01-01 | Secular cantata Dich loben die lieblichen Strahlen der Sonne (New Year) |  |  |  |  |  |  |  |
| 1152 | work | 1723-01-01 | Secular cantata for New Year (congratulation of Leopold of Anhalt-Köthen and his wife Frederica Henriette) |  |  |  |  |  |  |  |
| 1153 | work | 1720-12-10 | Secular cantata Heut ist gewiß ein guter Tag (birthday of Leopold of Anhalt-Köthen) |  |  |  |  |  |  |  |
| 1154 | work | 1722-07-29 | Cantata O vergnügte Stunden (birthday of John Augustus of Anhalt-Zerbst) |  |  |  |  |  |  |  |
| 1155 | work | 1723-08-09 | Ode in Latin (birthday of Frederick II of Saxe-Gotha) |  |  |  |  |  |  |  |
| 1156 | work | 1727-05-12 | Secular cantata Entfernet euch, ihr heitern Sterne (57th birthday of Augustus II) |  |  |  |  |  |  |  |
| 1157 | work | 1732-08-03 | Secular cantata Es lebe der König, der Vater im Lande (name day of Augustus II) |  |  |  |  |  |  |  |
| 1158 | work | 1733-08-03 | Secular cantata Frohes Volk, vergnügte Sachsen (name day of Augustus III) |  |  |  |  |  |  |  |
| 1159 | work | 1739-10-07 | Secular cantata "Serenade" (birthday of Augustus III) |  |  |  |  |  |  |  |
| 1160 | work | 1731-08-25 | Secular cantata So kämpfet nur, ihr muntern Töne (birthday of Joachim Friedrich von Flemming [de]) |  |  |  |  |  |  |  |
| 1161 | work | 1738-04-28 | Secular cantata Willkommen! Ihr herrschenden Götter der Erden in honour of the royal couple (Augustus III and Maria Josepha), and for the forthcoming marriage of princess Maria Amalia with Charles of Sicily |  |  |  |  |  |  |  |
| 1162 | work | 1732-06-05 | Secular cantata Froher Tag, verlangte Stunden (inauguration of St. Thomas school after renovation) |  |  |  |  |  |  |  |
| 1163 | work | 1725-11-27 | Secular cantata Auf, süß entzückende Gewalt (wedding of Peter, eldest son of Peter Hohmann, and Christiana Sibylla Mencke) |  |  |  |  |  |  |  |
| 1164 | work | 1712–1713 or earlier | Motet Ich lasse dich nicht, du segnest mich denn | F minor | 2SATB |  |  |  |  |  |
| 1177 | work | 1726-12-11 | March | D major | 3Tr Tmp 2Fl 2Ob Str Bc |  |  |  |  |  |
| 1178 | work |  | Chaconne and Fugue | D minor | Organ |  |  |  |  |  |
| 1179 | work |  | Chaconne | G minor | Organ |  |  |  |  |  |

## R Reconstructions (see also Reconstruction of music by Johann Sebastian Bach)

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| 1052R | section |  | Concerto |  |  |  |  |  |  |  |
| 1055R | section |  | Concerto |  |  |  |  |  |  |  |
| 1056R | section |  | Concerto |  |  |  |  |  |  |  |
| 1060R | section |  | Concerto |  |  |  |  |  |  |  |
| 1064R | section |  | Concerto |  |  |  |  |  |  |  |

## Anh. I Fragments – lost works

| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | Score keys | Score source | DB ids |
|---|---|---|---|---|---|---|---|---|---|---|
| I 1 | section |  | Cantata Gesegnet ist die Zuversicht (Trinity VII) |  |  |  |  |  |  |  |
| I 2 | section |  |  |  |  |  |  |  |  |  |
| I 3 | section |  |  |  |  |  |  |  |  |  |
| I 4 | section |  |  |  |  |  |  |  |  |  |
| I 4a | section |  |  |  |  |  |  |  |  |  |
| I 5 | section |  |  |  |  |  |  |  |  |  |
| I 6 | section |  |  |  |  |  |  |  |  |  |
| I 7 | section |  |  |  |  |  |  |  |  |  |
| I 8 | section |  |  |  |  |  |  |  |  |  |
| I 9 | section |  |  |  |  |  |  |  |  |  |
| I 10 | section |  |  |  |  |  |  |  |  |  |
| I 11 | section |  |  |  |  |  |  |  |  |  |
| I 12 | section |  |  |  |  |  |  |  |  |  |
| I 13 | section |  |  |  |  |  |  |  |  |  |
| I 14 | section |  |  |  |  |  |  |  |  |  |
| I 15 | section |  |  |  |  |  |  |  |  |  |
| I 16 | section |  | Cantata Schließt die Gruft! ihr Trauerglocken (mourning of Hedwig of Merseburg) |  |  |  |  |  |  |  |
| I 17 | section |  | Cantata Mein Gott, nimm die gerechte Seele (funeral) |  |  |  |  |  |  |  |
| I 18 | section |  |  |  |  |  |  |  |  |  |
| I 19 | section |  | Secular cantata Thomana saß annoch betrübt (welcome to Johann August Ernesti as new rector of St. Thomas school) |  |  |  |  |  |  |  |
| I 20 | section |  |  |  |  |  |  |  |  |  |
| N 190 | section |  | Cantata Ich bin ein Pilgrim auf der Welt (Easter 2) |  |  |  |  |  |  |  |
| N 191 | section |  | Cantata Leb ich oder leb ich nicht (Cantate) |  |  |  |  |  |  |  |
| N 192 | section |  |  |  |  |  |  |  |  |  |
| N 193 | section |  |  |  |  |  |  |  |  |  |
| N 194 | section |  |  |  |  |  |  |  |  |  |
| N 195 | section |  | Secular cantata Murmelt nur, ihr heitern Bäche (celebration of Johann Florenz Rivinus [de]) |  |  |  |  |  |  |  |
| N 196 | section |  |  |  |  |  |  |  |  |  |
| N 197 | section |  |  |  |  |  |  |  |  |  |
| N 198 | section |  |  |  |  |  |  |  |  |  |
| N 199 | section |  |  |  |  |  |  |  |  |  |
| N 200 | section |  | chorale setting "O Traurigkeit, o Herzeleid" (unused sketch for Orgelbüchlein) |  |  |  |  |  |  |  |
| N 209 | section |  |  |  |  |  |  |  |  |  |
| N 210 | section |  | Cantata Wo sind meine Wunderwerke [it] (leave-taking of Johann Matthias Gesner) |  |  |  |  |  |  |  |
| N 211 | section |  |  |  |  |  |  |  |  |  |
| N 212 | section |  |  |  |  |  |  |  |  |  |
| N 213 | section |  | Concerto |  |  |  |  |  |  |  |
| 223 | work | 1717–1718? | Cantata Meine Seele soll Gott loben | B♭ major |  |  |  |  |  |  |
| 224 | work | 1732 | Aria "Reißt euch los, bekränkte Sinnen" (fragment) |  | S |  |  |  |  |  |
| Anh. II | section |  | Works of doubtful authenticity |  |  |  |  |  |  |  |
| 53 | work |  | Aria "Schlage doch, gewünschte Stunde" (Funeral) | E major | a Bel Str Bc |  |  |  |  |  |
| 142 | work |  | Cantata Uns ist ein Kind geboren (Christmas) | A minor | atbSATB 2Fl 2Ob Str Bc |  |  |  |  | 963, 964, 965, 966, 967, 968, 969, 970, 971 |
| 189 | work |  | Cantata Meine Seele rühmt und preist (German Magnificat, Visitation) | B♭ major | t Fl Ob Vl Bc |  |  |  |  |  |
| 217 | work |  | Cantata Gedenke, Herr, wie es uns gehet (Epiphany I) |  | satbSATB Fl Str Bc |  |  |  |  |  |
| 220 | work |  | Cantata Lobt ihn mit Herz und Munde (24 June: feast of John the Baptist) |  | atbSATB Fl 2Ob Str Bc |  |  |  |  |  |
| 221 | work |  | Cantata Wer sucht die Pracht, wer wünscht den Glanz |  | tb 2Vl Bas Vc Org |  |  |  |  |  |
| III 159 | section |  |  |  |  |  |  |  |  |  |
| II 25 | section |  | Kyrie–Gloria Mass |  |  |  |  |  |  |  |
| 239 | work | 1738–1741 (JSB) | Sanctus | D minor | SATB Str Bc |  |  |  |  |  |
| II 28 | section |  | Sanctus |  |  |  |  |  |  |  |
| II 29 | section |  | Kyrie–Gloria Mass (only cello part extant) |  |  |  |  |  |  |  |
| III 167 | section |  | Kyrie–Gloria Mass for two choirs |  |  |  |  |  |  |  |
| II 30 | section |  | Magnificat for double choir |  |  |  |  |  |  |  |
| 246 | work | 1732-04-11 (JSB) | Passion St Luke Passion |  | ssatbSATB 2Fl 2Ob Tai Bas Str Bc |  |  |  |  |  |
| II 31 | section |  | chorale setting "Herr Gott, dich loben alle wir" |  |  |  |  |  |  |  |
| N 201 | section |  | chorale setting "Du Friedefürst, Herr Jesu Christ" |  |  |  |  |  |  |  |
| N 202 | section |  | chorale setting "Gott hat das Evangelium" |  |  |  |  |  |  |  |
| N 203 | section |  | chorale setting "Ich hebe meine Augen auf" |  |  |  |  |  |  |  |
| N 204 | section |  | chorale setting "O Traurigkeit, o Herzeleid" |  |  |  |  |  |  |  |
| II 32 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 1 "Getrost mein Geist, wenn Wind und Wetter krachen" |  |  |  |  |  |  |  |
| II 33 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 2 "Mein Jesus, spare nicht" |  |  |  |  |  |  |  |
| II 34 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 3 "Kann ich mit einem Tone" |  |  |  |  |  |  |  |
| II 35 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 4 "Meine Seele lass die Flügel" |  |  |  |  |  |  |  |
| II 36 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 5 "Ich stimm' itzund ein Straff-Lied an" |  |  |  |  |  |  |  |
| II 37 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 6 "Der schwarze Flügel trüber Nacht" |  |  |  |  |  |  |  |
| II 38 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 7 "Das Finsterniß tritt ein" |  |  |  |  |  |  |  |
| II 39 | section |  | Sieben geistliche Oden und ein Gedicht [scores] No. 8 "Ach was wollt ihr trüben Sinnen" |  |  |  |  |  |  |  |
| II 40 | section |  | Song "Ich bin nun wie ich bin" [scores] |  |  |  |  |  |  |  |
| II 41 | section |  | Song "Dir zu Liebe, wertes Herze" [scores] |  |  |  |  |  |  |  |
| 571 | work | c. 1704 | Fantasia, a.k.a. Concerto | G major | Organ |  |  |  |  | 298, 299, 300 |
| 580 | work |  | Fugue | D major | Organ |  |  |  |  | 309 |
| II 42 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| 576 | work |  | Fugue | G major | Organ |  |  |  |  | 305 |
| 577 | work |  | Fugue | G major | Organ |  |  |  |  | 306, 1191 |
| 581 | work |  | Fugue [scores] | G major | Organ |  |  |  |  | 310 |
| 131a | work |  | Fugue | G minor | Organ |  |  |  |  |  |
| 534 | work |  | Prelude and Fugue | F minor | Organ |  |  |  |  | 228, 229 |
| 536a | work | c.1760–1789? | Prelude and Fugue | A major | Organ |  |  |  |  | 232, 233, 1478 |
| 545b | work | 1708–1717 | Prelude, Trio and Fugue | B♭ major | Organ |  |  |  |  | 250, 251 |
| 553 | work |  | Eight Short Preludes and Fugues No. 1 | C major | Organ |  |  |  |  | 58, 265, 266 |
| 554 | work |  | Eight Short Preludes and Fugues No. 2 | D minor | Organ |  |  |  |  | 59, 267, 268 |
| 555 | work |  | Eight Short Preludes and Fugues No. 3 | E minor | Organ |  |  |  |  | 60, 269, 270 |
| 556 | work |  | Eight Short Preludes and Fugues No. 4 | F major | Organ |  |  |  |  | 61, 271, 272 |
| 557 | work |  | Eight Short Preludes and Fugues No. 5 | G major | Organ |  |  |  |  | 62, 273, 274 |
| 558 | work |  | Eight Short Preludes and Fugues No. 6 | G minor | Organ |  |  |  |  | 63, 275, 276 |
| 559 | work |  | Eight Short Preludes and Fugues No. 7 | A minor | Organ |  |  |  |  | 56, 277, 278 |
| 560 | work |  | Eight Short Preludes and Fugues No. 8 | B♭ major | Organ |  |  |  |  | 57, 279, 280 |
| 561 | work |  | Fantasia and Fugue | A minor | Organ |  |  |  |  | 281, 1115 |
| 568 | work |  | Prelude | G major | Organ |  |  |  |  | 295, 1500 |
| 584 | work |  | Trio [scores] | G minor | Organ |  |  |  |  | 313, 1362 |
| 1027 /1a /2a /4a | movement |  | Trio [scores] | G major | Organ |  |  |  |  | 1690 |
| 591 | work |  | Kleines harmonisches Labyrinth |  | Organ |  |  |  |  | 324, 325, 326 |
| 597 | work |  | Concerto for solo organ | E♭ major | Organ |  |  |  |  | 342, 343 |
| 598 | work |  | Pedal-Exercitium (fragment) |  | Organ |  |  |  |  | 1468 |
| 676a | work | 1739–1789 | chorale setting "Allein Gott in der Höh sei Ehr" (later variant) |  | Organ |  |  |  |  |  |
| 683a | work | 1739–1789 | chorale setting "Vater unser im Himmelreich" (later variant) |  | Organ |  |  |  |  |  |
| N 205 | section |  |  |  |  |  |  |  |  |  |
| II 48 | section |  | chorale setting "Allein Gott in der Höh sei Ehr" |  |  |  |  |  |  |  |
| II 49 | section |  | chorale setting "Ein feste Burg ist unser Gott" |  |  |  |  |  |  |  |
| II 50 | section |  | chorale setting "Erhalt uns, Herr, hei deinem Wort" |  |  |  |  |  |  |  |
| II 51 | section |  | chorale setting "Erstanden ist der heilge Christ" |  |  |  |  |  |  |  |
| II 52 | section |  | chorale setting "Freu dich sehr, o meine Seele" |  |  |  |  |  |  |  |
| II 53 | section |  | chorale setting "Freu dich sehr, o meine Seele" |  |  |  |  |  |  |  |
| II 54 | section |  | chorale setting "Helft mir Gotts Güte preisen" |  |  |  |  |  |  |  |
| II 54 | section |  | chorale setting "Von Gott will ich nicht lassen" |  |  |  |  |  |  |  |
| II 55 | section |  | chorale setting "Herr Christ, der einig Gottes Sohn" [scores] |  |  |  |  |  |  |  |
| II 58 | section |  | chorale setting "Jesu, meine Freude" |  |  |  |  |  |  |  |
| II 59 | section |  | chorale setting "Jesu, meine Freude" |  |  |  |  |  |  |  |
| II 60 | section |  | chorale setting "Nun lob, mein Seel, den Herren" [scores] |  |  |  |  |  |  |  |
| II 62a | section |  | chorale setting "Sei Lob und Ehr mit hohem Preis" |  |  |  |  |  |  |  |
| II 62b | section |  | chorale setting "Sei Lob und Ehr mit hohem Preis" |  |  |  |  |  |  |  |
| II 63 | section |  | chorale setting "Vom Himmel hoch" |  |  |  |  |  |  |  |
| II 64 | section |  | chorale setting "Vom Himmel hoch" |  |  |  |  |  |  |  |
| II 65 | section |  | chorale setting "Vom Himmel hoch" |  |  |  |  |  |  |  |
| II 66 | section |  | chorale setting "Wachet auf, ruft uns" |  |  |  |  |  |  |  |
| II 67 | section |  | chorale setting "Was Gott tut, das ist wohlgetan" |  |  |  |  |  |  |  |
| II 68 | section |  | chorale setting "Wer nur den lieben Gott läßt walten" |  |  |  |  |  |  |  |
| II 69 | section |  | chorale setting "Wir glauben all an einen Gott" |  |  |  |  |  |  |  |
| II 70 | section |  | chorale setting "Wir glauben all an einen Gott" [scores] |  |  |  |  |  |  |  |
| II 71 | section |  |  |  |  |  |  |  |  |  |
| II 72 | section |  | chorale setting "Christus der uns selig macht" (Canon) |  |  |  |  |  |  |  |
| II 74 | section |  | chorale setting "Schmücke dich, o liebe Seele" [scores] |  |  |  |  |  |  |  |
| II 75 | section |  | chorale setting "Herr Christ, der einig Gottes Sohn" [scores] |  |  |  |  |  |  |  |
| II 76 | section |  | chorale setting "Jesu, meine Freude" [scores] |  |  |  |  |  |  |  |
| II 77 | section |  | chorale setting "Herr Christ, der einig Gottes Sohn" [scores] |  |  |  |  |  |  |  |
| II 78 | section |  | chorale setting "Wenn wir in höchsten Nöten sein" [scores] |  |  |  |  |  |  |  |
| II 79 | section |  | chorale setting "Befiehl du deine Wege" |  |  |  |  |  |  |  |
| 691a | work | 1720–1789 | chorale setting "Wer nur den lieben Gott läßt walten" (variant) |  | Organ |  |  |  |  |  |
| 705 | work |  | chorale setting "Durch Adams Fall ist ganz verderbt" (Kirnb. coll. No. 16) |  | Organ |  |  |  |  |  |
| 708 | work | 1700–1789 | chorale setting "Ich hab mein Sach Gott heimgestellt" (alio modo; Kirnb. coll. No. 19) |  | Organ |  |  |  |  |  |
| 708a | work | 1700–1789 | chorale setting "Ich hab mein Sach Gott heimgestellt" |  | Organ |  |  |  |  |  |
| 716 | work |  | chorale setting "Allein Gott in der Höh sei Ehr" (Fantasia) |  | Organ |  |  |  |  |  |
| 726 | work | bef. c.1727 | chorale setting "Herr Jesu Christ, dich zu uns wend" |  | Organ |  |  |  |  |  |
| 743 | work | bef. c.1740 | chorale setting "Ach, was ist doch unser Leben" [scores] |  | Organ |  |  |  |  |  |
| 745 | work | 1700–1788 | chorale setting "Aus der Tiefe rufe ich" |  | Organ |  |  |  |  |  |
| 749 | work | c.1700–1717 | chorale setting "Herr Jesu Christ, dich zu uns wend" [scores] |  | Organ |  |  |  |  |  |
| 750 | work | c.1700–1703 | chorale setting "Herr Jesu Christ, meins Lebens Licht" [scores] |  | Organ |  |  |  |  |  |
| 752 | work | c.1700–1717 | chorale setting "Jesu, der du meine Seele" [scores] |  | Organ |  |  |  |  |  |
| 754 | work | bef. c.1740 | chorale setting "Liebster Jesu, wir sind hier" [scores] |  | Organ |  |  |  |  |  |
| 755 | work |  | chorale setting "Nun freut euch, lieben Christen g'mein" [scores] |  | Organ |  |  |  |  |  |
| 756 | work |  | chorale setting "Nun ruhen alle Wälder" [scores] |  | Organ |  |  |  |  |  |
| 757 | work |  | chorale setting "O Herre Gott, dein göttlichs Wort" [scores] |  | Organ |  |  |  |  |  |
| 758 | work |  | chorale setting "O Vater, allmächtiger Gott" |  | Organ |  |  |  |  |  |
| 762 | work | bef. c.1717 | chorale setting "Vater unser im Himmelreich" [scores] |  | Organ |  |  |  |  |  |
| 763 | work |  | chorale setting "Wie schön leucht uns der Morgenstern" [scores] |  | Organ |  |  |  |  |  |
| 765 | work | bef. c.1717 | chorale setting "Wir glauben all an einen Gott" |  | Organ |  |  |  |  |  |
| N 206 | section |  | chorale setting "Ach bleib mit deiner Gnade" [scores] |  |  |  |  |  |  |  |
| N 206 | section |  | chorale setting "Christus, der ist mein Leben" [scores] |  |  |  |  |  |  |  |
| II 80 | section |  | Suite [scores] |  |  |  |  |  |  |  |
| 821 | work |  | Suite | B♭ major | Keyboard |  |  |  |  | 432, 433, 434, 435, 436 |
| 834 | work |  | Allemande | C minor | Keyboard |  |  |  |  | 507 |
| 839 | work | 1735-03-07 or earlier | Sarabande [scores] | G minor | Keyboard |  |  |  |  | 513 |
| 844 | work |  | Toccatina No. 4 Scherzo | D minor | Keyboard |  |  |  |  | 518, 519, 1522 |
| 844a | work |  | Scherzo | E minor | Keyboard |  |  |  |  | 518, 519, 1522 |
| 845 | work |  | Gigue | F minor | Keyboard |  |  |  |  | 520 |
| II 81 | section |  | Gigue [scores] (incomplete) |  |  |  |  |  |  |  |
| II 82 | section |  | Ciacona [scores] |  |  |  |  |  |  |  |
| II 83 | section |  | Ciacona [scores] |  |  |  |  |  |  |  |
| II 84 | section |  | Ciacona [scores] |  |  |  |  |  |  |  |
| II 85 | section |  | Toccata and Fugue [scores] |  |  |  |  |  |  |  |
| 898 | work |  | Prelude and Fugue [scores] on B-A-C-H | B♭ major | Keyboard |  |  |  |  | 625 |
| II 86 | section |  | Fantasia |  |  |  |  |  |  |  |
| II 87 | section |  | Fantasia [scores] |  |  |  |  |  |  |  |
| 905 | work |  | Fantasia and Fugue | D minor | Keyboard |  |  |  |  | 638, 639, 1122 |
| 907 | work |  | Fantasia and Fughetta | B♭ major | Keyboard |  |  |  |  | 642, 643 |
| 908 | work |  | Fantasia and Fughetta | D major | Keyboard |  |  |  |  | 644, 645 |
| 909 | work |  | Concerto e Fuga | C minor | Keyboard |  |  |  |  | 646, 647, 1062 |
| 919 | work |  | Fantasia | C minor | Keyboard |  |  |  |  | 671, 1127 |
| 920 | work |  | Fantasia | G minor | Keyboard |  |  |  |  | 672 |
| 923a | work |  | Toccatina No. 3 Prelude | A minor | Keyboard |  |  |  |  | 675, 676 |
| II 89 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 90 | section |  | Fugue |  |  |  |  |  |  |  |
| II 91 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 92 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 93 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 95 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 96 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 98 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 99 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 100 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 101 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 102 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| 897/2 | movement |  | Fugue | A minor | Keyboard |  |  |  |  | 623, 624 |
| 945 | work |  | Fugue | E minor | Keyboard |  |  |  |  | 700 |
| 956 | work |  | Fugue | E minor | Keyboard |  |  |  |  | 711 |
| 958 | work |  | Fugue | A minor | Keyboard |  |  |  |  | 714, 1185 |
| 960 | work |  | Fugue (incomplete) | E minor | Keyboard |  |  |  |  | 716 |
| N 207 | section |  | Fugue |  |  |  |  |  |  |  |
| II 109 | section |  | Fugue [scores] on B-A-C-H |  |  |  |  |  |  |  |
| 964 | work |  | Sonata | D minor | Keyboard |  |  |  |  | 724, 725, 726, 727 |
| II 111 | section |  | Largo and Allegro [scores] |  |  |  |  |  |  |  |
| 968 | work |  | Adagio | G major | Keyboard |  |  |  |  | 740 |
| 969 | work |  | Toccatina No. 5 Andante | G minor | Keyboard |  |  |  |  | 741 |
| II 113 | section |  | Notebook A. M. Bach (1725) No. 3 Minuet |  |  |  |  |  |  |  |
| II 116 | section |  | Notebook A. M. Bach (1725) No. 7 Minuet |  |  |  |  |  |  |  |
| II 117 | section |  | Notebook A. M. Bach (1725) No. 8a and 8b two Polonaises |  |  |  |  |  |  |  |
| II 118 | section |  | Notebook A. M. Bach (1725) No. 9 Minuet |  |  |  |  |  |  |  |
| II 119 | section |  | Notebook A. M. Bach (1725) No. 10 Polonaise |  |  |  |  |  |  |  |
| II 120 | section |  | Notebook A. M. Bach (1725) No. 14 Minuet |  |  |  |  |  |  |  |
| II 121 | section |  | Notebook A. M. Bach (1725) No. 15 Minuet |  |  |  |  |  |  |  |
| II 126 | section |  | Notebook A. M. Bach (1725) No. 22 Musette |  |  |  |  |  |  |  |
| II 127 | section |  | Notebook A. M. Bach (1725) No. 23 March |  |  |  |  |  |  |  |
| II 128 | section |  | Notebook A. M. Bach (1725) No. 24 (Polonaise) |  |  |  |  |  |  |  |
| II 132 | section |  | Notebook A. M. Bach (1725) No. 36 Minuet |  |  |  |  |  |  |  |
| II 151 | section |  | Concerto |  |  |  |  |  |  |  |
| II 152 | section |  | Concerto |  |  |  |  |  |  |  |
| 990 | work |  | Sarabanda con Partitis | C major | Keyboard |  |  |  |  | 841, 842, 843, 844, 845, 846, 847, 848, 849, 850, 851, 852, 853, 854, 855, 856, 1506, 1507, 1508, 1509, 1510, 1511, 1512, 1513, 1514, 1515, 1516, 1517, 1518, 1519, 1520, 1521 |
| II 153 | section |  | Sonata |  |  |  |  |  |  |  |
| II 154 | section |  | Sonata |  |  |  |  |  |  |  |
| 1020 | work |  | Sonata | G minor | Vl Hc |  |  |  |  | 1706, 1707, 1708 |
| 1022 | work |  | Sonata [scores] | F major | Vl Hc |  |  |  |  |  |
| 1024 | work |  | Sonata [scores] | C minor | Vl Bc |  |  |  |  |  |
| 1031 | work |  | Sonata | E♭ major | Fl Hc |  |  |  |  | 1134, 1135 |
| 1033 | work |  | Sonata | C major | Fl Bc |  |  |  |  | 1139, 1140, 1141, 1142, 1143 |
| 1038 | work | 1732–1735 | Sonata | G major | Fl Vl Bc |  |  |  |  |  |
| 525a | work |  | Concerto (Trio sonata) | C major | Vl Vc Bc |  |  |  |  | 204, 205, 206, 1667, 1668, 1669 |
| II 155 | section |  | Concerto |  |  |  |  |  |  |  |
| I 22 | section |  | Concerto [scores] |  |  |  |  |  |  |  |
| 1070 | work |  | Orchestral Suite (No. 5) | G minor | Str Bc |  |  |  |  | 1363, 1364, 1365, 1366, 1367 |
| Anh. III | section |  | Works of other composers, spuriously attributed to Bach |  |  |  |  |  |  |  |
| III 156 | section |  | Cantata Herr Christ, der einge Gottes Sohn (Annunciation) |  |  |  |  |  |  |  |
| III 157 | section |  | Cantata Ich habe Lust zu scheiden (Purification) |  |  |  |  |  |  |  |
| 15 | work | 1726-04-21 (JSB) | Cantata Denn du wirst meine Seele nicht in der Hölle lassen (Easter) |  | satbSATB 3Tr Tmp Str Bc |  |  |  |  |  |
| 141 | work |  | Cantata Das ist je gewißlich wahr (3rd Sunday of Advent) |  | atbSATB 2Ob Str Bc |  |  |  |  |  |
| 145/b | movement |  | Cantata movement So du mit deinem Munde bekennest Jesum (Easter) | D major | SATB Tr Str Bc | 3/4; 4/4 | simple quadruple; simple triple | D major; E minor | chorales-370 |  |
| 160 | work | 1725–1732? | Cantata Ich weiß, daß mein Erlöser lebt (Easter) | C major | t Vl Bas Bc |  |  |  |  |  |
| 218 | work |  | Cantata Gott der Hoffnung erfülle euch (Pentecost) |  | satbSATB 2Hn Str Bc |  |  |  |  |  |
| 219 | work |  | Cantata Siehe, es hat überwunden der Löwe (Michaelmas) |  | sabSATB Str Bc |  |  |  |  |  |
| 222 | work |  | Cantata Mein Odem ist schwach (Purification) |  | sabSATB Str Bc |  |  |  |  |  |
| III 158 | section |  | Aria "Andrò dall'colle al Prato" |  |  |  |  |  |  |  |
| III 160 | section |  | Motet Jauchzet dem Herrn alle Welt, TWV 8:10 |  |  |  |  |  |  |  |
| III 161 | section |  | Motet Kündlich groß ist das gottselige Geheimnis/1 (Christmas) |  |  |  |  |  |  |  |
| III 162 | section |  | Motet Lob und Ehre und Weisheit und Dank |  |  |  |  |  |  |  |
| III 163 | section |  | Motet Merk auf, mein Herz, und sieh dorthin |  |  |  |  |  |  |  |
| III 164 | section |  | Motet Nun danket alle Gott [scores] |  |  |  |  |  |  |  |
| III 165 | section |  | Motet Unser Wandel ist im Himmel |  |  |  |  |  |  |  |
| III 166 | section |  | Kyrie–Gloria Mass Missa sopra cantilena "Allein Gott in der Höh' sei Ehr" |  |  |  |  |  |  |  |
| II 24 | section |  | Kyrie–Gloria Mass |  |  |  |  |  |  |  |
| II 26 | section |  | Kyrie–Gloria Mass [scores] |  |  |  |  |  |  |  |
| II 27 | section |  | Sanctus |  |  |  |  |  |  |  |
| III 168 | section |  | Kyrie and German Gloria |  |  |  |  |  |  |  |
| I 21 | section |  | Magnificat Meine Seel erhebt den Herren |  |  |  |  |  |  |  |
| III 169 | section |  | Passion Erbauliche Gedanken auf den Grünen Donnerstag und Charfreitag über den Leidenden Jesum |  |  |  |  |  |  |  |
| 8/6 | movement | 1713 (Vet.) 1724-09-24 (JSB) | chorale setting "Liebster Gott, wenn werd ich sterben" (s. 5) | E major | SATB | 4/4 | simple quadruple | E major | chorales-370 |  |
| 8/6 | movement | 1713 (Vet.) 1724-09-24 (JSB) | chorale setting "Liebster Gott, wenn werd ich sterben" (s. 5) | E major | SATB | 4/4 | simple quadruple | E major | chorales-370 |  |
| 8/6 | movement | 1713 (Vet.) 1724-09-24 (JSB) | chorale setting "Liebster Gott, wenn werd ich sterben" (s. 5) | D major | SATB | 4/4 | simple quadruple | E major | chorales-370 |  |
| 27/6 | movement | 1652 (Ros.) 1726-10-06 (JSB) | chorale setting "Welt, ade, ich bin dein müde" (s. 1) | B♭ major | SSATB |  |  |  |  | 1015 |
| III 170 | section |  | chorale setting "Welt, ade, ich bin dein müde" (s. 1) |  |  |  |  |  |  |  |
| 43/11 | movement | 1652 (Pet.) 1726-05-30 (JSB) | chorale setting "Du lebensfürst, Herr Jesu Christ" [choralwiki] (ss. 1, 13) | G major | SATB | 3/4 | simple triple | G major | chorales-370 |  |
| 43/11 | movement | 1652 (Pet.) 1726-05-30 (JSB) | chorale setting "Ermuntre dich, mein schwacher Geist" | G major | SATB | 3/4 | simple triple | G major | chorales-370 |  |
| 567 | work |  | Prelude | C major | Organ |  |  |  |  | 294 |
| III 178 | section |  | Toccata quasi Fantasia con Fuge |  |  |  |  |  |  |  |
| II 43 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 44 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 45 | section |  | Fugue [scores] on B-A-C-H |  |  |  |  |  |  |  |
| II 88 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 97 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 103 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 104 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 105 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 106 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| N 208 | section |  | Fugue |  |  |  |  |  |  |  |
| II 46 | section |  | Trio [scores] |  |  |  |  |  |  |  |
| 692 | work |  | chorale setting "Ach Gott und Herr" (Kirnb. coll. No. 3) | C major | Organ |  |  |  |  |  |
| 692a | work |  | chorale setting "Ach Gott und Herr" (early version) | C major | Organ |  |  |  |  |  |
| 693 | work |  | chorale setting "Ach Gott und Herr" (Kirnb. coll. No. 4) | C major | Organ |  |  |  |  |  |
| 723 | work |  | chorale setting "Gelobet seist du, Jesu Christ" (also in Neumeister Collection) |  | Organ |  |  |  |  |  |
| 740 | work |  | chorale setting "Wir glauben all an einen Gott" |  | Organ |  |  |  |  |  |
| 744 | work |  | chorale setting "Auf meinen lieben Gott" |  | Organ |  |  |  |  |  |
| 746 | work | 1715 or earlier (JCFF) | chorale setting "Christ ist erstanden" | D minor | Organ |  |  |  |  |  |
| 748 | work | 1700–1739 | chorale setting "Gott der Vater wohn uns bei" | D major | Organ |  |  |  |  |  |
| 748a | work | 1700–1789 | chorale setting "Gott der Vater wohn uns bei" (variant) | D major | Organ |  |  |  |  |  |
| 751 | work |  | chorale setting "In dulci jubilo" [scores] (also in Neumeister Collection) |  | Organ |  |  |  |  |  |
| 759 | work |  | chorale setting "Schmücke dich, o liebe Seele" | F major | Organ |  |  |  |  |  |
| 760 | work |  | chorale setting "Vater unser im Himmelreich" |  | Organ |  |  |  |  |  |
| 761 | work |  | chorale setting "Vater unser im Himmelreich" |  | Organ |  |  |  |  |  |
| 1096 | work |  | chorale setting "Christe, der du bist Tag und Licht" [scores] (3 versions; Neumeister Chorales No. 8) | A minor | Organ |  |  |  |  |  |
| 1096 | work |  | chorale setting "Wir danken dir, Herr Jesu Christ" [scores] (3 versions; Neumeister Chorales No. 8) | A minor | Organ |  |  |  |  |  |
| 771 | work |  | chorale setting "Allein Gott in der Höh sei Ehr" | G major | Organ |  |  |  |  |  |
| II 47 | section |  | chorale setting "Herzlich tut mich verlangen" [scores] |  |  |  |  |  |  |  |
| II 47 | section |  | chorale setting "Ach Herr, mich armen Sünder" [scores] |  |  |  |  |  |  |  |
| II 56 | section |  | chorale setting "Herr Jesu Christ dich zu uns wend" [scores] |  |  |  |  |  |  |  |
| II 57 | section |  | chorale setting "Jesu Leiden, Pein und Tod" [scores] |  |  |  |  |  |  |  |
| II 61 | section |  | chorale setting "O Mensch, bewein dein Sünde groß" [scores] |  |  |  |  |  |  |  |
| II 73 | section |  | chorale setting "Ich ruf zu dir, Herr Jesu Christ" [scores] |  |  |  |  |  |  |  |
| III 171 | section |  | chorale setting "Christ lag in Todesbanden" [scores] |  |  |  |  |  |  |  |
| III 172 | section |  | chorale setting "Herr Jesu Christ, dich zu uns wend" [scores] |  |  |  |  |  |  |  |
| 824 | work | 1720 (WFB) | Klavierbüchlein WFB No. 47: Suite | A major | Keyboard |  |  |  |  | 446, 447, 448 |
| 835 | work | 1761 (Kirnb.) | Allemande | A minor | Keyboard |  |  |  |  | 69, 508 |
| 838 | work |  | Allemande and Courante | A major | Keyboard |  |  |  |  | 511, 512 |
| 840 | work |  | Courante [scores] | G major | Keyboard |  |  |  |  | 514 |
| 897/1 | movement | c. 1736–1743 (CHD) | Prelude | A minor | Keyboard |  |  |  |  | 623, 624 |
| 962 | work | c. 1783 (JGA) | Fugue | E minor | Keyboard |  |  |  |  | 718 |
| 970 | work |  | Toccatina No. 6 Presto | D minor | Keyboard |  |  |  |  | 742 |
| II 94 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| II 107 | section |  | Fugue [scores] on B-A-C-H |  |  |  |  |  |  |  |
| II 108 | section |  | Fugue [scores] on B-A-C-H |  |  |  |  |  |  |  |
| II 110 | section |  | Fugue [scores] on B-A-C-H |  |  |  |  |  |  |  |
| II 112 | section |  | Grave [scores] |  |  |  |  |  |  |  |
| II 114 | section |  | Notebook A. M. Bach (1725) No. 4 Minuet |  |  |  |  |  |  |  |
| II 115 | section |  | Notebook A. M. Bach (1725) No. 5 Minuet |  |  |  |  |  |  |  |
| II 122 | section |  | Notebook A. M. Bach (1725) No. 16 March |  |  |  |  |  |  |  |
| II 123 | section |  | Notebook A. M. Bach (1725) No. 17 Polonaise |  |  |  |  |  |  |  |
| II 124 | section |  | Notebook A. M. Bach (1725) No. 18 March |  |  |  |  |  |  |  |
| II 125 | section |  | Notebook A. M. Bach (1725) No. 19 Polonaise |  |  |  |  |  |  |  |
| II 129 | section |  | Notebook A. M. Bach (1725) No. 27 Solo per il cembalo |  |  |  |  |  |  |  |
| II 130 | section |  | Notebook A. M. Bach (1725) No. 28 Polonaise |  |  |  |  |  |  |  |
| II 131 | section |  | Notebook A. M. Bach (1725) No. 32 |  |  |  |  |  |  |  |
| II 133 | section |  | Musical clock [scores] No. 1 Fantasia |  |  |  |  |  |  |  |
| II 134 | section |  | Musical clock [scores] No. 2 Scherzo |  |  |  |  |  |  |  |
| II 135 | section |  | Musical clock [scores] No. 3 Bourlesca |  |  |  |  |  |  |  |
| II 136 | section |  | Musical clock [scores] No. 4 Trio |  |  |  |  |  |  |  |
| II 137 | section |  | Musical clock [scores] No. 5 L'Intrada della Caccia |  |  |  |  |  |  |  |
| II 138 | section |  | Musical clock [scores] No. 6 Continuazione della Caccia |  |  |  |  |  |  |  |
| II 139 | section |  | Musical clock [scores] No. 7 Il Fine delle Caccia I |  |  |  |  |  |  |  |
| II 140 | section |  | Musical clock [scores] No. 8 Il Fine delle Caccia II |  |  |  |  |  |  |  |
| II 141 | section |  | Musical clock [scores] No. 9 Song "O Gott die Christenheit" |  |  |  |  |  |  |  |
| II 142 | section |  | Musical clock [scores] No. 10 Psalm 110 |  |  |  |  |  |  |  |
| II 143 | section |  | Musical clock [scores] No. 11 Polonaise |  |  |  |  |  |  |  |
| II 144 | section |  | Musical clock [scores] No. 12 Polonaise Trio |  |  |  |  |  |  |  |
| II 145 | section |  | Musical clock [scores] No. 13 March |  |  |  |  |  |  |  |
| II 146 | section |  | Musical clock [scores] No. 14 March |  |  |  |  |  |  |  |
| II 147 | section |  | Musical clock [scores] No. 15 La Combattuta |  |  |  |  |  |  |  |
| II 148 | section |  | Musical clock [scores] No. 16 Scherzo |  |  |  |  |  |  |  |
| II 149 | section |  | Musical clock [scores] No. 17 Minuet |  |  |  |  |  |  |  |
| II 150 | section |  | Musical clock [scores] No. 18 Trio |  |  |  |  |  |  |  |
| III 177 | section |  | Prelude and Fugue |  |  |  |  |  |  |  |
| III 179 | section |  | Fantasia durch alle Tonarten gehend [scores] |  |  |  |  |  |  |  |
| III 180 | section |  | Fugue |  |  |  |  |  |  |  |
| III 181 | section |  | Fugue [scores] |  |  |  |  |  |  |  |
| III 182 | section |  | Passacaglia |  |  |  |  |  |  |  |
| III 183 | section |  | Notebook A. M. Bach (1725) No. 6 Rondeau |  |  |  |  |  |  |  |
| 1036 | work | 1731 (CPE) | Trio | D minor | Vl Hc (2Vl Bc) |  |  |  |  |  |
| 1037 | work | c. 1740s (JGG) | Sonata | C major | 2Vl Bc |  |  |  |  |  |
| III 173 | section |  | Invention |  |  |  |  |  |  |  |
| III 174 | section |  | Invention |  |  |  |  |  |  |  |
| III 175 | section |  | Invention |  |  |  |  |  |  |  |
| III 176 | section |  | Invention |  |  |  |  |  |  |  |
| III 184 | section |  | Sonata |  |  |  |  |  |  |  |
| III 185 | section |  | Sonata |  |  |  |  |  |  |  |
| III 186 | section |  | Sonata [scores] |  |  |  |  |  |  |  |
| III 187 | section |  | Sonata (Trio) [scores] |  |  |  |  |  |  |  |
| III 188 | section |  | Sonata (Concerto) |  |  |  |  |  |  |  |
| I 23 | section |  | Concerto [scores] |  |  |  |  |  |  |  |
| III 189 | section |  | Concerto [scores] |  |  |  |  |  |  |  |
| Anh. N | section |  | New additions to the Anhang |  |  |  |  |  |  |  |
| — | section |  |  |  |  |  |  |  |  |  |
| 655b | work | 1708–1789 | chorale setting "Herr Jesu Christ, dich zu uns wend" (alternative version "a" in BGA) |  | Organ |  |  |  |  | 1684 |
| 655c | work | 1708–1789 | chorale setting "Herr Jesu Christ, dich zu uns wend" (alternative version "b" in BGA) |  | Organ |  |  |  |  | 1684 |
| 813a | work |  | French Suites, No. 2 – Version B (early version): No. 6 Menuet II | C minor | Keyboard |  |  |  |  | 105, 127, 383, 384, 385, 386, 387, 388, 1161, 1162, 1163, 1164, 1165, 1166, 1167, 1168, 1169, 1170 |
| deest | section |  | Motet Der Gerechte kömmt um (Wer ist der, so von Edom kömmt/39; funer. motet?) |  |  |  |  |  |  |  |
| deest | section |  | Passion Weimarer Passion |  |  |  |  |  |  |  |
| deest | section |  | Passion Jesus Christus ist um unsrer Missetat willen verwundet (St Mark Passion pastiche, Weimar version) |  |  |  |  |  |  |  |
| deest | section |  | Passion Jesus Christus ist um unsrer Missetat willen verwundet (St Mark Passion pastiche, 1st Leipzig version) |  |  |  |  |  |  |  |
| deest | section |  | Passion Wer ist der, so von Edom kömmt |  |  |  |  |  |  |  |
| deest (8/6*) | movement | c. 1735 | chorale setting "Liebster Gott, wenn werd ich sterben" | E♭ major | SATB |  |  |  |  |  |
| deest | section |  | Passion Jesus Christus ist um unsrer Missetat willen verwundet (St Mark Passion pastiche, 2nd Leipzig version) |  |  |  |  |  |  |  |
| deest | section |  | Kyrie–Gloria Mass arranged from Missa sine nomine a 6 |  |  |  |  |  |  |  |
| deest | section |  | Klavierbüchlein WFB No. 30: Bass sketch |  |  |  |  |  |  |  |
