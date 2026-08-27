# The disc image

## The cue sheet

Eleven tracks: one `MODE1/2048` data track and ten audio tracks, with a
two-second pregap before track 2 and none after.

```
CATALOG 0000000000000
FILE "... (Track 01 of 11) ...iso" BINARY
  TRACK 01 MODE1/2048
    INDEX 01 00:00:00
FILE "... (Track 02 of 11) ...wav" WAVE
  TRACK 02 AUDIO
    PREGAP 00:02:00
    INDEX 01 00:00:00
  ... tracks 03-11, no pregaps
```

**`CATALOG 0000000000000` — thirteen zeros**, syntactically valid and meaning
nothing. This is the second disc in the series to do that (The Speris Legacy
is the other); Dragonstone omits the line entirely and Marvin, Prey and
Legends all carry real UK EAN-13s. The field has three states, and the
presence of the line is not evidence of a catalogue number.

## The tracks

Reproduce with [`tools/tracks.py`](../tools/tracks.py).

| Track | Bytes | Sectors | Seconds |
|---|---:|---:|---:|
| 01 data | 169,175,040 | 82,605 in the image, **82,502 declared** | — |
| 02 | 65,310,336 | 27,768 | 370.2 |
| 03 | 23,011,968 | 9,784 | 130.5 |
| 04 | 10,593,408 | 4,504 | 60.1 |
| 05 | 30,914,688 | 13,144 | 175.3 |
| 06 | 43,257,984 | 18,392 | 245.2 |
| 07 | 32,194,176 | 13,688 | 182.5 |
| 08 | 37,462,656 | 15,928 | 212.4 |
| 09 | 47,999,616 | 20,408 | 272.1 |
| 10 | 36,559,488 | 15,544 | 207.3 |
| 11 | 36,935,808 | 15,704 | 209.4 |
| **audio total** | **364,240,128** | **154,864** | **2,064.9 s = 34:24.9** |

All ten are 44,100 Hz 16-bit stereo, as Red Book requires.

## How much of a CD this is

```
data track        82,502 sectors   24.8 % of a 74-minute (333,000-sector) disc
pregap                150 sectors
audio            154,864 sectors   46.5 %
                 ---------------
total            237,516 sectors   71.3 %
```

**This is the largest CD32 data track in the series by a factor of 1.4 over
the next largest** (Prey CD32, 59,787 sectors) and by a factor of 34 over
Legends. It also inverts the pattern the first six discs established. On
Dragonstone, Marvin, Speris and Legends the disc is a floppy game plus
whatever audio the budget allowed; here the *data* is 24.8 % of the disc on
its own, and the audio, at 46.5 %, is the smaller half of what is actually
stored.

**But read the next number before concluding that the game is 169 MB.**
Broken down by file type, of 168,272,839 bytes of files:

| | bytes | share |
|---|---:|---:|
| `*/Voice{1,2}.SAM` — digitised speech | 153,462,988 | **91.2 %** |
| `Wall01..71.VGM` — wall graphics | 11,911,386 | 7.1 % |
| everything else — code, geometry, text, fonts, samples | **2,898,465** | **1.7 %** |

So the honest reading is that Liberation is the first disc in this series
whose *bulk* is neither Red Book audio nor a floppy game: it is
**digitised speech stored as ordinary files**, exactly as Prey's is, at two
and a half times Prey's volume. The game itself — every executable, every
library, all 41 geometry files, all four sprite containers, both fonts, every
text file and every sound bank — is 2.9 MB, which is between Speris (4.5 MB)
and Dragonstone (2.7 MB). Section [10](10-audio.md) has the speech breakdown.

## The sector map

Built against the *declared* volume size, from the directory rather than the
image ([`tools/sectormap.py`](../tools/sectormap.py)):

```
image       82,605 sectors (169,175,040 bytes)
declared    82,502 sectors
files 187, directories 10
claimed 82,270, unclaimed 232
  unclaimed 82,270-82,501 (232 sectors), 0 non-zero bytes
beyond the declared volume: 103 sectors, 0 non-zero bytes
```

Two numbers here are worth recording because they break patterns the platform
notes had started to treat as fingerprints.

**The unclaimed run inside the volume is 232 sectors, not 32.** Marvin, Prey
CD32, Speris and Legends all leave exactly 32 zero sectors at the end of the
volume and the platform notes had that as an ISOCD 1.04 fingerprint on four
discs. This is a fifth ISOCD 1.04 disc and it leaves **232**. The fingerprint
does not survive; what survives is "a run of zeros at the end", which is much
weaker.

**The image overruns the declared volume by 103 sectors.** The notes record a
recurring overrun of exactly 152 on three discs and 106 on a fourth. 103 is a
new value. Both differences are entirely zero, so nothing is lost either way —
but build the map against the declared size, or 335 sectors of nothing read as
unclaimed space that means something.

The volume itself starts where the descriptors leave off, with no gap:

```
  0-15   system area, all zero
 16, 17  the primary volume descriptor, written twice, byte for byte
 18      the descriptor terminator
 19      the M path table
 20      the L path table
 21      the trademark block (2,048 bytes)          <- outside the file system
 22-25   the root directory (8,192 bytes, four blocks)
 26-     files
```
