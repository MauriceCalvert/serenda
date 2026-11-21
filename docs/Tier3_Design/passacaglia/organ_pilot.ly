\version "2.24.4"

\header {
  title = "Passacaglia in D minor"
  subtitle = "Organ study"
  tagline = ##f
}

global = { \key d \minor \time 3/4 }
ground = \absolute { d2. | c2. | bes,2. | a,2. | }

upper = \absolute {
  \global
  \tempo 4 = 64
  R2.*4 |
  f'2 a'4 | e'4 g'2 | f'4 d'2 | e'4 a' cis'' |
  f'4 a'8 bes' a' f' | e'4 g'8 a' g' e' |
  d'4 f'8 g' f' d' | cis'4 e'8 f' e' cis' |
  a'2 d''4 | e''2 g'4 | f'2 d''4 | cis''2 e''4 |
  f''8 e'' d'' f'' a'' f'' | e'' g'' f'' e'' d'' e'' |
  d'' f'' e'' d'' c'' d'' | cis'' b' cis'' e'' d'' cis'' |
  f''4 a''8 g'' f'' d'' | e''4 c''8 d'' e'' g'' |
  f''4 d''8 c'' bes' d'' | cis''4 a'8 b' cis'' e'' |
  f'2 a'4 | g'2 e'4 | d'4 f'2 | cis'2. | d'2.\fermata \bar "|."
}

lower = \absolute {
  \global
  R2.*4 |
  R2.*4 |
  a2. | c'2. | f2. | a2. |
  f4 a8 bes a f | g4 c'8 b c' g |
  bes4 f8 g f bes | a4 e8 f e a |
  a2 d'4 | g2 c'4 | bes2 f4 | e2 a4 |
  d'2 a4 | c'2 g4 | bes2 f4 | a2 cis'4 |
  d'2. | e2. | bes2. | a2. | f2.\fermata
}

pedals = { \global \repeat unfold 7 { \ground } \absolute { d2.\fermata } }

\score {
  <<
    \new PianoStaff <<
      \new Staff \with { midiInstrument = "church organ" } { \upper }
      \new Staff \with { midiInstrument = "church organ" } { \clef bass \lower }
    >>
    \new Staff \with { midiInstrument = "church organ" } { \clef bass \pedals }
  >>
  \layout { }
  \midi { }
}
