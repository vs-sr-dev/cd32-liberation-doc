"""File census: size, entropy, zlib ratio, first longword against the file
size, last non-zero byte, and the AmigaDOS hunk magic.

Section 5 of the platform checklist, in the order it insists on: the census
comes first, the magic-number scan second, because a scan that finds nothing
proves nothing.

Usage: census.py <extracted-tree>
"""
import os, sys, math, zlib, struct, hashlib

HUNK_MAGIC = bytes.fromhex('000003f3')


def entropy(b):
    if not b:
        return 0.0
    h = [0] * 256
    for x in b:
        h[x] += 1
    n = len(b)
    return -sum((c / n) * math.log2(c / n) for c in h if c)


def census(root):
    rows = []
    for dp, dn, fn in os.walk(root):
        for f in sorted(fn):
            p = os.path.join(dp, f)
            d = open(p, 'rb').read()
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            sample = d if len(d) <= 1 << 20 else d[:1 << 20]
            fl = struct.unpack_from('>I', d)[0] if len(d) >= 4 else 0
            lastnz = max((i for i, b in enumerate(d) if b), default=-1)
            rows.append((rel, len(d), entropy(sample),
                         len(zlib.compress(sample, 6)) / max(1, len(sample)),
                         fl, lastnz,
                         'HUNK' if d[:4] == HUNK_MAGIC else '',
                         hashlib.sha1(d).hexdigest()[:12]))
    return sorted(rows, key=lambda r: r[0])


if __name__ == '__main__':
    print('%-34s %10s %5s %5s %11s %10s %5s  %s' %
          ('file', 'size', 'ent', 'zlib', 'first_long', 'last_nz', 'hunk',
           'sha1'))
    for r in census(sys.argv[1]):
        tag = ''
        if r[4] == r[1]:
            tag = '  first_long == filesize'
        elif r[4] == r[1] - 4:
            tag = '  first_long == filesize-4'
        print('%-34s %10d %5.2f %5.2f %11d %10d %5s  %s%s' %
              (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], tag))
