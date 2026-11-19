\version "2.24.4"
\header {
  title = "Standard Prelude"
  subtitle = "Ornamented variation in C major"
  composer = "Sérenda"
  tagline = ##f
}
global = { \key c \major \time 3/4 }
upper = \absolute {
  \global \clef treble \tempo "Allegretto" 4 = 92
  e''8 g''8 d''32 e''32 f''32 e''32 d''8 c''16 d''16 c''8 |
  d''16 c''16 d''8 g''32 f''16. e''8 d''8 r8 |
  e''8 f''32 e''32 f''16 e''8 d''8 c''4 |
  d''4 e''16 d''16 c''16 d''16 r4 | \break
  d''32 e''32 f''32 e''32 f''32 e''32 f''32 e''32 d''8 e''16 f''16 g''4 |
  e''8 f''8 e''16 f''16 e''8 c''8 r8 |
  d''8 f''16 e''16 d''8 e''8 f''16 e''16 f''8 |
  d''16 e''16 d''8 e''8 f''32 e''32 d''32 e''32 d''8 r8 | \break
  e''2 g''4 |
  f''2~ f''8 r8 |
  d''8 e''32 d''32 c''32 d''32 e''8 f''8 g''16 a''16 g''8 |
  f''8 f''32 e''16. c''8 d''8 c''8 r8 | \break
  e''32 f''32 g''16 a''32 g''32 a''32 g''32 f''8 e''8 d''8 e''32 d''32 c''32 d''32 |
  c''32 d''32 e''8. f''8. e''16 d''8 r8 |
  f''8 e''8 d''4 e''32 d''32 e''32 d''32 e''32 d''32 c''32 d''32 |
  e''16 f''16 e''8 c''2 \bar "|."
}
lower = \absolute {
  \global \clef treble
  c'2. |
  f4 a4 f8 r8 |
  a4 a4 a4 |
  g2 r4 |
  c'2 g4 |
  a2~ a8 r8 |
  g4 c'4 a4 |
  b4 c'4 g8 r8 |
  c'8 a32 g16. a8 b32 c'32 b16 c'4 |
  a8 f32 g32 f16 a8 g32 f32 g16 f8 r8 |
  b4 c'4 b4 |
  a4 f4 c'8 r8 |
  c'4 a4 b4 |
  c'4 a4 f8 r8 |
  a4 b4 g4 |
  c'2. \bar "|."
}
\score {
  \new PianoStaff <<
    \new Staff \with { midiInstrument = "harpsichord" } \upper
    \new Staff \with { midiInstrument = "harpsichord" } \lower
  >>
  \layout {}
  \midi {}
}
