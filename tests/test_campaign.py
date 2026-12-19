"""Walk every reachable adventure state and check the bank used by the SNES."""
from __future__ import annotations

from collections import defaultdict, deque
from heapq import heappop, heappush
from pathlib import Path
import struct
import sys
import tempfile
from typing import NamedTuple
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import q_campaign as q
from build_game import read_rom

# These four clips are dispatched by the title, victory and continue handlers.
MENU = {'intro', 'title', 'victory', 'continue'}

# The original chapter indices must stay valid for the existing MSU file.
# By Illes the crystal and fairy encounters have consumed both of these
# scrolls. Retain the clips and exact set of now-unavailable actions.
ARCHIVED = {'i_drowned', 's_elder'}
SPENT_EXITS = {('i_elements', '@RELEASE'), ('s_battle', '@SEE'),
               ('s_maze', '@RELEASE'), ('s_maze', '@SEE')}


class State(NamedTuple):
    key: str
    items: int = 0
    checkpoint: str = ''
    previous: str = ''
    spent: int = 0
    undo: State | None = None

    @property
    def acquired(self):
        return self.items | self.spent


def enter(scenes, state, key):
    """Apply gifts before testing exits, including on a return from a loss."""
    if key == 'win':
        return State('win', state.items, spent=state.spent)
    if key == 'w_clearing':
        if state.spent & q.BITS['STAFF']:
            key = 'w_deserted'
        elif state.spent & q.BITS['SEE']:
            key = 'w_seen'
    scene = scenes[key]
    return State(key, state.items | (q.mask(scene.give) & ~state.spent),
                 key if scene.checkpoint else state.checkpoint,
                 state.previous if scene.auto else key,
                 state.spent, state.undo)


def moves(scenes, state, *, losses=True):
    scene = scenes[state.key]
    if state.undo and not scene.auto:
        yield 'undo', state.undo
    for action, expr in scene.exits():
        if action == 'Y' and state.acquired & q.BITS[scene.take[0]]:
            continue
        after = state
        if action.startswith('@'):
            bit = q.BITS[action[1:]]
            if not state.items & bit:
                continue
            if bit & q.CONSUMABLES:
                undo = state.undo
                if action == '@RELEASE' and state.key in ('w_mist', 'w_guard'):
                    undo = state
                after = state._replace(items=state.items & ~bit, spent=state.spent | bit, undo=undo)
        key = q.resolve(expr, state.acquired)
        if key in ('death', 'retry'):
            if not losses:
                continue
            # Continuing after the last life retains the pack. Lives and
            # healing therefore don't change which exits are available.
            key = state.checkpoint if key == 'death' else state.previous
            if not key:
                raise ValueError(f'No respawn target from {state}')
        if key != 'win' and key not in scenes:
            raise ValueError(f'{state.key} action {action} goes to unknown scene {key!r}')
        yield action, enter(scenes, after, key)


def prompts(parents, state):
    route = []
    while parents[state]:
        before, action = parents[state]
        if action != 'auto':
            route.append((before.key, action))
        state = before
    return route[::-1]


def winning_route():
    """Return a fastest lossless route as (scene, ordinal / Y / @ITEM) prompts."""
    scenes = q.campaign()
    start = enter(scenes, State(''), 'prologue')
    parents = {start: None}
    distance = {start: 0}
    pending = [(0, 0, start)]
    while pending:
        elapsed, _, state = heappop(pending)
        if elapsed != distance[state]:
            continue
        if state.key == 'win':
            return prompts(parents, state)
        scene = scenes[state.key]
        # Count exactly the even source frames inside [start, end).
        cost = elapsed + (scene.end + 1) // 2 - (scene.start + 1) // 2
        for action, dest in moves(scenes, state, losses=False):
            if dest not in distance or cost < distance[dest]:
                parents[dest] = state, action
                distance[dest] = cost
                heappush(pending, (cost, -dest.items.bit_count(), dest))
    raise AssertionError('No route from prologue to win without losing a life')


def audit(scenes):
    """Breadth-first exploration, then reverse search from every victory."""
    start = enter(scenes, State(''), 'prologue')
    parents = {start: None}
    reverse = defaultdict(list)
    queue = deque([start])
    wins, dead, actions = set(), set(), set()
    while queue:
        state = queue.popleft()
        if state.key == 'win':
            wins.add(state)
            continue
        exits = list(moves(scenes, state))
        if not exits:
            dead.add(state)
        for action, dest in exits:
            actions.add((state.key, action))
            reverse[dest].append(state)
            if dest not in parents:
                parents[dest] = state, action
                queue.append(dest)

    can_win = set(wins)
    queue.extend(wins)
    while queue:
        for state in reverse[queue.popleft()]:
            if state not in can_win:
                can_win.add(state)
                queue.append(state)

    reached = {s.key for s in parents}
    unreachable = scenes.keys() - MENU - reached
    unused = {(s.key, action) for s in scenes.values() if s.key in reached
              for action, _ in s.exits() if (s.key, action) not in actions}
    trapped = parents.keys() - can_win
    issues = []
    if unreachable != ARCHIVED:
        issues.append(f'Unexpected change to archived scenes: {sorted(unreachable ^ ARCHIVED)}')
    if unused != SPENT_EXITS:
        issues.append(f'Unexpected change to unavailable actions: {sorted(unused ^ SPENT_EXITS)}')
    if dead:
        issues.append(f'No available actions in {len(dead)} states: {sorted({s.key for s in dead})}')
    if trapped:
        # Show the first transition into trouble, not every later state.
        witness = next(s for s in parents if s in trapped)
        issues.append(f'{len(trapped)} unwinnable states in {sorted({s.key for s in trapped})}')
        issues.append(f'First at {witness} after {prompts(parents, witness)}')
    print(f'Checked {len(parents) - len(wins)} states and {len(wins)} winning inventories')
    return issues


class Quest(unittest.TestCase):
    def test_reachability(self):
        issues = audit(q.campaign())
        self.assertFalse(issues, '\n'.join(issues))

    def walk(self, state, *actions):
        scenes = q.campaign()
        for action in actions:
            exits = dict(moves(scenes, state))
            self.assertIn(action, exits, state)
            state = exits[action]
            self.assertFalse(state.spent & state.items)
        return state

    def start(self):
        return self.walk(enter(q.campaign(), State(''), 'prologue'), 'auto', '2')

    def test_fairies_remember_seeing_and_staff(self):
        # Find the fairies before picking up the staff, then return with it.
        seen = self.walk(self.start(), '3', '1', '2', '@SEE')
        self.assertEqual(seen.key, 'w_seen')
        self.assertEqual(seen.spent, q.BITS['SEE'])
        offered = self.walk(seen, '3', 'Y', '2')
        self.assertEqual(offered.key, 'w_seen')
        self.assertTrue(offered.items & q.BITS['STAFF'])
        gift = self.walk(offered, '@STAFF')
        self.assertEqual(gift.key, 'w_gift')
        self.assertEqual(gift.spent, q.mask('SEE STAFF'))
        # The forest now routes to advice and the empty clearing. Even on
        # a direct return to the pickup scene, Take must stay unavailable.
        advice = self.walk(gift, '2', '1', '1')
        self.assertEqual(advice.key, 'w_advice')
        self.assertEqual(self.walk(advice, '2').key, 'w_deserted')
        dryads = enter(q.campaign(), gift, 'w_dryads')
        self.assertNotIn('Y', dict(moves(q.campaign(), dryads)))

    def test_return_to_druce_does_not_refill_scrolls(self):
        healed = self.walk(self.start(), '2', '@UNDERSTAND')
        back = self.walk(healed, '1', '1', '2', '1', '1', '2', 'auto')
        self.assertEqual(back.key, 'w_start')
        self.assertEqual(back.spent, q.BITS['UNDERSTAND'])
        self.assertEqual(back.items, q.mask('SEE RELEASE'))
        falls = self.walk(back, '2')
        self.assertNotIn('@UNDERSTAND', dict(moves(q.campaign(), falls)))

    def test_release_undo_restores_exact_prompt(self):
        start = self.start()
        mist = self.walk(start, '2', '2', '3')
        # Spend Understanding as well. At the guard, the only remaining
        # item is Release. Undo must be reachable with an empty pack.
        guard = self.walk(start, '2', '@UNDERSTAND', '1', 'Y', '2', '@SEE', '@STAFF', '1')
        empty = self.walk(guard, '@RELEASE')
        self.assertEqual(empty.items, 0)
        self.assertEqual(self.walk(empty, 'undo'), guard)
        for before, detour in ((mist, ('1', 'Y')), (guard, ('1', '3', 'Y'))):
            with self.subTest(room=before.key):
                away = self.walk(before, '@RELEASE', *detour)
                self.assertTrue(away.items & q.BITS['FIRE'])
                self.assertTrue(away.spent & q.BITS['RELEASE'])
                self.assertEqual(self.walk(away, 'undo'), before)
        crystal = self.walk(start, '2', '3', '@RELEASE')
        self.assertEqual(crystal.key, 'w_crystal')
        self.assertEqual(crystal.spent, q.BITS['RELEASE'])
        self.assertIsNone(crystal.undo)

    def play(self, route):
        scenes = q.campaign()
        self.assertEqual(route[0][0], 'doors')
        steps = iter(route)
        state = enter(scenes, State(''), 'prologue')
        visited = set()
        while state.key != 'win':
            self.assertNotIn(state, visited, 'Loop on winning route')
            visited.add(state)
            if scenes[state.key].auto:
                action = 'auto'
            else:
                key, action = next(steps)
                self.assertEqual(state.key, key)
            state = dict(moves(scenes, state, losses=False))[action]
        self.assertIsNone(next(steps, None))
        self.assertTrue({'w_start', 'i_entry', 's_coast', 'i_final'} <= {s.key for s in visited})
        return state

    def test_route(self):
        self.play(winning_route())

    def test_all_items(self):
        # The longer authored route also covers the optional maze and palace.
        route = ([('doors', '2')] + q.weigard.ROUTE + q.illes.ROUTE + q.iscar.ROUTE
                 + q.illes.ROUTE2 + q.iscar.ROUTE2 + q.illes.ROUTE3)
        end = self.play(route)
        self.assertEqual(end.acquired, 0xffff)
        self.assertEqual(end.spent, q.mask('SEE RELEASE STAFF'))
        self.assertEqual(end.items, 0xffff ^ end.spent)

    def test_chapters(self):
        scenes = q.campaign()
        for scene, (a, b, channel) in zip(scenes.values(), q.chapters(), strict=True):
            self.assertEqual((a, b, channel), (scene.start, scene.end, scene.channel or 'L'))
            self.assertIn(channel, ('L', 'R'))
            self.assertGreater((b + 1) // 2, (a + 1) // 2, scene.key)

    def test_adventure_bank(self):
        scenes = q.campaign()
        ids = {key: n for n, key in enumerate(scenes)}
        with tempfile.TemporaryDirectory() as tmp:
            q.build(Path(tmp))
            data = (Path(tmp) / 'q-records.bin').read_bytes()

        def check_target(code, tree):
            if isinstance(tree, tuple):
                self.assertTrue(code & 0x8000)
                offset = code & 0x7fff
                self.assertGreaterEqual(offset, len(ids) * 64)
                bit, yes, no = struct.unpack_from('<3H', data, offset)
                self.assertEqual(bit, tree[0])
                check_target(yes, tree[1])
                check_target(no, tree[2])
            else:
                self.assertEqual(code, q.SPECIAL[tree] if tree in q.SPECIAL else ids[tree])

        slots = {'auto': 0, 'Y': 4, **{str(i+1): 6+i for i in range(4)},
                 **{'@'+item: 10+i for i, item in enumerate(q.ITEMS)}}
        for name, scene in scenes.items():
            with self.subTest(scene=name):
                words = struct.unpack_from('<32H', data, 64 * ids[name])
                self.assertEqual(words[1], int(scene.checkpoint) | (int(scene.heal) << 1))
                self.assertEqual(words[2], q.mask(scene.give))
                self.assertEqual(words[3], q.BITS[scene.take[0]] if scene.take else 0)
                self.assertEqual(words[5], len(scene.options))
                exits = dict(scene.exits())
                for action, slot in slots.items():
                    if action in exits:
                        check_target(words[slot], q.parse(exits[action]))
                    else:
                        self.assertEqual(words[slot], 0)
                for idx, offset in enumerate(words[26:]):
                    if idx == 0 or idx == 5 or idx <= len(scene.options):
                        self.assertTrue(64*len(ids) <= offset <= len(data)-60)
                    else:
                        self.assertEqual(offset, 0)

        path = ROOT / 'build/ThayersQuest.sfc'
        if not path.is_file():
            path = ROOT / 'prebuilt/ThayersQuest.sfc'
        if path.is_file():
            rom = read_rom(path)
            self.assertEqual(rom[0xe0000:0xe0008], b'TQPLAY01')
            self.assertEqual(rom[0xe0008:0xe0008+len(data)], data)


if __name__ == '__main__':
    unittest.main()
