"""Compile the adventure graph, item checks and colored HUD rows into bank 14."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re
import struct
import sys
import zlib

import weigard
import illes
import iscar

ITEMS = dict(zip('SEE RELEASE UNDERSTAND FIRE STAFF CRYSTAL MACE SCEPTRE BOW SEAL CHALICE HORN ORB COINS SWORD WHEAT'.split(),
    ('Seeing', 'Release', 'Understanding', 'Cold fire', 'Wood elf staff', 'Crystal of Lothar',
     'Black mace', 'Sceptre', 'Enchanted bow', 'Onyx seal', 'Golden chalice',
     'Hunting horn', 'Orb of Quoid', 'Coins', 'Blood sword', 'Silver wheat')))
BITS = {k: 1 << j for j, k in enumerate(ITEMS)}
CONSUMABLES = BITS["SEE"] | BITS["RELEASE"] | BITS["UNDERSTAND"] | BITS["STAFF"]
SPECIAL = dict(retry=0x7ffd, death=0x7ffe, win=0x7fff)
GOLD, IVORY, SKY, RUBY, JADE, DIM = range(6)


@dataclass
class Scene:
    key: str
    title: str
    start: int
    end: int
    options: tuple = ()
    auto: str | None = None
    give: str = ''
    use: dict | None = None
    take: tuple | None = None
    heal: bool = False
    checkpoint: bool = False
    hint: str = ''
    channel: str | None = None

    def exits(self):
        if self.auto:
            yield 'auto', self.auto
        for i, (_, dst) in enumerate(self.options):
            yield str(i+1), dst
        if self.take:
            yield 'Y', self.take[1]
        for item, dst in (self.use or {}).items():
            yield '@'+item, dst


def mask(gifts):
    value = 0
    for item in gifts.split():
        value |= BITS[item]
    return value


@lru_cache(None)
def parse(target):
    """An exit is a scene name or ITEM?if_present:if_missing, nestable."""
    parts = iter(re.split('([?:])', target))
    def read():
        key = next(parts)
        sep = next(parts, '')
        if not key:
            raise ValueError(target)
        if sep == '?':
            yes, delim = read()
            if delim != ':':
                raise ValueError(target)
            no, delim = read()
            return (BITS[key.upper()], yes, no), delim
        return key, sep
    tree, delim = read()
    if delim:
        raise ValueError(target)
    return tree


def resolve(target, items):
    node = parse(target)
    while isinstance(node, tuple):
        bit, yes, no = node
        node = yes if items & bit else no
    return node


def campaign():
    scenes = {}
    def add(*args, **kw):
        s = Scene(*args, **kw)
        if s.key in scenes or s.key in SPECIAL or not 0 <= s.start < s.end <= 50648:
            raise ValueError(s)
        if len(s.options) > 4 or (s.auto and (s.use or s.take or s.options)):
            raise ValueError(s)
        if not (s.auto or s.use or s.take or s.options or s.key in ('intro','title','victory','continue')):
            raise ValueError(s)
        scenes[s.key] = s

    add('intro', 'Thayer\'s Quest', 49626, 50550)
    add('title', 'Thayer\'s Quest', 50390, 50550)
    add('victory', 'The quest is complete', 49046, 49052)
    add('continue', 'The wizard', 1110, 1422)
    add('prologue', 'The five kingdoms', 0, 756, auto='doors')
    # Druce tests speed here. The left door passes. Later choices have no timer.
    add('doors', 'Test of magic', 756, 1088,
        [('4 Right door', 'retry'), ('3 Left door', 'w_start')], checkpoint=True,
        hint='The left door leads out')
    for zone in (weigard, illes, iscar):
        zone.register(add)
    return scenes


def chapters():
    return [(s.start, s.end, s.channel or 'L') for s in campaign().values()]


def build(folder):
    import cp_sprites as art
    scenes = campaign()
    ids = {key: i for i, key in enumerate(scenes)}
    data = bytearray(len(ids)*64)
    definitions = {}
    def append(blob):
        off = len(data)
        data.extend(blob)
        return off

    @lru_cache(None)
    def target(tree):
        if tree is None:
            return 0
        if isinstance(tree, str):
            return SPECIAL[tree] if tree in SPECIAL else ids[tree]
        bit, yes, no = tree
        off = append(struct.pack('<3H', bit, target(yes), target(no)))
        if off >= 0x8000:
            raise ValueError('Conditional branch table too large')
        return 0x8000 | off

    for i, s in enumerate(scenes.values()):
        try:
            actions = {k: target(parse(dst)) for k, dst in s.exits()}
            flags = (1 if s.checkpoint else 0) | (2 if s.heal else 0)
            values = [actions.get('auto', 0), flags, mask(s.give),
                      BITS[s.take[0]] if s.take else 0, actions.get('Y', 0), len(s.options)]
            values.extend(actions.get(str(j), 0) for j in range(1,5))
            values.extend(actions.get('@'+item, 0) for item in ITEMS)
            if (s.use or {}).keys() - ITEMS.keys():
                raise ValueError(s.use)
            struct.pack_into('<26H', data, i*64, *values)
        except Exception as e:
            raise ValueError(f'Bad exit in {s.key}: {e}') from e

    @lru_cache(None)
    def line(*parts):
        row = bytearray()
        for text, color in parts:
            for ch in text:
                if not (ch in art.FONT or ch in art.BUTTONS or ch in art.ART or ch == ' '):
                    raise ValueError(f'Missing glyph {ch!r} in {text!r}')
                row.extend((ord(ch), 0x30 + 2*color))
        if len(row) > 60:
            raise ValueError(f'Long row: {parts}')
        pad = (60-len(row))//4
        return append(bytes(2*pad)+row+bytes(60-2*pad-len(row)))

    def ui(name, *parts):
        definitions[name] = line(*parts)

    def lookup(name, rows):
        definitions[name] = append(struct.pack(f'<{len(rows)}H', *rows))

    ui('ATTRACT', ('* ', GOLD), ('START', SKY), ('  BEGIN YOUR QUEST ', IVORY), ('*', GOLD))
    ui('LOGO', ('* ', JADE), ("THAYER'S QUEST", GOLD), (' *', JADE))
    ui('NEW', ('< ', SKY), ('NEW QUEST', IVORY), (' >   ', SKY), ('a', RUBY), (' START', GOLD))
    ui('RESUME', ('< ', SKY), ('CONTINUE', JADE), (' >   ', SKY), ('a', RUBY), (' START', GOLD))
    ui('PLAY', ('START ', SKY), ('PAUSE', IVORY), ('    r ', GOLD), ('SKIP', IVORY))
    ui('SPENT', ('RELEASE SPENT  ', RUBY), ('START', SKY), (' TO UNDO', IVORY))
    ui('UNDO', ('x ', GOLD), ('REWIND TO RELEASE CAST', IVORY))
    ui('PAUSE', ('* ', GOLD), ('PAUSED', IVORY), (' *', GOLD))
    ui('RETURN', ('START ', SKY), ('RESUME', IVORY), ('   SEL ', GOLD), ('TITLE', IVORY))
    ui('EXPLORE', ('x ', SKY), ('MAGIC', IVORY), ('   b ', GOLD), ('REPLAY', IVORY), ('   SEL ', JADE), ('HINT', IVORY))
    lookup('TRIAL', [line(('* ', GOLD), ('CHOOSE AN EXIT   ', IVORY), (str(t), RUBY if t <= 3 else GOLD), (' *', GOLD))
                     for t in range(9)])
    ui('BAG', ('* ', GOLD), ('MAGIC AND ITEMS', SKY), ('   b ', GOLD), ('BACK', IVORY))
    ui('PUZZLE', ('x ', SKY), ('OPEN MAGIC', IVORY), ('   SEL ', JADE), ('HINT', IVORY))
    ui('HINT', ('* ', GOLD), ('HINT', JADE), (' *   ', GOLD), ('b ', GOLD), ('BACK', IVORY))
    ui('WRONG', ('* ', RUBY), ('NO EFFECT HERE', IVORY), (' *', RUBY))
    ui('EMPTY', ('* ', GOLD), ('NOTHING IN YOUR PACK', IVORY), (' *', GOLD))
    ui('DONE', ('* ', GOLD), ('QUEST COMPLETE', JADE), (' *', GOLD))
    ui('TITLE', ('START ', GOLD), ('RETURN TO TITLE', IVORY))
    ui('CONT', ('TRY AGAIN?', GOLD))
    ui('DECIDE', ('a ', RUBY), ('CONTINUE', IVORY), ('    b ', SKY), ('TITLE', IVORY))
    ui('LOSS', ('* ', RUBY), ('A LIFE LOST', IVORY), (' *', RUBY))
    ui('BONUS', ('* ', GOLD), ('NEW MAGIC IN YOUR PACK', JADE), (' *', GOLD))
    lookup('MAGIC', [line(('< ', SKY), (item.upper().ljust(19), GOLD), ('>  ', SKY), ('a ', RUBY),
                          ('USE', IVORY)) for item in ITEMS.values()])
    lookup('PICK', [line(('y ', JADE), ('TAKE ', IVORY), (item.upper(), GOLD), (' x ', SKY), ('BAG', IVORY))
                    for item in ITEMS.values()])
    for i, s in enumerate(scenes.values()):
        labels = [line(('* ', GOLD), (s.title.upper().ljust(22), GOLD), ('   ###', RUBY))]
        for j, (name, _) in enumerate(s.options):
            dots = ''.join('*' if j == k else '.' for k in range(len(s.options)))
            labels.append(line(('<', SKY), (dots.center(4), JADE), ('> ', SKY),
                               (name.upper().ljust(19), IVORY), ('a ', RUBY), ('OK', GOLD)))
        labels.extend([0] * (5-len(labels)))
        labels.append(line(((s.hint or 'Try another path or item').upper(), IVORY)))
        struct.pack_into('<6H', data, i*64+52, *labels)

    if len(data) > 65528:
        raise ValueError(f'Bank 14 overflow: {len(data)}')
    for name, value in BITS.items():
        definitions['BIT.'+name] = value
    definitions['CONSUMABLES'] = CONSUMABLES
    for name in ids:
        definitions['ID.'+name.upper()] = ids[name]
    definitions['COUNT'] = len(scenes)
    # The previous ROM stored the same room numbers and acquisition bits,
    # but had no way to mark a scroll spent or an item handed over.
    definitions['SAVE_LEGACY'] = 0xfa5f
    definitions['SAVE'] = zlib.crc32(data) & 0xffff
    assert definitions['SAVE'] != definitions['SAVE_LEGACY']
    (folder/'q-layout.inc').write_text(''.join(f'.def TQ.{k} {v}\n' for k,v in definitions.items()))
    (folder/'q-records.bin').write_bytes(data)
    print(f'{len(ids)} scenes, {len(data)} bytes in adventure bank')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
