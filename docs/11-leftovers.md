# Leftovers

Every CD32 disc documented in this series has turned out to be unswept. This
one is the least swept of the seven, and what survives on it is unusually
personal: a phone number, a project's old name, a note written for a
translation that never happened, and both authors' surnames inside a table of
random citizens.

## The four floppies, and the fifth volume

`captiveII`'s filename table ends with a run of volume names:

```
CaptiveII
CaptiveII_Disk1
CaptiveII_Disk2
CaptiveII_Disk3
CaptiveII_Disk4
Lib-Saves
```

Six names, and **only the first exists**: `CaptiveII:` is the assign the boot
script makes to `cd0:`. The other five are the A1200/A4000 floppy release —
four game disks and a **save disk** called `Lib-Saves`, whose name is the only
place on the disc where the word *Liberation* is abbreviated.

The disc names that release four separate ways.

1. The volume identifier in the ISO is **`Liberation_1`**, a volume-set name
   for a set of one.
2. `PlotGen` opens each of its three inputs twice, `CaptiveII:PGE.TXT` and
   then **`CaptiveII_Disk3:PGE.TXT`** — the CD path first, the floppy path
   second, and the fallback shipped. That places `PGE.TXT`, `DTE.TXT` and
   `CTE.TXT` on floppy 3.
3. `captiveII` carries the five volume names above.
4. Every path in the game is `CaptiveII:`-relative, which is an assign made
   for a floppy set and pointed at a CD.

## The game changed its name between 3 and 12 January 1994

The build system stamps the project name into every `$VER:` string:

```
$VER: CityGen 1.12 (CaptiveII :  Monday 03-Jan-94 02:17:04)
$VER: BuildingGen 1.3 (Liberation :  Wednesday 12-Jan-94 12:59:16)
$VER: Liberation : Ratt V2.02 : Wyvern V2.00c : ... Friday 08-Apr-94 09:35:08
```

`CityGen` on the 3rd still calls the project *CaptiveII*; `BuildingGen` on the
12th calls it *Liberation*. Somewhere in those nine days the title changed,
and nothing else on the disc followed: the executable is still `captiveII`,
the assign is still `CaptiveII:`, the floppy volumes are still
`CaptiveII_Disk1..4`, and the boot script's comment block still says
`CaptiveII: needs to be asigned to Liberation root` — a line written in the
middle of the rename, using both names in one sentence, with a typo.

## A demo build's refusal, in the shipped game

At hunk offset `0x546A` of `/captiveII`:

```
[Sorry, this is only a 1 disk demo.]
```

Bracketed, which is the text system's block syntax (section
[09](09-text-system.md)) — so it is not a debug `printf`, it is a **dialogue
record**, compiled into the retail executable, that the retail game can never
reach because it has four disks' worth of data on one CD. The demo build and
the shipped build were the same binary with a flag.

## A note to translators, with a phone number

`PGE.txt` opens with 384 words addressed to whoever would translate the game,
explaining the text-generation language control by control, signed **Ross
Goodley**, and ending

> *"...if you cannot make anything of it you phone me direct on (0742) ### ###
> and I can talk you through it."*

The subscriber digits are redacted here. The dialling code is not: `0742` was
Sheffield until PhONEday retired it on 16 April 1995, which dates and places
the note independently of everything else on the disc.

No translation shipped. Three separate things on the disc were built for one:

* the note itself;
* **twenty-three accented Latin capitals** in both fonts, at ASCII `0x7B` to
  `0x91`, which no shipped text prints (section [08](08-graphics.md));
* the generators' German, French and romanised-Japanese vocabulary —
  `Beobachter`, `Fernsehnachrichten`, `actualites`, `cha no mise`,
  `biru no mise`, `Terebi no Shimbun`, and a whole table of German surname
  roots.

## Both authors are in the random-name table

`captiveII` carries the surname list the game gives to procedurally generated
citizens:

```
$featherstonehaugh$patel$smythe$singh$meridew$sagan$murray$cherryh$chambers$
gaiman$cleese$simon$burkinshaw$forward$rector$alexy$jacobs$crowther$macleod$
leary$crowley$gibson$floyd$whittle$pitt$heath$goodley$chapman$palin$gilliam$
hake$turbot$
```

**`crowther`** and **`goodley`** — the two people the game's own copyright
string names as its authors. Around them: Carl Sagan, C. J. Cherryh, Neil
Gaiman, Robert L. Forward, William Gibson, Ken MacLeod, Timothy Leary, Aleister
Crowley; and `cleese`, `chapman`, `palin` and `gilliam` — four of the six
Pythons in a row. The first-name list has `Tone` in it, which is what Antony
Crowther is called.

Somewhere in Liberation's procedurally generated city there is a citizen
called Crowther and a citizen called Goodley, and the odds of meeting one are
1 in 32.

## Files the game names and the disc does not have

Checked by grepping every executable for filename-shaped strings and matching
them against the directory ([`tools/orphans.py`](../tools/orphans.py)):

| Named by | Not on the disc | What it was |
|---|---|---|
| `captiveII` | **`mod.ingame`** | the in-game ProTracker module, replaced by Red Book audio |
| `captiveII` | **`MainSP16.Img`** | a sixteen-colour variant of the main sprite set |
| `captiveII` | **`Wall.Log`** | an index for the wall banks, in the same format as `Voice1.LOG` |

(`mod.ingame` is found by reading the table rather than by the tool, whose
pattern wants an extension after the dot and this name puts it first.) It sits
between `:WALL*.VGM` and `:MainSP.Img`, and there is no tracker module
anywhere on the disc — no
`M.K.`, `M!K!`, `FLT4`, `4CHN`, `6CHN` or `8CHN` at offset 1080 of any file.

`MainSP16.Img` sits immediately after `:MainSP.Img`. `MainSp.img` is a
six-plane container; a `16` variant would be four planes. Something on the way
to release could display the game at sixteen colours and cannot any more.

`Wall.Log` is the most telling of the three. Everything else that comes in
numbered pieces on this disc has a `.LOG` index beside it, and the 71 wall
banks are opened through a template (`:WALL*.VGM`) with the digit patched in
instead. The index was designed and the loader ended up not needing it.

## Files on the disc that nothing names

| File | bytes | dated |
|---|---:|---|
| `/Demo.vfx` | 5,430 | 1993-11-02 15:27:57 |
| `/Demo11.x3d` | 1,914 | 1993-11-02 15:27:57 |
| `/FatAnt.x3d` | 3,668 | 1993-11-02 15:27:57 |
| `/BankVectors.x3g` | 4,594 | 1993-12-22 16:53:49 |
| `/BarVectors.x3g` | 6,030 | 1993-12-22 16:53:49 |
| `/ShopVectors.x3g` | 5,210 | 1993-12-22 16:53:50 |
| `c/CloseAnim` | 120 | 1993-11-02 15:59:44 |

**`Demo.vfx`, `Demo11.x3d` and `FatAnt.x3d` were written in the same second**
and nothing on the disc mentions any of them. `FatAnt.x3d` is a single `FORM
VCDO` with 52 vertices and a 2,806-byte polygon list; `Demo11.x3d` is 31
vertices; `Demo.vfx` is the `VFTX` texture table on its own, in the format
that is otherwise only found appended to `Objects.x3g`. **A test model, a
second test model and a test texture**, from an afternoon seven weeks before
the master, pressed onto a retail disc.

`BankVectors.x3g` is **byte-identical** to `0BankVectors.x3g` (SHA-1
`14d4bdc9b8c1…`). `BarVectors.x3g` and `ShopVectors.x3g` are the unprefixed
originals of families that were later split into four prefixed sets, and
differ from all four. The game names only the `0` form and patches the digit.
Three files from before the split, left behind.

`c/CloseAnim` is described in section [04](04-boot-chain.md): 120 bytes, the
documented `freeanim.library` one-liner, hand-written, with its `AL` and
`Panic` labels intact, on a disc whose boot script runs a different program to
do the same thing.

## Duplicated data that shipped

* **`/backup/CaptiveII`, `/backup/CityGen`, `/backup/PlotGen`,
  `/backup/BuildingGen`** — 292 KB of byte-identical second copies. Not a
  leftover: the code names them as fallbacks (section
  [06](06-executables.md)).
* **`DeskBord.ASP` is inside `intro.sty` twice**, at offsets `0x8095` and
  `0x3614D`, 30,247 bytes each, **byte-identical** (SHA-1
  `4a9a3b9cb96c…`). Two entries in the archive's directory point at two
  different copies of the same data. Two other entries — `HitComp.ASP` and
  `Phonecal.ASP` — have the same duplicate-directory-entry pattern but point
  at the *same* offset, which is what a second entry is supposed to look like.
  So one scene got copied where three got referenced twice. 30 KB of an
  archive wasted by a build script.
* **`endgamet/` duplicates `EndGame/`**: identical `.txt` and identical
  `Voice2.SAM`, with a different `Voice1.SAM`. Two takes of the ending
  conversation, both pressed, and the game's front end only names one
  (`End-Good.sty`, `End-Bad.sty` — neither directory).

## Boot-script comments and a commented-out line

```
;*****************************************************
;* CaptiveII: needs to be asigned to Liberation root *
;*****************************************************
...
;CaptiveII:c/dir >NIL: RRD:  (may be done by if not exists ...)
```

A banner comment with a typo and both project names in it, and a disabled
command with a note explaining why it is disabled. `c/dir` ships anyway, and
so does `c/Delete`, which nothing on the disc runs.

## Developer comments in the shipped text

The three source text files kept every comment:

```
^; Case of A=0-6...A=0 Normal node
^; A=1 Occupant is dead      ^; A=2 No Occupant
^; A=3 Attack                ^; A=4 Follow
^; A=5 Dead + Attack         ^; A=6 Dead + Follow
^;--- Flag E set means...
^;---Clue text begins here.....horrid business!---
^;a good path exists else skip to '|'
^; store 0 string term, 'S' next byte is security rating
^; security ratings are 0-7 easy to near impossible
^; requires definite artice          [sic]
^; have biased selection towards executive and fixer items
;Hacker Items Subroutine   ;Fixer Items Subroutine
;ShadowRunner items subr   ; Scholar items subr
; corporate executive items          ;-- Factory worker items
;cop items                 ;-- token subroutines
; anything is poss subr
```

`ObjText.txt` keeps its inline notes on the weapon table:

```
D1>[Brawling|1]      ;Short Sword
D2>[Swordsmanship|1] ;Long Sword
D7>[Sleight|1]       ;Parry
```

— three skills whose comments name a different weapon from the one the skill
is called after, which is a designer renaming things and leaving the old names
in the margin.

## Two version numbers, and neither is the game's

The dump is named `v2.02-2.00c` because the `$VER:` string carries both. They
are not a game version and a data version: they are **`Ratt V2.02`** and
**`Wyvern V2.00c`**, one per author, with the engine libraries carrying a
third set of numbers of their own (`MATH 1.2`, `TRIDEE 1.3`, `VECTOR 1.5`,
all `(C) Wyvern 1992`). Nothing on the disc states a version for *Liberation*.

## What the disc says about the people

* **Antony Crowther** and **Ross Goodley**, named in the game's copyright
  assertion as the authors of the program, and handled `Ratt` and `Wyvern` in
  the version string. Both in the random-surname table.
* **Kim Blake**, named with Ross Goodley in a second copyright assertion —
  compiled into four of the dialogue files as though it were a line of
  dialogue — as an author of *the text*. Named nowhere else on the disc.
* **D J Pocock**, in the ISO's data-preparer field, who ran the mastering
  tool. Named nowhere else on the disc, which makes this the first disc in the
  series whose preparer cannot be cross-checked against the game's own
  credits.
* **Mindscape**, in the publisher field, and buildable out of the company-name
  generator's own syllables (`Mind` + `Scape`).
