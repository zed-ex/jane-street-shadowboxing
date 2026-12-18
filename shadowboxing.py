"""Decode the Shadowboxing meta from the four solved grids (Python 3, no dependencies)."""
from itertools import permutations

green = '''..###########
.####.#.....#
.##.#########
..###.##.####
.#.#...####.#
.#.##.##.####
.#.##.##.##.#
.####.##.##.#
.#.####...#.#
.####.##.###.
.#########.##
.#.....#.####
.###########.'''.splitlines()
blue = '''##........##...##
#####.#####...###
.##.####..#.#.##.
....#.....#.#..#.
..###.....######.
#...#.##.##...#..
########.###..##.
.#...###.###..##.
.#.............#.
.##..###.###...#.
.##..###.########
..#...##.##.#...#
.######.....###..
.#..#.#.....#....
.##.#.#..####.##.
###...#####.#####
##...##........##'''.splitlines()
pink = '''......#....#
..####.#...#
##.....#...#
##.....#...#
..#####.##.#
..#####.##.#
..#####.##.#
..#####...#.
.#.....##.#.
#.####.##.#.
#.####...#..
#.....###...'''.splitlines()
orange = '''........#####...
.#....###...#...
.#....#...#.#...
####.###.##.....
...#########.#..
.#...#...###.##.
.##.....####.###
.###.#.###...#..
..#..###########
.########...#...
.##.....#.###...
##...##.#.#.....
###.###...#.....
.####.....##....
##.#......###...
#..#.......#....'''.splitlines()

# H and V are long bars; x is a printed square, * a central dot.
# U and T stand in for 21 and 20 so each square takes one character.
yellow = ['H  H7V * H8', ' H   H H 1 ', '  * HH  Hx ', '  xV  V VV ',
          ' H  *9   - ', 'U   x*VV   ', '  H  7V HH ', ' V   H x  V',
          ' x,  *  V  ', ' 3   H   H ', 'TV *HHV   .']
sheets = {'G':green, 'B':blue, 'P':pink, 'O':orange}
for grid in [yellow,*sheets.values()]:
    assert all(len(line)==len(grid) for line in grid)

def mask(order):
    tl,tr,bl,br = (sheets[k] for k in order)
    return ([left[-5:]+right[:6] for left,right in zip(tl[-6:-1],tr[-5:])]
            + [tl[-1][-5:]+'.'+br[0][:5]]
            + [left[-6:]+right[:5] for left,right in zip(bl[:5],br[1:6])])

def reveal(order):
    return [''.join(' ' if m=='#' else y for m,y in zip(row,clues))
            for row,clues in zip(mask(order),yellow)]

def candidates():
    for order in permutations(sheets):
        visible = ''.join(reveal(order))
        if not set('123789UT').intersection(visible) and set('-,.') <= set(visible):
            yield ''.join(order)

codes = '.- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..'.split()
morse = dict(zip(codes, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'))

def decode(lines,parallel):
    result = ''
    for line in lines:
        marks = ''.join(line).replace(' ','')
        if marks in ('',',','-','V.'):
            code = {'':' ', 'V.':'!'}.get(marks,marks)
            letter = code
        else:
            code = ''.join('-' if c in (parallel,'x') else '.' for c in marks)
            letter = morse[code]
        print(f'{marks:5} {code:5} {letter}')
        result += letter
    return result

if __name__=='__main__':
    order, = candidates()
    print('Unique upright assignment (TL TR BL BR):',order)
    exposed = reveal(order)
    print(*exposed,sep='\n')
    print('Rows:')
    first = decode(exposed,'H')
    print('Columns:')
    second = decode(zip(*exposed),'V')
    print(first+second)
