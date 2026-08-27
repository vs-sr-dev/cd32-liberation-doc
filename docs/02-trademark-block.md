# The trademark block

Follow the pointer, do not assume the position.
[`tools/tmblock.py`](../tools/tmblock.py) finds the `'TM'` tag in the primary
volume descriptor's application-use area, reads the length and LBA that follow
it, and dumps exactly that many bytes.

```
application-use area: 00 46 53 00 00 54 4d 00 14 00 00 08 00 00 00 00 15
'TM' tag at +5, length 2048 bytes (1.0 sectors), LBA 21
```

Decoded, this is the ISOCD 1.04 shape exactly:

```
offset 883:  00
offset 884:  46 53 00 00        "FS"
offset 888:  54 4D 00 14        "TM", 0x0014 = 20      <- the constant
offset 892:  00 00 08 00        0x0800 = 2048          <- the block's length
offset 896:  00 00 00 15        21                     <- the block's LBA
```

The block is outside the file system — no directory record covers it, and the
sector map built from the directory shows sector 21 as free space. There is no
`.TM` file in the root: the pointer is the only reference to it anywhere on the
disc.

## It is the fifth copy of the same 2,048 bytes

```
SHA-1  c5ffcef2a5e33d2df606185823cd95d1c174d65f   the whole sector, 2048 bytes
SHA-1  8d84115154d70360b3469acc99cdad3db0ed2c92   banner only, bytes 0x000..0x44C
SHA-1  690aae24a96b69659066e691d0b07db301260572   object file, bytes 0x44C..0x7B8
```

All three match Dragonstone, Marvin's Marvellous Adventure, the CD32 master of
Prey and Legends, byte for byte. **Five CD32-era discs, five studios, five
publishers, five engines with nothing in common, and thirty-eight months
between the oldest and the newest, all carrying the same sector.** The score
across the seven discs documented in this series is now **five with the
Commodore banner and one with the CDTV device driver** (The Speris Legacy), and
one CDTV master where the driver is correct.

1,640 of the 2,048 bytes are non-zero. The first ~1,100 are the ASCII-art
Commodore logo and `Copyright (c) 1993 - Commodore Electronics Ltd.`; at
offset `0x44C` there are 876 bytes of unlinked AmigaDOS object file, a
compilation unit named `exec` defining Commodore's own message-port functions
with the debug symbols still attached. That is Commodore's accident, made once
before June 1993 and copied onto every disc since; the platform notes carry the
full account.

Nothing on this disc reads it. Sector 21 is between the L path table at 20 and
the root directory at 22, and the disc would not boot without it, which is the
only reason it is there.
