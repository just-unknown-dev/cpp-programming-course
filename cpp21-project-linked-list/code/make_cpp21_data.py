#!/usr/bin/env python3
"""CPP21: turn this folder's sources and saved runs into remotion/src/episodes/cpp21/cpp21Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp21_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp21' / 'cpp21Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name, typed=()):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output. `typed` lists what was typed at the keyboard, in order: the next output row that ends
    with each one gets `input`, the column where the typing starts."""
    rows, cont, todo = [], False, list(typed)
    for l in lines(name):
        if l.startswith('$ ') and not cont:
            r = {'kind': 'cmd', 'text': l[2:]}
            cont = l.endswith('\\')
        elif cont:
            r = {'kind': 'cont', 'text': l}
            cont = l.endswith('\\')
        else:
            r = {'kind': 'out', 'text': l}
            if todo and l.endswith(todo[0]):
                r['input'] = len(l) - len(todo.pop(0))
        rows.append(r)
    if todo:
        raise SystemExit(f'{name}: typed input {todo!r} not found in the saved run')
    return rows


def outputs(rows):
    """Output rows grouped by the command before them: [[command, [output lines]]]."""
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
    if not lo <= got <= hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'MILLION_CPP': 'million.cpp',
    'FIFTY_THOUSAND_CPP': 'fifty_thousand.cpp',
    'MILLION_FIXED_CPP': 'million_fixed.cpp',
    'INSIDE_CPP': 'errors/inside.cpp',
    'THREE_CPP': 'three.cpp',
    'NODE_SIZE_CPP': 'node_size.cpp',
    'WRONG_ORDER_CPP': 'wrong_order.cpp',
    'LIST_HPP': 'linked_list/list.hpp',
    'LIST_CPP': 'linked_list/list.cpp',
    'LIST_TEST_CPP': 'linked_list/list_test.cpp',
    'DEMO_CPP': 'linked_list/demo.cpp',
    'CLASSICS_HPP': 'linked_list/classics.hpp',
    'CLASSICS_CPP': 'linked_list/classics.cpp',
    'CLASSICS_TEST_CPP': 'linked_list/classics_test.cpp',
    'NO_CLEAR_LIST_CPP': 'stages/1_no_clear/list.cpp',
    'NO_CLEAR_TEST_CPP': 'stages/1_no_clear/list_test.cpp',
    'TOO_EARLY_LIST_CPP': 'stages/2_too_early/list.cpp',
    'SMART_LIST_HPP': 'smart_list/list.hpp',
    'SMART_LIST_CPP': 'smart_list/list.cpp',
    'SMART_LIST_TEST_CPP': 'smart_list/list_test.cpp',
    'FLOYD_CPP': 'floyd.cpp',
    'ONE_FILE_CPP': 'one_file.cpp',
    'SPEED_VECTOR_CPP': 'speed/vector.cpp',
    'SPEED_LIST_CPP': 'speed/list.cpp',
    'SHORT_WALK_CPP': 'short/walk.cpp',
    'SHORT_LOOP_CPP': 'short/loop.cpp',
}

SESSIONS = {
    'RUN_CACHE_LINE': 'output_cache_line.txt',
    'RUN_DEMO': 'output_demo.txt',
    'RUN_EARLY': 'output_too_early.txt',
    'RUN_EARLY_ASAN': 'output_too_early_asan.txt',
    'RUN_FIFTY': 'output_fifty_thousand.txt',
    'RUN_FLOYD': 'output_floyd.txt',
    'RUN_INSIDE': 'output_inside.txt',
    'RUN_MILLION': 'output_million.txt',
    'RUN_MILLION_BUILDS': 'output_million_builds.txt',
    'RUN_MILLION_FIXED': 'output_million_fixed.txt',
    'RUN_MILLION_GDB': 'output_million_gdb.txt',
    'RUN_NODE_SIZE': 'output_node_size.txt',
    'RUN_NO_CLEAR_ASAN': 'output_no_clear_asan.txt',
    'RUN_ONE_FILE': 'output_one_file.txt',
    'RUN_REMOVE': 'output_remove.txt',
    'RUN_SHORT_LOOP': 'output_short_loop.txt',
    'RUN_SHORT_WALK': 'output_short_walk.txt',
    'RUN_SMART': 'output_smart.txt',
    'RUN_SMART_GREP': 'output_smart_grep.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_STACK_LIMIT': 'output_stack_limit.txt',
    'RUN_TESTS': 'output_tests.txt',
    'RUN_TESTS_ALL': 'output_tests_all.txt',
    'RUN_THREE': 'output_three.txt',
    'RUN_WRONG': 'output_wrong_order.txt',
    'RUN_WRONG_ASAN': 'output_wrong_order_asan.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def builds(key):
    """What the compiler said to every compile command of a session."""
    return [o for c, o in outputs(ses[key]) if '++ ' in c]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def trim(key, wanted):
    """Whole rows of a session, in order: for each entry of `wanted` the next row that contains it (a command row if the
    entry starts with `$ `). A `…` row marks every gap, and the end if rows were left out there; a gap of empty rows only
    isn't marked."""
    rows, res, at = ses[key], [], 0

    def gap(lo, hi):
        if any(r['text'] for r in rows[lo:hi]):
            res.append({'kind': 'out', 'text': '…'})

    for w in wanted:
        cmd = w.startswith('$ ')
        i = next((i for i in range(at, len(rows)) if (w[2:] if cmd else w) in rows[i]['text']
                  and (rows[i]['kind'] == 'cmd') == cmd), None)
        if i is None:
            raise SystemExit(f'{key}: no row with {w!r} after row {at}')
        if at:
            gap(at, i)
        res.append(rows[i])
        at = i + 1
    gap(at, len(rows))
    return res


def window(key, first, last):
    """Lines `first` to `last` of a file, with the line number to start the code card at."""
    return {'start': first, 'lines': src[key][first - 1:last]}


def line(key, n, want):
    """Line n of a source, as the scripts name it."""
    return check(f'{SOURCES[key]}, line {n}', src[key][n - 1].strip(), want)

def function(key, name):
    """One function of a source, from the line that names it to its closing brace."""
    ls = src[key]
    a = next(i for i, l in enumerate(ls) if re.match(rf'\S.*[ *]{name}\(.*\{{$', l))
    b = next(i for i in range(a, len(ls)) if ls[i] == '}')
    return ls[a:b + 1]


GPP = 'g++ -std=c++23 -Wall -Wextra -o million '
CRASH = 'Segmentation fault (core dumped)'
TESTS = './tests --gtest_brief=1'

# ── S01, S14, S15: a million nodes ──
MILLION_MAIN = window('MILLION_CPP', 9, 22)
for n, want in ((6, 'std::unique_ptr<Node> next;'), (12, 'head = std::make_unique<Node>(i, std::move(head));'), (16, 'while (p != nullptr) {'),
                (19, '}'), (21, 'std::println("done");'), (22, '}')):
    line('MILLION_CPP', n, want)
total = sum(range(1, 1_000_001))
check('one to a million, added up', total, 500_000_500_000)
check('million', runs('RUN_MILLION', './million'), [[f'sum: {total}', 'done', CRASH]])
check('million: no warning, no delete', (builds('RUN_MILLION'), [l for l in src['MILLION_CPP'] if 'delete' in l]), ([[]], []))
check('million: the same in the other three builds', runs('RUN_MILLION_BUILDS', './million'), [[f'sum: {total}', 'done', CRASH]] * 3)
check('fifty thousand: nothing happens', outputs(ses['RUN_FIFTY'])[1:], [['./million', [f'sum: {sum(range(1, 50_001))}', 'done']], ['echo $?', ['0']]])
check('the two differ only in the number', [l.replace("50'000", "1'000'000") for l in src['FIFTY_THOUSAND_CPP']], src['MILLION_CPP'])
check('the stack: eight megabytes', any(l.strip() in ('8192', '8388608') for r in ses['RUN_STACK_LIMIT'] for l in [r['text']]), True)
GDB_ROWS = trim('RUN_MILLION_GDB', ['$ gdb -batch', 'Program received signal SIGSEGV', 'in Node::~Node', 'in std::default_delete<Node>::operator()',
                                    '::~unique_ptr', 'in main () at million.cpp:22'])
calls = int(re.match(r'#(\d+) ', GDB_ROWS[-1]['text'])[1])
check('gdb: the last four rows', [int(r['text'][1:7]) for r in GDB_ROWS[-4:]], [calls - 3, calls - 2, calls - 1, calls])
check_range('almost two hundred thousand calls', calls, 190_000, 200_000)
check_range('about sixty-five thousand nodes', calls / 3, 65_000, 66_000)
# The innermost few calls aren't part of the pattern of three, so the exact node isn't calls / 3: show it rounded.
DEPTH = {'calls': calls, 'perNode': 3, 'nodes': calls // 3000 * 1000}
DEPTH['label'] = f"about {DEPTH['nodes']:,} nodes"
FIXED_END = window('MILLION_FIXED_CPP', 24, 27)
line('MILLION_FIXED_CPP', 25, 'clear(head);')
check('fixed: done means done', [o for c, o in outputs(ses['RUN_MILLION_FIXED']) if '++ ' not in c], [[f'sum: {total}', 'done'], ['0']] * 3)
RUN_FIXED_SHORT = ses['RUN_MILLION_FIXED'][:6]
check('fixed: the first of three builds', [r['text'] for r in RUN_FIXED_SHORT], [GPP + 'million_fixed.cpp', './million', f'sum: {total}', 'done', 'echo $?', '0'])
SMART_CLEAR = window('SMART_LIST_CPP', 52, 54)
line('SMART_LIST_CPP', 53, 'while (head != nullptr) head = std::move(head->next);')
check('the same clear in both files', function('MILLION_FIXED_CPP', 'clear'), SMART_CLEAR['lines'])

# ── S04: the node ──
NODE_RAW = window('LIST_HPP', 5, 8)
line('LIST_HPP', 6, 'int value;')
line('LIST_HPP', 7, 'Node* next;')
line('INSIDE_CPP', 3, 'Node next;  // a node inside a node, inside a node …')
INSIDE_ERROR = trim('RUN_INSIDE', ['$ g++', "inside.cpp:3:10: error: field 'next' has incomplete type 'Node'", '    3 |     Node next;', '^~~~'])
addresses = [int(r['text'].split(': ')[1], 16) for r in ses['RUN_NODE_SIZE'] if re.match(r'[ab]: 0x', r['text'])]
check('node_size: sixteen bytes', has('RUN_NODE_SIZE', 'a node: 16 bytes'), True)
NODE_BYTES = {'value': 4, 'padding': 4, 'next': 8, 'allocator': addresses[1] - addresses[0] - 16, 'total': addresses[1] - addresses[0]}
check('thirty-two bytes for one int', NODE_BYTES['total'], 32)

# ── S05: three by hand ──
for n, want in ((9, 'Node third{90, nullptr};'), (10, 'Node second{85, &third};'), (11, 'Node first{72, &second};'),
                (12, 'for (Node* p = &first; p != nullptr; p = p->next) {'), (13, 'std::println("{}", p->value);')):
    line('THREE_CPP', n, want)
check('three', runs('RUN_THREE', './three'), [['72', '85', '90']])

# ── S06, S08, S10, S12: the list ──
PUSH_FRONT = window('LIST_CPP', 3, 7)
SIZE_FN = window('LIST_CPP', 9, 15)
FIND_FN = window('LIST_CPP', 17, 22)
PUSH_BACK = window('LIST_CPP', 24, 32)
REMOVE = window('LIST_CPP', 34, 49)
REMOVE_END = window('LIST_CPP', 42, 48)
CLEAR = window('LIST_CPP', 51, 57)
for n, want in ((3, 'void push_front(Node*& head, int value) {'), (4, 'Node* node = new Node{value, nullptr};'), (5, 'node->next = head;'), (6, 'head = node;'),
                (12, '++count;'), (19, 'if (p->value == value) return p;'), (21, 'return nullptr;'), (25, 'if (head == nullptr) {'), (28, '}'),
                (30, 'while (last->next != nullptr) last = last->next;'), (31, 'last->next = new Node{value, nullptr};'),
                (37, 'while (p != nullptr && p->value != value) {'), (38, 'before = p;'), (39, 'p = p->next;'),
                (41, 'if (p == nullptr) return false;  // not there'), (43, 'head = p->next;  // it was the first one'), (45, 'before->next = p->next;'),
                (47, 'delete p;'), (53, 'Node* next = head->next;'), (54, 'delete head;'), (55, 'head = next;')):
    line('LIST_CPP', n, want)
DEMO_MAIN = window('DEMO_CPP', 4, 17)
for n, want in ((6, 'push_front(head, 90);'), (7, 'push_front(head, 85);'), (8, 'push_front(head, 72);')):
    line('DEMO_CPP', n, want)
check('demo', runs('RUN_DEMO', './demo'), [['72 -> 85 -> 90', '72 -> 85 -> 90 -> 99', 'size: 4', '85? true', '50? false', '(empty)']])

# ── S07: the wrong order ──
WRONG_PUSH = window('WRONG_ORDER_CPP', 5, 9)
line('WRONG_ORDER_CPP', 7, 'head = node;')
line('WRONG_ORDER_CPP', 8, 'node->next = head;')
check('wrong order: the same lines, two of them swapped', sorted(function('WRONG_ORDER_CPP', 'push_front')), sorted(PUSH_FRONT['lines']))
check('wrong order: no warning', builds('RUN_WRONG'), [[]])
check('wrong order: it points at itself', runs('RUN_WRONG', './wrong_order'), [['first: 64', 'after it: 64']])
WRONG_REPORT = trim('RUN_WRONG_ASAN', ['$ g++', '$ ./wrong_order', 'first: 64', 'after it: 64', 'ERROR: LeakSanitizer: detected memory leaks',
                                       'SUMMARY: AddressSanitizer: 48 byte(s) leaked in 3 allocation(s).'])

# ── S09, S10: the tests ──
TEST_MIDDLE = window('NO_CLEAR_TEST_CPP', 10, 14)
TEST_MIDDLE_CLEAR = window('LIST_TEST_CPP', 11, 16)
line('NO_CLEAR_TEST_CPP', 10, 'TEST(Remove, Middle) {')
line('LIST_TEST_CPP', 11, 'TEST(Remove, Middle) {')
line('LIST_TEST_CPP', 15, 'clear(head);')
cards = re.findall(r'TEST\(Remove, (\w+)\) \{.*?EXPECT_(TRUE|FALSE)\(remove\(head, (\d+)\)\);.*?"(.*?)"', '\n'.join(src['LIST_TEST_CPP']), re.S)
CARDS = [{'name': n, 'remove': int(v), 'back': b, 'returns': t == 'TRUE'} for n, t, v, b in cards]
check('the four cards', [(c['name'], c['remove'], c['back'], c['returns']) for c in CARDS],
      [('First', 72, '85 -> 90', True), ('Middle', 85, '72 -> 90', True), ('Last', 90, '72 -> 85', True), ('NotThere', 50, '72 -> 85 -> 90', False)])
check('remove: four green', runs('RUN_REMOVE', TESTS)[0][-1], '[  PASSED  ] 4 tests.')
RUN_REMOVE_SHORT = trim('RUN_REMOVE', ['$ g++', '$ ./tests', '[  PASSED  ] 4 tests.'])
check('stage 1 is the list without clear', [l for l in src['NO_CLEAR_LIST_CPP']], src['LIST_CPP'][:50] + src['LIST_CPP'][58:])
check('its tests are the same without clear', [l for l in src['NO_CLEAR_TEST_CPP']], [l for l in src['LIST_TEST_CPP'] if l != '    clear(head);'])

# ── S11: one line too early ──
REMOVE_EARLY = window('TOO_EARLY_LIST_CPP', 34, 49)
line('TOO_EARLY_LIST_CPP', 42, 'delete p;')
line('TOO_EARLY_LIST_CPP', 44, 'head = p->next;  // it was the first one')
moved = list(src['NO_CLEAR_LIST_CPP'])
moved.insert(41, moved.pop(46))
check('stage 2: one line moved', src['TOO_EARLY_LIST_CPP'], moved)
check('too early: no warning', builds('RUN_EARLY'), [[]])
check('too early: a crash, and no line number', runs('RUN_EARLY', TESTS), [['Running main() from ./googletest/src/gtest_main.cc', CRASH]])
EARLY_REPORT = trim('RUN_EARLY_ASAN', ['$ g++', '$ ./tests', 'ERROR: AddressSanitizer: heap-use-after-free', 'READ of size 8',
                                       'in remove(Node*&, int) /cpp21/list/list.cpp:44', 'freed by thread T0 here:', 'in remove(Node*&, int) /cpp21/list/list.cpp:42'])

# ── S12: the ones that stay ──
LEFT_OVER = [c['back'].count('->') + 1 for c in CARDS]
check('two, two, two and three', LEFT_OVER, [2, 2, 2, 3])
NO_CLEAR_REPORT = trim('RUN_NO_CLEAR_ASAN', ['$ g++', '$ ./tests', '[  PASSED  ] 4 tests.', 'ERROR: LeakSanitizer: detected memory leaks',
                                             f'SUMMARY: AddressSanitizer: {16 * sum(LEFT_OVER)} byte(s) leaked in {sum(LEFT_OVER)} allocation(s).'])
check('finished: exit code 0', runs('RUN_TESTS', 'echo $?'), [['0']])
check('finished: nothing to report', has('RUN_TESTS', 'ERROR'), False)
RUN_TESTS_SHORT = trim('RUN_TESTS', ['$ g++', '$ ./tests', '[  PASSED  ] 13 tests.', '$ echo $?', '0'])
check('thirteen tests', sum(l.startswith('TEST(') for k in ('LIST_TEST_CPP', 'CLASSICS_TEST_CPP') for l in src[k]), 13)

# ── S13: unique_ptr ──
SMART_NODE = window('SMART_LIST_HPP', 6, 9)
SMART_PUSH_FRONT = window('SMART_LIST_CPP', 3, 7)
SMART_REMOVE_END = window('SMART_LIST_CPP', 43, 48)
for n, want in ((4, 'auto node = std::make_unique<Node>(value, nullptr);'), (5, 'node->next = std::move(head);'), (6, 'head = std::move(node);'),
                (44, 'head = std::move(p->next);  // it was the first one'), (46, 'before->next = std::move(p->next);')):
    line('SMART_LIST_CPP', n, want)
line('SMART_LIST_HPP', 8, 'std::unique_ptr<Node> next;')
check('the same four tests, without clear', [l.replace('auto head', 'Node* head') for l in src['SMART_LIST_TEST_CPP']], src['NO_CLEAR_TEST_CPP'])
check('new and delete: four lines, then none', [o for _, o in outputs(ses['RUN_SMART_GREP'])], [['4'], ['0']])
RUN_SMART_SHORT = trim('RUN_SMART', ['$ g++', '$ ./tests', '[  PASSED  ] 4 tests.', '$ echo $?', '0'])
check('smart: nothing to report', has('RUN_SMART', 'ERROR'), False)

# ── S16 to S19: the four classics ──
REVERSE = window('CLASSICS_CPP', 3, 12)
MIDDLE = window('CLASSICS_CPP', 14, 22)
HAS_LOOP = window('CLASSICS_CPP', 24, 33)
MERGE = window('CLASSICS_CPP', 35, 50)
for n, want in ((4, 'Node* before = nullptr;'), (6, 'Node* after = head->next;'), (7, 'head->next = before;'), (8, 'before = head;'), (9, 'head = after;'),
                (11, 'return before;'), (18, 'slow = slow->next;'), (19, 'fast = fast->next->next;'), (30, 'if (slow == fast) return true;'),
                (36, 'Node start{0, nullptr};  // a stop before the first one'), (39, 'if (a->value <= b->value) {'), (41, 'a = a->next;'),
                (42, '} else {'), (44, 'b = b->next;'), (48, 'last->next = a != nullptr ? a : b;')):
    line('CLASSICS_CPP', n, want)
check('has_loop is middle with one line more', len([l for l in HAS_LOOP['lines'][3:8] if l not in MIDDLE['lines']]), 1)
steps = [tuple(int(x) for x in re.findall(r'\d+', l)) for l in runs('RUN_FLOYD', './floyd')[0] if l.startswith('slow ')]
check('floyd', runs('RUN_FLOYD', './floyd')[0][-1], 'they meet: a loop')
FLOYD = [{'slow': 1, 'fast': 1}] + [{'slow': s, 'fast': f} for s, f in steps]
inside = [i for i, p in enumerate(FLOYD) if p['slow'] >= 3 and p['fast'] >= 3]
GAPS = [{'step': i, 'gap': (FLOYD[i]['slow'] - FLOYD[i]['fast']) % 6} for i in inside]
check('the gap: four, three, two, one, and they meet', [g['gap'] for g in GAPS], [4, 3, 2, 1, 0])
for name in ('push_front', 'size', 'find', 'push_back', 'remove', 'clear', 'make_list', 'text'):
    check(f'one_file.cpp: the same {name}', function('ONE_FILE_CPP', name), function('LIST_CPP', name))
for name in ('reverse', 'middle', 'has_loop', 'merge'):
    check(f'one_file.cpp: the same {name}', function('ONE_FILE_CPP', name), function('CLASSICS_CPP', name))
check('one_file: the same in every build', len({json.dumps(o) for o in runs('RUN_ONE_FILE', './one_file')}), 1)

# ── S20: list or vector ──
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    m = re.fullmatch(r'(.+): (\d+) in ([\d.]+) ms', l)
    speed_runs.setdefault({'vector': 'vector', 'list, in order': 'inOrder', 'list, scattered': 'scattered'}[m[1]], []).append(float(m[3]))
    check('the same sum every time', m[2], '495000000')
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'vector': 5, 'inOrder': 5, 'scattered': 5})
SPEED = {k: statistics.median(v) for k, v in speed_runs.items()}
SPEED_SPREAD = {k: (max(v) - min(v)) / SPEED[k] for k, v in speed_runs.items()}
SPEED_TIMES = {k: round(SPEED[k] / SPEED['vector'], 1) for k in SPEED}
check_range('the vector: a few thousandths of a second', SPEED['vector'], 2, 9)
check_range('the list: roughly ten times', SPEED_TIMES['inOrder'], 6, 14)
check_range('scattered: hundreds of times', SPEED_TIMES['scattered'], 250, 950)
SPEED_LABELS = {'vector': f"{SPEED['vector']:.0f} ms", 'inOrder': f"{SPEED['inOrder']:.0f} ms", 'scattered': f"{SPEED['scattered'] / 1000:.1f} seconds"}
check('the cache line', runs('RUN_CACHE_LINE', 'getconf LEVEL1_DCACHE_LINESIZE'), [['64']])
CACHE = {'line': 64, 'ints': 64 // 4, 'nodes': 64 // NODE_BYTES['total']}
check('sixteen ints, two nodes', (CACHE['ints'], CACHE['nodes']), (16, 2))

# ── The Short ──
SHORT_WALK = window('SHORT_WALK_CPP', 11, 15)
SHORT_LOOP = window('SHORT_LOOP_CPP', 6, 17)
for w in (SHORT_WALK, SHORT_LOOP):
    check('short: the card fits 40 characters by 12 lines', max(len(l) for l in w['lines']) <= 40 and len(w['lines']) <= 12, True)
line('SHORT_LOOP_CPP', 14, 'if (slow == fast) return true;')
check('short: it runs in circles', runs('RUN_SHORT_WALK', './walk | head -n 24 | xargs'), [['1 2 3 4 5 6 7 8' + ' 3 4 5 6 7 8' * 2 + ' 3 4 5 6']])
short_rows = runs('RUN_SHORT_LOOP', './loop')[0]
check('short: the same race as floyd.cpp', short_rows, [f'{s} {f}' for s, f in steps] + ['true'])
SHORT_STEPS = FLOYD

# ── what's shown fits its card, and nothing is left over from a colored terminal ──
WHOLE = ['MILLION_CPP', 'INSIDE_CPP', 'THREE_CPP', 'WRONG_ORDER_CPP', 'LIST_HPP', 'LIST_CPP', 'LIST_TEST_CPP', 'DEMO_CPP', 'CLASSICS_CPP']
for k in WHOLE:
    check(f'{k}: at most 60 characters a line', max(len(l) for l in src[k]) <= 60, True)
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

LOCKERS = {'90': '2a0', '85': '2c0', '72': '2e0', '64': '300', '99': '320'}
TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out. The rows are long: soft-wrap them, never cut them'
win = 'a part of the file, `start` is its first line number (CppCodeCard `startLine`)'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp21-project-linked-list/code/make_cpp21_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
WINDOWS = {
    'MILLION_MAIN': 'main of million.cpp (lines 9 to 22)',
    'FIXED_END': 'the end of million_fixed.cpp (lines 24 to 27)',
    'NODE_RAW': 'the struct in linked_list/list.hpp (lines 5 to 8)',
    'PUSH_FRONT': 'push_front in linked_list/list.cpp (lines 3 to 7)',
    'SIZE_FN': 'size in linked_list/list.cpp (lines 9 to 15)',
    'FIND_FN': 'find in linked_list/list.cpp (lines 17 to 22)',
    'PUSH_BACK': 'push_back in linked_list/list.cpp (lines 24 to 32)',
    'REMOVE': 'remove in linked_list/list.cpp (lines 34 to 49)',
    'REMOVE_END': 'the end of that remove (lines 42 to 48)',
    'CLEAR': 'clear in linked_list/list.cpp (lines 51 to 57)',
    'DEMO_MAIN': 'main of linked_list/demo.cpp (lines 4 to 17)',
    'WRONG_PUSH': 'push_front in wrong_order.cpp (lines 5 to 9)',
    'TEST_MIDDLE': 'the second test of stages/1_no_clear/list_test.cpp (lines 10 to 14)',
    'TEST_MIDDLE_CLEAR': 'the same test in linked_list/list_test.cpp, now with clear (lines 11 to 16)',
    'REMOVE_EARLY': 'remove in stages/2_too_early/list.cpp, with the delete one step too early (lines 34 to 49)',
    'SMART_NODE': 'the struct in smart_list/list.hpp (lines 6 to 9)',
    'SMART_PUSH_FRONT': 'push_front in smart_list/list.cpp (lines 3 to 7)',
    'SMART_REMOVE_END': 'the end of remove in smart_list/list.cpp (lines 43 to 48)',
    'SMART_CLEAR': 'clear in smart_list/list.cpp (lines 52 to 54); million_fixed.cpp has the same one',
    'REVERSE': 'reverse in linked_list/classics.cpp (lines 3 to 12)',
    'MIDDLE': 'middle in linked_list/classics.cpp (lines 14 to 22)',
    'HAS_LOOP': 'has_loop in linked_list/classics.cpp (lines 24 to 33)',
    'MERGE': 'merge in linked_list/classics.cpp (lines 35 to 50)',
    'SHORT_WALK': 'The Short: the walk in short/walk.cpp (lines 11 to 15)',
    'SHORT_LOOP': 'The Short: has_loop in short/loop.cpp (lines 6 to 17)',
}
for k, c in WINDOWS.items():
    check(f'{k}: fits its card', max(len(l) for l in globals()[k]['lines']) <= 60 and len(globals()[k]['lines']) <= 18, True)
    parts.append(ts(k, globals()[k], f'{c}: {win}.'))
parts += [
    ts('LOCKERS', LOCKERS, 'Illustration: the made-up locker number of every value, the same in every scene.'),
    ts('GDB_ROWS', GDB_ROWS, f'RUN_MILLION_GDB, trimmed: {note}.'),
    ts('DEPTH', DEPTH, 'How deep the cleanup got before the stack was full: calls (the number of the last frame in output_million_gdb.txt), calls per node, and nodes, rounded, with the text for the screen.'),
    ts('RUN_FIXED_SHORT', RUN_FIXED_SHORT, 'RUN_MILLION_FIXED, its first build only (g++ without optimization).'),
    ts('INSIDE_ERROR', INSIDE_ERROR, f'RUN_INSIDE, trimmed: {note}.'),
    ts('NODE_BYTES', NODE_BYTES, 'One node made with new, in bytes: the int, four empty bytes, the pointer, and what the allocator adds. `total` is the distance between two nodes in output_node_size.txt.'),
    ts('WRONG_REPORT', WRONG_REPORT, f'RUN_WRONG_ASAN, trimmed: {note}.'),
    ts('CARDS', CARDS, 'The four tests of remove as flash cards, read from linked_list/list_test.cpp. Every one starts from 72 -> 85 -> 90.'),
    ts('RUN_REMOVE_SHORT', RUN_REMOVE_SHORT, f'RUN_REMOVE, trimmed: {note}.'),
    ts('EARLY_REPORT', EARLY_REPORT, f'RUN_EARLY_ASAN, trimmed: {note}. The addresses change with every run.'),
    ts('NO_CLEAR_REPORT', NO_CLEAR_REPORT, f'RUN_NO_CLEAR_ASAN, trimmed: {note}.'),
    ts('LEFT_OVER', LEFT_OVER, 'How many nodes each of the four tests leaves in its list: nine together.'),
    ts('RUN_SMART_SHORT', RUN_SMART_SHORT, f'RUN_SMART, trimmed: {note}.'),
    ts('RUN_TESTS_SHORT', RUN_TESTS_SHORT, f'RUN_TESTS, trimmed: {note}.'),
    ts('FLOYD', FLOYD, 'The race of floyd.cpp: where the two runners are, from the start (both at stop 1), then after each step (output_floyd.txt).'),
    ts('GAPS', GAPS, 'Once both runners are in the ring of six stops (3 to 8): how far the slow one is ahead of the fast one, by index into FLOYD.'),
    ts('SHORT_STEPS', SHORT_STEPS, 'The Short: the same race (output_short_loop.txt prints the same steps).'),
    ts('SPEED', SPEED, 'Median of five timed runs each of speed/*.cpp, in milliseconds, for adding up ten million ints (output_speed_runs.txt; g++ -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in milliseconds (output_speed_runs.txt).'),
    ts('SPEED_TIMES', SPEED_TIMES, 'The medians, as a multiple of the vector.'),
    ts('SPEED_LABELS', SPEED_LABELS, 'The medians as text for the bars.'),
    ts('CACHE', CACHE, 'What the processor gets from memory in one piece: bytes (output_cache_line.txt), ints, and nodes of 32 bytes.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
print(f'depth: {DEPTH}; node: {NODE_BYTES}')
print('speed: ' + ', '.join(f'{k} {SPEED[k]:.1f} ms, {SPEED_TIMES[k]}x (spread {SPEED_SPREAD[k]:.0%})' for k in SPEED))
