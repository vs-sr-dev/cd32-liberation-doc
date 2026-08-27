# Audio

Four places to look, and this disc uses three of them.

## Red Book — ten tracks, 34 minutes

2,064.9 seconds across ten tracks, 154,864 sectors, all 44.1 kHz 16-bit
stereo (section [01](01-disc-image.md)). `captiveII` opens `cd.device` and
holds a message port called **`ASP CD Port`**, and `c/playasp` opens
`cd.device`, `cdtv.device` **and** `audio.device` and holds `ASP Audio Port`.
So the two programs talk over named message ports and the CD audio is driven
from whichever of them owns the drive.

## Digitised speech — 195 minutes, 91 % of the disc

Five directories, each with a matched pair of banks:

```
Char1/     Voice1.SAM 30,951,426    Voice2.SAM 39,784,606    566 lines
shop1/     Voice1.SAM 27,420,346    Voice2.SAM 45,163,932    601 lines
newChar/   Voice1.SAM  4,023,376    Voice2.SAM  4,528,846     71 lines
EndGame/   Voice1.SAM    420,108    Voice2.SAM    405,412      5 lines
endgamet/  Voice1.SAM    359,524    Voice2.SAM    405,412      5 lines
                                                 ------------
                                                 1,248 lines x 2 voices
                                                 153,462,988 bytes
                                                 194.9 minutes
```

A `.SAM` is **a run of ordinary IFF `FORM 8SVX` samples with nothing between
them** — no container header, no index, no padding. The `.LOG` beside it is
the index:

```
'  LG'
ULONG  file offset of line 0
ULONG  file offset of line 1
...
ULONG  the file size                   -- a sentinel, so line i is [off i, off i+1)
```

[`tools/speech.py`](../tools/speech.py) reads both, and
[`notes/speech-index.md`](../notes/speech-index.md) is the full table. The two
`.LOG` files in a directory always have the **same number of entries**, so the
same script was recorded twice.

**The numbering is shared with the dialogue bytecode**, and the two halves
agree without either having been decoded from the other. Counting distinct
`0xB1` speech markers in the compiled text against lines in the `.LOG`
([`tools/text.py`](../tools/text.py),
[`notes/text-records.md`](../notes/text-records.md)):

| Directory | distinct `0xB1` indices | range | lines in `Voice1.LOG` |
|---|---:|---|---:|
| `Char1` | 566 | 0..565 | **566** |
| `shop1` | 602 | 0..23473 (one spurious) | **601** |
| `newChar` | 71 | 0..70 | **71** |
| `EndGame` | 5 | 0..4 | **5** |

**Voice1 and Voice2 are two different recordings, not two encodings.** The
sample rates say so:

| | Voice1 | Voice2 |
|---|---|---|
| `Char1` | 10,054–11,621 Hz, five distinct rates | 15,040–15,980 Hz, three rates |
| `shop1` | 7,365–15,980 Hz, **fifteen** distinct rates | 13,064–18,451 Hz, six rates |
| `newChar` | 10,054–16,726 Hz | 15,040–15,980 Hz |
| `EndGame`, `endgamet` | 19,886 Hz | 19,886 Hz |

Voice 1 lives around 10–11 kHz and Voice 2 around 16 kHz, and neither is a
resample of the other: `Char1` is 2,814 seconds in Voice 1 and 2,512 in
Voice 2 for the same 566 lines, so they are different performances of
different lengths. Every clip carries its own rate in its own `VHDR`, and
`shop1/Voice1` uses fifteen of them across 568 clips — the rate was chosen
per line, to fit a budget, one clip at a time. Compression byte is 0 on all
2,433 clips: **raw 8-bit signed PCM, nothing packed**.

The obvious reading is a male and a female actor, with the game choosing by
the gender of the NPC it generated — the dossier template has
`^XIzv=1[he|she]` and `^XIzc=1[Male|Female]` all through it, so gender is a
first-class variable of the generator.

### 63 lines nobody recorded

An entry of `0xFFFFFFFF` in a `.LOG` is a line with no clip. There are 63:

```
Char1     Voice1  20 missing
shop1     Voice1  33 missing
shop1     Voice2   4 missing
newChar   Voice1   5 missing
newChar   Voice2   1 missing
```

Fifty-eight of the sixty-three are Voice 1 and five are Voice 2, so one of the
two sessions finished and the other did not. The missing indices cluster —
`shop1/Voice1` is short at 29/33/35, then 110/114/116, then 305/307/311/313,
then 380/382/384, then a run of eight between 512 and 524, then six between
584 and 600 — which is what a script with a few unrecorded *speakers* looks
like rather than a few unrecorded lines. The line numbers are listed in
[`notes/speech-index.md`](../notes/speech-index.md).

`endgamet/` is a near-duplicate of `EndGame/`: identical `.txt`, identical
`Voice2.SAM` (SHA-1 `6dd47dcc6599…`), and a `Voice1.SAM` that is 60 KB
shorter. Two takes of the ending, both pressed.

## Sound effects — 46 samples, three banks and an archive

`Samples.BIN`, `Samples0.BIN` and `Samples1.BIN` are the same container with a
count word in front:

```
UWORD  sample count
FORM 8SVX x count
```

and the walk lands on the file size to the byte in all three
([`tools/samples.py`](../tools/samples.py)):

| File | samples | seconds | rates |
|---|---:|---:|---|
| `Samples.BIN` | 27 | 13.79 | twenty distinct, 1,883 to 17,633 Hz |
| `Samples0.BIN` | 6 | 5.36 | 5,006 / 6,357 / 7,867 / 8,442 Hz |
| `Samples1.BIN` | 6 | 3.51 | 4,463 / 5,593 / 5,965 / 6,369 / 15,980 / 16,726 Hz |

The game's filename table holds `:Samples.BIN` and `:Samples%.BIN` with a
literal `%`, so `Samples0` and `Samples1` are per-something banks selected by a
digit.

Seven more are inside `intro.sty`, sitting as plain `FORM 8SVX` among the
packed scripts and, unlike everything in `Samples*.BIN`, **named**:

| | bytes | rate | seconds |
|---|---:|---:|---:|
| `Shoot.SAM` | 2,137 | 8,363 | 0.26 |
| `tone_p.sam` | 693 | 8,363 | 0.08 |
| `bumb_p.sam` | 369 | 8,363 | 0.04 |
| `ping_p.sam` | 1,963 | 8,363 | 0.23 |
| `slam_p.sam` | 15,927 | 8,363 | 1.90 |
| `PickUp.sam` | 1,745 | 9,131 | 0.19 |
| `StepOut.sam` | 5,647 | 15,362 | 0.37 |

Five of the seven share one rate and one naming convention (`_p`), which is
one recording session; the other two do not.

Their `VHDR`s are worth a line because they are wrong. The `sCompression`
byte reads **3 and 4** on these seven, and IFF 8SVX defines only 0 (none) and
1 (Fibonacci delta); `oneShotHiSamples` reads twice the sample count. The
`Samples*.BIN` banks have `sCompression = 0` and `oneShotHiSamples = 0` with
the length in `repeatHiSamples` instead, which is also not what the
specification says. Two in-house converters, two different sets of junk in the
same header, and nothing on the disc reads those fields — the game gets the
length from the `BODY` chunk and the rate from the one field both converters
did fill in. See [12-open-questions.md](12-open-questions.md).

## What is not here

**No ProTracker module.** Zero hits for `M.K.`, `M!K!`, `FLT4`, `4CHN`,
`6CHN` or `8CHN` at offset 1080 of anything on the disc — and yet
`captiveII`'s filename table holds

```
:mod.ingame
```

immediately after `:WALL*.VGM` and immediately before `:MainSP.Img`, in the
Amiga `mod.<name>` convention, and
there is no such file. **The in-game music was a tracker module and the CD32
release replaced it with Red Book audio, leaving the name behind.** That is
the floppy release showing through, and it is one of five such traces
(section [11](11-leftovers.md)).

`AUD0LCH` and `AUD0VOL` are written absolutely by both `captiveII` (4 times)
and `c/playasp` (7 times), so Paula is driven by hand for the speech and the
effects while the CD plays the music.
