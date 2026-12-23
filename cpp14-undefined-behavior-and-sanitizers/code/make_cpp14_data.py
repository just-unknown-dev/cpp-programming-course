#!/usr/bin/env python3
"""CPP14: turn this folder's sources and saved runs into remotion/src/episodes/cpp14/cpp14Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp14_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp14' / 'cpp14Data.ts'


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
    'GROWS_CPP': 'grows.cpp',
    'GUESTS_CPP': 'guests.cpp',
    'GUESTS_FIXED_CPP': 'guests_fixed.cpp',
    'GUESTS_ARRAY_CPP': 'guests_array.cpp',
    'ONLY_GUESTS_CPP': 'only_guests.cpp',
    'DOUBLING_CPP': 'doubling.cpp',
    'DOUBLING_PRINTF_CPP': 'doubling_printf.cpp',
    'READY_CPP': 'ready.cpp',
    'SCORE_CPP': 'score.cpp',
    'ORDER_CPP': 'order.cpp',
    'BONUS_CPP': 'bonus.cpp',
    'BONUS_FIXED_CPP': 'bonus_fixed.cpp',
    'PARTY_ON_LIST_CPP': 'party/on_list.cpp',
    'PARTY_TEST_CPP': 'party/on_list_test.cpp',
    'PARTY_CMAKE': 'party/CMakeLists.txt',
    'PRIMES_CPP': 'speed/primes.cpp',
    'LIVES_CPP': 'quiz/lives.cpp',
    'TOTAL_CPP': 'quiz/total.cpp',
    'NINTH_CPP': 'quiz/ninth.cpp',
    'ROOM_CPP': 'quiz/room.cpp',
    'FIRST_CPP': 'quiz/first.cpp',
    'LIST_CPP': 'list.cpp',
    'LIST_FIXED_CPP': 'list_fixed.cpp',
}

SESSIONS = {
    'RUN_GROWS_O0': 'output_grows_O0.txt',
    'RUN_GROWS_O2': 'output_grows_O2.txt',
    'RUN_GUESTS_O0': 'output_guests_O0.txt',
    'RUN_GUESTS_O2': 'output_guests_O2.txt',
    'RUN_DOUBLING_O0': 'output_doubling_O0.txt',
    'RUN_DOUBLING_O2': 'output_doubling_O2.txt',
    'RUN_READY_GCC': 'output_ready_gcc.txt',
    'RUN_READY_CLANG_O0': 'output_ready_clang_O0.txt',
    'RUN_READY_CLANG_O2': 'output_ready_clang_O2.txt',
    'RUN_SCORE': 'output_score.txt',
    'RUN_LONG': 'output_long.txt',
    'RUN_ORDER': 'output_order.txt',
    'RUN_WARNINGS': 'output_warnings.txt',
    'RUN_UBSAN_GUESTS': 'output_ubsan_guests.txt',
    'RUN_UBSAN_GUESTS_CLANG': 'output_ubsan_guests_clang.txt',
    'RUN_UBSAN_STOP': 'output_ubsan_stop.txt',
    'RUN_UBSAN_DOUBLING': 'output_ubsan_doubling.txt',
    'RUN_UBSAN_GROWS': 'output_ubsan_grows.txt',
    'RUN_ASAN_GUESTS': 'output_asan_guests.txt',
    'RUN_GUESTS_FIXED': 'output_guests_fixed.txt',
    'RUN_ONLY_GUESTS': 'output_only_guests.txt',
    'RUN_READY_SAN': 'output_ready_san.txt',
    'RUN_MSAN_READY': 'output_msan_ready.txt',
    'RUN_SANITIZERS': 'output_sanitizers.txt',
    'RUN_TESTS': 'output_tests.txt',
    'RUN_TESTS_SAN': 'output_tests_san.txt',
    'RUN_HARDENED': 'output_hardened.txt',
    'RUN_BONUS': 'output_bonus.txt',
    'RUN_BONUS_FIXED': 'output_bonus_fixed.txt',
    'RUN_LIVES': 'output_quiz_lives.txt',
    'RUN_TOTAL': 'output_quiz_total.txt',
    'RUN_NINTH': 'output_quiz_ninth.txt',
    'RUN_ROOM': 'output_quiz_room.txt',
    'RUN_ROOM_CLANG': 'output_quiz_room_clang.txt',
    'RUN_FIRST': 'output_quiz_first.txt',
    'RUN_FIRST_SAN': 'output_quiz_first_san.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_SHORT_O0': 'output_short_O0.txt',
    'RUN_SHORT_O2': 'output_short_O2.txt',
    'RUN_SHORT_WARN': 'output_short_warn.txt',
    'RUN_SHORT_UBSAN': 'output_short_ubsan.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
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


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
check('guests.cpp: the lines the script names', (src['GUESTS_CPP'][2], src['GUESTS_CPP'][5], src['GUESTS_CPP'][6].strip()),
      ('int guests[4] = {12, 47, 63, 80};', '    for (int i = 0; i <= 4; ++i) {', 'if (guests[i] == id) return true;'))

# ── S01, S04: x + 1 > x ──
check('grows, clang++ -O0', runs('RUN_GROWS_O0', './grows'), [['false']])
check('grows, clang++ -O2', runs('RUN_GROWS_O2', './grows'), [['true']])
GROWS_ASM_O0 = asm('output_grows_asm_O0.txt')
GROWS_ASM_O2 = asm('output_grows_asm_O2.txt')
check('grows -O0: adds one, compares, answers', [i for i in GROWS_ASM_O0 if i.split()[0] in ('add', 'cmp', 'setg')],
      ['add eax,0x1', 'cmp eax,DWORD PTR [rbp-0x4]', 'setg al'])
check('grows -O0: ten instructions', len(GROWS_ASM_O0), 10)
check('grows -O2: two instructions', GROWS_ASM_O2, ['mov al,0x1', 'ret'])
check('the biggest int plus one, wrapped', (2**31 - 1, (2**31 - 1 + 1) - 2**32), (2147483647, -2147483648))

# ── S01, S05: the guest list ──
check('guests, g++ -O0', runs('RUN_GUESTS_O0', './guests'), [['12: true', '99: false']])
check('guests, g++ -O2', runs('RUN_GUESTS_O2', './guests'), [['12: true', '99: true']])
for k in ('RUN_GUESTS_O0', 'RUN_GUESTS_O2'):
    build = outputs(ses[k])[0]
    check(f'{k}: no warning with -Wall -Wextra', ('-Wall -Wextra' in build[0], build[1]), (True, []))
ONLIST_ASM_O0 = asm('output_guests_asm_O0.txt')
ONLIST_ASM_O2 = asm('output_guests_asm_O2.txt')
check('on_list -O2: two instructions', ONLIST_ASM_O2, ['mov eax,0x1', 'ret'])
check('on_list -O0: eighteen instructions', len(ONLIST_ASM_O0), 18)

# ── S06: the doubling loop ──
check('doubling -O0: 31 lines', runs('RUN_DOUBLING_O0', './doubling | wc -l'), [['31']])
check('doubling -O0: up to about a billion', runs('RUN_DOUBLING_O0', './doubling | tail -n 2'), [['536870912', '1073741824']])
check('doubling -O2: lines 31 to 35', runs('RUN_DOUBLING_O2', './doubling | head -n 35 | tail -n 5'),
      [['1073741824', '-2147483648', '0', '0', '0']])
check('2^30 is line 31', 2**30, 1073741824)
DOUBLING_ASM_O0 = asm('output_doubling_asm_O0.txt')
DOUBLING_ASM_O2 = asm('output_doubling_asm_O2.txt')
DOUBLING_TEST_O0 = DOUBLING_ASM_O0[11:13]
DOUBLING_LOOP_O2 = DOUBLING_ASM_O2[2:]
check('doubling -O0: the test', DOUBLING_TEST_O0, ['cmp DWORD PTR [rbp-0x4],0x0', 'jg <main+0x11>'])
check('doubling -O2: the loop', DOUBLING_LOOP_O2,
      ['mov esi,ebx', 'mov edi,0x402004', 'xor eax,eax', 'add ebx,ebx', 'call <printf@plt>', 'jmp <main+0x10>'])
check('doubling -O2: no test left', [i for i in DOUBLING_ASM_O2 if i.split()[0] in ('cmp', 'test') or re.match(r'j(?!mp)', i)], [])

# ── S07: the bool nobody set ──
check('ready, g++', runs('RUN_READY_GCC', './ready'), [['not ready', 'done']])
check('ready, clang++ -O0', runs('RUN_READY_CLANG_O0', './ready'), [['ready', 'done']])
check('ready, clang++ -O2 prints nothing', runs('RUN_READY_CLANG_O2', './ready'), [[]])
EXIT_CODE = runs('RUN_READY_CLANG_O2', 'echo $?')[0]
check('ready, clang++ -O2: an exit code nobody wrote (not 0)', len(EXIT_CODE) == 1 and EXIT_CODE[0] != '0', True)
READY_ASM_O2 = [l for l in lines('output_ready_asm_O2.txt') if not l.startswith('$ ')]
check('ready, clang++ -O2: main is empty', [l.split('#')[0].strip() or l for l in READY_ASM_O2],
      ['main:', '.cfi_startproc', '# %bb.0:', '.Lfunc_end0:'])
score = runs('RUN_SCORE', './score')
SCORE_RUNS = {'cpp23': [s[0] for s in score[:3]], 'cpp26': [s[0] for s in score[3:]]}
check('score, C++23: different in every run', len(set(SCORE_RUNS['cpp23'])), 3)
check('score, C++26: zero every time', SCORE_RUNS['cpp26'], ['0', '0', '0'])

# ── S08: four programs, four builds ──
BUILDS = ['g++', 'g++ -O2', 'clang++', 'clang++ -O2']
grid = {}
for l in lines('output_grid.txt'):
    build, prog, *rest = [p.strip() for p in l.split('|')]
    grid.setdefault(prog, {})[build] = rest[0] if rest else ''
GRID = {
    'builds': BUILDS,
    'grows': [grid['grows'][b] for b in BUILDS],
    'guests': [grid['guests'][b].removeprefix('99: ') for b in BUILDS],
    # 1,000 lines is where run.sh stops counting: that build was still printing
    'doubling': ['never ends' if grid['doubling'][b] == '1000 lines' else grid['doubling'][b] for b in BUILDS],
    'ready': [grid['ready'][b].removesuffix('done').strip() or '(nothing)' for b in BUILDS],
}
check('grid', {k: v for k, v in GRID.items() if k != 'builds'}, {
    'grows': ['true', 'true', 'false', 'true'],
    'guests': ['false', 'true', 'false', 'false'],
    'doubling': ['31 lines', 'never ends', '31 lines', 'never ends'],
    'ready': ['not ready', 'not ready', 'ready', '(nothing)'],
})
check('grid: not one row agrees with itself', [len(set(GRID[p])) > 1 for p in ('grows', 'guests', 'doubling', 'ready')], [True] * 4)

# ── S09: implementation-defined, unspecified ──
check('long: 8 bytes on Linux, 4 on Windows', [o for _, o in outputs(ses['RUN_LONG'])],
      [['#define __SIZEOF_LONG__ 8'], ['#define __SIZEOF_LONG__ 4']])
check('long: the second one is Windows', 'windows' in cmds('RUN_LONG')[1], True)
check('order: g++ step two first, clang++ step one first', runs('RUN_ORDER', './order'),
      [['step 2, step 1, sum 3'], ['step 1, step 2, sum 3']])

# ── S10: what the warnings catch ──
WARNINGS = {}
for c, o in outputs(ses['RUN_WARNINGS']):
    WARNINGS.setdefault(c.split()[-1], {})[c.split()[0]] = sum(' warning: ' in l for l in o)
check('warnings', WARNINGS, {'grows.cpp': {'g++': 0, 'clang++': 0}, 'guests.cpp': {'g++': 0, 'clang++': 0},
                             'doubling.cpp': {'g++': 0, 'clang++': 0}, 'ready.cpp': {'g++': 1, 'clang++': 1}})
WARNING_ROWS = [r['text'] for r in ses['RUN_WARNINGS'] if ' warning: ' in r['text']]
check('warnings: the two rows', WARNING_ROWS, [
    "ready.cpp:5:5: warning: 'ready' is used uninitialized [-Wuninitialized]",
    "ready.cpp:5:9: warning: variable 'ready' is uninitialized when used here [-Wuninitialized]"])

# ── S11: UBSan ──
UBSAN_ROW = "guests.cpp:7:21: runtime error: index 4 out of bounds for type 'int [4]'"
UBSAN_SHORT = trim('RUN_UBSAN_GUESTS', ['$ g++', '$ ./guests', '12: true', UBSAN_ROW, '99: false', '$ echo $?', '0'])
check('ubsan: reports and goes on', [r['text'] for r in UBSAN_SHORT],
      ['g++ -std=c++23 -g -fsanitize=undefined -o guests guests.cpp', './guests', '12: true', UBSAN_ROW, '…', '99: false', 'echo $?', '0'])
check('ubsan: the doubling loop', runs('RUN_UBSAN_DOUBLING', './doubling > /dev/null'),
      [["doubling.cpp:4:34: runtime error: signed integer overflow: 1073741824 * 2 cannot be represented in type 'int'"]])
check('ubsan -fno-sanitize-recover=all: stops', ([r['text'] for r in ses['RUN_UBSAN_STOP'][1:]], '-fno-sanitize-recover=all' in cmds('RUN_UBSAN_STOP')[0]),
      (['./guests', '12: true', UBSAN_ROW, 'echo $?', '1'], True))
check('ubsan, clang++: x + 1 is caught too', has('RUN_UBSAN_GROWS', 'grows.cpp:4:14: runtime error: signed integer overflow: 2147483647 + 1'), True)

# ── S12: ASan, and the fix ──
ASAN_SHORT = trim('RUN_ASAN_GUESTS', ['$ g++', '$ ./guests', '12: true', 'ERROR: AddressSanitizer: global-buffer-overflow', 'READ of size 4 at',
                                      'in on_list(int) /cpp14/guests.cpp:7', 'in main /cpp14/guests.cpp:14',
                                      "is located 0 bytes after global variable 'guests' defined in 'guests.cpp:3:5'"])
check('asan: sixteen bytes long', ASAN_SHORT[-2]['text'].endswith('of size 16'), True)
check('asan: stops before the last line', has('RUN_ASAN_GUESTS', '99:'), False)
check('fixed: false in every build, no reports', runs('RUN_GUESTS_FIXED', './guests'), [['12: true', '99: false']] * 3)
check('fixed: the first build has both sanitizers', '-fsanitize=address,undefined' in cmds('RUN_GUESTS_FIXED')[0], True)

# ── S13: what they miss ──
check('only guests: no report, the bug still there', (runs('RUN_ONLY_GUESTS', './only_guests'), src['ONLY_GUESTS_CPP'][5]),
      ([['12: true', '80: true']], src['GUESTS_CPP'][5]))
check('ready with both sanitizers: both answers, no report', runs('RUN_READY_SAN', './ready'), [['ready', 'not ready', 'done']])
MSAN_ROW = next(r['text'] for r in ses['RUN_MSAN_READY'] if 'MemorySanitizer: use-of' in r['text'])
check('msan', MSAN_ROW.endswith('WARNING: MemorySanitizer: use-of-uninitialized-value'), True)
san = outputs(ses['RUN_SANITIZERS'])
check('msan: g++ has none', san[-2], ['g++ -std=c++23 -g -fsanitize=memory -o ready ready.cpp',
                                      ["g++: error: unrecognized argument to '-fsanitize=' option: 'memory'"]])
check('address and thread together: no', san[-1][1], ["cc1plus: error: '-fsanitize=thread' is incompatible with '-fsanitize=address'"])
check('tsan: both compilers', [o[0].startswith('SUMMARY: ThreadSanitizer: data race') for c, o in san if c.startswith('./race')], [True, True])
SUPPORT = {'-fsanitize=undefined': ['g++', 'clang++'], '-fsanitize=address': ['g++', 'clang++'],
           '-fsanitize=thread': ['g++', 'clang++'], '-fsanitize=memory': ['clang++']}

# ── S14: in the tests ──
TESTS_SHORT = trim('RUN_TESTS', ['$ cmake -B build', '$ cmake --build build', '$ ctest', '1/2 Test #1', '2/2 Test #2', '100% tests passed'])
check('tests: both pass', [r['text'].split('...')[-1].split()[-3] for r in TESTS_SHORT if '/2 Test' in r['text']], ['Passed', 'Passed'])
TESTS_SAN_SHORT = trim('RUN_TESTS_SAN', ['$ cmake -B build-san', '$ cmake --build build-san', '$ ctest', '1/2 Test #1', '2/2 Test #2',
                                         "/cpp14/party/on_list.cpp:7:21: runtime error: index 4 out of bounds for type 'int [4]'",
                                         '50% tests passed, 1 tests failed out of 2'])
check('tests with the sanitizers: the second one fails', '***Failed' in next(r['text'] for r in TESTS_SAN_SHORT if '2/2 Test' in r['text']), True)
check('one extra option', cmds('RUN_TESTS_SAN')[0], 'cmake -B build-san -G Ninja -DCMAKE_CXX_FLAGS="-g -fsanitize=address,undefined"')

# ── S15: what it costs ──
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, sec = l.split()
    speed_runs.setdefault(name, []).append(float(sec))
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'plain': 5, 'undefined': 5, 'address': 5, 'both': 5})
SPEED = {k: statistics.median(v) for k, v in speed_runs.items()}
SPEED_SPREAD = {k: (max(v) - min(v)) / SPEED[k] for k, v in speed_runs.items()}
# The narrated "about twice" is Clang's documentation, not this run. Only a steady run may be shown as bars.
SPEED_STEADY = max(SPEED_SPREAD.values()) < 0.15
check('both sanitizers are slower', SPEED['both'] > SPEED['plain'], True)
check('primes up to 1 million', [o[0] for c, o in outputs(ses['RUN_SPEED']) if c.startswith('time ')], ['78498 primes'] * 2)
hard = runs('RUN_HARDENED', './guests')
check('std::array, -O2: 99 gets in', hard[0], ['99: true'])
ASSERTION_ROW = hard[1][0]
ASSERTION_END = "Assertion '__n < this->size()' failed."
check("std::array with the library's checks: stops", (ASSERTION_ROW.endswith(ASSERTION_END), hard[1][1:]), (True, ['Aborted (core dumped)']))
check('-O2 in both builds, one define more', [c for c in cmds('RUN_HARDENED') if c.startswith('g++')],
      ['g++ -std=c++23 -O2 -o guests guests_array.cpp', 'g++ -std=c++23 -O2 -D_GLIBCXX_ASSERTIONS -o guests guests_array.cpp'])

# ── S16: in older code ──
check('bonus, clang++ -O0 and -O2', runs('RUN_BONUS', './bonus'), [['too many points!', '2147483600'], ['-2147483596']])
check('bonus: 100 more, wrapped', 2147483600 + 100 - 2**32, -2147483596)
check('bonus fixed, both compilers -O2', runs('RUN_BONUS_FIXED', './bonus'), [['too many points!', '2147483600']] * 2)

# ── S17–S18: problem time ──
check('1: wraps, no report', runs('RUN_LIVES', './lives'), [['4294967295']])
TOTAL_ROW = "total.cpp:6:25: runtime error: signed integer overflow: 2000000000 + 1000000000 cannot be represented in type 'int'"
check('2: overflows as int', runs('RUN_TOTAL', './total'), [[TOTAL_ROW, '-1294967296']])
check('3: .at stops', runs('RUN_NINTH', './ninth'), [["terminate called after throwing an instance of 'std::out_of_range'",
      '  what():  vector::_M_range_check: __n (which is 9) >= this->size() (which is 3)', 'Aborted']])
room = runs('RUN_ROOM', './room')
check('4: prints seven, and with ASan and UBSan too', room[:2], [['7'], ['7']])
check('4: the second build has both sanitizers', '-fsanitize=address,undefined' in cmds('RUN_ROOM')[2], True)
ROOM_ASSERTION_ROW = room[2][0]
check("4: the library's check catches it", (ROOM_ASSERTION_ROW.endswith(ASSERTION_END), room[2][1]), (True, 'Aborted (core dumped)'))
check("4: clang++'s ASan catches it", has('RUN_ROOM_CLANG', 'ERROR: AddressSanitizer: container-overflow'), True)
FIRST_SAN_SHORT = trim('RUN_FIRST_SAN', ['$ g++', '$ ./first', 'ERROR: AddressSanitizer: heap-use-after-free', 'READ of size 4 at',
                                         'in main /cpp14/first.cpp:8', 'freed by thread T0 here:', 'in main /cpp14/first.cpp:7'])
check('5: line 7 is the push_back, line 8 reads the reference', [l.strip() for l in src['FIRST_CPP'][6:8]], ['scores.push_back(64);', 'int score = first;'])

# ── The Short ──
check('short: false, then true', (runs('RUN_SHORT_O0', './list'), runs('RUN_SHORT_O2', './list')), ([['false']], [['true']]))
check('short: no warning', outputs(ses['RUN_SHORT_WARN']), [['g++ -std=c++23 -Wall -Wextra -O2 -c list.cpp', []]])
SHORT_ASM = asm('output_short_asm.txt')
check('short: two instructions', SHORT_ASM, ['mov eax,0x1', 'ret'])
SHORT_UBSAN = next(r['text'] for r in ses['RUN_SHORT_UBSAN'] if 'index 4 out of bounds' in r['text'])
check('short: the report', SHORT_UBSAN, "list.cpp:6:21: runtime error: index 4 out of bounds for type 'int [4]'")
check('short: line 6 is the bad read', src['LIST_CPP'][5].strip(), 'if (guests[i] == id) return true;')
check('short: fixed', runs('RUN_SHORT_FIXED', './list'), [['false']])
check('list.cpp fits the Short card (41 characters at 36 px, 1000 px wide)', max(len(l) for k in ('LIST_CPP', 'LIST_FIXED_CPP') for l in src[k]), 41)

# ── nothing left over from a colored terminal ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp14-undefined-behavior-and-sanitizers/code/make_cpp14_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
parts += [
    ts('GROWS_ASM_O0', GROWS_ASM_O0, 'grows(int), clang++ without optimization (output_grows_asm_O0.txt, without the nop padding): 10 instructions.'),
    ts('GROWS_ASM_O2', GROWS_ASM_O2, 'grows(int), clang++ -O2 (output_grows_asm_O2.txt, without the nop padding): put 1 in the answer, return.'),
    ts('ONLIST_ASM_O0', ONLIST_ASM_O0, 'on_list(int), g++ without optimization (output_guests_asm_O0.txt): 18 instructions.'),
    ts('ONLIST_ASM_O2', ONLIST_ASM_O2, 'on_list(int), g++ -O2 (output_guests_asm_O2.txt, without the nop padding): 2 instructions, no loop, no compare.'),
    ts('DOUBLING_TEST_O0', DOUBLING_TEST_O0, 'The test in the doubling loop, g++ without optimization (output_doubling_asm_O0.txt, doubling_printf.cpp).'),
    ts('DOUBLING_LOOP_O2', DOUBLING_LOOP_O2, 'The whole doubling loop, g++ -O2 (output_doubling_asm_O2.txt, doubling_printf.cpp): no test, only a jump back to the first row (+0x10).'),
    ts('READY_ASM_O2', READY_ASM_O2, 'main of ready.cpp, clang++ -O2 (output_ready_asm_O2.txt): a label, and no instructions before the end of the function.'),
    ts('SCORE_RUNS', SCORE_RUNS, 'Three runs of score.cpp per standard, g++ (output_score.txt). The C++23 values change with every rerun of run.sh.'),
    ts('GRID', GRID, 'Four programs, four builds (output_grid.txt). "never ends": still printing after 1,000 lines, where run.sh cut it off.'),
    ts('WARNINGS', WARNINGS, 'Warnings per program and compiler with -Wall -Wextra -O2 (output_warnings.txt).'),
    ts('WARNING_ROWS', WARNING_ROWS, "The two warnings about ready.cpp: g++'s, then clang++'s (output_warnings.txt)."),
    ts('UBSAN_SHORT', UBSAN_SHORT, f'RUN_UBSAN_GUESTS, trimmed: {note}.'),
    ts('UBSAN_ROW', UBSAN_ROW, "UBSan's report about the guest list (output_ubsan_guests.txt)."),
    ts('ASAN_SHORT', ASAN_SHORT, f'RUN_ASAN_GUESTS, trimmed: {note}. The rows are long: soft-wrap them, never cut them.'),
    ts('MSAN_ROW', MSAN_ROW, "clang++'s MemorySanitizer about ready.cpp (output_msan_ready.txt)."),
    ts('SUPPORT', SUPPORT, 'Which of the two compilers has which sanitizer (output_sanitizers.txt and the UBSan/ASan runs). address and thread can\'t be combined.'),
    ts('TESTS_SHORT', TESTS_SHORT, f'RUN_TESTS, trimmed: {note}.'),
    ts('TESTS_SAN_SHORT', TESTS_SAN_SHORT, f'RUN_TESTS_SAN, trimmed: {note}.'),
    ts('SPEED', {k: round(v, 3) for k, v in SPEED.items()}, 'Median of five timed runs each of speed/primes.cpp, in seconds (output_speed_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_STEADY', SPEED_STEADY, 'true only if, for every build, the slowest and the fastest run are less than 15 % of the median apart. If false, do not show SPEED (see S15).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in seconds (output_speed_runs.txt).'),
    ts('ASSERTION_ROW', ASSERTION_ROW, "The library's message for the std::array guest list (output_hardened.txt), whole."),
    ts('ROOM_ASSERTION_ROW', ROOM_ASSERTION_ROW, "The library's message for quiz/room.cpp (output_quiz_room.txt), whole."),
    ts('ASSERTION_END', ASSERTION_END, 'The part of both messages to light; the rest of the row stays muted.'),
    ts('TOTAL_ROW', TOTAL_ROW, "UBSan's report about quiz/total.cpp (output_quiz_total.txt)."),
    ts('FIRST_SAN_SHORT', FIRST_SAN_SHORT, f'RUN_FIRST_SAN, trimmed: {note}.'),
    ts('SHORT_ASM', SHORT_ASM, 'The Short: on_list(int), g++ -O2 (output_short_asm.txt, without the nop padding).'),
    ts('SHORT_UBSAN', SHORT_UBSAN, "The Short: UBSan's report about list.cpp (output_short_ubsan.txt)."),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
print(f'speed: plain {SPEED["plain"]:.3f} s, both {SPEED["both"]:.3f} s, largest spread {max(SPEED_SPREAD.values()):.0%} of the median')
if not SPEED_STEADY:
    print('WARNING: the timings wobble too much to show. Run run_speed.sh on a quiet machine, then this script again.')
