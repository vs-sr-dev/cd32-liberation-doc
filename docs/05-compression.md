# Compression

## The census first

The platform checklist is emphatic that a magic-number scan which finds
nothing proves nothing, and that the census comes first: sizes, entropy, zlib
ratio, the first longword compared against the file size, and the last
non-zero byte. [`tools/census.py`](../tools/census.py) does it over the
extracted tree; the interesting rows:

| Family | files | entropy | zlib | first longword |
|---|---:|---|---|---|
| `*.x3g`, `*.x3d` — 3D geometry | 41 | 3.3–5.8 | 0.29–0.73 | `FORM` |
| `*.img` — sprite containers | 4 | 4.0–5.4 | 0.45–0.49 | `ImgA` |
| `*.VGM`, `*.spr` — sprite banks | 72 | 4.4–6.0 | 0.46–0.68 | `AmSp` |
| `*.FNT` — fonts | 2 | 2.9–3.8 | 0.37–0.48 | `CHAR` |
| `*.SAM` — speech | 10 | 4.6–6.4 | 0.39–0.69 | `FORM` |
| `Samples*.BIN` | 3 | 6.6–6.8 | 0.80–0.82 | a count word |
| `*.txt` — text | 9 | 4.9–5.7 | 0.35–0.51 | ASCII |
| **`*.ASP`** | 2 | **7.76–7.81** | **0.98–1.01** | **`RNC\2`** |
| **`*.sty`** | 3 | **7.81–7.85** | **0.97–0.99** | `FORM` |
| hunk executables | 19 | 3.7–7.5 | 0.54–0.97 | `00 00 03 F3` |

The census makes the answer obvious before any scan: **only five files on the
disc score above 7.0**, and they are the two `.ASP` scripts and the three
`.sty` story archives. Everything else is raw. Nothing on the disc has a first
longword equal to the file size or the file size minus four, so there is no
headerless container of the kind Legends used.

There is one exception the census catches and a magic scan would not:
`c/warning` scores 7.47 with a zlib ratio of 0.97, and it is a hunk
executable. Its DATA hunk **declares 7,232 bytes and stores 2,460** — the
"declared allocation far larger than the stored body" tell — and the body is a
packed stream.

## Then the scan

Over the whole 169 MB image, for `RNC\1`, `RNC\2`, `IMP!`, `ATN!`, `PP20`,
`PP11`, `XPKF`, `CrM!`, `LZX` and `SQSH`
([`tools/scan.py --magic`](../tools/scan.py)):

* **`RNC\2` — 46 hits.** Two are `.ASP` files; 39 are inside the three `.sty`
  archives; two are inside `c/playasp`'s code (immediate operands); one is
  inside `captiveII`'s code (an immediate operand); one is `c/warning`'s data
  hunk; one is `backup/CaptiveII`'s copy of the immediate.
* **`RNC\1` — none.** `IMP!`, `ATN!`, `PP20`, `PP11`, `XPKF`, `CrM!` — none.
* `LZX` and `SQSH` hit thirteen and one time inside `Voice*.SAM`, all of them
  three or four bytes of 8-bit PCM that happen to spell the word.

So **one codec, one container, and 44 real occurrences of it**, covering the
intro, the two endings, the loading screen and the reset warning — 1.0 MB of
the 2.9 MB that is not speech or wall graphics. The other 1.9 MB is raw, which
is the choice five of seven discs in this series made.

## The container is not RNC ProPack

The header wears RNC ProPack's method-2 magic and is **twelve bytes, not
eighteen**:

```
offset 0   'RNC' 0x02
offset 4   ULONG  unpacked length
offset 8   ULONG  packed length
offset 12  packed data
```

`12 + packed length == file size` on both `.ASP` files and on every block
inside the three `.sty` archives, so the layout is confirmed across 44 files
before a bit is decoded. There is no CRC, no leeway byte and no chunk count —
RNC ProPack has all three at offsets 12–17, and here offsets 12–15 are the
first four bytes of packed data.

## The decruncher, out of the executable

The routine is 380 bytes at hunk offset **`0x1DA30`** of `/captiveII`, found by
grepping the code hunk for the magic as an immediate
(`b2 bc 52 4e 43 02` = `cmp.l #'RNC',2,d1`). It is entered with A0 pointing at
the container and D1 either zero (decrunch in place, 260 bytes above the
source) or a destination pointer.

```
1DA30   movea.l a1,a2
1DA32   move.w  d1,-(a7)
1DA34   bne.s   .dest
1DA36   movea.l a0,a1               ; in place: destination is
1DA38   lea     $104(a1),a2         ;   the source + 260
.dest:  bsr     readlong            ; magic
        cmp.l   #$524E4302,d1
        bne     fail
        bsr     readlong
        adda.l  d1,a2               ; a2 = destination END
        bsr     readlong
        lea     (a0,d1.l),a6        ; a6 = source END
        lea     table(pc),a5
        move.b  -(a6),d3            ; the LAST byte of the stream is
        andi.w  #$F,d3              ;   two parameters, not data:
        move.b  d3,(a5)             ;   low nibble  -> widest offset field
        move.b  (a6),d3
        lsr.b   #4,d3
        move.b  d3,-8(a5)           ;   high nibble -> widest length field
        movea.l a0,a4               ; a4 = source START, the stop condition
        movea.l a2,a3               ; a3 = write pointer, walking DOWN
```

**Both pointers walk backwards.** The source is read from its last byte down
and the output is written from its last byte down, which is the classic Amiga
in-place trick: the write pointer stays above the read pointer, so the buffers
may overlap. It also explains why the packed data *begins* with the literal
bytes `FORM` — the last thing the decoder does is copy the head of the output,
and that copy sits at the head of the packed stream.

The bit reader is one byte with a sentinel, and the literal-byte copy shares
the same source pointer without touching the bit accumulator:

```
GETBIT: add.b   d3,d3           ; C = X = bit 7, Z when the byte is spent
        bne.s   .have
        move.b  -(a6),d3        ; refill; MOVE leaves X alone
        addx.b  d3,d3           ; d3 = 2*d3 + X, carrying the sentinel in
.have:
```

The grammar, transcribed:

```
loop:   GETBIT
        if bit: literal run
                GETBIT; if 0 -> count = 1
                else    count = 1; limit = 1; width = 0
                        repeat: count += read(width+1) bits
                                if count < limit: stop
                                limit = limit*2 + 1; width += 1
                copy count+1 bytes  -(a6) -> -(a3)
        if a6 <= a4: done
        length = 1
        GETBIT
        if bit:                          ; long match
                tier = unary(2..-1)      ; 0 / 10 / 110 / 111
                length = read(LENBITS[tier]) + LENBASE[tier]
                tier = unary(1..-1)      ; 0 / 10 / 11
                offset = read(OFFBITS[tier]) + OFFBASE[tier]
        else:                            ; short match, length 2
                GETBIT; 6 bits + 0, or 9 bits + 64
        copy length+1 bytes from a3+offset+length downwards
```

with the two tables read out of the routine's own data at hunk `0x1DB60`:

| length tier | extra bits | base | copies |
|---|---|---|---|
| `0` | none (the entry is `0xFF`) | 1 | 3 |
| `10` | 1 | 3 | 4–5 |
| `110` | 2 | 5 | 6–9 |
| `111` | **patched from the stream** | 9 | 10 upward |

| offset tier | extra bits | base | range |
|---|---|---|---|
| `0` | 8 | 32 | 32–287 |
| `10` | 5 | 0 | 0–31 |
| `11` | **patched from the stream** | 288 | 288 upward |

Both patched widths come from the nibbles of the very last byte of the packed
stream, so **each file carries its own two table entries** — `loading.asp`
uses 5 and 10 bits, `StartUp.ASP` uses 3 and 13. The lengths and offsets each
tile a contiguous range with no gap and no overlap, which is what confirms the
table entries were read from the right places.

## An honest failure

[`tools/rnc2.py`](../tools/rnc2.py) is that transcription in Python. **It does
not round-trip.** The first token of `loading.asp` decodes correctly and
verifiably — a ten-byte literal run that reproduces the last ten bytes of the
packed stream, which is exactly the shape a backwards decoder's first token
must have — and the second match then asks for an offset of 24 bytes when only
twelve bytes have been written. Something in the grammar above is off by a
small amount that a search over the obvious variants (tier permutations, base
and count off-by-ones, both branch senses, the short-match field widths) did
not find. The measurement is in
[12-open-questions.md](12-open-questions.md); the routine is transcribed here
because it is the specification and a future reader with a working emulator
will settle it in an afternoon.

What that costs: the contents of the three `.sty` archives and the two `.ASP`
scripts stay closed, which is the intro, both endings, the loading screen and
the reset warning. What it does not cost: the directory of those archives is
in plain text and is listed in [09-text-system.md](09-text-system.md), and the
seven sound effects inside `intro.sty` are stored uncompressed and are read in
[10-audio.md](10-audio.md).
