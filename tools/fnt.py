"""Read a `CHAR` font -- `0Liberation.FNT` and `1Liberation.FNT`.

    'CHAR'
    UWORD  glyph count      (114 on both files)
    UWORD  1                (unexplained; identical on both)
    UWORD  8                (row pitch; seven rows are stored)
    UWORD  2                (bitplanes)
    repeat glyph count times, once per plane:
        UBYTE width in pixels
        UBYTE row[7]        one byte, so glyphs are at most 8 pixels wide

Both planes of a glyph carry the same width byte.  Plane 1 is the darker
edge, so the font is a two-plane four-colour face with its own shading
built in rather than an outline drawn at run time.

Glyph 0 is the space, and the glyphs run straight up the ASCII table from
0x20, which puts the last of the 114 at 0x91 -- twenty-three positions past
`z`, filled with accented Latin capitals nothing on the disc prints.

    fnt.py FILE [first] [count]
"""
import sys, struct

SHADE = ' .:#'


def glyphs(d):
    assert d[:4] == b'CHAR', 'not a CHAR font'
    n, a, h, planes = struct.unpack_from('>4H', d, 4)
    o = 12
    for i in range(n):
        recs = [d[o + p * 8: o + p * 8 + 8] for p in range(planes)]
        o += 8 * planes
        yield i, recs
    return


if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    n, a, h, planes = struct.unpack_from('>4H', d, 4)
    print('%s: %d glyphs, field2=%d, pitch=%d, %d planes, %d bytes'
          % (sys.argv[1], n, a, h, planes, len(d)))
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 32
    for i, recs in glyphs(d):
        if i < first or i >= first + count:
            continue
        art = []
        for y in range(7):
            s = ''
            for x in range(8):
                v = 0
                for p, r in enumerate(recs):
                    if (r[1 + y] >> (7 - x)) & 1:
                        v |= 1 << p
                s += SHADE[v]
            art.append(s)
        c = 0x20 + i
        print('%3d 0x%02X %-3s w=%d  %s'
              % (i, c, repr(chr(c)) if c < 0x7F else '', recs[0][0],
                 ' | '.join(art)))
