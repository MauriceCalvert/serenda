\version "2.24.4"

\header {
  title = "Chromatic Fantasia in E-flat minor"
  subtitle = "For harpsichord"
  tagline = ##f
}

upper = \absolute {
  \key d \minor
  \time 4/4
  \tempo 4 = 79

  % 1–8. The call, its answer, and a half-close.
  r4 a'16 d'' f'' e'' d'' cis'' d'' a' f' a' d'' f'' |
  e''8 cis'' a'4 r8 e''16 f'' g'' e'' cis'' a' |
  bes'8 d'' f''16 es'' d'' c'' bes'4 r8 f''16 d'' |
  bes'16 g' bes' d'' g'' f'' es'' d'' cis''8 e'' a''4 |
  a''16 f'' e'' d'' a' d'' f'' a'' d''' c''' bes'' a'' g'' f'' e'' d'' |
  bes'8 d'' g''4 f''16 es'' d'' c'' bes' a' g' f' |
  e'16 g' bes' cis'' e'' d'' cis'' bes' a'8 f' d'4 |
  e'8 a' cis'' e'' cis''16 b' cis'' d'' e''4 |

  % 9–16. Recitative and enharmonic turn.
  \tempo 4 = 76
  f''4. e''8 d''8. cis''16 d''4 |
  a''8 g''16 f'' e''8 f'' d''4. r8 |
  d''8. es''16 d''8 bes' f''4. e''8 |
  e''4 cis''8. d''16 cis''4 r4 |
  d''4. es''8 d''16 c'' bes' a' bes'4 |
  c''8 ees'' fis'' a'' ees''4 r4 |
  bis'8 dis'' fis'' a'' gis''8. fis''16 dis''4 |
  cis''4 gis'8 cis'' e''4. dis''8 |

  % 17–24. C-sharp minor opens out and turns towards A.
  \tempo 4 = 79
  e''16 gis'' cis''' gis'' e'' dis'' cis'' b' gis'8 e'' cis''4 |
  a'16 cis'' fis'' a'' gis'' fis'' e'' dis'' cis''8 a' fis'4 |
  gis'8 bis' dis''8. fis''16 e''8 dis'' gis''4 |
  e''16 cis'' gis' cis'' e'' gis'' cis''' b'' a'' gis'' fis'' e'' dis'' e'' cis'' b' |
  gis'8. a'16 gis'8 e' cis''16 e'' gis'' e'' cis'' b' gis' e' |
  a'8 cis'' e''4 r8 e''16 fis'' a'' gis'' fis'' e'' |
  d''8 b' gis'16 a' b' d'' e'' d'' cis'' b' gis'8 b' |
  a'4 r8 e''16 fis'' g'' e'' cis'' a' e''4 |

  % 25–36. The gesture returns and climbs into the close.
  \tempo 4 = 82
  b'16 e'' gis'' b'' d''' cis''' b'' gis'' a'' gis'' e'' cis'' e''8 a' |
  bes'16 d'' f'' bes'' a'' f'' d'' bes' g'' f'' es'' d'' c'' bes' a' g' |
  bes'8. c''16 d''8 g'' f''16 es'' d'' c'' bes' a' bes' d'' |
  e''8 cis'' a'16 b' cis'' d'' e'' g'' a'' g'' f'' e'' d'' cis'' |
  d''8 a'16 d'' f'' a'' d''' a'' f'' e'' d'' a' f'8 a' |
  bes'16 d'' f'' bes'' a'' g'' f'' es'' d'' f'' bes'' f'' d'' c'' bes' a' |
  bes'16 d'' g'' bes'' d''' c''' bes'' a'' g'' f'' es'' d'' c'' bes' a' g' |
  a'16 cis'' e'' a'' e'' g'' a'' cis''' e''' d''' cis''' b'' a'' g'' f'' e'' |
  \tempo 4 = 72
  d''8 a''16 g'' f'' e'' d'' cis'' d''8 f'' a''4 |
  bes''8 g'' es'' d'' cis''16 d'' e'' f'' g''8 bes'' |
  a''16 bes'' a'' g'' f'' e'' d'' cis'' d'' e'' cis'' a' cis''4 |
  d''8 a' f' a' d''2\fermata \bar "|."
}

lower = \absolute {
  \key d \minor
  \time 4/4
  <d f a>2. a,4 |
  <a, cis e>2 e4 a, |
  <bes, d f>2 f4 bes, |
  <g, bes, d>2 <a, cis e> |
  <f, a, d>4 a, d f |
  <g, bes, d>2 <bes, d g>4 d |
  <cis e g>4 e g <a, cis e> |
  <a, cis e>1 |

  <d f a>2 f4 <a, d f> |
  <c d f>2 <a, d f>4 f |
  <bes, d f>2 <d f>4 f |
  <a, cis e>2 <e g>4 a, |
  <g, bes, d>2 <d g>4 bes, |
  <fis, a, c>4 <c ees fis> <ees fis a> a, |
  <gis, bis, fis>2. <dis fis>4 |
  <cis e gis>2 <gis, cis>4 e |

  <cis e gis>4 gis, cis e |
  <fis, a, cis>4 cis a, fis, |
  <gis, bis, fis>2 dis4 gis, |
  <cis e gis>4 e gis e |
  <cis e gis>2 gis,4 cis |
  <a, cis e>4 e cis a, |
  <e gis b>2 <d gis>4 e |
  <a, cis e>2 cis4 e |

  <e gis b>4 gis <a, cis e> cis |
  <bes, d f>4 f d bes, |
  <g, bes, d>2 d4 g, |
  <a, cis e>4 e g a, |
  <d f a>4 a, f, a, |
  <bes, d f>4 f d f |
  <g, bes, d>4 bes, d g |
  <a, cis e>2 e4 g |
  <f a d'>4 d a, d |
  <g, bes, d>2 <a, cis e>4 e |
  <a, cis e>2. <a, cis g>4 |
  <d f a>1\fermata
}

\score {
  \new PianoStaff <<
    \new Staff \with { midiInstrument = "harpsichord" } { \transpose d ees \upper }
    \new Staff \with { midiInstrument = "harpsichord" } { \clef bass \transpose d ees \lower }
  >>
  \layout { }
  \midi { }
}
