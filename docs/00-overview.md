# Overview

**Liberation: Captive II**, Byte Engineers for Mindscape International, 1994,
Amiga CD32. One `MODE1/2048` data track of **82,502 sectors — 169 MB — and ten
Red Book audio tracks** of another 34 minutes. It is by a very long way the
largest data track in this series of CD32 documentation, and the first disc on
which the game data is not a rounding error next to the soundtrack.

The disc holds 187 files in ten directories: one 240 KB game executable, three
in-house shared libraries that are the 3D engine, **three procedural
generators the game runs as separate programs**, 71 wall-graphics banks, 41
files of 3D geometry, a dialogue system with its own bytecode, and **three and
a quarter hours of digitised speech recorded twice over**.

## What the disc says about itself

The first string in the game executable is the whole provenance:

```
$VER: Liberation : Ratt V2.02 : Wyvern V2.00c :
(c) 1993 ( The Byte Engineers.  The rights of Antony Crowther and Ross Goodley
to be identified as the authors of this program are hereby asserted.
: Friday 08-Apr-94 09:35:08 )
```

That answers the two version numbers in the dump's filename in one line.
**They are two people, not two components.** `Ratt` is Antony Crowther, whose
demo-scene and Gremlin-era handle it has been since the C64; `Wyvern` is the
name on all three shared libraries (`MATH 1.2 (C) Wyvern 1992`, `VECTOR 1.5`,
`TRIDEE 1.3`), which are Ross Goodley's half of the program. Each half carries
its own version number and the disc prints both.

It also dates the build to the second, and that date is worth keeping: the
executable was linked **1994-04-08 09:35:08** and the ISO was cut
**1994-04-15 09:39:39**, seven days later — while the executable's own
directory record on the disc reads **1992-02-05**. The binary is the control
that proves its own datestamp wrong (section [03](03-filesystem.md)).

## The shape of the program

| | |
|---|---|
| Boot | `s/startup-sequence` → `c/FreeAnim` → `c/Liberation` |
| Front end | `c/Liberation`, 1,984 bytes, runs `c/PlayASP` on the intro and then launches the game |
| Game | `/captiveII`, 245,628 bytes, 4 hunks, 1,356 relocations, **181 library calls across nine libraries** |
| Fallback | `/backup/CaptiveII` and `/backup/{City,Plot,Building}Gen`, byte-identical copies the code names as second choices |
| 3D engine | `libs/vector.library` (blitter), `libs/tridee.library` (geometry), `libs/math.library` (512-entry sine table, integer square root, perspective divide) |
| Generators | `/CityGen`, `/PlotGen`, `/BuildingGen` — separate executables the game runs to build each city and plot |
| Display | its own Intuition screen; AmigaDOS alive throughout; on the CD32 six bitplanes, **64 colours at 24 bits** through `LoadRGB32`; `LoadRGB4` for older machines |
| Akiko | **untouched** — zero pointer loads of `$00B80000` and zero references to the C2P port in any code hunk on the disc |
| Save | the console's own memory, through `nonvolatile.library` (item `Lib` / `SG`); a reset-surviving RAM disk as the second choice ([12](12-open-questions.md), 9) |
| Speech | 1,248 lines, recorded in two voices, 194.9 minutes, 91.2 % of everything on the disc |

## The four working days the disc records

Sorted by timestamp the directory is a build log ([03](03-filesystem.md)):

```
1993-11-02 15:27:57   Demo.vfx, Demo11.x3d, FatAnt.x3d      three test objects
1993-11-04 03:33:32   Wall01.VGM ... Wall71.VGM             71 files in 35 seconds
1993-11-25 02:33:54   shop1/Voice1.SAM ... endgamet         all 20 speech files, 49 minutes
1993-12-22 16:53:34   libs/, geometry, fonts, text          the bulk of the game
1994-01-03 23:33:22   CityGen, then the shop/bar/bank sets
1994-01-12 13:04:04   BuildingGen 1.3
1994-01-23 19:17:58   cte.txt                               the last file written
1994-04-08 09:35:08   captiveII linked                      (from the binary, not the directory)
1994-04-15 09:39:39   the master
```

Between 3 January and 12 January the project changed its name: `CityGen`'s
version string reads `$VER: CityGen 1.12 (CaptiveII : Monday 03-Jan-94
02:17:04)` and `BuildingGen`'s reads `$VER: BuildingGen 1.3 (Liberation :
Wednesday 12-Jan-94 12:59:16)`. The build system prints the project name, and
the project name changed from *Captive II* to *Liberation* in those nine days.
Every other name on the disc — the volume assign `CaptiveII:`, the executable
`captiveII`, the floppy volumes `CaptiveII_Disk1`..`4` — is from before.

## Where to go next

| Doc | Contents |
|---|---|
| [01-disc-image.md](01-disc-image.md) | The cue sheet, ten audio tracks, the sector map, and the largest data track in the series |
| [02-trademark-block.md](02-trademark-block.md) | The `.TM` block; a fifth disc with the same 2,048 bytes |
| [03-filesystem.md](03-filesystem.md) | ISO 9660 field by field, and an executable that disproves its own datestamp |
| [04-boot-chain.md](04-boot-chain.md) | A boot script that mounts a recoverable RAM disk, and two programs that open `freeanim.library` |
| [05-compression.md](05-compression.md) | The census, and the `RNC\2` container that is not RNC ProPack |
| [06-executables.md](06-executables.md) | Nine libraries, 181 calls, the backup-copy fallback, and Akiko measured to zero |
| [07-3d-engine.md](07-3d-engine.md) | Three Wyvern libraries, the sine table, the perspective divide, and 40 geometry files |
| [08-graphics.md](08-graphics.md) | `ImgA`, `AmSp`, `CHAR`, and 10,792 pre-rendered wall sprites |
| [09-text-system.md](09-text-system.md) | The text bytecode, the generators, and a note to translators that shipped |
| [10-audio.md](10-audio.md) | 34 minutes of Red Book, 195 minutes of speech, 46 sound effects |
| [11-leftovers.md](11-leftovers.md) | The archaeology |
| [12-open-questions.md](12-open-questions.md) | Everything unresolved, with the measurement beside it |
