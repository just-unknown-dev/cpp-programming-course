#!/usr/bin/env python3
"""CPP22: turn this folder's sources and saved runs into remotion/src/episodes/cpp22/cpp22Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp22_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import math
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp22' / 'cpp22Data.ts'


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


SOURCES = {
    'CAKE_CPP': 'cake.cpp',
    'MEMBER_CPP': 'member.cpp',
    'WHICH_CPP': 'which.cpp',
    'WRITES_CPP': 'errors/writes.cpp',
    'LOOKS_CPP': 'errors/looks.cpp',
    'HALF_CPP': 'half.cpp',
    'LOCKED_CPP': 'errors/locked.cpp',
    'ENTRANCE_CPP': 'entrance.cpp',
    'PARTY_CPP': 'party.cpp',
    'PARTY_FIXED_CPP': 'party_fixed.cpp',
    'CAKE_STRUCT_CPP': 'kind/cake_struct.cpp',
    'CAKE_CLASS_CPP': 'kind/cake_class.cpp',
    'CAKE_PUBLIC_CPP': 'kind/cake_public.cpp',
    'CAKE_PRIVATE_CPP': 'kind/cake_private.cpp',
    'POINT_CPP': 'point.cpp',
    'SETTER_CPP': 'setter.cpp',
    'SIZE_CPP': 'size.cpp',
    'CALLER_CPP': 'caller.cpp',
    'CALL_CPP': 'call.cpp',
    'FRACTION_HPP': 'split/fraction.hpp',
    'FRACTION_CPP': 'split/fraction.cpp',
    'SPLIT_MAIN_CPP': 'split/main.cpp',
    'SUM_CPP': 'split/sum.cpp',
    'FRACTION_TEST_CPP': 'split/fraction_test.cpp',
    'SEMICOLON_CPP': 'errors/semicolon.cpp',
    'BACKDOOR_CPP': 'backdoor.cpp',
    'BACKDOOR_CLOSED_CPP': 'errors/backdoor_closed.cpp',
    'OLDER_C': 'older.c',
    'CLOCK_OPEN_CPP': 'quiz/clock_open.cpp',
    'CLOCK_CPP': 'quiz/clock.cpp',
}

SESSIONS = {
    'RUN_CAKE': 'output_cake.txt',
    'RUN_CAKE_UBSAN': 'output_cake_ubsan.txt',
    'RUN_CAKE_CLANG_O2': 'output_cake_clang_O2.txt',
    'RUN_MEMBER': 'output_member.txt',
    'RUN_WHICH': 'output_which.txt',
    'RUN_WRITES': 'output_writes.txt',
    'RUN_LOOKS': 'output_looks.txt',
    'RUN_LOOKS_GCC': 'output_looks_gcc.txt',
    'RUN_HALF': 'output_half.txt',
    'RUN_LOCKED': 'output_locked.txt',
    'RUN_ENTRANCE': 'output_entrance.txt',
    'RUN_PARTY': 'output_party.txt',
    'RUN_PARTY_FIXED': 'output_party_fixed.txt',
    'RUN_KIND_STRUCT': 'output_kind_struct.txt',
    'RUN_KIND_CLASS': 'output_kind_class.txt',
    'RUN_KIND_PUBLIC': 'output_kind_public.txt',
    'RUN_KIND_SAME': 'output_kind_same.txt',
    'RUN_POINT': 'output_point.txt',
    'RUN_SETTER': 'output_setter.txt',
    'RUN_SIZE': 'output_size.txt',
    'RUN_CALLER_ASM': 'output_caller_asm.txt',
    'RUN_CALL_ASM': 'output_call_asm.txt',
    'RUN_SPLIT': 'output_split.txt',
    'RUN_SUM': 'output_sum.txt',
    'RUN_TESTS': 'output_tests.txt',
    'RUN_SEMICOLON': 'output_semicolon.txt',
    'RUN_BACKDOOR': 'output_backdoor.txt',
    'RUN_BACKDOOR_CLOSED': 'output_backdoor_closed.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_CLOCK_OPEN': 'output_clock_open.txt',
    'RUN_CLOCK': 'output_clock.txt',
    'RUN_SHORT_STRUCT': 'output_short_struct.txt',
    'RUN_SHORT_CLASS': 'output_short_class.txt',
    'RUN_SHORT_PUBLIC': 'output_short_public.txt',
    'RUN_SHORT_PRIVATE': 'output_short_private.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def row(key, text):
    """The one row of a session that contains `text`, whole."""
    found = [r['text'] for r in ses[key] if text in r['text']]
    check(f'{key}: exactly one row with {text!r}', len(found), 1)
    return found[0]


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


def cut(key, first, last, starts):
    """Lines `first` to `last` of a source, with their real numbers. `starts` is how line `first` begins."""
    part = src[key][first - 1:last]
    check(f'{SOURCES[key]} line {first}', part[0].strip().startswith(starts), True)
    return {'file': SOURCES[key].split('/')[-1], 'startLine': first, 'lines': part}


def asm(name, function):
    """One function from an objdump session: its instructions, without the padding (nop) rows after them."""
    ls = lines(name)
    at = ls.index(f'<{function}>:')
    code = []
    for l in ls[at + 1:]:
        if not l.startswith(' '):
            break
        code.append(re.sub(r'\s+', ' ', l.strip()))
    return [l for l in code if not l.startswith('nop')]


CRASH = 'Floating point exception (core dumped)'
ABORT = 'Aborted (core dumped)'
PARTY = ['The music starts.', 'Everybody dances.', 'Everybody goes home.']

# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('CAKE_STRUCT_CPP', 'CAKE_CLASS_CPP', 'CAKE_PUBLIC_CPP', 'CAKE_PRIVATE_CPP'):
    check(f'{k}: fits the Short card', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))

# ── S01, S07: the cake with a zero at the bottom ──
check('cake: seventy-five, the party, the crash', runs('RUN_CAKE', './cake'), [['cake left: 75%', *PARTY, CRASH]])
check('cake: no warning with -Wall -Wextra', outputs(ses['RUN_CAKE'])[0], ['g++ -std=c++23 -Wall -Wextra -o cake cake.cpp', []])
CAKE_LINES = {'divides': 9, 'cake': 13, 'mistake': 15, 'crash': 19}
check('cake.cpp: the lines the script names', [src['CAKE_CPP'][n - 1].strip() for n in CAKE_LINES.values()],
      ['return 100 * f.top / f.bottom;', 'Fraction cake{3, 4};', 'cake = {0, 0};  // somebody ate the rest',
       'std::println("cake left: {}%", percent(cake));'])
check('the mistake is four lines further up', CAKE_LINES['crash'] - CAKE_LINES['mistake'], 4)
check('UBSan names line 9', row('RUN_CAKE_UBSAN', 'runtime error'), 'cake.cpp:9:24: runtime error: division by zero')
check('cake, clang++ -O2: seventy-five percent of nothing', runs('RUN_CAKE_CLANG_O2', './cake'), [['cake left: 75%', *PARTY, 'cake left: 75%']])
CAKE_BUILDS = [dict(zip(('build', 'last'), map(str.strip, l.split('|')))) for l in lines('output_cake_builds.txt')]
check('cake: six builds', [b['build'] for b in CAKE_BUILDS], ['g++', 'g++ -O1', 'g++ -O2', 'clang++', 'clang++ -O1', 'clang++ -O2'])
check('cake: the two builds the episode shows', (CAKE_BUILDS[0]['last'], CAKE_BUILDS[5]['last']), (CRASH, 'cake left: 75%'))

# ── S04, S05: a member function, and this ──
check('member: seventy-five and fifty', runs('RUN_MEMBER', './member'), [['cake left: 75%', 'pie left:  50%']])
which = [l.split() for l in runs('RUN_WHICH', './which')[0]]
check('which: four rows', [w[0] for w in which], ['&cake:', 'this:', '&pie:', 'this:'])
WHICH = {'cake': which[0][1], 'cakeThis': which[1][1], 'pie': which[2][1], 'pieThis': which[3][1]}
check('which: each pair matches, the two pairs differ', (WHICH['cake'] == WHICH['cakeThis'], WHICH['pie'] == WHICH['pieThis'], WHICH['cake'] == WHICH['pie']),
      (True, True, False))

# ── S06: const ──
WRITES_ROW = row('RUN_WRITES', ' error: ')
check('writes', WRITES_ROW, "writes.cpp:6:13: error: assignment of member 'Fraction::top' in read-only object")
LOOKS_ROW = row('RUN_LOOKS', ' error: ')
check('looks', LOOKS_ROW, "looks.cpp:12:25: error: 'this' argument to member function 'percent' has type 'const Fraction', but function is not marked const")
check('looks: clang++', outputs(ses['RUN_LOOKS'])[0][0].startswith('clang++ '), True)

# ── S07: two quarters ──
check('half: false', runs('RUN_HALF', './half'), [['false']])

# ── S08: locked ──
LOCKED_ROW = row('RUN_LOCKED', ' error: ')
check('locked', LOCKED_ROW, "locked.cpp:17:10: error: 'int Fraction::bottom_' is private within this context")
check('locked.cpp: the lines the script names', [src['LOCKED_CPP'][n - 1].strip() for n in (3, 4, 9, 10, 11, 17)],
      ['class Fraction {', 'public:', 'private:', 'int top_ = 3;', 'int bottom_ = 4;', 'cake.bottom_ = 0;'])

# ── S09: the entrance ──
check('entrance: two quarters, fifty hundredths, one over minus two', runs('RUN_ENTRANCE', './entrance'), [['1/2', '1/2', '-1/2']])
check('gcd(50, 100)', math.gcd(50, 100), 50)

# ── S10: the party again ──
check('party: stops before the music', runs('RUN_PARTY', './party')[0][0::2], ['cake left: 75%', ABORT])
PARTY_ASSERTION = row('RUN_PARTY', 'Assertion')
check('party: the assertion', PARTY_ASSERTION, "party: party.cpp:9: Fraction::Fraction(int, int): Assertion `bottom != 0' failed.")
check('party fixed: zero percent', runs('RUN_PARTY_FIXED', './party'), [['cake left: 75%', *PARTY, 'cake left: 0%']])
check('party.cpp: main is cake.cpp\'s main, with the button', [l.replace('percent(cake)', 'cake.percent()') for l in src['CAKE_CPP'][11:]], src['PARTY_CPP'][25:])
check('party_fixed.cpp: one line changed', [(i + 1, b.strip()) for i, (a, b) in enumerate(zip(src['PARTY_CPP'], src['PARTY_FIXED_CPP'])) if a != b],
      [(29, 'cake = {0, 4};  // somebody ate the rest')])

# ── S11 and the Short: struct or class ──
check('one word changed', [(a, b) for a, b in zip(src['CAKE_STRUCT_CPP'], src['CAKE_CLASS_CPP']) if a != b], [('struct Cake {', 'class Cake {')])
check('one line added', [l for l in src['CAKE_PUBLIC_CPP'] if l != 'public:'], src['CAKE_CLASS_CPP'])
check('kind: eight, and eight', (runs('RUN_KIND_STRUCT', './cake'), runs('RUN_KIND_PUBLIC', './cake')), ([['8']], [['8']]))
KIND_CLASS_ROW = row('RUN_KIND_CLASS', ' error: ')
KIND_CLASS_NOTE = row('RUN_KIND_CLASS', ' note: ')
check('kind: private', KIND_CLASS_ROW, "cake_class.cpp:9:29: error: 'slices' is a private member of 'Cake'")
check('kind: implicitly', KIND_CLASS_NOTE, 'cake_class.cpp:4:9: note: implicitly declared private here')
KIND_SAME_SHORT = trim('RUN_KIND_SAME', ['$ cmp struct.text class.text', 'same machine code'])
check('kind: same machine code', outputs(ses['RUN_KIND_SAME'])[-1][1], ['same machine code'])
check('short: eight, and eight', (runs('RUN_SHORT_STRUCT', './cake'), runs('RUN_SHORT_PUBLIC', './cake')), ([['8']], [['8']]))
SHORT_CLASS_ROW = row('RUN_SHORT_CLASS', ' error: ')
check('short: private', SHORT_CLASS_ROW, "cake_class.cpp:9:29: error: 'int Cake::slices' is private within this context")
check('private in a struct: the same error', row('RUN_SHORT_PRIVATE', ' error: ').split(' error: ')[1], SHORT_CLASS_ROW.split(' error: ')[1])

# ── S12: a point, and a setter ──
check('point', runs('RUN_POINT', './point'), [['-2.5, 0']])
check('setter: the same crash', runs('RUN_SETTER', './setter'), [[CRASH]])

# ── S13: under the hood ──
check('size: eight and eight', runs('RUN_SIZE', './size'), [['without functions: 8', 'with functions:    8']])
CALLER_ASM = asm('output_caller_asm.txt', 'cake_percent()')
PERCENT_ASM = asm('output_call_asm.txt', 'Fraction::percent() const')
PERCENT_OF_ASM = asm('output_call_asm.txt', 'percent_of(Fraction const*)')
check('caller: the address goes into rdi, right before the call', [CALLER_ASM[i][:4] for i in (3, 4)] + [CALLER_ASM[3]], ['lea ', 'call', 'lea rdi,[rsp+0x8]'])
check('percent: four instructions', PERCENT_ASM, ['imul eax,DWORD PTR [rdi],0x64', 'cdq', 'idiv DWORD PTR [rdi+0x4]', 'ret'])
check('0x64 is a hundred', 0x64, 100)
check('the same four with a pointer', PERCENT_OF_ASM, PERCENT_ASM)
check('and with -O2', (asm('output_call_asm_O2.txt', 'Fraction::percent() const'), asm('output_call_asm_O2.txt', 'percent_of(Fraction const*)')), (PERCENT_ASM, PERCENT_ASM))

# ── S14: two files ──
check('split: six eighths, three quarters', runs('RUN_SPLIT', './cake'), [['3/4', 'cake left: 75%']])
check('split/main.cpp: six eighths', any('Fraction cake{6, 8};' in l for l in src['SPLIT_MAIN_CPP']), True)

# ── S15: two traps ──
SEMICOLON_ROW = row('RUN_SEMICOLON', ' error: ')
check('semicolon', SEMICOLON_ROW, "semicolon.cpp:6:2: error: expected ';' after struct definition")
check('backdoor: no warning, the same crash', outputs(ses['RUN_BACKDOOR']), [['g++ -std=c++23 -Wall -Wextra -o backdoor backdoor.cpp', []], ['./backdoor', [CRASH]]])
BACKDOOR_CLOSED_ROW = row('RUN_BACKDOOR_CLOSED', ' error: ')
check('backdoor closed', BACKDOOR_CLOSED_ROW, 'backdoor_closed.cpp:17:19: error: expression is not assignable')
check('backdoor closed: line 8', src['BACKDOOR_CLOSED_CPP'][7].strip(), 'int bottom() const { return bottom_; }')

# ── S16: C ──
check('older', runs('RUN_OLDER', './older'), [['75%']])

# ── S17, S18: a third and a sixth ──
top, bottom = 1 * 6 + 1 * 3, 3 * 6
check('nine eighteenths', (top, bottom), (9, 18))
check('one half', (top // math.gcd(top, bottom), bottom // math.gcd(top, bottom)), (1, 2))
check('sum: one half, three eighths', runs('RUN_SUM', './sum'), [['1/2', '3/8']])
TEST_NAMES = [m.group(1) for r in ses['RUN_TESTS'] if (m := re.match(r'\[       OK \] (\S+) ', r['text']))]
check('five tests', TEST_NAMES, ['FractionDeathTest.RefusesAZeroBottom', 'Fraction.Adds', 'Fraction.Multiplies', 'Fraction.IsAlwaysShort', 'Fraction.KeepsTheMinusOnTop'])
TESTS_SHORT = trim('RUN_TESTS', ['$ ./tests', *(f'[       OK ] {n}' for n in TEST_NAMES), '[  PASSED  ] 5 tests.'])

# ── S19: the clock ──
check('open clock', runs('RUN_CLOCK_OPEN', './clock'), [['23:60', '25:61']])
check('clock: midnight, then stopped', runs('RUN_CLOCK', './clock')[0][0::2], ['00:00', ABORT])
CLOCK_ASSERTION = row('RUN_CLOCK', 'Assertion')
check('clock: the assertion', CLOCK_ASSERTION, "clock: clock.cpp:8: Clock::Clock(int, int): Assertion `0 <= hour && hour < 24' failed.")
check("main didn't change", src['CLOCK_CPP'][20:], src['CLOCK_OPEN_CPP'][12:])
CLOCK_MINUTES = {'before': 23 * 60 + 59, 'after': (23 * 60 + 59 + 1) % (24 * 60), 'day': 24 * 60}
check('the last minute, then midnight', CLOCK_MINUTES, {'before': 1439, 'after': 0, 'day': 1440})

# ── parts of longer files, with their real line numbers ──
CUTS = {
    'CAKE_STRUCT_PART': (cut('CAKE_CPP', 3, 6, 'struct Fraction {'), 'S01: the struct.'),
    'CAKE_PERCENT': (cut('CAKE_CPP', 8, 10, 'int percent(Fraction f)'), 'S04: percent, before it moves in.'),
    'MEMBER_STRUCT': (cut('MEMBER_CPP', 3, 10, 'struct Fraction {'), 'S03, S04, S06: the struct with its button.'),
    'MEMBER_PERCENT': (cut('MEMBER_CPP', 7, 9, 'int percent() const {'), 'S05: the one copy of the code.'),
    'WHICH_BODY': (cut('WHICH_CPP', 8, 22, 'struct Fraction {'), 'S05: without the helper that prints.'),
    'CTOR': (cut('ENTRANCE_CPP', 7, 14, 'Fraction(int top, int bottom)'), 'S09: the constructor.'),
    'PARTY_MAIN': (cut('PARTY_CPP', 26, 34, 'int main() {'), 'S10: the same main as cake.cpp.'),
    'PARTY_FIXED_MAIN': (cut('PARTY_FIXED_CPP', 26, 34, 'int main() {'), 'S10: zero over four.'),
    'POINT_STRUCT': (cut('POINT_CPP', 3, 6, 'struct Point {'), 'S12: open.'),
    'SETTER_CLASS': (cut('SETTER_CPP', 3, 14, 'class Fraction {'), 'S12: a getter and a setter.'),
    'SIZE_TYPES': (cut('SIZE_CPP', 3, 13, 'struct TwoInts {'), 'S13: the same two ints.'),
    'CALLER_BODY': (cut('CALLER_CPP', 7, 10, 'int cake_percent() {'), 'S13: the call.'),
    'PERCENT_OF': (cut('CALL_CPP', 11, 13, 'int percent_of(const Fraction* f) {'), 'S13: the same function by hand.'),
    'FRACTION_CPP_TOP': (cut('FRACTION_CPP', 1, 17, '#include "fraction.hpp"'), 'S14: the constructor and print.'),
    'BACKDOOR_CLASS': (cut('BACKDOOR_CPP', 3, 13, 'class Fraction {'), 'S15: the back door.'),
    'ADD_BODY': (cut('FRACTION_CPP', 19, 22, 'Fraction Fraction::add'), 'S17 (line 19 only, before the pause), S18.'),
    'MULTIPLY_BODY': (cut('FRACTION_CPP', 24, 27, 'Fraction Fraction::multiply'), 'S18.'),
    'CLOCK_OPEN_TYPE': (cut('CLOCK_OPEN_CPP', 3, 11, 'struct Clock {'), 'S19: before.'),
    'CLOCK_CLASS': (cut('CLOCK_CPP', 4, 19, 'class Clock {'), 'S19: after.'),
    'CLOCK_OPEN_MAIN': (cut('CLOCK_OPEN_CPP', 13, 19, 'int main() {'), 'S19: main, before.'),
    'CLOCK_MAIN': (cut('CLOCK_CPP', 21, 27, 'int main() {'), 'S19: main, after. The same lines.'),
}

# ── nothing left over from a colored terminal ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp22-structs-and-classes/code/make_cpp22_data.py from the saved runs\n'
    '// in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (value, comment) in CUTS.items():
    parts.append(ts(k, value, f'{comment} Lines {value["startLine"]} to {value["startLine"] + len(value["lines"]) - 1} of {value["file"]}.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
parts += [
    ts('CAKE_LINES', CAKE_LINES, 'S01, S10: the lines of cake.cpp that matter. The mistake is 4 lines above the crash.'),
    ts('CAKE_BUILDS', CAKE_BUILDS, 'The last row of cake.cpp in six builds (output_cake_builds.txt): what a zero at the bottom did on this machine.'),
    ts('WHICH', WHICH, 'S05: the addresses in output_which.txt. They change with every rerun of run.sh.'),
    ts('WRITES_ROW', WRITES_ROW, 'S06: the error, whole (g++).'),
    ts('LOOKS_ROW', LOOKS_ROW, 'S06: the error, whole (clang++). Long: soft-wrap it, never cut it.'),
    ts('LOCKED_ROW', LOCKED_ROW, 'S08: the error, whole (g++).'),
    ts('PARTY_ASSERTION', PARTY_ASSERTION, 'S10: the assertion, whole. Long: soft-wrap it.'),
    ts('KIND_CLASS_ROW', KIND_CLASS_ROW, 'S11: the error, whole (clang++).'),
    ts('KIND_CLASS_NOTE', KIND_CLASS_NOTE, 'S11: its note, whole (clang++).'),
    ts('KIND_SAME_SHORT', KIND_SAME_SHORT, f'S11 and the Short: RUN_KIND_SAME, trimmed: {note}.'),
    ts('CALLER_ASM', CALLER_ASM, 'S13: cake_percent(), g++ -O1 (output_caller_asm.txt). The target of `call` is filled in by the linker.'),
    ts('PERCENT_ASM', PERCENT_ASM, 'S13: Fraction::percent() const, g++ -O1 (output_call_asm.txt): 4 instructions.'),
    ts('PERCENT_OF_ASM', PERCENT_OF_ASM, 'S13: percent_of(Fraction const*), g++ -O1 (output_call_asm.txt): the same 4 instructions.'),
    ts('SEMICOLON_ROW', SEMICOLON_ROW, 'S15: the error, whole (g++).'),
    ts('BACKDOOR_CLOSED_ROW', BACKDOOR_CLOSED_ROW, 'S15: the error, whole (clang++).'),
    ts('TESTS_SHORT', TESTS_SHORT, f'S18: RUN_TESTS, trimmed: {note}.'),
    ts('CLOCK_ASSERTION', CLOCK_ASSERTION, 'S19: the assertion, whole. Long: soft-wrap it.'),
    ts('CLOCK_MINUTES', CLOCK_MINUTES, 'S19: minutes since midnight at 23:59, after one tick, and in a day.'),
    ts('SHORT_CLASS_ROW', SHORT_CLASS_ROW, 'The Short: the error, whole (g++).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(CUTS)} parts, {len(SESSIONS)} sessions; every narrated number checked')
