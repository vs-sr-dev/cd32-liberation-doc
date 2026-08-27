# The file system and the dates

Reproduce with [`tools/pvd.py`](../tools/pvd.py),
[`tools/isofs.py`](../tools/isofs.py) and
[`tools/timestamps.py`](../tools/timestamps.py).

## The primary volume descriptor

Written twice, at sectors 16 and 17, byte for byte identical, with the
terminator at 18 — the one habit that crosses mastering tools.

| Field | Value |
|---|---|
| system identifier | `CDTV` — as on every CD32 disc in this series |
| volume identifier | `Liberation_1` |
| volume space size | **82,502** sectors (LE and BE agree) |
| logical block size | 2,048 |
| M path table | 19 (optional pointer: 19) |
| L path table | 20 (optional pointer: 20) |
| root directory | LBA 22, 8,192 bytes |
| publisher | `Mindscape` |
| data preparer | **`D J Pocock - ISOCD 1.04 by Pantaray, Inc. USA -`** |
| application identifier | `Liberation CD32` |
| creation date | **`1994-04-15 09:39:39.00 +00:00`** |
| modification / expiration / effective | NUL |
| string padding | NUL throughout |

Every ISOCD 1.04 habit the platform notes list is present: the duplicated
descriptor, the optional path-table pointers filled with the mandatory ones,
NUL padding where ISO 9660 asks for spaces, and a signed preparer field.

**The volume identifier has a `_1` on the end.** `Liberation_1` is a
volume-set name for a set that has only one member, and it is the first hint —
before any executable is opened — that this disc is a repackaging of something
that came on more than one volume. Section [11](11-leftovers.md) finds the
other four names inside the executable.

**The preparer names a person, and this time the person is not in the game.**
Six of seven discs in this series name someone in that box. `D J Pocock` does
not appear anywhere else on this disc: not in the credits text, not in a
version string, not in a file name. Every other named preparer so far
(Sajjad Majid, Stewart Gilray, Richard Teather) turns out to be findable in the
title's own data. This one is not, which is a reminder that the field names
whoever ran the tool and nothing more.

## The four epochs, and an executable that disproves its own date

197 directory records: 187 files and ten directories. They fall into three
groups.

**One record at the AmigaDOS 1978 epoch.** The root directory's own record
reads `4E 01 01 00 00 00 00` = `1978-01-01 00:00:00` — day zero of the
AmigaDOS `DateStamp`, on a machine whose clock had not been set. Exactly one
record on the disc has it, and it is the one ISOCD synthesises rather than
copies.

**Twelve records at 1992-02-05, and they are wrong.**

```
1992-02-05 14:50:23  D /libs
1992-02-05 14:50:47    /PlotGen
1992-02-05 14:50:47    /The Game.info
1992-02-05 14:50:47    /The Game
1992-02-05 14:50:48  D /backup
1992-02-05 14:50:48    /backup/PlotGen
1992-02-05 14:50:48  D /c
1992-02-05 14:50:48    /c/Liberation
1992-02-05 14:50:48    /c/playasp
1992-02-05 14:50:48    /captiveII
1992-02-05 14:50:49    /backup/CaptiveII
1992-02-05 15:05:34  D /newChar
```

Two years and two months before the master, on a title for a console announced
in July 1993 — the pattern the platform notes call "check before you call this
a dead clock battery". Here it can be checked, and the disc contains its own
control:

> **`/captiveII` carries a 1992-02-05 directory record and the file itself
> says `Friday 08-Apr-94 09:35:08`.**

The `$VER:` string is written by the build system at link time, and the binary
that carries it is the same binary the record describes. There is no earlier
release for the datestamp to have been inherited from, and no reading of
1992-02-05 that survives a build stamp from 1994 inside the same 245,628
bytes. So on this disc the answer is unambiguous: **a wrong clock**, on the
machine that assembled the final tree, on the twelve files copied there last.
`c/playasp` is in the same group and its own `$VER:` reads
`PlayASP Version 1.7 ( 07-Jul-93 )` — also later than its record.

This is the cleanest demonstration of the section-3 rule the format has
produced: a two-year-early date is a hypothesis, and the file's own version
string is the cheapest way to test it.

**The other 184 records carry real dates**, 1993-05-19 to 1994-01-23, and
sorted they are a work log.

```
1993-05-19 12:06:29   c/FreeAnim                        the oldest file on the disc
1993-06-17 14:40:04   c/Assign
1993-11-02 15:27:57   Demo.vfx, Demo11.x3d, FatAnt.x3d  three test objects, one second
1993-11-02 15:59:43   c/Delete, c/CloseAnim
1993-11-03 11:22:26   c/noopenwb
1993-11-04 03:33:32   Wall01.VGM
      ...             71 files
1993-11-04 03:34:07   Wall71.VGM                        35 seconds for 11.9 MB
1993-11-04 03:40:37   c/dir
1993-11-04 12:48:00   c/setpatch
1993-11-07 15:21:18   c/mount, Devs/Mountlist, c/relabel   the RAD: machinery
1993-11-09 03:01:20   end-bad.sty, end-good.sty
1993-11-17 18:44:53   intro.sty
1993-11-21 05:52:47   StartUp.ASP
1993-11-22 20:45:29   c/copy, c/makedir, s/Startup-sequence2
1993-11-23 05:23:42   s/startup-sequence
1993-11-23 19:54:09   gamemenu.spr
1993-11-25 02:33:54   shop1/Voice1.SAM
      ...             all twenty speech files
1993-11-25 03:22:02   endgamet/Voice2.SAM               49 minutes for 146 MB
1993-12-07 13:57:01   c/warning
1993-12-22 16:53:34   libs/vector.library
      ...             48 files: the libraries, the geometry, the fonts, the text
1993-12-22 19:53:53   3CityVectors.x3g
1994-01-03 15:10:20   loading.asp
1994-01-03 23:33:22   CityGen         and 23:33:28 backup/CityGen, six seconds later
1994-01-03 23:36:12   the Shop, Bar and Bank vector sets
1994-01-05 09:38:52   newChar/NewChar.txt
1994-01-07 14:37:08   libs/tridee.library
1994-01-11 23:05:10   ObjText.txt
1994-01-12 13:04:04   BuildingGen     and 13:04:08 backup/BuildingGen, four seconds later
1994-01-23 19:17:58   cte.txt                           the last file written
```

Three things fall out of the sort.

**The 71 wall banks were written in 35 seconds at 3:33 in the morning** —
11.9 MB in one batch export, one file every half second, which is a converter
running unattended rather than an artist saving.

**All twenty speech files were written in 49 minutes on the same night**,
02:33 to 03:22 on 25 November, 146 MB in one session. The order is
`shop1` → `Char1` → `newChar` → `EndGame` → `endgamet`, Voice1 before Voice2 in
every directory, and the two voices of a directory are seconds apart — so both
voices existed before the conversion ran, and the conversion ran once.

**The backup copies were made by hand, immediately after each build.**
`CityGen` at 23:33:22 and `backup/CityGen` at 23:33:28; `BuildingGen` at
13:04:04 and `backup/BuildingGen` at 13:04:08. Six seconds and four seconds
apart. Whoever built a generator copied it into `backup/` in the same breath,
which is exactly what you would do if the game were written to fall back on
that copy (section [06](06-executables.md)).

## The PVD date against the files it indexes

The descriptor is stamped `1994-04-15 09:39:39` and **every file it indexes is
older**, the newest by 82 days. That is the ordering an ISO cut from a finished
tree should have, and it is worth stating because it is not universal: on
Legends nine files are stamped two hours *after* the descriptor. Here the two
halves of the timestamp evidence agree, and the only disagreement on the disc
is the internal one described above.

The gap between the game's link stamp (1994-04-08 09:35:08) and the master
(1994-04-15 09:39:39) is **seven days and four and a half minutes**. The
community dump is named `(1994-04-08)`, which is the *build* date taken from
the executable's version string, not the date on the master.
