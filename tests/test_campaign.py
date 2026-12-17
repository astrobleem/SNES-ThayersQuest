"""Walk every reachable adventure state and check the bank used by the SNES."""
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


class State(NamedTuple):
    key: str
    items: int = 0
    checkpoint: str = ''
    previous: str = ''


def enter(scenes, state, key):
    """Apply gifts before testing exits, including on a return from a loss."""
    if key == 'win':
        return State('win', state.items)
    scene = scenes[key]
    return State(key, state.items | q.mask(scene.give),
                 key if scene.checkpoint else state.checkpoint,
                 state.previous if scene.auto else key)


def moves(scenes, state, *, losses=True):
    scene = scenes[state.key]
    for action, expr in scene.exits():
        if action == 'Y' and state.items & q.BITS[scene.take[0]]:
            continue
        if action.startswith('@') and not state.items & q.BITS[action[1:]]:
            continue
        key = q.resolve(expr, state.items)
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
        yield action, enter(scenes, state, key)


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
    unreachable = sorted(scenes.keys() - MENU - reached)
    unused = sorted((s.key, action) for s in scenes.values() if s.key in reached
                    for action, _ in s.exits() if (s.key, action) not in actions)
    trapped = parents.keys() - can_win
    issues = []
    if unreachable:
        issues.append(f'Unreachable scenes: {unreachable}')
    if unused:
        issues.append(f'Never enabled: {unused}')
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
        return state.items

    def test_route(self):
        self.play(winning_route())

    def test_all_items(self):
        # The longer authored route also covers the optional maze and palace.
        route = ([('doors', '2')] + q.weigard.ROUTE + q.illes.ROUTE + q.iscar.ROUTE
                 + q.illes.ROUTE2 + q.iscar.ROUTE2 + q.illes.ROUTE3)
        self.assertEqual(self.play(route), 0xffff)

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
