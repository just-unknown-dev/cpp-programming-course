#!/usr/bin/env python3
"""CPP05: turn this folder's sources and saved runs into remotion/src/episodes/cpp03/cpp05Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp05_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import math
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp05' / 'cpp05Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name, typed=()):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output. `typed` lists, in order, the lines typed at the keyboard (run.sh's `typed`); the
    output row that ends with each one gets `input`: the column where the typing starts."""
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
    todo = list(typed)
    for r in rows:
        if todo and r['kind'] == 'out' and r['text'].endswith(todo[0]):
            r['input'] = len(r['text']) - len(todo[0])
            todo.pop(0)
    if todo:
        raise SystemExit(f'{name}: typed input {todo!r} not found in the saved run')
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


def run_outputs(name, command, typed=()):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(session(name, typed)) if c == command]


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


def check_range(name, got, lo, hi):
    if not lo <= got < hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'COUNTDOWN_CPP': 'countdown.cpp',
    'COUNTDOWN_FIXED_CPP': 'countdown_fixed.cpp',
    'LIFTOFF_CPP': 'liftoff.cpp',
    'LIFTOFF_FOR_CPP': 'liftoff_for.cpp',
    'SQUARES_CPP': 'squares.cpp',
    'FIZZBUZZ_CPP': 'fizzbuzz.cpp',
    'SCOPE_CPP': 'errors/scope.cpp',
    'PICK_CPP': 'pick.cpp',
    'SCORES_CPP': 'scores.cpp',
    'TOTAL_CPP': 'total.cpp',
    'JUMPS_CPP': 'jumps.cpp',
    'TABLE_CPP': 'table.cpp',
    'OFFBYONE_CPP': 'offbyone.cpp',
    'SEMICOLON_CPP': 'semicolon.cpp',
    'SUM_TO_CPP': 'sum_to.cpp',
    'OLDER_CPP': 'older.cpp',
    'DIGITS_CPP': 'digits.cpp',
    'DIGITS_FIXED_CPP': 'digits_fixed.cpp',
    'PRIME_SLOW_CPP': 'prime_slow.cpp',
    'PRIME_CPP': 'prime.cpp',
    'TRIANGLE_CPP': 'triangle.cpp',
    'PYRAMID_CPP': 'pyramid.cpp',
    'COUNT_CPP': 'count.cpp',
}

# name -> (file, the lines typed at the keyboard, in order; see run.sh)
SESSIONS = {
    'RUN_COUNTDOWN': ('output_countdown.txt', ()),
    'RUN_COUNTDOWN_WARN': ('output_countdown_warn.txt', ()),
    'RUN_COUNTDOWN_FIXED': ('output_countdown_fixed.txt', ()),
    'RUN_LIFTOFF': ('output_liftoff.txt', ()),
    'RUN_LIFTOFF_FOR': ('output_liftoff_for.txt', ()),
    'RUN_LIFTOFF_SAME': ('output_liftoff_same.txt', ()),
    'RUN_CTRL_C': ('output_ctrl_c.txt', ()),
    'RUN_SQUARES': ('output_squares.txt', ()),
    'RUN_FIZZBUZZ': ('output_fizzbuzz.txt', ()),
    'RUN_ERROR_SCOPE': ('output_error_scope.txt', ()),
    'RUN_PICK': ('output_pick.txt', ('7', '0', '2')),
    'RUN_SCORES': ('output_scores.txt', ()),
    'RUN_TOTAL': ('output_total.txt', ()),
    'RUN_JUMPS': ('output_jumps.txt', ()),
    'RUN_TABLE': ('output_table.txt', ()),
    'RUN_OFFBYONE': ('output_offbyone.txt', ()),
    'RUN_SEMICOLON': ('output_semicolon.txt', ()),
    'RUN_SUM_TO_O0': ('output_sum_to_O0.txt', ()),
    'RUN_SUM_TO_CLANG_O2': ('output_sum_to_clang_O2.txt', ()),
    'RUN_OLDER': ('output_older.txt', ()),
    'RUN_DIGITS': ('output_digits.txt', ('1234', '9045', '-1234')),
    'RUN_DIGITS_FIXED': ('output_digits_fixed.txt', ('-1234',)),
    'RUN_PRIME': ('output_prime.txt', ('97', '91', '2', '1')),
    'RUN_PRIME_SPEED': ('output_prime_speed.txt', ()),
    'RUN_TRIANGLE': ('output_triangle.txt', ('4',)),
    'RUN_PYRAMID': ('output_pyramid.txt', ('4',)),
    'RUN_COUNT': ('output_count.txt', ()),
    'RUN_SHORT_COUNTDOWN': ('output_short_countdown.txt', ()),
    'RUN_SHORT_FIXED': ('output_short_fixed.txt', ()),
    'RUN_SHORT_WARN': ('output_short_warn.txt', ()),
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f, t) for k, (f, t) in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    f, t = SESSIONS[key]
    return run_outputs(f, command, t)


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def cmds(key):
    return [r['text'] for r in ses[key] if r['kind'] == 'cmd']


# ── S01 / S12: the countdown ──
check('countdown', runs('RUN_COUNTDOWN', './countdown | head -n 8'),
      [['3', '2', '1', '0', '4294967295', '4294967294', '4294967293', '4294967292']])
check('countdown: the biggest unsigned int', 2**32 - 1, 4294967295)
check('countdown: built with -Wall, still silent', outputs(ses['RUN_COUNTDOWN'])[0][1], [])
check('g++ -Wextra warns', has('RUN_COUNTDOWN_WARN', "warning: comparison of unsigned expression in '>= 0' is always true [-Wtype-limits]"), True)
cw = outputs(ses['RUN_COUNTDOWN_WARN'])
check('clang++ -Wall -Wextra says nothing', (cw[1][0].startswith('clang++'), cw[1][1]), (True, []))
check('countdown fixed', runs('RUN_COUNTDOWN_FIXED', './countdown'), [['3', '2', '1', '0', 'Liftoff!']])

# ── S03–S08 ──
check('liftoff', runs('RUN_LIFTOFF', './liftoff'), [['3...', '2...', '1...', 'Liftoff!']])
check('liftoff as a for: the same output', runs('RUN_LIFTOFF_FOR', './liftoff_for'), runs('RUN_LIFTOFF', './liftoff'))
check('liftoff: cmp agrees', runs('RUN_LIFTOFF_SAME', 'cmp while.txt for.txt && echo same output'), [['same output']])
cc = runs('RUN_CTRL_C', './countdown')[0]
cc_left = int(cc[5].split()[1])
check('ctrl+c: the rows', (cc[:5], cc[5], cc[-1]), (['3', '2', '1', '0', '4294967295'], f'[... {cc_left} more rows ...]', '^C'))
check('ctrl+c: the rows left out add up', [int(x) for x in cc[6:8]], [2**32 - 1 - cc_left - 1, 2**32 - 1 - cc_left - 2])
check_range('ctrl+c: thousands of rows', cc_left, 10_000, 10_000_000)
check('squares', runs('RUN_SQUARES', './squares'), [['1 4 9 16 25']])
check('fizzbuzz', runs('RUN_FIZZBUZZ', './fizzbuzz'), [['1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz']])
check('scope error', has('RUN_ERROR_SCOPE', "error: 'i' was not declared in this scope"), True)
check('pick', runs('RUN_PICK', './pick'), [['Pick 1, 2 or 3: 7', 'Pick 1, 2 or 3: 0', 'Pick 1, 2 or 3: 2', 'You picked 2.']])
check('scores', runs('RUN_SCORES', './scores'), [['total 311, average 77.75']])
check('scores: running totals', [sum([72, 85, 90, 64][:k]) for k in range(1, 5)], [72, 157, 247, 311])
check('total', runs('RUN_TOTAL', 'echo 4 8 15 16 23 42 | ./total'), [['6 numbers, total 108']])

# ── S09–S10 ──
check('jumps', runs('RUN_JUMPS', './jumps'), [['first multiple of 7: 56', '2 4 6 8 10']])
TABLE = runs('RUN_TABLE', './table')[0]
check('table', TABLE, ['   1   2   3   4   5', '   2   4   6   8  10', '   3   6   9  12  15', '   4   8  12  16  20', '   5  10  15  20  25'])

# ── S11 ──
check('off by one: six stars', runs('RUN_OFFBYONE', './offbyone'), [['* * * * * *']])
check('semicolon', runs('RUN_SEMICOLON', './semicolon'), [['i is 3']])
check('semicolon: g++ warns', has('RUN_SEMICOLON', "warning: this 'for' clause does not guard... [-Wmisleading-indentation]"), True)
check('semicolon: clang++ warns', has('RUN_SEMICOLON', 'warning: for loop has empty body [-Wempty-body]'), True)


# ── S13: under the hood ──
def asm_funcs(name):
    """objdump's functions → {name: [instructions]}."""
    funcs, cur = {}, None
    for l in lines(name):
        m = re.match(r'^<(.+)>:$', l)
        if m:
            cur = funcs.setdefault(m.group(1), [])
        elif cur is not None and l.startswith(' ') and l.strip():
            cur.append(re.sub(r'\s+', ' ', l.strip()))
    return funcs


SUM_TO_O0 = asm_funcs('output_sum_to_O0.txt')['sum_to(int)']
SUM_TO_CLANG_O2 = asm_funcs('output_sum_to_clang_O2.txt')['sum_to(int)']
check('O0: fifteen instructions', len(SUM_TO_O0), 15)
check('O0: a compare and a jump back', SUM_TO_O0[10:12], ['cmp eax,DWORD PTR [rbp-0x14]', 'jle <sum_to(int)+0x17>'])
check('clang -O2: eleven instructions', len(SUM_TO_CLANG_O2), 11)
check('clang -O2: no jump back (only the n <= 0 test)', [i for i in SUM_TO_CLANG_O2 if i.startswith('j')], ['jle <sum_to(int)+0x17>'])
check('clang -O2: imul and shr', [i.split()[0] for i in SUM_TO_CLANG_O2[4:6]], ['imul', 'shr'])
# clang's code: (n-1)(n-2)/2 + 2n - 1, which is n(n+1)/2
check('clang -O2: the formula', all((n - 1) * (n - 2) // 2 + 2 * n - 1 == n * (n + 1) // 2 for n in range(1, 2000)), True)

# ── S14 ──
check('older', runs('RUN_OLDER', './older'), [['1 2 3 4', '1 2 3 4']])

# ── S15–S17: problem time ──
check('digits', runs('RUN_DIGITS', './digits'), [['1234', '10'], ['9045', '18'], ['-1234', '-10']])
check('digits fixed', runs('RUN_DIGITS_FIXED', './digits'), [['-1234', '10']])
check('prime', runs('RUN_PRIME', './prime'), [['97', '97 is prime'], ['91', '91 is not prime'], ['2', '2 is prime'], ['1', '1 is not prime']])
check('91 = 7 x 13', 7 * 13, 91)
spd = outputs(ses['RUN_PRIME_SPEED'])
check('speed: both say prime', [o[0] for c, o in spd if c.startswith('time ')], ['1000000007 is prime', '1000000007 is prime'])
prime_runs = {}
for l in lines('output_prime_runs.txt'):
    name, sec = l.split()
    prime_runs.setdefault(name, []).append(float(sec))
check('five runs each', sorted((k, len(v)) for k, v in prime_runs.items()), [('prime', 5), ('prime_slow', 5)])
PRIME_SPEED = {k: statistics.median(v) for k, v in prime_runs.items()}
check_range('prime_slow: "about two and a half seconds"', PRIME_SPEED['prime_slow'], 2.2, 2.8)
check_range('prime: "about a thousandth of a second"', PRIME_SPEED['prime'], 0.0005, 0.002)
N = 1_000_000_007
TRIES = {'prime_slow': N - 2, 'prime': math.isqrt(N) - 1}
check('tries: "about a billion" and "about thirty-one thousand"', TRIES, {'prime_slow': 1_000_000_005, 'prime': 31_621})
check('triangle', runs('RUN_TRIANGLE', './triangle'), [['4', '*', '**', '***', '****']])
check('pyramid', runs('RUN_PYRAMID', './pyramid'), [['4', '   *', '  ***', ' *****', '*******']])

# ── S18–S19: interview corner ──
COUNT = runs('RUN_COUNT', './count')[0]
check('count', COUNT, ['n = 1000: 500500', 'n = 2000: 2001000', 'n = 4000: 8002000'])
check('n(n+1)/2', [n * (n + 1) // 2 for n in (1000, 2000, 4000)], [500500, 2001000, 8002000])
check_range('doubling n: "about four times"', 2001000 / 500500, 3.99, 4.0)

# ── The Short ──
check('short countdown', run_outputs('output_short_countdown.txt', './go | head -n 8', ()),
      [['3', '2', '1', '0', '4294967295', '4294967294', '4294967293', '4294967292']])
check('short fixed', run_outputs('output_short_fixed.txt', './go', ()), [['3', '2', '1', '0', 'Liftoff!']])
check('short warns', has('RUN_SHORT_WARN', '[-Wtype-limits]'), True)
check('COUNTDOWN_CPP fits the Short card (43 characters at 36 px, 1000 px wide)', max(len(l) for l in src['COUNTDOWN_CPP']), 43)
check('COUNTDOWN_FIXED_CPP fits the Short (40 characters)', max(len(l) for l in src['COUNTDOWN_FIXED_CPP']) <= 40, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp05-loops/code/make_cpp05_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (f, t) in SESSIONS.items():
    note = ' Rows with `input` were typed at the keyboard from that column on.' if t else ''
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).{note}'))
parts += [
    ts('TABLE', TABLE, "table.cpp's five rows (output_table.txt)."),
    ts('SUM_TO_O0', SUM_TO_O0, 'sum_to(int) at -O0 with g++ (output_sum_to_O0.txt): 15 instructions; the loop is the cmp and the jle back to +0x17.'),
    ts('SUM_TO_CLANG_O2', SUM_TO_CLANG_O2, 'sum_to(int) at -O2 with clang++ (output_sum_to_clang_O2.txt): 11 instructions, no loop: (n-1)(n-2)/2 + 2n - 1 = n(n+1)/2.'),
    ts('PRIME_SPEED', {k: round(v, 3) for k, v in PRIME_SPEED.items()}, 'Median of five timed runs each on 1000000007, in seconds (output_prime_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('PRIME_RUNS', prime_runs, 'Every timed run, in seconds (output_prime_runs.txt).'),
    ts('PRIME_TRIES', TRIES, 'How many divisors each version tries for 1000000007 (a prime): d from 2 to n - 1, and d from 2 while d * d <= n.'),
    ts('COUNT', COUNT, "count.cpp's output (output_count.txt)."),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
