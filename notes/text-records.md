# Text records

Record statistics for the six compiled text files, from
[`tools/text.py`](../tools/text.py). No dialogue is reproduced here: the
point of the table is the cross-check in the last two columns, which is what
ties the text system to the speech index without decoding either.

```
../_work/iso/cte.txt  17809 bytes
  209 records, 1 block terminators
  ids 1..65534, 209 distinct, 0 used more than once
  lengths 3..440, total 16110 bytes
  0 speech markers, indices -..-, 0 distinct
  1191 caret control introducers, 427 "|" alternation separators
../_work/iso/dossier.txt  4849 bytes
  12 records, 0 block terminators
  ids 0..14, 12 distinct, 0 used more than once
  lengths 23..1141, total 4403 bytes
  0 speech markers, indices -..-, 0 distinct
  122 caret control introducers, 22 "|" alternation separators
../_work/iso/Char1/char1.txt  89596 bytes
  687 records, 96 block terminators
  ids 0..65075, 301 distinct, 34 used more than once
  lengths 3..6134, total 119876 bytes
  811 speech markers, indices 0..565, 566 distinct
  1887 caret control introducers, 835 "|" alternation separators
../_work/iso/shop1/shop1.txt  108229 bytes
  691 records, 93 block terminators
  ids 0..65074, 308 distinct, 34 used more than once
  lengths 3..7315, total 148467 bytes
  857 speech markers, indices 0..23473, 602 distinct
  2015 caret control introducers, 951 "|" alternation separators
../_work/iso/newChar/NewChar.txt  74932 bytes
  573 records, 87 block terminators
  ids 0..65074, 314 distinct, 25 used more than once
  lengths 3..2016, total 92434 bytes
  83 speech markers, indices 0..70, 71 distinct
  1715 caret control introducers, 682 "|" alternation separators
../_work/iso/EndGame/EndGame.txt  1003 bytes
  12 records, 2 block terminators
  ids 0..21, 8 distinct, 4 used more than once
  lengths 3..440, total 1434 bytes
  9 speech markers, indices 0..4, 5 distinct
  13 caret control introducers, 2 "|" alternation separators
../_work/iso/endgamet/endgamet.txt  1003 bytes
  12 records, 2 block terminators
  ids 0..21, 8 distinct, 4 used more than once
  lengths 3..440, total 1434 bytes
  9 speech markers, indices 0..4, 5 distinct
  13 caret control introducers, 2 "|" alternation separators
```

## The cross-check

The `0xB1` markers index the `.LOG` beside the same directory, and the two
counts agree without either having been decoded from the other:

| Directory | distinct `0xB1` indices | index range | lines in `Voice1.LOG` |
|---|---:|---|---:|
| `Char1` | 566 | 0..565 | **566** |
| `shop1` | 602 | 0..23473 (one spurious) | **601** |
| `newChar` | 71 | 0..70 | **71** |
| `EndGame` | 5 | 0..4 | **5** |

`cte.txt` and `dossier.txt` carry no speech markers at all: they are the
generator templates for character text and the police dossier, which are
read rather than spoken.
