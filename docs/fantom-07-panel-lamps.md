# FANTOM-07 panel lamps

Date: 2026-11-28. Status: measured on one FANTOM-07. Each
statement is marked **observed** (seen in a capture or on the panel) or **inferred** (reasoned, not tested).

## What was measured

1. Lamp map: a script lit one lamp at a time (all others off) and the person at the keyboard named
   the control whose lamp was lit. The answers are in
   [fantom-07-panel-lamps-2026-11-28-answers.tsv](fantom-07-panel-lamps-2026-11-28-answers.tsv)
   (lamp number, control name; a dash means nothing lit). Lamps 0 to 131 are in the file; an earlier walk of 132 to 300 found nothing lit.
2. Trace: the stock panel application was traced while the panel was operated (button presses, PAD
   MODE, pad colors). Only the lamp words it wrote were decoded. The decode is incomplete: the trace
   truncated long writes, so the last words of many bursts are missing (often pads 3 and up on a mode
   change). The decoded words are in
   [fantom-07-panel-lamps-2026-11-28-decoded.txt](fantom-07-panel-lamps-2026-11-28-decoded.txt)
   (time since the first lamp word, lamp, mode, level).

## Lamp numbers (observed)

Lamps run from 1 to 131. Lamps 0, 55 and 57 light nothing; no lamp above 131 lit anything.

| Lamp | Control |
|---|---|
| 1 | ['TEMPO green'] |
| 2 | ['TEMPO red'] |
| 3 | ['tone1'] |
| 4 | ['tone2'] |
| 5 | ['tone3'] |
| 6 | ['tone4'] |
| 7 | ['tone5'] |
| 8 | ['tone6'] |
| 9 | ['tone7'] |
| 10 | ['tone8'] |
| 11 | ['tone9'] |
| 12 | ['tone10'] |
| 13 | ['tone11'] |
| 14 | ['tone12'] |
| 15 | ['tone13'] |
| 16 | ['tone14'] |
| 17 | ['tone15'] |
| 18 | ['tone16'] |
| 19 | ['play'] |
| 20 | ['record'] |
| 22 | ['padMode'] |
| 23 | ['clipBoard'] |
| 24 | ['bank'] |
| 25 | ['hold'] |
| 26 | ['osc'] |
| 27 | ['amp'] |
| 28 | ['fx'] |
| 29 | ['lfo'] |
| 30 | ['pattern'] |
| 31 | ['group'] |
| 32 | ['song'] |
| 33 | ['trRec'] |
| 34 | ['rhythmPattern'] |
| 35 | ['param'] |
| 36 | ['filterType'] |
| 37 | ['LPF'] |
| 38 | ['HPF'] |
| 39 | ['BPF'] |
| 40 | ['PKG'] |
| 41 | ['WRITE'] |
| 42 | ['masterFx'] |
| 43 | ['motionalPad'] |
| 44 | ['dawCtrl'] |
| 45 | ['MENU'] |
| 46 | ['sceneSelect'] |
| 47 | ['sceneChain'] |
| 48 | ['zoneView'] |
| 49 | ['singleTone'] |
| 50 | ['shift'] |
| 51 | ['exit'] |
| 52 | ['enter'] |
| 53 | ['panLevel'] |
| 54 | ['ctrl'] |
| 56 | ['assign'] |
| 58 | ['zone9to16'] |
| 59 | ['zoneSelect'] |
| 60 | ['split'] |
| 61 | ['chordMemory'] |
| 62 | ['arpeggio'] |
| 63 | ['transpose'] |
| 64 | ['octaveDown'] |
| 65 | ['octaveUp'] |
| 66 | ['slider button 1 green'] |
| 67 | ['slider button 2 green'] |
| 68 | ['slider button 3 green'] |
| 69 | ['slider button 4 green'] |
| 70 | ['slider button 5 green'] |
| 71 | ['slider button 6 green'] |
| 72 | ['slider button 7 green'] |
| 73 | ['slider button 8 green'] |
| 74 | ['slider button 1 red'] |
| 75 | ['slider button 2 red'] |
| 76 | ['slider button 3 red'] |
| 77 | ['slider button 4 red'] |
| 78 | ['slider button 5 red'] |
| 79 | ['slider button 6 red'] |
| 80 | ['slider button 7 red'] |
| 81 | ['slider button 8 red'] |
| 82 | ['S1'] |
| 83 | ['S2'] |

Lamp 21 answered twice ("padMode" and "sampling") and lamp 22 also answered "padMode": the two
lamps next to each other are one PAD MODE button and one SAMPLING button, and the walk did not
settle which number is which (unresolved). Lamps 66 to 81 are the slider buttons: 66 to 73 green 1 to 8,
74 to 81 red 1 to 8. Lamps 82 and 83 are S1 and S2.

Pads: each of the 16 pads has three lamps, one per color channel (observed):

| Channel | Lamps for pad 1 to 16 |
|---|---|
| red | 84 to 99 |
| green | 100 to 115 |
| blue | 116 to 131 |

So pad n uses lamps 83+n, 99+n and 115+n. The three words of one pad are sent in the same millisecond (observed).

## Lamp words carry a level (observed)

A lamp word names the lamp, a mode and a level. The level is 0 to 255, not on/off:

- Plain buttons: the panel application sends mode 1 with level 150 for lit, and level 0 (mode 1 or
  mode 0) for off. Level 255 was seen on two lamps.
- Pad colors are the three channel levels mixed. Pad 1, as seen (red, green, blue):

| Color | Levels |
|---|---|
| pink (at start and after leaving PAD MODE) | 212, 20, 90 |
| teal (PAD MODE) | 0, 51, 16 |
| light blue | 27, 115, 153 |
| dim orange-yellow | 63, 31, 0 |
| green | 13, 48, 2 |
| white | 204, 204, 204 |
| dim white | 64, 64, 64 |
| red | 240, 0, 0 |
| orange (pad 2) | 255, 50, 0 |

  A dim copy of a color uses about a quarter of the level (64 against 240 to 255, observed on red and orange).
- Matching of these colors to the pad modes is by order in the sequence and by how the values look
  (inferred, not timed against the panel). Orange-yellow, yellow and a brighter teal were not decoded
  because their words were truncated (unobserved).
- Flash (mode 2): pad 13 received one burst with mode 2, level 240 on all three channels (white). The
  next words, 2.2 s later, set pink again in mode 1. Nothing repeated in between, so the flash looks
  like a command and not like the application toggling the lamp (observed: the single burst and the
  later pink; inferred: that mode 2 is a timed flash; whether it flashes once or until changed is not known).
  Writing mode 2 to the panel has not been tried.
- TEMPO (lamp 1) blinks in the trace as short lit and off pairs about every 0.55 s (observed).

## Other words (observed, not understood)

Other lamp-word numbers appeared in the trace (0x8b, 0x8c) around a screen change. They are not
lamps; no relation to any light was shown.

## For an implementation

A host that only knows on and off needs a level (0 to 255) and the three channel levels for pads. The
mode-2 flash is untested.
