# Graphics

Four container formats, all in-house, none compressed, all planar and all
**plane-separated** — all of plane 0, then all of plane 1. Nothing on this disc
is interleaved and nothing is chunky.

## `ImgA` — the sprite containers

`MainSp.img` (158 images), `backpack.img` (176), `3dView.img` (23) and
`taxi.img` (4). [`tools/img.py`](../tools/img.py).

```
'ImgA'
UWORD  image count
ULONG  offset of each image, from the start of the file
```

and each image:

```
UWORD  0
UWORD  width in pixels
UWORD  height in rows
UWORD  flags       -- the high byte is the number of plane slots, always 6
UWORD  total size, header included
UWORD  plane offset x 6      -- relative to this header
BYTE[] the planes
```

Rows are word-aligned, so a 21-pixel-wide image has a 4-byte plane row. The
format has one idea in it and it is a good one:

> **A plane offset of zero means the plane is all zeros and is not stored, and
> two slots may hold the same offset and share one buffer.**

The size field counts only the distinct non-zero planes, which is why
`total = 14 + distinct × planeSize` and not `14 + 6 × planeSize`. Counting
*distinct* non-zero plane pointers per image:

| File | images | 6 buffers | 5 | 4 | 3 | 2 | 1 | stored | six full planes | saved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `MainSp.img` | 158 | 62 | 18 | 28 | 26 | 1 | 23 | 51,460 | 77,052 | **1.50:1** |
| `backpack.img` | 176 | 119 | 24 | 32 | 1 | — | — | 46,908 | 50,508 | 1.08:1 |
| `taxi.img` | 4 | 4 | — | — | — | — | — | 15,984 | 15,984 | 1.00:1 |

So the container gets **up to 1.5:1 for free**, with no codec, no
decompression time and no buffer, purely by not storing empty or duplicated
planes. On a disc where 2.9 MB of 169 is game data that is not a saving that
mattered — but it is 1992 thinking, and it is part of why nothing here needed
a cruncher.

Rendered at six planes plane-separated, `backpack.img` is exactly what its
name says: droid heads, chests, left and right arms, left and right legs, and
inventory objects, matching the part names in `ObjText.txt`
(`HE>[HEAD] CH>[CHEST] LA>[LEFT ARM] RA>[RIGHT ARM] LL>[LEFT LEG] RL>[RIGHT LEG]`).
`taxi.img` is four images of 192×22, 192×27, 192×27 and 188×35 at six planes.

`3dView.img` uses a **second, nested layout**: its 23 entries each begin with
a count word and a run of 16-bit sub-offsets before the image headers start,
so it is a container of containers. Its images are 14 pixels wide and 74 to
244 rows tall — the vertical furniture around the 3D viewport. The nesting is
described but not fully parsed;
see [12-open-questions.md](12-open-questions.md).

## `AmSp` — the sprite banks

`gamemenu.spr` and the 71 `WallNN.VGM`. There is no header documentation to
work from, so the format below is the arithmetic `captiveII` performs at hunk
`0x25208`, which walks the file and **rewrites each header in place** as it
goes:

```
025208  movea.l (a4),a0
02520A  movea.l 4(a4),a1
02520E  move.l  (a0)+,d0
025210  cmp.l   #'AmSp',d0
025216  bne.s   .fail
025218  move.w  (a0)+,d0          ; sprite count
02521A  subq.w  #1,d0
02521C  move.l  a0,(a1)+          ; record the sprite's address
02521E  move.w  (a0),d1           ; w0
025220  add.w   d1,d1             ; bytes per row = w0 * 2
025222  bcc.s   .even
025224  subq.w  #1,d1             ;   ...minus one if bit 15 of w0 was set
.even:  move.w  d1,(a0)           ; write it back
025228  move.w  2(a0),d2          ; height
02522C  move.w  4(a0),d3          ; plane count
025230  move.w  6(a0),d4          ; flags
025234  move.w  d3,-(a7)
025236  mulu.w  d1,d2             ; plane size
025238  move.w  d2,4(a0)          ; write it back
02523C  mulu.w  d2,d3
02523E  addi.w  #10,d3
025242  move.w  d3,6(a0)          ; total size, write it back
025246  move.w  (a7)+,8(a0)       ; plane count, into the spare word
02524A  subi.w  #10,d3
02524E  tst.w   d4
025250  bpl.s   .nomask
025252  add.w   d2,d3             ; flags negative: one more plane, a MASK
.nomask:addi.w  #11,d3
025258  bclr    #0,d3             ; round the record length up to even
02525C  adda.w  d3,a0
02525E  dbf     d0,$2521C
```

So the record is

```
UWORD  w0      bytes per row = w0*2, minus one if bit 15 was set (odd widths)
UWORD  height
UWORD  planes
UWORD  flags   negative -> one extra plane follows: a one-bit mask
UWORD  spare   (the loader writes the plane count back here)
BYTE[] plane 0, plane 1, ..., [mask]
```

and the record occupies `10 + planes×planeSize (+planeSize if masked)`,
rounded up to even. Banks concatenate: a file may hold several `AmSp` blocks
back to back. [`tools/amsp.py`](../tools/amsp.py) walks them with exactly that
arithmetic.

**`gamemenu.spr`** is one bank of one sprite: **320 × 109, five planes, no
mask**, 21,810 bytes — and the file is 21,880, so there are **64 bytes of
slack after the walk**. Those 64 bytes are a **32-entry `$0RGB` palette**:

```
0000 0334 0556 0778 099a 0bbc 0dde 0fff 0777 0410 0500 0101
0111 0112 0223 0445 0754 0620 07f3 0f33 0040 0742 0ff0 0c73
0200 0550 0310 0660 0711 0321 0371 0770
```

Thirty-two entries for a five-plane image, every value ≤ `0x0FFF`, so **12-bit
colour with no AGA depth at all**, and it is not Extra-Half-Brite (entries
32–63 do not exist). This is the only palette stored anywhere on the disc as
data; the others are tables inside the executable, and the CD32's is a 24-bit one
([below](#what-the-display-is)).

## The 71 wall banks, and what they actually are

Every `WallNN.VGM` is **exactly 167,766 bytes**, and the walk lands on that
figure to the byte in all 71:

```
bank 0 @0         42 sprites   41,510 bytes
bank 1 @41510     45 sprites   60,426 bytes
bank 2 @101936    24 sprites   28,858 bytes
bank 3 @130794    41 sprites   36,972 bytes
walk ends at 167766, file is 167766 bytes, slack 0
```

**All 71 files share that geometry exactly** — same four banks, same 152
sprites, same width, height, plane count and mask flag for every one. Only the
pixels differ. That is 10,792 sprites across the family, all four planes plus
a one-bit mask, in sizes from 16×12 to 96×100.

Rendered, they are not tiles. They are **pre-rendered perspective views of one
wall face** — the same arched, windowed facade skewed and foreshortened at
dozens of angles and distances, each one a trapezoid with a mask.

That settles what the "3D" in this game is. `vector.library` is a Blitter
program (section [07](07-3d-engine.md)); the city's polygons come out of the
`.x3g` files; and the *surfaces* of the buildings are not texture-mapped at
run time at all. They are blitted from a bank of pre-computed projections,
picked by view, with a mask for the edges. What the four banks divide the 152
sprites *by* is not settled — distance is the obvious reading, and the sprite
sizes in bank 2 (up to 96×100) against bank 3 (mostly 16 wide) fit it — but
the disc does not say. 11.9 MB — 7.1 % of everything on it — is that lookup
table.

## `CHAR` — the two fonts

`0Liberation.FNT` and `1Liberation.FNT`, both 1,836 bytes.
[`tools/fnt.py`](../tools/fnt.py).

```
'CHAR'
UWORD  114     glyph count
UWORD  1
UWORD  8       row pitch
UWORD  2       bitplanes
repeat 114 times, once per plane:
    UBYTE width in pixels
    UBYTE row[7]
```

Sixteen bytes a glyph: two eight-byte records, each a width byte and seven
rows of an eight-bit bitmap. Both records of a glyph carry the same width, so
glyphs are at most eight pixels wide and the font is proportional — widths run
from 2 to 8.

Plane 1 is not a mask and not an outline: it is a second colour that traces
the letterforms one row down and one column across, so **the font is a
two-plane, four-colour face with its own shading baked in**. Glyph 0 is the
space and the glyphs run straight up the ASCII table from `0x20`:

```
  1 0x21 '!' w=4  :.:      | :.:      | :.:      |  .       |          |  .       |
  3 0x23 '#' w=6   . .     | .....    |  . .     |  . .     | .....    |  . .     |
 16 0x30 '0' w=7  :....:   | ..  ..   | .. ...   | ... ..   | ..  ..   | :....:   |
 33 0x41 'A' w=7  :....:   | ..  ..   | ..  ..   | ......   | ..  ..   | ..  ..   |
                 (plane 0 = '.', plane 1 = ':', both = '#'; the seventh row
                  is blank on all four and is the descender line)
```

114 glyphs from `0x20` puts the last at **`0x91`** — twenty-three positions
past `z`. Those twenty-three are **accented Latin capitals**: A, E, O, U and
C with acute, grave, circumflex and diaeresis, and two more with descenders
that are cedillas. Nothing on the disc prints them: the shipped text is
English only, and every byte above `0x7A` in the text files is one of the text
system's own binary markers (section [09](09-text-system.md)), not a
character. They were drawn for a translation that this release does not
contain — and `PGE.txt` on the same disc is addressed to the translators who
would have needed them.

The two files are the same 114 glyphs at two weights: **109 of 114 glyphs have
a different width** between them and only 5 bitmaps are identical. The game's
filename table holds `:%Liberation.FNT` with a literal `%`, which it fills in
with the digit.

## What the display is

No executable on the disc writes a bitplane pointer, a colour register,
`BPLCON0` or `FMODE`. The screen is an Intuition screen, and the palette is loaded
through `graphics.library`: with `LoadRGB4`, the 12-bit call, at four places, and
with `LoadRGB32`, the 24-bit one, at two.

Which it is depends on the option `\a` and on the system's version
([06](06-executables.md)). On the CD32 it is `LoadRGB32`, on a screen of six
bitplanes that is not Extra-Half-Brite: 64 colours of their own, from a table of
24-bit ones. **So the CD32 version does use AGA, for its colours and for nothing
else**: no wide fetches, no eighth plane, no hardware register touched.

*This page said the opposite until December 2026: that `LoadRGB32` was never
called. It had been looked for at −858, and it is at −882.*
