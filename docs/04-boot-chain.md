# The boot chain

## `s/startup-sequence`

Twenty-two non-blank lines, and it is the most elaborate boot script in this
series by a wide margin. Every other CD32 disc documented here runs between
three and nine; this one mounts a device.

```
c:setpatch >NIL:
c:noopenwb
resident >NIL: c:assign

;*****************************************************
;* CaptiveII: needs to be asigned to Liberation root *
;*****************************************************

assign captiveII: cd0:

assign >NIL: libs: captiveII:Libs ADD
assign >NIL: c: CaptiveII:C

failat 99
CaptiveII:c/mount >NIL: RRD: from CaptiveII:DEVS/Mountlist

IF NOT EXISTS "RRD:s"
C:makedir >NIL: rrd:s
C:copy >NIL: captiveII:s/startup-sequence2 rrd:s/startup-sequence
C:copy >NIL: captiveII:c/WARNING RRD:
ENDIF

failat 20

;CaptiveII:c/dir >NIL: RRD:  (may be done by if not exists ...)

C:relabel >NIL: rrd: Ram_Reset
Resident >NIL: assign REMOVE

C:FreeAnim
C:Liberation
```

Two developer comments survive in it, one of them a spelling mistake
(`asigned`) and one a note-to-self about a line that is commented out.

**The volume is addressed by an assign named after the working title.**
`assign captiveII: cd0:` and then everything — `libs:`, `c:`, and every data
file the game opens — goes through `CaptiveII:`. The disc's own volume name is
`Liberation_1`; the assign is `CaptiveII:`; the game executable is
`captiveII`. The rename to *Liberation* (section [00](00-overview.md)) never
reached the plumbing.

## `RRD:` — the reset-surviving RAM disk

The interesting part, and nothing else on this format does it:

```
CaptiveII:c/mount >NIL: RRD: from CaptiveII:DEVS/Mountlist
```

`Devs/Mountlist` is eleven lines:

```
RRD:       Device = ramdrive.device
           Unit = 0
           Flags = 0
           Surfaces = 2
           BlocksPerTrack = 11
           Reserved = 2
           Interleave = 0
           LowCyl = 0  ;  HighCyl = 11
           Buffers = 5
           BufMemType = 1
```

`ramdrive.device` is AmigaOS's **recoverable** RAM disk — the one whose
contents survive a warm reset, normally mounted as `RAD:`. Twelve cylinders of
two surfaces and eleven blocks is 264 blocks of 512 bytes, **132 KB** of
reset-proof memory, `BufMemType = 1` meaning any memory.

The script then makes that RAM disk *bootable*:

```
IF NOT EXISTS "RRD:s"
C:makedir >NIL: rrd:s
C:copy >NIL: captiveII:s/startup-sequence2 rrd:s/startup-sequence
C:copy >NIL: captiveII:c/WARNING RRD:
ENDIF
C:relabel >NIL: rrd: Ram_Reset
```

`s/Startup-sequence2` is twelve bytes:

```
rrd:WARNING
```

So: on first boot the disc creates a bootable RAM disk called `Ram_Reset`
whose entire startup sequence is one command, `WARNING`. A CD32 reset boots
the highest-priority bootable device, and a recoverable RAM disk outranks the
CD. **If the machine is reset, the RAM disk boots instead of the disc and runs
`c/WARNING`.** The disc is protecting the player's game state from a reset,
and it is protecting it in the one place on a CD32 that survives one.

`c/warning` is a 3,060-byte hunk file with two hunks: 548 bytes of code and a
DATA hunk that declares 7,232 bytes and stores 2,460. The stored body is an
`RNC\2` container, 2,446 packed bytes unpacking to 7,184 — a program that
decrunches its own data hunk in place before drawing anything (section
[05](05-compression.md)). It opens `intuition.library` and
`graphics.library`; the text it draws is inside the packed hunk and is not
legible without a working decruncher.

## `c/` — fourteen commands, and two that are never run

| Command | `$VER:` | Run by |
|---|---|---|
| `c/Assign` | `assign 37.4 (25.4.91)` | the boot script, `The Game` |
| `c/CloseAnim` | none | **nothing** |
| `c/Delete` | `delete 37.8 (6.6.91)` | nothing |
| `c/FreeAnim` | none (SAS/C) | the boot script |
| `c/Liberation` | none | the boot script, `The Game` |
| `c/copy` | `copy 40.1 (9.2.93)` | the boot script |
| `c/dir` | `dir 37.5 (4.6.91)` | **commented out** in the boot script |
| `c/makedir` | `makedir 37.2 (5.4.91)` | the boot script |
| `c/mount` | `mount 40.1 (9.2.93)` | the boot script |
| `c/noopenwb` | `noopenwb 37.1 (3.11.93)` | the boot script |
| `c/playasp` | `PlayASP Version 1.7 ( 07-Jul-93 )` | `c/Liberation` |
| `c/relabel` | `relabel 37.2 (16.4.91)` | the boot script |
| `c/setpatch` | `setpatch 40.12 (16.9.93)` | the boot script |
| `c/warning` | none | the RAM disk's own boot script |

Commodore's commands span **April 1991 to February 1993** — `assign` 37.4 from
Workbench 2.04 next to `copy` and `mount` 40.1 from 3.1, which is the same
"whatever was to hand" assembly the platform notes record on Legends. The
SetPatch is 40.12 (16.9.93), byte-identical in version to Prey's; Marvin and
Legends ship 39.6 and Dragonstone 40.14. Five discs, four versions, still no
agreement.

`c/dir` ships and the line that would have run it is commented out, with a
note explaining why. `c/Delete` ships and nothing runs it.

## `freeanim.library`, twice

This disc has **two** programs for the CD32 boot animation and runs one of
them.

`c/FreeAnim`, 3,492 bytes, is a SAS/C 6 program — `HEADDBGV01` before the
first hunk, `main.c`, `_main`, `LINE` debug records — that opens
`dos.library`, `intuition.library` and `freeanim.library`, and its `ReadArgs`
template is

```
/auto/close/wait
```

which is the **third** sighting of that exact string on this format (Prey's
`c/freeanim` and `cdgsxl` 1.48 are the others). It is the same command-line
wrapper, circulating between studios. It also carries the standard AmigaDOS
break handling — `** User Abort Requested **`, `*** Break: `, `CONTINUE`,
`ABORT` — which nothing on a console can trigger.

`c/CloseAnim`, **120 bytes**, is the documented one-liner written by hand, and
its two symbols survived the link:

```
        lea     name(pc),a0
        moveq   #0,d0
        movea.l 4.w,a6
        jsr     -552(a6)        ; OpenLibrary
        tst.l   d0
        beq.s   Panic
        movea.l d0,a1
        jsr     -414(a6)        ; CloseLibrary
Panic:  moveq   #0,d0
        rts
name:   dc.b 'freeanim.library',0

HUNK_SYMBOL:  AL = 0x1C     Panic = 0x1A
```

48 bytes of code, no relocations, and it is `CloseLibrary(OpenLibrary(
"freeanim.library", 0))` — the exact idiom the *Amiga CD32 Developer Notes*
print, with the `tst.l d0` the notes say can be omitted, and with the error
path labelled `Panic` even though it does nothing but return zero. **The boot
script never runs it.** Nothing on the disc names it.

That makes nine sightings of the freeanim idiom across six CD32 discs, and
this is the first disc to carry two independent implementations of it and use
the larger one.

## `The Game` — the second entry point

The root holds `The Game.info` — an Amiga icon, magic `E3 10 00 01`, 2,500
bytes, with `DefaultTool = SYS:c/iconx` and a tool type `TAB=8` — and
`The Game`, the 169-byte AmigaDOS script it runs:

```
resident >NIL: c:assign

assign >NIL: captiveII: ""
assign >NIL: libs: captiveII:Libs ADD
assign >NIL: c: CaptiveII:C ADD

Resident >NIL: assign REMOVE

C:Liberation
```

The boot sequence minus `SetPatch`, minus `noopenwb`, minus the RAM disk, and
with `assign captiveII: ""` — the current directory rather than `cd0:`. That
is the A1200/A4000 desktop entry point: double-click the icon and Workbench
hands the script to `IconX`. The `DefaultTool` is `SYS:c/iconx`, the *system*
copy — this disc ships no `IconX` of its own, so the icon works only on a
machine that already has one, which a CD32 does not. It is the third disc in this series to carry
one (Marvin and Legends are the others), and unlike Legends' — which is a
whole hard-disk installer copied over unedited — this one is a live, correct
alternative way in.

Both boot paths converge on `C:Liberation`, which is the front end
(section [06](06-executables.md)).
