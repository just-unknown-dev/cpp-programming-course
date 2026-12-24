#!/usr/bin/env python3
"""CPP16: turn this folder's sources and saved runs into remotion/src/episodes/cpp16/cpp16Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp16_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics
import struct

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp16' / 'cpp16Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output."""
    rows, cont = [], False
    for l in lines(name):
        if l.startswith('$ ') and not cont:
            rows.append({'kind': 'cmd', 'text': l[2:]})
            cont = l.endswith('\\')
        elif cont:
            rows.append({'kind': 'cont', 'text': l})
            cont = l.endswith('\\')
        else:
            rows.append({'kind': 'out', 'text': l})
    return rows


def outputs(rows):
    """Output rows grouped by the command before them: [(command, [output lines])]."""
    res = []
    for r in rows:
        if r['kind'] == 'cmd':
            res.append([r['text'], []])
        elif r['kind'] == 'out':
            res[-1][1].append(r['text'])
    return res


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


def check_range(name, got, lo, hi):
    if not lo <= got < hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'ITEM_CPP': 'item.cpp',
    'ITEM_SORTED_CPP': 'item_sorted.cpp',
    'WHERE_CPP': 'where.cpp',
    'DOWN_CPP': 'down.cpp',
    'FOREVER_CPP': 'forever.cpp',
    'REUSE_CPP': 'reuse.cpp',
    'BIG_CPP': 'big.cpp',
    'BIG_FIXED_CPP': 'big_fixed.cpp',
    'SCORES_CPP': 'scores.cpp',
    'STRINGS_CPP': 'strings.cpp',
    'TICKET_CPP': 'ticket.cpp',
    'ALIGN_CPP': 'align.cpp',
    'SHELVES_CPP': 'shelves.cpp',
    'SHELVES_SORTED_CPP': 'shelves_sorted.cpp',
    'MILLIONS_CPP': 'millions.cpp',
    'MILLIONS_SORTED_CPP': 'millions_sorted.cpp',
    'PACKED_CPP': 'packed.cpp',
    'BOX_STACK_CPP': 'speed/box_stack.cpp',
    'BOX_HEAP_CPP': 'speed/box_heap.cpp',
    'SIZES_CPP': 'quiz/sizes.cpp',
    'PLACES_CPP': 'quiz/places.cpp',
    'SHORT_ITEM_CPP': 'short/item.cpp',
    'SHORT_SORTED_CPP': 'short/sorted.cpp',
}

SESSIONS = {
    'RUN_ITEM': 'output_item.txt',
    'RUN_ITEM_SORTED': 'output_item_sorted.txt',
    'RUN_ITEM_CLANG': 'output_item_clang.txt',
    'RUN_WHERE': 'output_where.txt',
    'RUN_WHERE_CLANG': 'output_where_clang.txt',
    'RUN_WHERE_PIE': 'output_where_pie.txt',
    'RUN_DOWN': 'output_down.txt',
    'RUN_FOREVER': 'output_forever.txt',
    'RUN_REUSE': 'output_reuse.txt',
    'RUN_BIG': 'output_big.txt',
    'RUN_BIG_FIXED': 'output_big_fixed.txt',
    'RUN_SCORES': 'output_scores.txt',
    'RUN_SCORES_GDB': 'output_scores_gdb.txt',
    'RUN_STRINGS': 'output_strings.txt',
    'RUN_STRINGS_CLANG': 'output_strings_clang.txt',
    'RUN_TICKET': 'output_ticket.txt',
    'RUN_ALIGN': 'output_align.txt',
    'RUN_SHELVES': 'output_shelves.txt',
    'RUN_SHELVES_GDB': 'output_shelves_gdb.txt',
    'RUN_SHELVES_SORTED': 'output_shelves_sorted.txt',
    'RUN_SHELVES_SORTED_GDB': 'output_shelves_sorted_gdb.txt',
    'RUN_LAYOUT': 'output_layout.txt',
    'RUN_MILLIONS': 'output_millions.txt',
    'RUN_WPADDED': 'output_wpadded.txt',
    'RUN_PACKED': 'output_packed.txt',
    'RUN_PACKED_UBSAN': 'output_packed_ubsan.txt',
    'RUN_SIZES': 'output_quiz_sizes.txt',
    'RUN_SIZES_CLANG': 'output_quiz_sizes_clang.txt',
    'RUN_PLACES': 'output_quiz_places.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_SHORT_ITEM': 'output_short_item.txt',
    'RUN_SHORT_SORTED': 'output_short_sorted.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def cmds(key):
    return [r['text'] for r in ses[key] if r['kind'] == 'cmd']


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def trim(key, wanted):
    """Whole rows of a session, in order: for each entry of `wanted` the next row that contains it (a command row if the
    entry starts with `$ `). A `…` row marks every gap, and the end if rows were left out there."""
    rows, res, at = ses[key], [], 0
    for w in wanted:
        cmd = w.startswith('$ ')
        i = next((i for i in range(at, len(rows)) if (w[2:] if cmd else w) in rows[i]['text']
                  and (rows[i]['kind'] == 'cmd') == cmd), None)
        if i is None:
            raise SystemExit(f'{key}: no row with {w!r} after row {at}')
        if i > at:
            res.append({'kind': 'out', 'text': '…'})
        res.append(rows[i])
        at = i + 1
    if at < len(rows):
        res.append({'kind': 'out', 'text': '…'})
    return res


def asm(name):
    """One function from an objdump session: its instructions, without the padding (nop) rows after or between them."""
    code = [l for l in lines(name) if l.startswith(' ')]
    return [re.sub(r'\s+', ' ', l.strip()) for l in code if not re.search(r'\bnop\b', l)]


def addresses(rows):
    """`name  0x…` output rows as [{label, address}], the address exactly as printed."""
    return [dict(zip(('label', 'address'), l.split())) for l in rows]


def num(entry):
    return int(entry['address'], 16)


def tag(entry):
    """A locker's short number: the last three digits of its address."""
    return entry['address'][-3:]


def region(entry):
    """Which neighborhood an address of a g++ run (without -pie) belongs to; `fixed` = code or static memory."""
    n = num(entry)
    return 'stack' if n >= 0x7f0000000000 else 'fixed' if n < 0x500000 else 'heap'


def gdb_rows(key, command):
    """The memory rows gdb printed after a command, each as [address, values…]."""
    rows = [r['text'] for r in ses[key]]
    res = []
    for l in rows[rows.index(f'(gdb) {command}') + 1:]:
        if not l.startswith('0x'):
            break
        res.append(re.split(r'[:\s]+', l))
    return res


def layout(members, offsets, size, shelf):
    """A struct for the shelves: its members with their bytes, the empty places in between, and the shelf's width."""
    used = {b for n, s in members for b in range(offsets[n], offsets[n] + s)}
    return {'size': size, 'shelf': shelf, 'members': [{'name': n, 'at': offsets[n], 'size': s} for n, s in members],
            'padding': [b for b in range(size) if b not in used]}


# ── every source fits its card, and the lines the script names are where it says ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('SHORT_ITEM_CPP', 'SHORT_SORTED_CPP'):
    check(f'{k}: fits the Short card', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))
for k, n, text in [
    ('ITEM_CPP', 4, 'char grade;'), ('ITEM_CPP', 5, 'double price;'), ('ITEM_CPP', 6, 'int count;'),
    ('ITEM_SORTED_CPP', 4, 'double price;'), ('ITEM_SORTED_CPP', 5, 'int count;'), ('ITEM_SORTED_CPP', 6, 'char grade;'),
    ('WHERE_CPP', 5, 'int visits = 0;'), ('WHERE_CPP', 12, 'int age = 21;'),
    ('WHERE_CPP', 13, 'std::vector<int> scores = {72, 85, 90};'),
    ('WHERE_CPP', 14, 'show("show()", reinterpret_cast<void*>(&show));'),
    ('DOWN_CPP', 8, 'int here = level;'), ('DOWN_CPP', 9, 'show(level, &here);'),
    ('DOWN_CPP', 10, 'if (level < 4) down(level + 1);'), ('FOREVER_CPP', 10, 'down(level + 1);'),
    ('REUSE_CPP', 19, 'monday();'), ('REUSE_CPP', 20, 'tuesday();'),
    ('BIG_CPP', 4, 'int main() {'), ('BIG_CPP', 5, 'std::println("Let\'s go!");'),
    ('BIG_CPP', 6, "std::array<int, 3'000'000> scores = {};"), ('BIG_FIXED_CPP', 6, "std::vector<int> scores(3'000'000);"),
    ('SCORES_CPP', 10, 'std::vector<int> scores = {72, 85, 90};'), ('SCORES_CPP', 11, "std::vector<int> many(1'000'000);"),
    ('STRINGS_CPP', 10, 'std::string fits = "fifteen letters";'), ('STRINGS_CPP', 11, 'std::string longer = "sixteen letters!";'),
    ('TICKET_CPP', 4, 'static int ticket = 0;'),
    ('SHELVES_CPP', 5, 'char grade;'), ('SHELVES_CPP', 6, 'double price;'), ('SHELVES_CPP', 7, 'int count;'),
    ('MILLIONS_CPP', 13, "std::vector<Item> items(10'000'000);"),
    ('PACKED_CPP', 3, '#pragma pack(push, 1)'), ('PACKED_CPP', 9, '#pragma pack(pop)'),
    ('BOX_STACK_CPP', 7, 'std::array<int, 16> box = {};'), ('BOX_HEAP_CPP', 7, 'std::vector<int> box(16);'),
    ('SIZES_CPP', 4, 'struct One {'), ('SIZES_CPP', 10, 'struct Two {'), ('SIZES_CPP', 16, 'struct Three {'),
    ('PLACES_CPP', 10, 'int games = 0;'), ('PLACES_CPP', 12, 'void play(int round) {'), ('PLACES_CPP', 13, 'static int best = 0;'),
    ('PLACES_CPP', 14, 'std::vector<int> points(5);'), ('PLACES_CPP', 15, 'std::string name = "Grace";'),
    ('SHORT_ITEM_CPP', 4, 'char grade;     // 1 byte'), ('SHORT_SORTED_CPP', 4, 'double price;   // 8 bytes'),
]:
    check(f'{k}: line {n}', src[k][n - 1].strip(), text)

# ── S01: 13, 24, 16 ──
check('one plus eight plus four', 1 + 8 + 4, 13)
check('item: 24 bytes', runs('RUN_ITEM', './item'), [['24 bytes']])
check('item, sorted: 16 bytes', runs('RUN_ITEM_SORTED', './item'), [['16 bytes']])
check('clang++ agrees', runs('RUN_ITEM_CLANG', './item'), [['24 bytes'], ['16 bytes']])

# ── S03–S05: four neighborhoods, twice ──
WHERE_RUNS = [addresses(o) for o in runs('RUN_WHERE', './where')]
WHERE_RUNS_CLANG = [addresses(o) for o in runs('RUN_WHERE_CLANG', './where')]
WHERE_RUNS_PIE = [addresses(o) for o in runs('RUN_WHERE_PIE', './where')]
for name, rs, moved in (('g++', WHERE_RUNS, [False, False, True, True]), ('clang++', WHERE_RUNS_CLANG, [True] * 4),
                        ('g++ -pie', WHERE_RUNS_PIE, [True] * 4)):
    check(f'where, {name}: two runs of four rows', [[e['label'] for e in r] for r in rs], [['show()', 'visits', 'scores[0]', 'age']] * 2)
    check(f'where, {name}: code, static, heap, stack from low to high', [[num(e) for e in r] == sorted(num(e) for e in r) for r in rs], [True] * 2)
    check(f'where, {name}: which ones move', [a['address'] != b['address'] for a, b in zip(*rs)], moved)
GAP_TB = round((num(WHERE_RUNS[0][3]) - num(WHERE_RUNS[0][2])) / 1e13) * 10
check('the gap between heap and stack: about 140 TB', GAP_TB, 140)

# ── S06: one frame per call ──
DOWN_ADDRESSES = [o.split(': ')[1] for o in runs('RUN_DOWN', './down')[0]]
check('down: four levels, 48 bytes apart, downwards', [int(a, 16) - int(b, 16) for a, b in zip(DOWN_ADDRESSES, DOWN_ADDRESSES[1:])], [48] * 3)
FRAME_BYTES = 48
DOWN_ASM = asm('output_down_asm.txt')
check('down: keeps the old rbp, then takes 32 bytes', DOWN_ASM[:3], ['push rbp', 'mov rbp,rsp', 'sub rsp,0x20'])
check('32 for its variables, 8 for the old rbp, 8 for the way back', 0x20 + 8 + 8, FRAME_BYTES)

# ── S07: the same place again ──
REUSE = addresses(runs('RUN_REUSE', './reuse')[0])
check('reuse: coffee, then tea, one address', ([e['label'] for e in REUSE], len({e['address'] for e in REUSE})), (['coffee', 'tea'], 1))

# ── S08: 8 MB, and 12 MB that don't fit ──
STACK_KB = int(runs('RUN_FOREVER', 'ulimit -s')[0][0])
check('ulimit -s: 8 MB', STACK_KB, 8 * 1024)
check('three million ints: 12 MB, more than there is', (3_000_000 * 4, 3_000_000 * 4 > STACK_KB * 1024), (12_000_000, True))
check('big: no warning, then a crash before its first line', [o for _, o in outputs(ses['RUN_BIG'])], [[], ['Segmentation fault (core dumped)']])
check('big, with a vector', [o for _, o in outputs(ses['RUN_BIG_FIXED'])], [[], ["Let's go!", 'first score: 72']])

# ── S09: how deep? ──
PREDICTED_CALLS = STACK_KB * 1024 // FRAME_BYTES
check('8 MB in frames of 48 bytes: about 175,000', PREDICTED_CALLS, 174762)
forever_asm = asm('output_forever_asm.txt')  # starts with the compiler's warning about the recursion
check('forever: the same frame', forever_asm[forever_asm.index('push rbp'):][:3], DOWN_ASM[:3])
forever = runs('RUN_FOREVER', './forever 2>&1 | tail -n 1')[0]
FOREVER_LEVEL = int(re.match(r'level (\d+): 0x', forever[0])[1])
check_range('forever: the last level, just over 174,000', FOREVER_LEVEL, 174_000, PREDICTED_CALLS)
check('forever: ends with a segmentation fault', forever[1:], ['Segmentation fault (core dumped)'])
FOREVER_SHORT = trim('RUN_FOREVER', ['$ ulimit -s', '8192', '$ g++', '$ ./forever', 'level ', 'Segmentation fault'])

# ── S10: the vector and its locker ──
scores = runs('RUN_SCORES', './scores')[0]
SCORES = addresses(scores[:2])
check('scores: the vector on the stack, its numbers on the heap', [region(e) for e in SCORES], ['stack', 'heap'])
check('scores: both vectors are 24 bytes', scores[2:], ['scores: 24 bytes', 'many:   24 bytes'])
inside = [int(v, 16) for r in gdb_rows('RUN_SCORES_GDB', 'x/3xg &scores') for v in r[1:]]
check('scores in gdb: three values', len(inside), 3)
SCORES_INSIDE = dict(zip(('start', 'end', 'room'), (f'{v:x}' for v in inside)))
first = gdb_rows('RUN_SCORES_GDB', 'x/3dw &scores[0]')[0]
check('scores in gdb: the first value is the address of 72, 85, 90', (int(first[0], 16), first[1:]), (inside[0], ['72', '85', '90']))
check('scores in gdb: the numbers end after three ints, and so does the locker', (inside[1] - inside[0], inside[2] - inside[0]), (12, 12))
SCORES_GDB_SHORT = trim('RUN_SCORES_GDB', ['$ g++', '$ gdb', '(gdb) break 12', '(gdb) run', '12      ',
                                           '(gdb) x/3xg &scores', '0x7fff', '0x7fff', '(gdb) x/3dw', '0x4'])

# ── S11: a string's pocket ──
strings = runs('RUN_STRINGS', './strings')[0]
STRINGS = addresses(strings[:4])
check('15 and 16 characters', (len('fifteen letters'), len('sixteen letters!')), (15, 16))
check('fits: its letters are 16 bytes further on, inside its 32', num(STRINGS[1]) - num(STRINGS[0]), 16)
check('longer: its letters are on the heap', [region(e) for e in STRINGS], ['stack', 'stack', 'stack', 'heap'])
check('a string here: 32 bytes, room for 15', strings[4], '32 bytes, room for 15')
strings_clang = runs('RUN_STRINGS_CLANG', './strings')[0]
check("clang++'s library: 24 bytes, room for 22", strings_clang[4], '24 bytes, room for 22')
in_clang = [num(e) for e in addresses(strings_clang[:4])]
check("clang++'s library: both strings hold their own letters", (0 < in_clang[1] - in_clang[0] < 24, 0 < in_clang[3] - in_clang[2] < 24), (True, True))

# ── S12: one ticket for the whole program ──
check('ticket', runs('RUN_TICKET', './ticket'), [['ticket 1', 'ticket 2', 'ticket 3']])

# ── S13–S15: alignment, and the shelves ──
check('alignof', runs('RUN_ALIGN', './align'), [['char:   1', 'int:    4', 'double: 8']])


def item_layout(key, command, members, size):
    out = runs(key, command)[0]
    check(f'{command}: {size} bytes', out[3], f'{size} bytes in all')
    return layout(members, {l.split(':')[0]: int(l.split()[-1]) for l in out[:3]}, size, 8)


ITEM_LAYOUT = item_layout('RUN_SHELVES', './shelves', [('grade', 1), ('price', 8), ('count', 4)], 24)
ITEM_SORTED_LAYOUT = item_layout('RUN_SHELVES_SORTED', './shelves_sorted', [('price', 8), ('count', 4), ('grade', 1)], 16)
check('grade, price and count each start a shelf', [m['at'] for m in ITEM_LAYOUT['members']], [0, 8, 16])
check('sorted: price fills one shelf, count and grade share the next', [m['at'] for m in ITEM_SORTED_LAYOUT['members']], [0, 8, 12])
check('seven empty places, then four', ITEM_LAYOUT['padding'], [*range(1, 8), *range(20, 24)])
check('sorted: three empty places', ITEM_SORTED_LAYOUT['padding'], [13, 14, 15])
check('with 20 bytes the next price would start at 28, no multiple of 8; with 24, at 32', ((20 + 8) % 8 != 0, (24 + 8) % 8), (True, 0))
ITEM_BYTES = [[v[2:] for v in r[1:]] for r in gdb_rows('RUN_SHELVES_GDB', 'x/24xb &item')]
check('gdb: three rows of eight', [len(r) for r in ITEM_BYTES], [8, 8, 8])
check('gdb: the letter A, then 9.99, then 3', (chr(int(ITEM_BYTES[0][0], 16)), struct.unpack('<d', bytes.fromhex(''.join(ITEM_BYTES[1])))[0],
      struct.unpack('<i', bytes.fromhex(''.join(ITEM_BYTES[2][:4])))[0]), ('A', 9.99, 3))
SHELVES_GDB_SHORT = trim('RUN_SHELVES_GDB', ['$ g++', '$ gdb', '(gdb) break 12', '(gdb) run', '(gdb) x/24xb &item', '0x7fff', '0x7fff', '0x7fff'])
plan = [o for _, o in outputs(ses['RUN_LAYOUT'])]
check("clang++'s plan: where they start", [[l.split('|')[0].strip() for l in o[1:4]] for o in plan], [['0', '8', '16'], ['0', '8', '12']])
check("clang++'s plan: the sizes", [re.search(r'sizeof=(\d+), .*align=(\d+)', o[4]).groups() for o in plan], [('24', '8'), ('16', '8')])

# ── S16: ten million ──
mil = runs('RUN_MILLIONS', './millions')
MILLIONS = {'items': 10_000_000, **{k: {'bytes': int(o[0].split()[0]), 'rssKb': int(re.fullmatch(r'VmRSS:\s+(\d+) kB', o[1])[1])}
                                    for k, o in zip(('first', 'sorted'), mil)}}
check('240 MB and 160 MB', (MILLIONS['first']['bytes'], MILLIONS['sorted']['bytes']), (240_000_000, 160_000_000))
check('80 MB, a third less', (240 - 160, 3 * (240 - 160)), (80, 240))
for k, mb in (('first', 240), ('sorted', 160)):
    check_range(f'the whole program, {k}, in MB', MILLIONS[k]['rssKb'] * 1024 / 1e6, mb, mb + 8)
WPADDED_ROWS = [r['text'] for r in ses['RUN_WPADDED'] if ' warning: ' in r['text']]
check('-Wpadded', WPADDED_ROWS, [
    "item.cpp:5:12: warning: padding struct to align 'Item::price' [-Wpadded]",
    'item.cpp:3:8: warning: padding struct size to alignment boundary with 4 bytes [-Wpadded]',
    'item_sorted.cpp:3:8: warning: padding struct size to alignment boundary with 3 bytes [-Wpadded]'])

# ── S17: what room costs ──
BOX_STACK_ASM = asm('output_box_stack_asm.txt')
check('box on the stack: ten instructions', len(BOX_STACK_ASM), 10)
check('box on the stack: one makes the room, one gives it back', [i for i in BOX_STACK_ASM if 'rsp,0x' in i], ['sub rsp,0x48', 'add rsp,0x48'])
check('0x48: sixteen ints, and 8', 0x48, 16 * 4 + 8)
calls = [i for i in asm('output_box_heap_asm.txt') if '<' in i and 'clone' not in i]
check('box on the heap: new, use, delete', calls,
      ['call <operator new(unsigned long)@plt>', 'call <use(int const*)>', 'jmp <operator delete(void*, unsigned long)@plt>'])
BOX_HEAP_SHORT = [r for c in calls for r in ('…', c)] + ['…']
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, sec = l.split()
    speed_runs.setdefault(name.removeprefix('box_'), []).append(float(sec))
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'stack': 5, 'heap': 5})
SPEED = {k: statistics.median(v) for k, v in speed_runs.items()}
SPEED_SPREAD = {k: (max(v) - min(v)) / SPEED[k] for k, v in speed_runs.items()}
SPEED_STEADY = max(SPEED_SPREAD.values()) < 0.15
check('a hundred million times', ["100'000'000" in src[k][11] for k in ('BOX_STACK_CPP', 'BOX_HEAP_CPP')], [True, True])
check_range('the heap takes several times as long', SPEED['heap'] / SPEED['stack'], 4, 12)
HEAP_NS = round((SPEED['heap'] - SPEED['stack']) / 1e8 * 1e9)
check_range('one trip: around ten billionths of a second', HEAP_NS, 7, 15)

# ── S18: in older code ──
check('packed', runs('RUN_PACKED', './packed'), [['13 bytes', 'price: 9.99']])
PACKED_LAYOUT = layout([('grade', 1), ('price', 8), ('count', 4)], {'grade': 0, 'price': 1, 'count': 9}, 13, 8)
check('packed: no empty places', PACKED_LAYOUT['padding'], [])
PACKED_UBSAN_SHORT = trim('RUN_PACKED_UBSAN', ['$ g++', '$ ./packed', 'packed.cpp:14:36: runtime error', '13 bytes', 'price: 9.99'])
PACKED_ROW = PACKED_UBSAN_SHORT[2]['text']
m = re.fullmatch(r"packed\.cpp:14:36: runtime error: reference binding to misaligned address (0x[0-9a-f]+) for type 'double', "
                 r'which requires 8 byte alignment', PACKED_ROW)
check('packed: the report, about an address that is no multiple of 8', bool(m) and int(m[1], 16) % 8 != 0, True)

# ── S19: guess the size ──
check('sizes', runs('RUN_SIZES', './sizes'), [['One:   12 bytes', 'Two:   8 bytes', 'Three: 40 bytes']])
check('sizes, clang++: its string is smaller', runs('RUN_SIZES_CLANG', './sizes'), [['One:   12 bytes', 'Two:   8 bytes', 'Three: 32 bytes']])
SIZES_LAYOUT = {
    'One': layout([('won', 1), ('points', 4), ('lost', 1)], {'won': 0, 'points': 4, 'lost': 8}, 12, 4),
    'Two': layout([('points', 4), ('won', 1), ('lost', 1)], {'points': 0, 'won': 4, 'lost': 5}, 8, 4),
    'Three': layout([('name', 32), ('age', 4)], {'name': 0, 'age': 32}, 40, 8),
}
check('empty places: 6, 2, 4', [len(l['padding']) for l in SIZES_LAYOUT.values()], [6, 2, 4])
check('number three: 36 bytes of data', sum(m['size'] for m in SIZES_LAYOUT['Three']['members']), 36)

# ── S20: where does it live? ──
PLACES = [{**e, 'region': r} for e, r in zip(addresses(runs('RUN_PLACES', './places')[0]), ('static', 'stack', 'static', 'stack', 'heap', 'stack'))]
check('places: the rows', [e['label'] for e in PLACES], ['games', 'round', 'best', 'points', 'points[0]', 'name[0]'])
check('places: the addresses agree', [region(e) for e in PLACES], ['fixed', 'stack', 'fixed', 'stack', 'heap', 'stack'])
check('places: games and best are next to each other', abs(num(PLACES[0]) - num(PLACES[2])) < 64, True)

# ── The Short ──
check('short: 24 and 16', (runs('RUN_SHORT_ITEM', './item'), runs('RUN_SHORT_SORTED', './sorted')), ([['24']], [['16']]))
check('short: the other eleven', 24 - 13, len(ITEM_LAYOUT['padding']))

# ── nothing left over from a colored terminal ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
varies = 'changes with every rerun of run.sh'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp16-stack-heap-and-memory-layout/code/make_cpp16_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
parts += [
    ts('WHERE_RUNS', WHERE_RUNS, f'Two runs of where.cpp, g++ (output_where.txt). The first two addresses stay, the other two change; {varies}.'),
    ts('WHERE_RUNS_CLANG', WHERE_RUNS_CLANG, 'Two runs of where.cpp, clang++ (output_where_clang.txt): all four change.'),
    ts('GAP_TB', GAP_TB, 'From scores[0] (heap) to age (stack) in the first g++ run, in TB, to the nearest ten. Addresses, not memory.'),
    ts('DOWN_ADDRESSES', DOWN_ADDRESSES, f'Level 1 to level 4 (output_down.txt); {varies}.'),
    ts('FRAME_BYTES', FRAME_BYTES, 'The step from one level to the next: 32 bytes for its variables, 8 for the old rbp, 8 for the return address.'),
    ts('REUSE', REUSE, 'coffee and tea: one address (output_reuse.txt).'),
    ts('STACK_KB', STACK_KB, 'ulimit -s, in kilobytes (output_forever.txt).'),
    ts('PREDICTED_CALLS', PREDICTED_CALLS, 'STACK_KB * 1024 / FRAME_BYTES, rounded down.'),
    ts('FOREVER_LEVEL', FOREVER_LEVEL, f'The last level forever.cpp printed (output_forever.txt); {varies}.'),
    ts('FOREVER_SHORT', FOREVER_SHORT, f"RUN_FOREVER without the compiler's warning: {note}."),
    ts('SCORES', SCORES, 'The vector and its first number (output_scores.txt).'),
    ts('SCORES_TAG', tag(SCORES[1]), "The locker's tag: the last three digits of the address of scores[0]."),
    ts('SCORES_INSIDE', SCORES_INSIDE, 'The three addresses inside the vector, from gdb (output_scores_gdb.txt), without 0x and leading zeros. In gdb the heap starts somewhere else than in RUN_SCORES.'),
    ts('SCORES_GDB_SHORT', SCORES_GDB_SHORT, f'RUN_SCORES_GDB, trimmed: {note}. S10 shows the rows from (gdb) x/3xg on.'),
    ts('STRINGS', STRINGS, 'Two strings and their first letters, g++ (output_strings.txt).'),
    ts('LONGER_TAG', tag(STRINGS[3]), "The locker's tag: the last three digits of the address of longer[0]."),
    ts('ITEM_LAYOUT', ITEM_LAYOUT, 'struct Item on the shelves (output_shelves.txt): at = first byte, padding = the empty bytes, shelf = places per shelf.'),
    ts('ITEM_SORTED_LAYOUT', ITEM_SORTED_LAYOUT, 'The same, biggest first (output_shelves_sorted.txt).'),
    ts('ITEM_BYTES', ITEM_BYTES, 'The 24 real bytes of item, eight to a shelf, in hexadecimal without 0x (output_shelves_gdb.txt). The bytes in the empty places are leftovers.'),
    ts('SHELVES_GDB_SHORT', SHELVES_GDB_SHORT, f'RUN_SHELVES_GDB, trimmed: {note}. S14 shows the rows from (gdb) x/24xb on.'),
    ts('MILLIONS', MILLIONS, 'Ten million items (output_millions.txt): the bytes in the vector, and VmRSS of the whole program in kB. first = grade first, sorted = biggest first.'),
    ts('WPADDED_ROWS', WPADDED_ROWS, "g++'s warnings with -Wpadded: two for item.cpp, one for item_sorted.cpp (output_wpadded.txt)."),
    ts('BOX_STACK_ASM', BOX_STACK_ASM, 'work() of speed/box_stack.cpp, g++ -O2 (output_box_stack_asm.txt): 10 instructions.'),
    ts('BOX_HEAP_SHORT', BOX_HEAP_SHORT, 'work() of speed/box_heap.cpp, g++ -O2 (output_box_heap_asm.txt): its three calls, … for the rows left out.'),
    ts('SPEED', {k: round(v, 3) for k, v in SPEED.items()}, 'Median of five timed runs each of speed/box_*.cpp, in seconds, for a hundred million boxes (output_speed_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_STEADY', SPEED_STEADY, 'true only if, for both programs, the slowest and the fastest run are less than 15 % of the median apart.'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in seconds (output_speed_runs.txt).'),
    ts('HEAP_NS', HEAP_NS, 'What one trip to the heap costs on top, in nanoseconds: (heap - stack) / a hundred million.'),
    ts('PACKED_LAYOUT', PACKED_LAYOUT, 'struct Item with #pragma pack: price starts at byte 1, count at byte 9, nothing is empty. Drawn on shelves of 8.'),
    ts('PACKED_ROW', PACKED_ROW, "UBSan's first report about packed.cpp (output_packed_ubsan.txt)."),
    ts('PACKED_UBSAN_SHORT', PACKED_UBSAN_SHORT, f'RUN_PACKED_UBSAN, trimmed: {note}. The report is long: soft-wrap it, never cut it.'),
    ts('SIZES_LAYOUT', SIZES_LAYOUT, 'The three structs of problem 1 on their shelves (output_quiz_sizes.txt).'),
    ts('PLACES', PLACES, 'Problem 2: six addresses and their neighborhoods (output_quiz_places.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
print(f'speed: stack {SPEED["stack"]:.3f} s, heap {SPEED["heap"]:.3f} s, spread {SPEED_SPREAD["stack"]:.0%} and {SPEED_SPREAD["heap"]:.0%} of the median')
if not SPEED_STEADY:
    print('WARNING: the timings wobble. Run run_speed.sh on a quiet machine, then this script again.')
