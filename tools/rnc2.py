"""The `RNC\\2` decruncher, transcribed out of `captiveII` at hunk 0x1DA30.

The container wears an RNC ProPack method-2 magic, but the header is twelve
bytes rather than eighteen -- magic, unpacked size, packed size, and then the
stream -- and the stream itself is a **backwards** bit reader: the source
pointer walks down from the end of the packed data and the destination
pointer walks down from the end of the output buffer.  So the routine on the
disc is the specification, not any published description of RNC.

Bits come out of one byte, most significant first, with a sentinel:

    add.b   d3,d3           ; shift the top bit into X/C
    bne.s   .have           ; the byte still holds data
    move.b  -(a6),d3        ; refill from the byte below
    addx.b  d3,d3           ; and shift again, carrying the sentinel in

Two of the routine's own constants are patched at run time from the nibbles
of the last byte of the packed stream -- the widest length field and the
widest offset field -- so every file carries its own two table entries.
`loading.asp` reads 5 and 10 bits there; `StartUp.ASP` reads 3 and 13.

**This transcription does not round-trip yet.**  The first token of
`loading.asp` decodes correctly -- a ten-byte literal run that reproduces the
last ten bytes of the packed stream, which is the shape a backwards decoder's
first token has to have -- and the second match then asks for an offset of 24
bytes when twelve have been written.  A search over the obvious variants did
not find the discrepancy.  It is kept here because the routine is the
specification: see docs/05-compression.md and docs/12-open-questions.md.

    rnc2.py <packed> <out>          decrunch one file
    rnc2.py --test <packed> ...     decrunch and report, writing nothing
"""
import sys, struct

MAGIC = b'RNC\x02'
HDR = 12

# The routine's table, as it sits at hunk 0x1DB60.  a5 points at index 8, and
# the two entries marked below are overwritten from the stream's last byte.
#          a5-8  a5-7  a5-6  a5-5   a5-4  a5-3  a5-2  a5-1
#          0x09  0x01  0x00  0xFF   0x09  0x05  0x03  0x01
#          a5+0  a5+1  a5+2  a5+3   a5+4/5      a5+6/7      a5+8/9
#          0x0B  0x04  0x07  0x00   0x0120      0x0000      0x0020
LEN_BITS = {2: None, 1: 0x00, 0: 0x01, -1: 0x09}   # -7(a5,d1.w); None = 0xFF
LEN_BASE = {2: 0x01, 1: 0x03, 0: 0x05, -1: 0x09}   # -3(a5,d1.w)
OFF_BITS = {1: 0x07, 0: 0x04, -1: 0x0B}            #  1(a5,d1.w)
OFF_BASE = {1: 0x0020, 0: 0x0000, -1: 0x0120}      #  6(a5,d1*2.w)


class Bits:
    """The backwards byte-wise reader, emulated flag for flag.

        add.b   d3,d3       ; C = X = bit 7, Z set when the byte is spent
        bne.s   .have
        move.b  -(a6),d3    ; refill -- clears C, leaves X
        addx.b  d3,d3       ; d3 = 2*d3 + X, so the spent byte's last bit
    .have:                  ; becomes the new sentinel at the bottom
    """

    def __init__(self, data, pos):
        self.d = data
        self.p = pos
        self.x = 0
        self.acc = self.byte()          # the prime read at hunk 0x1DA70

    def byte(self):
        self.p -= 1
        return self.d[self.p]

    def bit(self):
        c = (self.acc >> 7) & 1
        r = (self.acc << 1) & 0xFF
        self.x = c
        if r:
            self.acc = r
            return c
        b = self.byte()
        c2 = (b >> 7) & 1
        self.acc = ((b << 1) | self.x) & 0xFF
        self.x = c2
        return c2

    def bits(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | self.bit()
        return v


def decrunch(data):
    assert data[:4] == MAGIC, 'not an RNC\\2 container'
    unpacked, packed = struct.unpack_from('>II', data, 4)
    assert HDR + packed == len(data), (
        'declared packed size %d + 12 != file size %d' % (packed, len(data)))
    src = data[HDR:HDR + packed]

    # the two patched constants, out of the last byte of the stream
    last = src[-1]
    lb = dict(LEN_BITS)
    ob = dict(OFF_BITS)
    lb[-1] = last >> 4          # move.b d3,-8(a5) after lsr.b #4
    ob[-1] = last & 0x0F        # move.b d3,(a5)

    bs = Bits(src, len(src) - 1)     # the last byte carried the constants
    out = bytearray(unpacked)
    w = unpacked                     # the write pointer walks down

    while True:
        if bs.bit():
            # ---- literal run -------------------------------------------
            n = 1
            if bs.bit():
                limit, width, n = 1, 0, 1
                while True:
                    v = bs.bits(width + 1)
                    n += v
                    if n < limit:
                        break
                    limit = limit * 2 + 1
                    width += 1
            for _ in range(n + 1):
                w -= 1
                out[w] = bs.byte()
        if bs.p <= 0:
            break
        # ---- match -----------------------------------------------------
        length = 1
        if bs.bit():
            d1 = 2
            while d1 > -1 and bs.bit():
                d1 -= 1
            nb = lb[d1]
            length = 1 if nb is None else bs.bits(nb + 1)
            length += LEN_BASE[d1]
            d1 = 1
            while d1 > -1 and bs.bit():
                d1 -= 1
            off = bs.bits(ob[d1] + 1) + OFF_BASE[d1]
        else:
            nb, base = 5, 0
            if bs.bit():
                nb, base = 8, 0x40
            off = bs.bits(nb + 1) + base
        src_p = w + off + length if off else w + 1
        for _ in range(length + 1):
            src_p -= 1
            w -= 1
            out[w] = out[src_p]
    return bytes(out), w


if __name__ == '__main__':
    if sys.argv[1] == '--test':
        for p in sys.argv[2:]:
            d = open(p, 'rb').read()
            try:
                o, w = decrunch(d)
                print('%-24s %7d -> %7d  ends at %d  head %r'
                      % (p, len(d), len(o), w, o[:8]))
            except Exception as e:
                print('%-24s FAILED: %s' % (p, e))
    else:
        o, w = decrunch(open(sys.argv[1], 'rb').read())
        open(sys.argv[2], 'wb').write(o)
        print('%s -> %s  %d bytes, write pointer ended at %d'
              % (sys.argv[1], sys.argv[2], len(o), w))
