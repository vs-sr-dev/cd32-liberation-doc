"""Sort the directory by timestamp and print it as a build log.

Section 3 of the platform checklist: do this before reading a single file.
Records at the AmigaDOS 1978 epoch, the MS-DOS 1980 epoch and a clock that is
wrong by years are all called out; the PVD's own creation date is printed
first so it can be compared with the files it indexes.

Usage: timestamps.py <track01.iso>
"""
import sys, struct, collections
from isofs import Iso


def epoch(y, mo, d):
    if (y, mo) == (1978, 1):
        return 'AmigaDOS day zero'
    if (y, mo) == (1980, 1) or (y == 1980 and mo <= 3):
        return 'MS-DOS epoch'
    return ''


if __name__ == '__main__':
    iso = Iso(sys.argv[1])
    print('PVD creation date: %s' % iso.pvd[813:830].decode('latin-1'))
    r = iso.root_rec
    print('root directory record: %s' % ' '.join('%02X' % b for b in r[18:25]))
    rows = []
    for e in iso.walk():
        y, mo, dd, h, mi, s, off = e.date
        rows.append((1900 + y, mo, dd, h, mi, s, e))
    print('%d records: %d files, %d directories'
          % (len(rows), sum(1 for r in rows if not r[6].is_dir),
             sum(1 for r in rows if r[6].is_dir)))
    by = collections.Counter((r[0], r[1], r[2]) for r in rows)
    for k in sorted(by):
        print('  %04d-%02d-%02d  %4d records  %s'
              % (k + (by[k], epoch(*k))))
    print()
    for r in sorted(rows, key=lambda r: r[:6] + (r[6].path.lower(),)):
        e = r[6]
        print('%04d-%02d-%02d %02d:%02d:%02d %s %-36s %9d'
              % (r[0], r[1], r[2], r[3], r[4], r[5],
                 'D' if e.is_dir else ' ', e.path.split(';')[0], e.size))
