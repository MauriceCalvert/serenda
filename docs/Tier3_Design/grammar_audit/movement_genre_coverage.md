# Bach movement genre coverage

This record explains the movement-level catalogue labels added in the November review. The sources below justify the new matches, and the coverage counts describe that review's population.

The November 2026 catalogue review adds 11 score- or catalogue-attested movement
forms. It also sets aside the single-form label on the combined Passacaglia and
Fugue, BWV 582/1. The starting preferred BWV population had 778 labelled movements
out of 1,318. The catalogue projection with the updated work labels gives 788 of
1,318, with 530 blank movement genres. Parent work genres remain available separately.

## Sources and encoded matches

| BWV | Movement genre | Identification |
| --- | --- | --- |
| 588/1 | canzona | The named, undivided organ Canzona in D minor. The canonical source has one window. [Neue Bach-Ausgabe score listing](https://imslp.org/wiki/Category:Pages_with_items_from_edition_%22Neue_Bach-Ausgabe_(Bach,_Johann_Sebastian)%22) |
| 596/3 | fugue | Third of five separately encoded segments. The organ score lists it as Fuga, and the selected third source contains 70 encoded bars. [Autograph score and movement list](https://imslp.org/wiki/Organ_Concerto_in_D_minor,_BWV_596_(Bach,_Johann_Sebastian)) |
| 597/2 | gigue | Second of two encoded movements, in 12/8. The score identifies it as Gigue. [Urtext score](https://imslp.org/wiki/Organ_Concerto_in_E-flat_major,_BWV_597_(Bach,_Johann_Sebastian)) |
| 909/2 | fugue | The second and separately encoded part of the work the catalogue titles *Concerto e Fuga*. [Bach-Gesellschaft score listing](https://imslp.org/wiki/Bach-Gesellschaft_Ausgabe) |
| 931/1 | prelude | Undivided prelude from the notebook for Wilhelm Friedemann. The canonical source has one window. [Notebook score](https://imslp.org/wiki/Klavierb%C3%BCchlein_f%C3%BCr_Wilhelm_Friedemann_Bach_(Bach,_Johann_Sebastian)) |
| 932/1 | prelude | Undivided prelude fragment from the same notebook. The canonical source has one window. [Notebook score](https://imslp.org/wiki/Klavierb%C3%BCchlein_f%C3%BCr_Wilhelm_Friedemann_Bach_(Bach,_Johann_Sebastian)) |
| 977/3 | gigue | Third of three separately encoded movements, in 12/8, headed Giga. [Bach-Gesellschaft score](https://imslp.org/wiki/Concerto_in_C_major,_BWV_977_(Bach,_Johann_Sebastian)) |
| 1053/2 | siciliano | Second movement, in 12/8, headed Siciliano. [Autograph and Bach-Gesellschaft score](https://imslp.org/wiki/Concerto_for_Harpsichord,_BWV_1053_(Bach,_Johann_Sebastian)) |
| 1061/3 | fugue | Separately encoded finale, headed Fuga. Vivace in the score. [Bach-Gesellschaft score](https://imslp.org/wiki/Concerto_for_2_Harpsichords_in_C_major,_BWV_1061_(Bach,_Johann_Sebastian)) |
| 1063/2 | siciliano | Second marker window of the three-harpsichord concerto, titled Alla Siciliana in the MIDI and score. [Neue Bach-Ausgabe score](https://imslp.eu/files/imglnks/euimg/b/b9/IMSLP831063-PMLP719625-bachNBAVII%2C6.pdf) |
| 1077/1 | canon | The undivided *Canone doppio sopr' il soggetto*. The canonical source has one window. [Neue Bach-Ausgabe score listing](https://imslp.org/wiki/Category:Pages_with_items_from_edition_%22Neue_Bach-Ausgabe_(Bach,_Johann_Sebastian)%22) |

BWV 588, 931, 932 and 1077 use the established standalone inheritance rule. The
remaining seven use explicit movement ordinals. Attribution is independent of form
and follows the existing catalogue entries. Seven additions can already be projected
from the existing database. The other four require the updated work-level entries,
which the rebuild reads from the catalogue.

The [catalogue reassessment](genre_catalogue_reassessment.md) documented BWV 582's
293-bar combined span. An explicit title-only movement entry now prevents the
standalone rule from supplying the work's `passacaglia` genre to the full span.

BWV 1055/2 remains a Larghetto with a blank movement genre. The preferred MIDI
filename supplies an extra Siciliano description, while the score supplies the
tempo heading. The catalogue header now records that distinction. [Score and
Larghetto part](https://imslp.org/wiki/Harpsichord_Concerto_No.4,_BWV_1055_(Bach,_Johann_Sebastian))

Blank movement genres still include tempo-only designations, compound spans,
uncertain ordinal joins and vocal scoring or function names. The corpus keeps
work types such as concerto, cantata, sonata and variation at work level. The
blind predictions supply hypotheses about musical structure. The catalogue
adds a genre when its source identifies a form and the encoded span is verified.

## Effect on the saved blind predictions

The historical test scored 724 of its 1,264 movements. The catalogue-aware
single-form score excluded the combined BWV 582 span and had 723 cases. Of
the 11 additions, ten were options in the original blind menu. The saved
predictions have five exact and five family hits among those ten. In this
retrospective comparison the total rises to 262/733 exact (35.7%) and
322/733 by family (43.9%).

Canzona was outside the original menu. Its reference addition can be used in
a future test. The model's earlier fugue call for BWV 588/1 records the
imitative writing the packet exposed, and the catalogue supplies the
canzona label. This is a coverage update to the saved predictions. No new
predictions entered the comparison.

## Rebuild verification

The staged rebuild reproduced the 1,318 preferred BWV movement keys, selected
source hashes, note and actuator counts, origins and metre fields. The exact
genre diff contained the 11 additions and the one composite correction above.
The 89 regenerated DCML MIDI files matched the previous corpus's hashes. The
32 focused catalogue, coverage and ordinal-agreement checks passed.
The full canonical certification then passed with zero violations.
