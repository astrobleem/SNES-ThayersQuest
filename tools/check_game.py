#!/usr/bin/env python3
"""Play Thayer's Quest through Snes9x libretro using ordinary pad input.

The checker observes WRAM, video and sound. It never patches the game or
writes to emulated RAM. A build with a matching WLA symbol file is required.
"""

import argparse
from contextlib import ExitStack
import ctypes as c
import os
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NAME = 'ThayersQuest'
PAD, SYSTEM_RAM = 1, 2
B, Y, SELECT, START, UP, DOWN, LEFT, RIGHT, A = range(9)
X, L, R = 9, 10, 11
ATTRACT, TITLE, PLAY, CHOICE, BAG, HINT, CONTINUE, VICTORY = range(8)
import q_campaign as q
SCENES = q.campaign()
IDS = {key: i for i, key in enumerate(SCENES)}
KEYS = list(SCENES)


def read_symbols(path):
    """WLA emits absolute WRAM labels as bbbb:7exxxx or bbbb:7fxxxx."""
    symbols = {}
    for line in path.read_text().splitlines():
        if line[4:7] in (':7e', ':7f'):
            addr, name = line.split()[:2]
            symbols[name] = int(addr.split(':')[1], 16) - 0x7e0000
    return symbols


class GameInfo(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', c.c_void_p), ('size', c.c_size_t), ('meta', c.c_char_p)]


class Console:
    def __init__(self, core_path, path, symbols, video_file=None, audio_file=None):
        self.symbols = symbols
        self.msu = path.with_suffix(".msu")
        self.tick_count = 0
        self.frame = None
        self.peak = self.samples = 0
        self.pad = ()
        self.callbacks = []
        self.video_file = video_file
        self.audio_file = audio_file
        core = self.core = c.CDLL(str(core_path.resolve()))
        ptr, ui, size = c.c_void_p, c.c_uint, c.c_size_t

        def register(name, fn, *types):
            callback = c.CFUNCTYPE(*types)(fn)
            self.callbacks.append(callback)
            getattr(core, 'retro_set_' + name)(callback)

        def environment(cmd, data):
            if cmd == 10:  # RETRO_ENVIRONMENT_SET_PIXEL_FORMAT
                return c.c_uint.from_address(data).value == 2  # RGB565
            return cmd in (11, 18, 35, 36)

        register('environment', environment, c.c_bool, ui, ptr)
        register('video_refresh', self.video, None, ptr, ui, ui, size)
        register('audio_sample', lambda l, r: None, None, c.c_int16, c.c_int16)
        register('audio_sample_batch', self.audio, size, ptr, size)
        register('input_poll', lambda: None, None)
        register('input_state', lambda p, d, i, b: int(p == 0 and d == PAD and b in self.pad),
                 c.c_int16, ui, ui, ui, ui)
        rom = path.read_bytes()
        checksum = sum(rom) & 0xffff
        if struct.unpack_from('<HH', rom, 0xffdc) != (checksum ^ 0xffff, checksum):
            raise AssertionError('Invalid HiROM checksum')
        core.retro_init()
        self.buf = c.create_string_buffer(rom)
        info = GameInfo(os.fsencode(path.resolve()), c.addressof(self.buf), len(rom), None)
        core.retro_load_game.restype = c.c_bool
        if not core.retro_load_game(c.byref(info)):
            core.retro_deinit()
            raise RuntimeError('Snes9x failed to load ROM')
        self.pal = bool(core.retro_get_region())
        core.retro_get_memory_data.restype = ptr
        core.retro_get_memory_size.restype = size
        addr = core.retro_get_memory_data(SYSTEM_RAM)
        if not addr or core.retro_get_memory_size(SYSTEM_RAM) < 0x20000:
            self.close()
            raise RuntimeError('Snes9x did not expose WRAM')
        self.ram = (c.c_ubyte * 0x20000).from_address(addr)
        core.retro_set_controller_port_device(0, PAD)
        core.retro_set_controller_port_device(1, 0)

    def video(self, data, width, height, pitch):
        if data:
            pixels = (c.c_uint16 * (height * pitch // 2)).from_address(data)
            self.frame = np.ctypeslib.as_array(pixels).reshape(height, -1)[:, :width].copy()

    def audio(self, data, n):
        if n:
            samples = np.ctypeslib.as_array((c.c_int16 * (n * 2)).from_address(data))
            self.peak = max(self.peak, abs(int(samples.min())), int(samples.max()))
            if self.audio_file:
                self.audio_file.write(samples.astype('<i2', copy=False).tobytes())
            self.samples += n
        return n

    def close(self):
        self.core.retro_unload_game()
        self.core.retro_deinit()

    def word(self, name):
        return struct.unpack_from('<H', self.ram, self.symbols[name])[0]

    def require(self, condition, message):
        if not condition:
            fields = ('cpState', 'cpItems', 'cpRoom', 'cpMagic', 'cpCursor', 'cpClock',
                      'cpPrevious', 'cpLives', 'cpSpent', 'cpUndoRoom', 'cpPaused', 'cpFlash', 'cpCheckpoint', 'cpTimer',
                      'GLOBAL.currentChapter', 'GLOBAL.currentFrame')
            details = ' '.join(f'{k}={self.word(k)}' for k in fields if k in self.symbols)
            raise AssertionError(f'Tick {self.tick_count} — {message}\n{details}')

    def tick(self, *pad):
        self.pad = pad
        self.core.retro_run()
        self.tick_count += 1
        if self.video_file:
            if self.frame is None:
                self.video_file.write(bytes(256 * 224 * 2))
            else:
                self.video_file.write(self.frame.astype('<u2', copy=False).tobytes())

    def idle(self, ticks):
        for _ in range(ticks):
            self.tick()

    def tap(self, button):
        self.tick(button)
        self.idle(5)

    def wait(self, limit=240, **fields):
        for _ in range(limit):
            if all(self.word(k) == v for k, v in fields.items()):
                return
            self.tick()
        self.require(False, f'Timed out waiting for {fields}')

    def boot(self):
        self.idle(100)
        self.require(self.frame is not None and self.frame.shape == (224, 256),
                     'Expected 256x224 output')
        self.require(self.word('cpState') == ATTRACT, 'Expected the opening movie')
        self.require(self.word('GLOBAL.currentFrame') > 0, 'Opening movie failed to start')

    def new(self):
        self.boot()
        self.tap(START)
        self.wait(cpState=TITLE)
        self.idle(16)
        self.tap(START)
        self.wait(cpState=PLAY, cpRoom=IDS['prologue'], cpLives=3)
        self.idle(14)

    def check_picture(self, key, count):
        # Decode the final 640 tiles independently of the emulator. RGB565
        # output may duplicate a low green bit when expanding SNES BGR555.
        with self.msu.open('rb') as f:
            def pointer(offset):
                f.seek(offset)
                return int.from_bytes(f.read(4), 'little')
            entry = pointer(32 + IDS[key]*4)
            f.seek(pointer(entry + count*4) + 6)
            maps = np.frombuffer(f.read(1280), '<u2')
            tiles = np.frombuffer(f.read(20480), 'u1').reshape(640, 2, 8, 2)
            colors = np.frombuffer(f.read(256), '<u2')
        bits = np.unpackbits(tiles.transpose(0, 2, 1, 3).reshape(640,8,4,1), axis=-1)
        indices = np.sum(bits * np.array([1,2,4,8], dtype='u1')[None,None,:,None], axis=2)
        pixels = colors[indices + (maps >> 10)[:,None,None]*16]
        image = pixels.reshape(20,32,8,8).transpose(0,2,1,3).reshape(160,256)
        expected = ((image & 31) << 11) | ((image & 992) << 1) | (image >> 10)
        top = 31 if self.pal else 26
        actual = self.frame[top:top+160] & 0xffdf
        # The decision panel is drawn at fixed screen coordinates. Compare
        # every other film pixel, including the strips on both sides and
        # the bottom edge, on both NTSC and PAL.
        changed = actual != expected
        panel = np.s_[86-top:184-top, 32:224]
        covered = changed[panel].copy()
        changed[panel] = False
        self.require(not changed.any(),
                     f'{key} has {np.count_nonzero(changed)} wrong pixels outside the menu')
        # Even a two-choice panel fills 192 by 64 pixels. Require a wide,
        # multi-row overlay with visible ink, not an empty or black box.
        self.require(np.count_nonzero(covered.sum(axis=1) >= 160) >= 40,
                     f'{key} has a missing or incomplete decision panel')
        menu = actual[panel][covered]
        self.require(np.count_nonzero(menu >= 0xc000) >= 500 and
                     np.count_nonzero(menu < 0x4000) >= 2000,
                     f'{key} has no visible selection or background')

    def prompt(self, key, natural=False):
        for tick in range(9000):
            if self.word('cpState') != PLAY:
                break
            if not natural and tick % 14 == 6:
                self.tick(R)
            else:
                self.tick()
        # Allow the tile upload and OAM/palette commit to reach the PPU.
        self.idle(12)
        self.require(self.word('cpRoom') == IDS[key] and self.word('cpState') == CHOICE,
                     f'Expected {key}, got {KEYS[self.word("cpRoom")]}')
        scene = SCENES[key]
        count = (scene.end+1)//2 - (scene.start+1)//2
        self.require(self.word('GLOBAL.currentFrame') == count, f'{key} did not reach its final frame')
        self.require(self.word('GLOBAL.currentChapter') == IDS[key], 'Chapter and prompt diverged')
        self.require(self.frame[31:186].max() > 0, f'Black picture on {key}')
        self.check_picture(key, count)
        self.require(self.word('cpCursor') == 0, 'Cursor not initialized')
        held, spent = self.word('cpItems'), self.word('cpSpent')
        self.require(not (held & spent) and not (spent & ~q.CONSUMABLES), 'Invalid inventory')
        pickup = bool(scene.take and not (held | spent) & q.BITS[scene.take[0]])
        rows = len(scene.options) + pickup + (key != 'doors')
        self.require(self.word('cpRows') == rows, f'Wrong number of menu rows at {key}')

    def move(self, action):
        if action == 'Y':
            self.tap(Y)
        elif action.startswith('@'):
            item = action[1:]
            self.require(self.word('cpItems') & q.BITS[item], f'Missing {item}')
            self.tap(X)
            self.wait(cpState=BAG)
            index = list(q.ITEMS).index(item)
            for _ in range(16):
                if self.word('cpMagic') == index:
                    break
                self.tap(RIGHT)
            self.require(self.word('cpMagic') == index, f'{item} not in inventory')
            self.tap(A)
        else:
            for _ in range(int(action)-1):
                self.tap(DOWN)
            self.require(self.word('cpCursor') == int(action)-1, 'Menu selection failed')
            self.tap(A)

    def complete(self, natural, all_items):
        if all_items:
            route = ([('doors','2')] + q.weigard.ROUTE + q.illes.ROUTE + q.iscar.ROUTE
                     + q.illes.ROUTE2 + q.iscar.ROUTE2 + q.illes.ROUTE3)
        else:
            sys.path.insert(0, str(ROOT / 'tests'))
            from test_campaign import winning_route
            route = winning_route()
        self.new()
        for index, (key, action) in enumerate(route, 1):
            self.prompt(key, natural)
            if index % 10 == 0 or index == 1:
                print(index, key, hex(self.word('cpItems')), self.tick_count, flush=True)
            self.move(action)
        self.wait(limit=1200, cpState=VICTORY, cpRoom=IDS['victory'])
        self.idle(100)
        self.require(self.word('cpLives') == 3 and self.peak > 500, 'Unexpected death or silent game')
        if all_items:
            held, spent = self.word('cpItems'), self.word('cpSpent')
            self.require(held | spent == 0xffff, 'Not all 16 items collected')
            self.require(spent == q.mask('SEE RELEASE STAFF') and not (held & spent),
                         'Unexpected inventory at victory')
        print(f'PASS {len(route)} decisions, inventory {self.word("cpItems"):04x}, '
              f'{self.tick_count} refreshes, peak {self.peak}, victory')
        self.tap(START)
        self.wait(cpState=TITLE, cpResume=1)

    def attract(self):
        self.new()
        self.prompt('doors')
        self.move('2')
        self.prompt('w_start')
        self.tap(START)
        self.tap(SELECT)
        self.wait(cpState=TITLE, cpResume=1)
        self.idle(20)
        ram = self.core.retro_get_memory_data(0)
        size = self.core.retro_get_memory_size(0)
        self.require(ram and size >= 26, 'No SRAM')
        saved = c.string_at(ram, size)
        timeout = (50 if self.pal else 60) * 25
        for button in (None, B, A, START):
            self.idle(timeout - 60)
            self.tap(LEFT)
            selection = self.word('cpCursor')
            self.idle(timeout - 15)
            self.require(self.word('cpState') == TITLE, 'Idle timer failed to reset')
            self.wait(limit=20, cpState=ATTRACT, cpRoom=IDS['intro'])
            self.idle(12)
            if button is not None:
                self.tap(button)
            self.wait(limit=9000 if button is None else 30, cpState=TITLE, cpResume=1)
            self.idle(16)
            self.require(self.word('cpCursor') == selection, 'Selection lost')
            self.require(c.string_at(ram, size) == saved, 'Preview changed SRAM')
        self.require(self.word('cpCursor') == 1, 'Expected Continue')
        self.tap(A)
        self.prompt('w_start')
        print('PASS title timer, replay, dismiss, selection, unchanged SRAM and Continue')

    def regress(self):
        self.new()
        self.tap(START)
        self.wait(cpPaused=1)
        paused = self.word('cpClock')
        self.idle(90)
        self.require(self.word('cpClock') == paused, 'Pause advanced the movie')
        self.tap(START)
        self.wait(cpPaused=0)
        self.prompt('doors')
        self.wait(limit=550, cpState=CONTINUE)
        self.idle(12)
        self.tap(A)
        for lives in (2, 1, 0):
            self.prompt('doors')
            self.move('1')
            self.require(self.word('cpLives') == lives, 'Wrong life count')
        self.wait(cpState=CONTINUE)
        self.idle(12)
        self.tap(A)
        self.prompt('doors')
        self.move('2')
        self.prompt('w_start')
        self.tap(SELECT)
        self.wait(cpState=HINT)
        self.tap(B)
        self.wait(cpState=CHOICE)
        self.tap(X)
        self.tap(LEFT)
        self.require(self.word('cpMagic') == 2, 'Inventory did not wrap')
        self.tap(A)
        self.require(self.word('cpState') == BAG and self.word('cpFlash'), 'No wrong spell feedback')
        self.require(self.word('cpItems') == 7 and not self.word('cpSpent'),
                     'A rejected selection used up a scroll')
        self.tap(B)
        self.tap(B)
        self.wait(cpState=PLAY)
        self.prompt('w_start')
        self.move('1')
        self.prompt('w_village')
        self.move('1')
        self.prompt('w_village')
        self.require(self.word('cpLives') == 2, 'Death clip did not deduct a life')
        self.tap(START)
        self.tap(SELECT)
        self.wait(cpState=TITLE, cpResume=1)
        self.idle(15)
        self.tap(A)
        self.prompt('w_village')
        self.require(self.word('cpLives') == 2 and self.word('cpItems') == 7, 'Save restored wrong state')
        self.tap(START)
        self.tap(SELECT)
        self.wait(cpState=TITLE)
        self.idle(20)
        self.tap(LEFT)
        self.tap(A)
        self.prompt('doors')
        self.require(self.word('cpLives') == 3 and self.word('cpItems') == 0, 'New game retained old state')
        print('PASS pause, timed trial, loss, continue, replay, hints, invalid magic, save and restart')

        # Both extra rows at the crystal must be usable without the X/Y shortcuts.
        self.move('2')
        for key, action in q.weigard.ROUTE:
            self.prompt(key)
            if key == 'w_rock':
                break
            self.move(action)
        self.tap(UP)
        self.tap(UP)
        self.require(self.word('cpCursor') == 3, 'Take is missing after the three paths')
        self.tap(A)
        self.wait(cpRoom=IDS['w_blast'])
        self.prompt('w_rock')
        self.require(self.word('cpLives') == 2, 'Take bypassed the crystal trap')
        self.tap(UP)
        self.tap(A)
        self.wait(cpState=BAG)
        for _ in q.ITEMS:
            if q.BITS['RELEASE'] == 1 << self.word('cpMagic'):
                break
            self.tap(RIGHT)
        self.tap(A)
        self.prompt('w_crystal')
        self.require(self.word('cpItems') & q.BITS['CRYSTAL'], 'Release failed')
        self.require(self.word('cpSpent') == q.BITS['RELEASE'] and not self.word('cpUndoRoom'),
                     'Release at the crystal must be final')
        self.move('1')
        self.prompt('w_marsh')
        self.tap(Y)
        self.require(self.word('cpState') == CHOICE, 'Duplicate pickup remained active')
        print('PASS crystal Take, inventory, Release and hidden pickup')

    def check_pack(self, expected):
        self.require(self.word('cpItems') == q.mask(expected), f'Expected {expected!r}')
        self.tap(X)
        if not expected:
            self.wait(cpState=HINT, cpEmpty=1)
        else:
            self.wait(cpState=BAG)
            bits = [q.BITS[name] for name in expected.split()]
            for button in (RIGHT, LEFT):
                found = []
                for _ in bits:
                    found.append(1 << self.word('cpMagic'))
                    self.tap(button)
                self.require(sorted(found) == sorted(bits) and
                             1 << self.word('cpMagic') == found[0], 'Stale or missing pack entry')
        self.tap(B)
        self.wait(cpState=CHOICE)

    def spells(self):
        def follow(steps):
            for room, action in steps:
                self.prompt(room)
                self.move(action)

        def resume(room, restart=False):
            self.tap(START)
            self.tap(SELECT)
            self.wait(cpState=TITLE, cpResume=1)
            self.idle(16)
            if restart:
                self.tap(LEFT)
            self.tap(A)
            self.prompt(room)

        self.new()
        follow([('doors','2'), ('w_start','2'), ('w_falls','@UNDERSTAND'),
                ('w_heal','1'), ('w_dryads','1'), ('w_nigel','2'), ('w_clearing','@SEE')])
        self.prompt('w_seen')
        self.check_pack('RELEASE')
        resume('w_seen')
        self.check_pack('RELEASE')
        self.move('3')
        follow([('w_dryads','Y'), ('w_staff','2'), ('w_seen','@STAFF')])
        self.prompt('w_gift')
        self.check_pack('RELEASE')
        resume('w_gift')
        self.check_pack('RELEASE')
        self.move('2')
        follow([('w_deserted','1'), ('w_nigel','1'), ('w_advice','2'),
                ('w_deserted','3'), ('w_guard','@RELEASE')])
        self.prompt('w_scrolls')
        self.check_pack('')
        resume('w_scrolls')
        self.check_pack('')
        self.tap(START)
        self.tap(X)
        self.prompt('w_guard')
        self.check_pack('RELEASE')
        self.require(not self.word('cpUndoRoom'), 'Undo remained in the restored scene')
        resume('doors', restart=True)
        self.require(not self.word('cpItems') and not self.word('cpSpent'), 'New game kept history')
        self.move('2')
        follow([('w_start','2'), ('w_falls','2'), ('w_marsh','3'), ('w_mist','@RELEASE'),
                ('w_escape','1'), ('w_marsh','Y')])
        self.prompt('w_fire')
        resume('w_fire')
        self.check_pack('SEE UNDERSTAND FIRE')
        self.tap(START)
        self.tap(X)
        self.prompt('w_mist')
        self.check_pack('SEE RELEASE UNDERSTAND')
        self.require(not self.word('cpSpent') and not self.word('cpUndoRoom'),
                     'Undo did not restore the original inventory')
        print('PASS one-use spells, staff, fairy revisits, empty pack, autosave and both rewinds')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('core', type=Path, help='Snes9x libretro core')
    parser.add_argument('--rom', type=Path, default=ROOT/'distribution'/(NAME+'.sfc'))
    parser.add_argument('--sym', type=Path, default=ROOT/'build'/(NAME+'.sym'))
    parser.add_argument('--mode', choices=['all', 'short', 'regress', 'spells', 'attract'], default='all')
    parser.add_argument('--natural', action='store_true', help='Let each clip play through')
    args = parser.parse_args()
    with ExitStack() as stack:
        game = Console(args.core, args.rom, read_symbols(args.sym))
        stack.callback(game.close)
        print('PAL' if game.pal else 'NTSC')
        if args.mode == 'attract':
            game.attract()
        elif args.mode == 'regress':
            game.regress()
        elif args.mode == 'spells':
            game.spells()
        else:
            game.complete(args.natural, args.mode == 'all')


if __name__ == '__main__':
    main()
