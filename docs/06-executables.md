# The executables

Twenty-five files on the disc carry the AmigaDOS hunk magic `00 00 03 F3`:
the game and its three generators, byte-identical backup copies of all four,
five in-house tools in `c/`, nine Commodore commands, and the three shared
libraries. [`tools/hunk.py`](../tools/hunk.py) reads them.

| File | hunks | code | data | bss | reloc32 | memory |
|---|---:|---:|---:|---:|---:|---|
| `/captiveII` | 4 | 225,396 | 14,684 | 32,396 + 40 | 1,356 | any, **40 bytes chip** |
| `/CityGen` | 2 | 10,824 | — | 4,888 | 1 | any |
| `/PlotGen` | 2 | 12,388 | — | 27,016 | 3 | any |
| `/BuildingGen` | 2 | 23,252 | — | 3,956 | 1 | any |
| `c/Liberation` | 3 | 1,848 | — | 3,156 + 64 | 9 | any, 64 chip |
| `c/playasp` | 3 | 21,048 | — | 1,768 + 72 | 23 | any, 72 chip |
| `c/warning` | 2 | 548 | 2,460 (declares 7,232) | — | 0 | any |
| `c/FreeAnim` | 2 | 2,788 | 348 | — | 9 | any |
| `c/CloseAnim` | 1 | 48 | — | — | 0 | any |
| `libs/vector.library` | 1 | 11,112 | — | — | 18 | any |
| `libs/tridee.library` | 1 | 7,096 | — | — | 21 | any |
| `libs/math.library` | 1 | 3,556 | — | — | 29 | any |

**Forty bytes of chip RAM.** That is the whole of `captiveII`'s static chip
allocation, in a fourth hunk that is almost certainly one copper list or one
audio structure. Everything the display and the blitter need is allocated at
run time. Compare Marvin, which claims 1.57 MB of a CD32's 2 MB before the
program does anything.

**No `HUNK_DEBUG` and no `HUNK_SYMBOL` anywhere except in `c/`.**
`c/FreeAnim` keeps its SAS/C `HEADDBGV01` block, `main.c` and `_main`;
`c/CloseAnim` keeps `AL` and `Panic`. The game, the generators and all three
libraries were stripped.

**1,356 relocations in 225 KB of code, and four hunks with a real DATA and BSS
split.** That is a compiled-and-linked program with a proper data section, not
the single-hunk hand-written assembler Dragonstone and Prey ship. The
assembler is still hand-written in places (the decruncher, the sprite walker),
but the program as a whole is structured.

## Nine libraries and 181 calls

`captiveII` keeps every library base in one A5-relative globals block, which
makes the `jsr d(a6)` calls resolvable rather than ambiguous:
[`tools/libcalls.py`](../tools/libcalls.py) walks the code, tracks the last
thing loaded into A6, and attributes each vector call to it. The bases were
read out of the open sequence at hunk `0x1C6AC`.

```
$150(a5)  dos.library          $160(a5)  vector.library     $3350(a5) lowlevel.library
$154(a5)  SysBase              $164(a5)  tridee.library     $34A0(a5) math.library
$158(a5)  intuition.library    $168(a5)  nonvolatile.library
$15C(a5)  graphics.library
```

| Library | calls | vectors used |
|---|---:|---|
| exec | 55 | `OpenLibrary`×2, `CloseLibrary`×2, `OpenDevice`×3, `CloseDevice`×4, `DoIO`×5, `SendIO`×3, `WaitIO`×3, `AbortIO`, `FindTask`×4, `SetTaskPri`, `AllocSignal`×3, `FreeSignal`×3, `Wait`, `WaitPort`, `GetMsg`×4, `ReplyMsg`×4, `AllocMem`, `AllocAbs`, `FreeMem`×2, `AvailMem`, `SetIntVector`×2, `AddIntServer`, `RemIntServer`, `Forbid`, `CacheClearU` |
| dos | 46 | `Open`×7, `Close`×10, `Read`×8, `Write`×2, `Seek`, `Input`, `Lock`×5, `UnLock`×5, `Examine`×2, `ExNext`, `Info`, `CurrentDir`×2, `SetComment` |
| intuition | 19 | `OpenScreen`×2, `CloseScreen`, `MoveScreen`×4, `ScreenToFront`, `RethinkDisplay`×3, `OpenWindow`, `CloseWindow`, `SetPointer`×2, `ClearPointer`, `GetPrefs`, `CloseWorkBench`, `OpenWorkBench` |
| graphics | 19 | `LoadRGB4`×4, **`LoadRGB32`×2**, `WaitTOF`×4, `GetSprite`×3, `MoveSprite`, `FreeSprite`×3, `OwnBlitter`, `DisownBlitter` |
| **vector** (in-house) | 15 | all four of its exports; −42 alone is called twelve times |
| **tridee** (in-house) | 10 | five of its seven exports |
| **lowlevel** | 7 | `ReadJoyPort`×2, `AddKBInt`, `RemKBInt`, `SystemControlA`, `AddVBlankInt`, `RemVBlankInt` |
| **math** (in-house) | 6 | its rotate (×5) and its integer square root |
| **nonvolatile** | 4 | `GetCopyNV`, `FreeNVData`, `StoreNV`, `DeleteNV` — one call each, through `$168(a5)`; `GetNVInfo` is a fifth, made with the base already in A6 |

*Corrected in December 2026: the table of vectors this census was first made with
had been written from memory, and most of its names were shifted by a few entries.
The counts and the offsets were right. The names now come from Commodore's own
headers, and the calls have been watched running, in
[pc-liberation](https://github.com/vs-sr-dev/pc-liberation).*

**All the opens go through `OpenLibrary` (−552), not `OldOpenLibrary`
(−408)**, which is what Marvin, Prey, Gloom and Guardian use, and which
requests no version. This one asks — with `moveq #0,d0`, so it asks for
version zero, which is the same thing, but through the modern vector. There
are exactly two `OpenLibrary` call sites: one shared by the seven libraries
opened in the block at `0x1C6AC`, and one for `lowlevel.library` at
`0x1E000`.

**Two of the nine opens are guarded by the same flag.**

```
1C6AC   lea     nonvolatile_name.l,a1
1C6B2   moveq   #0,d0
1C6B4   tst.b   $3299(a5)
1C6B8   bne.s   .skip                    ; flag set -> do not open it
1C6BA   bsr.s   open
.skip:  move.l  d0,$168(a5)

1E000   clr.l   $3350(a5)
1E004   lea     lowlevel_name(pc),a1
1E008   moveq   #0,d0
1E00A   tst.b   $3299(a5)
1E00E   bne.s   .skip
1E010   movea.l 4.w,a6
1E014   jsr     -552(a6)
1E018   move.l  d0,$3350(a5)
```

`$3299(a5)` gates **`nonvolatile.library` and `lowlevel.library` and nothing
else** — which is to say, exactly the two CD32-specific modules, exactly the
two that a plain A1200 running Workbench 3.0 does not have. And they are the
only two opens whose failure is not fatal: the other seven are followed by
`beq` to the give-up path, these two are not. So the game runs without them,
degrades gracefully, and has a switch that turns them off on purpose.

## Akiko: measured, and absent

The checklist warns that the byte pattern `00 B8 00` is not evidence and that
the test which means something is a pointer load or a reference to the
chunky-to-planar port. Over the code and data hunks of every executable and
library on the disc
([`tools/scan.py --akiko`](../tools/scan.py)):

| | count |
|---|---:|
| `lea $00B80000,aN` (any A register) | **0** |
| `movea.l #$00B80000,aN` (any A register) | **0** |
| any reference to `$00B80038` or `$00B8003C`, the C2P port | **0** |
| the identification constant `$C0DE0000` | **0** |
| the byte pattern `00 B8 00 xx`, anywhere in code or data | 7 |

Those seven are all coincidence and all identifiable: four in `captiveII`'s
tables (`00 0a 00 b8 00 b8 00 b8 00 10`, a run of parameters), two in
`vector.library` where `3d 6e 00 b8 00 ca` is `move.w $B8(a6),$CA(a6)` — a
stack-frame displacement — one in `c/setpatch`, one in `captiveII`'s data
hunk. Over the whole 169 MB image there are 364 occurrences of the longword
`00 B8 00 00` and six of `00 B8 00 38`; **every one of them is inside a
`Wall*.VGM` pixel bank, a `.x3g` vertex table, or a relocation table.**

**Liberation does not use Akiko.** This is the sixth CD32 disc in the series
and the fifth to leave the chip alone completely; the sixth, Dragonstone,
reaches `$B80000` as the **CD-ROM controller** and not for chunky-to-planar.
Open question 5 of the platform notes asked specifically whether any CD32
title drives the chunky-to-planar hardware in the game, and Liberation was the
most plausible remaining candidate on this disc list — a first-person polygon engine on a 1994 CD32
release, from a studio whose two authors were both experienced Amiga
programmers. It does not. The reason is legible in the same executable: the
two CD32-only libraries are both behind a runtime flag, `The Game.info` is a
desktop entry point, and the four floppy volume names of the A1200 release are
compiled into the binary. **The same 245,628 bytes had to run on an A1200,
and Akiko exists only on the CD32.**

There is a second reason in the graphics: nothing on this disc is chunky.
Section [08](08-graphics.md) shows every sprite bank is plane-separated planar
already, and section [07](07-3d-engine.md) shows the renderer is the blitter
drawing pre-shaded polygons, not a span filler writing bytes. A C2P pass would
have had nothing to convert.

## The custom chips

Absolute `$00DFF0xx` references, by low byte
([`tools/scan.py --regs`](../tools/scan.py)) — the histogram, not the count of
`lea $DFF000,aN`, because a program that writes registers absolutely scores
zero on the latter:

| | `captiveII` | `c/playasp` | `vector.library` | `tridee.library` |
|---|---:|---:|---:|---:|
| total | 40 | 31 | **47** | **0** |
| `DMACON` / `DMACONR` | 8 | 9 | 2 | |
| `INTENA` / `INTREQ` | 12 | 10 | | |
| `VHPOSR` | 4 | 4 | | |
| `JOY0DAT` / `JOY1DAT` | **2** | | | |
| `AUD0LCH` / `AUD0VOL` | 4 | 7 | | |
| Blitter (`BLTCON0`…`BLTSIZE`, pointers, modulos) | | | **45** | |
| bitplane pointers, colour registers, copper | **0** | **0** | **0** | 0 |

Three readings fall straight out.

**`vector.library` is the blitter and nothing else.** Forty-five of its
forty-seven register references are `BLTCON0`, `BLTCON1`, `BLTAFWM`,
`BLTALWM`, the four channel pointers, the four modulos, `BLTADAT`, `BLTBDAT`
and `BLTSIZE`. It touches no bitplane pointer, no colour register and no
copper list. The 3D renderer is a blitter program.

**`tridee.library` touches no hardware at all.** It is pure geometry.

**`captiveII` reads the joystick port directly *and* through
`lowlevel.library`.** Two absolute reads of `JOY0DAT`/`JOY1DAT` alongside two
`ReadJoyPort` calls, which return the CD32 pad's seven buttons in one longword.
So the game uses the CD32 pad properly when the library is there and falls back
to reading the port itself when the flag at `$3299(a5)` says it is not — which
is the same A1200 compatibility story as the guarded opens. The keyboard is a
third input path: `AddKBInt` with the library, `keyboard.device` without it.

**The display is AmigaOS's, and the colours are AGA's.** No executable writes
`BPLxPTH`, `COLORxx`, `COP1LCH`, `BPLCON0` or `FMODE`: the screen is an Intuition
screen, and the palette goes in through `graphics.library`. There are two ways in,
and the game chooses at run time:

* `LoadRGB4`, 12 bits a colour, when the option `\a` is not on its command line or
  the system is older than version 39;
* **`LoadRGB32`, 24 bits a colour, otherwise** (hunk `0x1C9FC` and `0x1CAEA`), for
  a screen of six bitplanes that is not Extra-Half-Brite: **64 colours of their
  own**, which ECS cannot show. The table is in the executable at file offset
  `0x3BEAC`, three bytes a colour (`0C0C18 33333D 555561 777784` ...), and 97 of its
  192 components cannot be written in four bits.

`c/Liberation` passes `\a` on the CD32, so **the CD32 gets the AGA palette**. The
rest of the display is an Amiga game's that happens to run on a CD32.

`c/playasp` goes behind the system: it writes in the screen's `ColorMap`, and
while a film plays it changes the `MOVE`s of the copper list that graphics.library
has built, which it reaches from the screen's `ViewPort` (`DspIns`).

## `c/Liberation`, the front end

1,848 bytes of code that open `dos`, `intuition`, `graphics`, `tridee`, `math`
and `vector`, and hold five command lines and three program paths:

```
 \DYHA1RE0 -m^2 captiveII:StartUp.asp captiveII:Intro.sty
 \HRE0 -m^3 captiveII:End-Good.sty
 \HRE0 -m^4 captiveII:End-Bad.sty
 \HK captiveII:Loading.asp
CaptiveII:c/PlayASP
CaptiveII:CaptiveII
CaptiveII:BackUp/CaptiveII
```

So the front end is a dispatcher: it runs `c/PlayASP` with one of four
argument strings — intro, good ending, bad ending, loading screen — and it
runs the game. **And it names the game twice.** `CaptiveII:CaptiveII` and
`CaptiveII:BackUp/CaptiveII` are consecutive strings in the same table, and
`/backup/CaptiveII` is byte-for-byte identical to `/captiveII`
(SHA-1 `cdce4d20a1c3…`). The game executable does the same thing for the three
generators: its filename table reads

```
:CityGen  :PlotGen  :BuildingGen  :backup/CityGen  :backup/PlotGen  :backup/BuildingGen
```

in that order, and all three backup copies are byte-identical to their
originals.

**This is a shipped fault-tolerance mechanism, not a leftover.** The
timestamps confirm the intent from the other direction: each backup copy was
made four to six seconds after its original was built (section
[03](03-filesystem.md)). A 1994 double-speed CD drive that fails to read a
sector of the one file the game cannot run without is a support call; a second
copy 6,400 sectors away on the disc is 240 KB of insurance. It is the only
disc in this series that does it, and `backup/` — a directory name that looks
exactly like a developer's stray folder — is a deliberate part of the loader.

## The generators

Three separate AmigaDOS executables that `captiveII` runs by name.

```
$VER: CityGen 1.12 (CaptiveII :  Monday 03-Jan-94 02:17:04)
$VER: BuildingGen 1.3 (Liberation :  Wednesday 12-Jan-94 12:59:16)
```

`PlotGen` carries no version string and names its inputs instead:

```
CaptiveII:PGE.TXT          CaptiveII_Disk3:PGE.TXT
CaptiveII:DTE.TXT          CaptiveII_Disk3:DTE.TXT
CaptiveII:CTE.TXT          CaptiveII_Disk3:CTE.TXT
```

Two paths for each of its three inputs: the CD assign, and **`CaptiveII_Disk3:`**,
the third floppy of the A1200 release. The fallback shipped. It also reconstructs
part of the floppy layout for free: `PGE.TXT`, `DTE.TXT` and `CTE.TXT` were on
disk 3.

`CityGen` makes two library calls and opens `dos.library`; `BuildingGen` makes
none at all and has one relocation in 23 KB of code — a self-contained
computation with no OS involvement, which is what a procedural generator that
is handed a buffer and a seed looks like. What each of them produces is in
section [09](09-text-system.md).
