\version "2.24.4"
\header {
  title = "Standard Prelude"
  subtitle = "C major"
  composer = "Sérenda"
  tagline = ##f
}
global = { \key c \major \time 3/4 }
upper = \absolute {
  \global \clef treble \tempo "Andante" 4 = 80
  e''8 g'' e'' d'' c''4 | d''4 f''8 e'' d'' r |
  f''4 e''8 d'' c''4 | d''2 r4 \break
  e''4 d''8 e'' g''4 | f''4 e'' c''8 r |
  d''8 f''16 e'' d''8 e'' f''4 | d''4 e'' d''8 r \break
  e''2 g''4 | f''2~ f''8 r |
  d''4 e''8 f'' g''4 | f''8 e'' d''4 c''8 r \break
  g''4 f''8 e'' d''4 | e''4 f'' d''8 r |
  f''8 e'' d''2 | e''4 c''2 \bar "|."
}
lower = \absolute {
  \global \clef treble
  c'2. | f4 a f8 r |
  a4 a a | g2 r4 |
  c'2 g4 | a2~ a8 r |
  g4 c' a | b c' g8 r |
  c'8 g a b c'4 | a8 f a g f r |
  b4 c' b | a f c'8 r |
  c'4 a b | c' a f8 r |
  a4 b g | c'2.
}
\score {
  \new PianoStaff <<
    \new Staff \with { midiInstrument = "harpsichord" } \upper
    \new Staff \with { midiInstrument = "harpsichord" } \lower
  >>
  \layout {}
  \midi {}
}
