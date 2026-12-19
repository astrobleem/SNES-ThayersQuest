"""Generate the two-line 8x8 OBJ alphabet and its SNES palettes."""

from pathlib import Path
import struct
import sys


# A compact arcade alphabet. Bit 6 is the leftmost pixel.
FONT = {
    '0': (62, 99, 103, 107, 115, 99, 62),
    '1': (12, 28, 60, 12, 12, 12, 63),
    '2': (62, 99, 3, 14, 56, 96, 127),
    '3': (62, 99, 3, 30, 3, 99, 62),
    '4': (6, 14, 30, 54, 102, 127, 6),
    '5': (127, 96, 126, 3, 3, 99, 62),
    '6': (30, 48, 96, 126, 99, 99, 62),
    '7': (127, 99, 3, 6, 12, 24, 24),
    '8': (62, 99, 99, 62, 99, 99, 62),
    '9': (62, 99, 99, 63, 3, 6, 60),
    'A': (28, 54, 99, 99, 127, 99, 99),
    'B': (126, 99, 99, 126, 99, 99, 126),
    'C': (62, 99, 96, 96, 96, 99, 62),
    'D': (124, 102, 99, 99, 99, 102, 124),
    'E': (127, 96, 96, 124, 96, 96, 127),
    'F': (127, 96, 96, 124, 96, 96, 96),
    'G': (62, 99, 96, 111, 99, 99, 62),
    'H': (99, 99, 99, 127, 99, 99, 99),
    'I': (63, 12, 12, 12, 12, 12, 63),
    'J': (15, 3, 3, 3, 3, 99, 62),
    'K': (99, 102, 108, 120, 108, 102, 99),
    'L': (96, 96, 96, 96, 96, 96, 127),
    'M': (99, 119, 127, 107, 99, 99, 99),
    'N': (99, 115, 123, 127, 111, 103, 99),
    'O': (62, 99, 99, 99, 99, 99, 62),
    'P': (126, 99, 99, 126, 96, 96, 96),
    'Q': (62, 99, 99, 99, 107, 102, 59),
    'R': (126, 99, 99, 126, 108, 102, 99),
    'S': (62, 99, 96, 62, 3, 99, 62),
    'T': (63, 12, 12, 12, 12, 12, 12),
    'U': (99, 99, 99, 99, 99, 99, 62),
    'V': (99, 99, 99, 99, 54, 28, 8),
    'W': (99, 99, 99, 107, 127, 119, 99),
    'X': (99, 99, 54, 28, 54, 99, 99),
    'Y': (51, 51, 51, 30, 12, 12, 12),
    'Z': (127, 3, 6, 28, 48, 96, 127),
}

GOLD, IVORY, SKY, RUBY, JADE, DIM = range(6)

# The lettering and meter re-use the four leading inks. The other colors
# are common to every palette for the sword, arrow bevels and jewel accents.
INKS = (
    (0xfffee5, 0xffdf59, 0xff9a2b, 0x992333),
    (0xffffff, 0xfff7da, 0xc6dffa, 0x4c418d),
    (0xf1fffe, 0x76ebff, 0x3199f6, 0x2a3983),
    (0xffdfb5, 0xff6960, 0xd92955, 0x681a53),
    (0xecfff7, 0x79ff9c, 0x10c49f, 0x185080),
    (0x626285, 0x393962, 0x2b2341, 0x140d2e),
)
ACCENTS = (0xfffbd3, 0xffdd40, 0xff862d, 0xba312b, 0x601a3a,
           0x9fdfff, 0x3786cf, 0x322979, 0xff4852, 0xd21544, 0xffffff)
HIDDEN = bytes((0, 239, 0, 0))
SIZE = 52 * 4


def palettes():
    result = bytearray()
    for inks in INKS:
        for rgb in (0, *inks, *ACCENTS):
            color = sum(((rgb >> (19 - 8 * c)) & 31) << (5 * c) for c in range(3))
            result.extend(struct.pack('<H', color))
    return result


def letter(rows):
    shades = (1, 2, 2, 2, 3, 3, 3)
    pixels = [[0] * 8 for _ in range(8)]
    for y, row in enumerate(rows):
        for x in range(7):
            if row & (64 >> x):
                pixels[y + 1][x + 1] = 4
                pixels[y][x] = shades[y]
    return pixels


def shape(rows):
    return [[int(c, 16) for c in row] for row in rows]


def bitplanes(tile):
    return bytes(sum(((ink >> bit) & 1) << (7-x) for x, ink in enumerate(row))
                 for pair in (0, 2) for row in tile for bit in (pair, pair+1))


FONT.update({
    "'": (24, 24, 16, 0, 0, 0, 0),
    '/': (1, 3, 6, 12, 24, 48, 96),
    '-': (0, 0, 0, 62, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 24, 24),
    '?': (62, 99, 3, 14, 12, 0, 12),
    '!': (24, 24, 24, 24, 24, 0, 24),
    ',': (0, 0, 0, 0, 24, 24, 16),
    '+': (0, 12, 12, 63, 12, 12, 0),
    ':': (0, 24, 24, 0, 24, 24, 0),
    '&': (56, 108, 56, 59, 102, 102, 59),
    '<': (6, 14, 30, 62, 30, 14, 6),
    '>': (48, 56, 60, 62, 60, 56, 48),
})
ART = {
    '*': ('00010000','00121000','01562100','15f76210','01273100','00131000','00010000','00000000'),
    '#': ('05500550','5df55dd5','5fddddda','5ddddeea','05ddeea0','005eea00','000aa000','00000000'),
    '~': ('04400440','40044004','40000004','40000004','04000040','00400400','00044000','00000000'),
    '^': ('00000000','00011000','00022000','01222210','01222210','00022000','00011000','00000000'),
}
BUTTONS = {'a': (14,17,31,17,17), 'b': (30,17,30,17,30),
           'x': (17,10,4,10,17), 'y': (17,10,4,4,4), 'r': (30,17,30,18,17)}


def button(rows):
    tile = shape(('00111100','01222210','12222221','12222221',
                  '12222221','13333331','01333310','00444400'))
    for y, row in enumerate(rows):
        for x in range(5):
            if row & (16 >> x):
                tile[y+1][x+1] = 9
    return tile


def build(out):
    chars = {c: letter(v) for c, v in FONT.items()}
    chars.update({c: shape(v) for c, v in ART.items()})
    chars.update({c: button(v) for c, v in BUTTONS.items()})
    tiles = bytearray(128 * 32)
    for c, pixels in chars.items():
        tiles[ord(c)*32:ord(c)*32+32] = bitplanes(pixels)
    (out / 'tiles.bin').write_bytes(tiles)
    (out / 'palette.bin').write_bytes(palettes())
    visible = b''.join(bytes((8+i*8, y, 0, 0x30)) for y in (4, 15) for i in range(30))
    (out / 'oam.bin').write_bytes(visible + HIDDEN * 68 + bytes(15) + bytes([0xaa])*17)


if __name__ == '__main__':
    build(Path(sys.argv[1]))
