#!/usr/bin/env python3
"""CPP06: turn this folder's sources and saved runs into remotion/src/episodes/cpp06/cpp06Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp06_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import math
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp06' / 'cpp06Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, or output."""
    return [{'kind': 'cmd', 'text': l[2:]} if l.startswith('$ ') else {'kind': 'out', 'text': l} for l in lines(name)]


def outputs(rows):
    """Output rows grouped by the command before them: [(command, [output lines])]."""
    res = []
    for r in rows:
        if r['kind'] == 'cmd':
            res.append([r['text'], []])
        else:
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
    'SWAP_CPP': 'swap.cpp',
    'SWAP_INSIDE_CPP': 'swap_inside.cpp',
    'SWAP_REF_CPP': 'swap_ref.cpp',
    'TIP_CPP': 'tip.cpp',
    'PRIMES_CPP': 'primes.cpp',
    'CARD_CPP': 'card.cpp',
    'SCOPE_CPP': 'errors/scope.cpp',
    'FITS_COPY_CPP': 'fits_copy.cpp',
    'FITS_REF_CPP': 'fits_ref.cpp',
    'ORDER_CPP': 'errors/order.cpp',
    'ORDER_FIXED_CPP': 'order_fixed.cpp',
    'TIP_DEFAULT_CPP': 'tip_default.cpp',
    'SHOW_CPP': 'show.cpp',
    'AMBIGUOUS_CPP': 'errors/ambiguous.cpp',
    'AMBIGUOUS_FIXED_CPP': 'ambiguous_fixed.cpp',
    'DISCOUNT_CPP': 'discount.cpp',
    'DISCOUNT_FIXED_CPP': 'discount_fixed.cpp',
    'CALL_CPP': 'call.cpp',
    'FACTORIAL_CPP': 'factorial.cpp',
    'DIVE_CPP': 'dive.cpp',
    'OLDER_CPP': 'older.cpp',
    'GCD_SLOW_CPP': 'gcd_slow.cpp',
    'GCD_CPP': 'gcd.cpp',
    'POWER_SLOW_CPP': 'power_slow.cpp',
    'POWER_CPP': 'power.cpp',
    'CHANGE_CPP': 'change.cpp',
    'SHORT_SWAP_CPP': 'short/swap.cpp',
    'SHORT_SWAP_REF_CPP': 'short/swap_ref.cpp',
    'SHORT_SWAP_STD_CPP': 'short/swap_std.cpp',
}

SESSIONS = {
    'RUN_SWAP': 'output_swap.txt',
    'RUN_SWAP_CLANG': 'output_swap_clang.txt',
    'RUN_SWAP_INSIDE': 'output_swap_inside.txt',
    'RUN_SWAP_REF': 'output_swap_ref.txt',
    'RUN_TIP': 'output_tip.txt',
    'RUN_PRIMES': 'output_primes.txt',
    'RUN_CARD': 'output_card.txt',
    'RUN_ERROR_SCOPE': 'output_error_scope.txt',
    'RUN_FITS_SPEED': 'output_fits_speed.txt',
    'RUN_ERROR_ORDER': 'output_error_order.txt',
    'RUN_ORDER_FIXED': 'output_order_fixed.txt',
    'RUN_TIP_DEFAULT': 'output_tip_default.txt',
    'RUN_SHOW': 'output_show.txt',
    'RUN_ERROR_AMBIGUOUS': 'output_error_ambiguous.txt',
    'RUN_AMBIGUOUS_FIXED': 'output_ambiguous_fixed.txt',
    'RUN_DISCOUNT': 'output_discount.txt',
    'RUN_DISCOUNT_CLANG': 'output_discount_clang.txt',
    'RUN_DISCOUNT_FIXED': 'output_discount_fixed.txt',
    'RUN_CALL_O0': 'output_call_O0.txt',
    'RUN_CALL_O2': 'output_call_O2.txt',
    'RUN_FACTORIAL': 'output_factorial.txt',
    'RUN_FACTORIAL_GDB': 'output_factorial_gdb.txt',
    'RUN_DIVE': 'output_dive.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_GCD': 'output_gcd.txt',
    'RUN_POWER': 'output_power.txt',
    'RUN_CHANGE': 'output_change.txt',
    'RUN_SHORT_SWAP': 'output_short_swap.txt',
    'RUN_SHORT_REF': 'output_short_ref.txt',
    'RUN_SHORT_STD': 'output_short_std.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}


def run(key, command):
    """The output lines of the one `command` in a session."""
    found = [o for c, o in outputs(ses[key]) if c == command]
    if len(found) != 1:
        raise SystemExit(f'{key}: {command!r} is there {len(found)} times')
    return found[0]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def line(key, n, want):
    """The script names this line of this file."""
    check(f'{key} line {n}', src[key][n - 1].strip(), want)


CUT = {'kind': 'out', 'text': '…'}  # rows left out here, marked on screen


def split_build(key):
    """A session that builds with a warning, then runs: the build with its message, and the build and the run without
    it (whole rows dropped, marked with …)."""
    rows = ses[key]
    second = [i for i, r in enumerate(rows) if r['kind'] == 'cmd'][1]
    return rows[:second], [rows[0], CUT, *rows[second:]]


# ── S01, S06, S07: the swap ──
BEFORE, SWAPPED = 'before: a = 1, b = 2', 'after:  a = 2, b = 1'
check('swap swaps nothing', run('RUN_SWAP', './swap'), [BEFORE, 'after:  a = 1, b = 2'])
check('swap with clang++: the same', run('RUN_SWAP_CLANG', './swap'), [BEFORE, 'after:  a = 1, b = 2'])
check('swap: not one warning from two compilers, with -Wall -Wextra',
      [(c.split()[0], '-Wall -Wextra' in c, o) for c, o in (outputs(ses[k])[0] for k in ('RUN_SWAP', 'RUN_SWAP_CLANG'))],
      [('g++', True, []), ('clang++', True, [])])
check('swap_inside: swapped inside, not outside', run('RUN_SWAP_INSIDE', './swap_inside'),
      [BEFORE, 'inside: a = 2, b = 1', 'after:  a = 1, b = 2'])
check('swap_ref', run('RUN_SWAP_REF', './swap_ref'), [BEFORE, SWAPPED])
diff = [(a, b) for a, b in zip(src['SWAP_CPP'], src['SWAP_REF_CPP']) if a != b]
check('the fix is two characters', diff, [('void swap(int a, int b) {', 'void swap(int& a, int& b) {')])
line('SWAP_CPP', 10, 'int a = 1, b = 2;')
line('SWAP_CPP', 12, 'swap(a, b);')
line('SWAP_INSIDE_CPP', 11, 'int a = 1, b = 2;')
line('SWAP_INSIDE_CPP', 13, 'swap(a, b);')

# ── S03–S05 ──
check('tip: forty-six and six', run('RUN_TIP', './tip'), ['dinner: 46.00', 'coffee: 6.00'])
line('TIP_CPP', 9, 'double dinner = with_tip(40.0, 15.0);')
check('primes', run('RUN_PRIMES', './primes'), ['2 3 5 7 11 13 17 19 23 29'])
line('PRIMES_CPP', 4, 'if (n < 2) return false;')
line('PRIMES_CPP', 5, 'for (long long d = 2; d * d <= n; ++d) {')
line('PRIMES_CPP', 6, 'if (n % d == 0) return false;')
line('PRIMES_CPP', 8, 'return true;')
line('PRIMES_CPP', 13, 'if (is_prime(n)) std::print("{} ", n);')
check('card', run('RUN_CARD', './card'), ['+----------------+', '| Ada Lovelace   |', '+----------------+'])
line('CARD_CPP', 10, 'print_line(16);')
line('CARD_CPP', 12, 'print_line(16);')
check('scope error', has('RUN_ERROR_SCOPE', "error: 'dashes' was not declared in this scope"), True)
line('SCOPE_CPP', 10, 'std::println("{}", dashes);')

# ── S08: a copy or a reference ──
fits_runs = {}
for l in lines('output_fits_runs.txt'):
    name, sec = l.split()
    fits_runs.setdefault(name, []).append(float(sec))
check('five runs each', sorted((k, len(v)) for k, v in fits_runs.items()), [('fits_copy', 5), ('fits_ref', 5)])
FITS_SPEED = {k: statistics.median(v) for k, v in fits_runs.items()}
FITS_RATIO = FITS_SPEED['fits_copy'] / FITS_SPEED['fits_ref']
check_range('"more than a hundred times longer"', FITS_RATIO, 100, 250)
check('both say the same', [o[0] for c, o in outputs(ses['RUN_FITS_SPEED']) if c.startswith('time ')], ['0 of 1000 fit', '0 of 1000 fit'])
check('the only difference is the parameter', [(a, b) for a, b in zip(src['FITS_COPY_CPP'], src['FITS_REF_CPP']) if a != b],
      [('bool fits(std::string text) {', 'bool fits(const std::string& text) {')])
line('FITS_REF_CPP', 5, 'return text.size() <= 280;')
line('FITS_REF_CPP', 9, "std::string text(10'000'000, 'x');  // ten million x's")
line('FITS_REF_CPP', 11, 'for (int i = 0; i < 1000; ++i) {')

# ── S09–S11 ──
check('order error', has('RUN_ERROR_ORDER', "order.cpp:4:28: error: 'with_tip' was not declared in this scope"), True)
check('order fixed', run('RUN_ORDER_FIXED', './order'), ['46.00'])
line('ORDER_FIXED_CPP', 3, 'double with_tip(double bill, double percent);')
check('default arguments: forty-four, forty-six', run('RUN_TIP_DEFAULT', './tip_default'), ['44.00', '46.00'])
line('TIP_DEFAULT_CPP', 3, 'double with_tip(double bill, double percent = 10.0) {')
check('show', run('RUN_SHOW', './show'), ['int: 42', 'double: 2.5', 'text: hello'])
check('ambiguous call', has('RUN_ERROR_AMBIGUOUS', "error: call of overloaded 'show(long long int&)' is ambiguous"), True)
AMBIGUOUS_SHORT = [*ses['RUN_ERROR_AMBIGUOUS'][:6], CUT]
check('ambiguous: what the trimmed card keeps', AMBIGUOUS_SHORT[-2]['text'].strip(), '• there are 2 candidates')
check('ambiguous fixed', run('RUN_AMBIGUOUS_FIXED', './ambiguous'), ['long long: 8200000000'])
line('AMBIGUOUS_CPP', 12, 'show(people);')
line('AMBIGUOUS_FIXED_CPP', 9, 'void show(long long n) {')

# ── S12: a path with no return ──
check('discount with g++: a crash at age 30', run('RUN_DISCOUNT', './discount'), ['age 8: 50% off', 'Illegal instruction (core dumped)'])
check('discount with clang++ -O2: the senior discount at age 30', run('RUN_DISCOUNT_CLANG', './discount'), ['age 8: 50% off', 'age 30: 40% off'])
check('built with -O2', '-O2' in ses['RUN_DISCOUNT_CLANG'][0]['text'], True)
check('g++ warns', has('RUN_DISCOUNT', 'warning: control reaches end of non-void function [-Wreturn-type]'), True)
check('clang++ warns', has('RUN_DISCOUNT_CLANG', 'warning: non-void function does not return a value in all control paths [-Wreturn-type]'), True)
check('discount fixed', run('RUN_DISCOUNT_FIXED', './discount'), ['age 8: 50% off', 'age 30: 0% off'])
line('DISCOUNT_CPP', 4, 'if (age < 12) return 50;')
line('DISCOUNT_CPP', 5, 'if (age >= 65) return 40;')
line('DISCOUNT_FIXED_CPP', 6, 'return 0;')
DISCOUNT_WARN, DISCOUNT_RUN = split_build('RUN_DISCOUNT')
DISCOUNT_CLANG_WARN, DISCOUNT_CLANG_RUN = split_build('RUN_DISCOUNT_CLANG')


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


o0, o2 = asm_funcs('output_call_O0.txt'), asm_funcs('output_call_O2.txt')
ADD_O0, FIVE_O0, ADD_O2, FIVE_O2 = o0['add(int, int)'], o0['five()'], o2['add(int, int)'], o2['five()']
check('O0: two arguments in registers, then a call', FIVE_O0[2:5], ['mov esi,0x3', 'mov edi,0x2', 'call <add(int, int)>'])
check('O0: add leaves its answer in eax, and returns', (ADD_O0[-3], ADD_O0[-1]), ('add eax,edx', 'ret'))
check('O2: the call is gone, five is left', FIVE_O2, ['mov eax,0x5', 'ret'])
check('call: main returns five', [run('RUN_CALL_O0', 'echo $?'), run('RUN_CALL_O2', 'echo $?')], [['5'], ['5']])
line('CALL_CPP', 6, 'return add(2, 3);')

# ── S14–S15: recursion ──
check('factorial', run('RUN_FACTORIAL', './factorial'), ['5! = 120'])
FACTORIAL_BT = [r['text'] for r in ses['RUN_FACTORIAL_GDB'] if r['kind'] == 'out']
check('the debugger: five calls of factorial, top first, then main',
      [m[1] if (m := re.search(r'factorial \(n=(\d)\)', l)) else l.split(' in ')[1].split()[0] for l in FACTORIAL_BT],
      ['1', '2', '3', '4', '5', 'main'])
FACTORIAL_RETURNS = [math.factorial(n) for n in range(1, 6)]
check('unwinding: one, then two, six, twenty-four, a hundred and twenty', FACTORIAL_RETURNS, [1, 2, 6, 24, 120])
line('FACTORIAL_CPP', 4, 'if (n <= 1) return 1;')
line('FACTORIAL_CPP', 5, 'return n * factorial(n - 1);')
check('dive: past 150,000 calls, then a crash', run('RUN_DIVE', './dive'),
      ['call 50000', 'call 100000', 'call 150000', 'Segmentation fault (core dumped)'])
STACK_KB = int(run('RUN_DIVE', 'ulimit -s')[0])
check('the stack: eight megabytes', STACK_KB, 8 * 1024)
check('dive: g++ warns', has('RUN_DIVE', 'warning: infinite recursion detected [-Winfinite-recursion]'), True)
line('DIVE_CPP', 5, 'dive(depth + 1);')
dive_cmds = [i for i, r in enumerate(ses['RUN_DIVE']) if r['kind'] == 'cmd']
DIVE_WARN, DIVE_RUN = ses['RUN_DIVE'][:dive_cmds[1]], ses['RUN_DIVE'][dive_cmds[1]:dive_cmds[2]]

# ── S16 ──
check('older: pointers swap too', run('RUN_OLDER', './older'), ['a = 2, b = 1'])
line('OLDER_CPP', 11, 'swap(&a, &b);')


# ── S17–S18: problem time ──
def euclid(a, b):
    steps = []
    while b:
        steps.append([a, b, a % b])
        a, b = b, a % b
    return a, steps


BIG_A, BIG_B = 1_836_311_903, 1_134_903_170
check('gcd: one divisor at a time', run('RUN_GCD', './gcd_slow'), ['12 after 24 steps', '1 after 1134903169 steps'])
check('gcd: Euclid', run('RUN_GCD', './gcd'), ['12 after 2 steps', '1 after 44 steps'])
check('the pair is in the code', all(f"gcd(1'836'311'903, 1'134'903'170, steps)" in ' '.join(src[k]) for k in ('GCD_SLOW_CPP', 'GCD_CPP')), True)
check('"two numbers over a billion"', min(BIG_A, BIG_B) > 10**9, True)
fib = [1, 1]
while len(fib) < 46:
    fib.append(fib[-1] + fib[-2])
check('"picked to be hard for Euclid": two Fibonacci numbers in a row', fib[-1:-3:-1], [BIG_A, BIG_B])
g, EUCLID_STEPS = euclid(48, 36)
check('Euclid on 48 and 36: the floor, the strip', (g, EUCLID_STEPS), (12, [[48, 36, 12], [36, 12, 0]]))
check('counting down from 36 to 12', 36 - 12, 24)
check('Euclid on the big pair', (euclid(BIG_A, BIG_B)[0], len(euclid(BIG_A, BIG_B)[1])), (1, 44))
line('GCD_SLOW_CPP', 5, 'while (a % d != 0 || b % d != 0) {')
line('GCD_CPP', 4, 'if (b == 0) return a;')
line('GCD_CPP', 6, 'return gcd(b, a % b, steps);')
EXP = 1_000_000_000
check('power: the same digits, a billion and forty-three', [run('RUN_POWER', './power_slow'), run('RUN_POWER', './power')],
      [['376, 1000000000 multiplications'], ['376, 43 multiplications']])
check('power: Python agrees', pow(2, EXP, 1000), 376)
POWER_DIGITS = math.floor(EXP * math.log10(2)) + 1
check('"over three hundred million digits"', POWER_DIGITS, 301_029_996)
HALVINGS = [EXP]
while HALVINGS[-1]:
    HALVINGS.append(HALVINGS[-1] // 2)
check('thirty halvings to zero', len(HALVINGS) - 1, 30)
check('forty-three: a squaring per halving, one more for each odd power', 30 + sum(n % 2 for n in HALVINGS), 43)
line('POWER_SLOW_CPP', 6, 'result = result * base % 1000;')
line('POWER_CPP', 5, 'int half = power(base, exp / 2, count);')
line('POWER_CPP', 6, 'int result = half * half % 1000;')
line('POWER_CPP', 8, 'if (exp % 2 == 1) {')

# ── S19–S20: interview corner ──
check('change', run('RUN_CHANGE', './change'), ['1 20'])
line('CHANGE_CPP', 3, 'void change(int a, int& b) {')
line('CHANGE_CPP', 10, 'change(x, y);')

# ── The Short ──
check('short: swaps nothing', run('RUN_SHORT_SWAP', './go'), ['1 2'])
check('short: no warnings', [outputs(ses[k])[0][1] for k in ('RUN_SHORT_SWAP', 'RUN_SHORT_REF', 'RUN_SHORT_STD')], [[], [], []])
check('short: the fix, and std::swap', [run('RUN_SHORT_REF', './go'), run('RUN_SHORT_STD', './go')], [['2 1'], ['2 1']])
check('short: two characters', [(a, b) for a, b in zip(src['SHORT_SWAP_CPP'], src['SHORT_SWAP_REF_CPP']) if a != b],
      [('void swap(int a, int b) {', 'void swap(int& a, int& b) {')])
for k in ('SHORT_SWAP_CPP', 'SHORT_SWAP_REF_CPP', 'SHORT_SWAP_STD_CPP'):
    check(f'{k} fits the Short card (40 characters, 12 lines)', (max(map(len, src[k])) <= 40, len(src[k]) <= 12), (True, True))

# ── Everything fits its card ──
for k, v in src.items():
    check(f'{k} fits the code card (60 characters, 19 lines)', (max(map(len, v)) <= 60, len(v) <= 19), (True, True))

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp06-functions/code/make_cpp06_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
parts += [
    ts('AMBIGUOUS_SHORT', AMBIGUOUS_SHORT, 'S11: RUN_ERROR_AMBIGUOUS without the candidate list (whole rows dropped, marked with …).'),
    ts('DISCOUNT_WARN', DISCOUNT_WARN, "S12: g++'s build of discount.cpp with its warning (the first rows of RUN_DISCOUNT)."),
    ts('DISCOUNT_RUN', DISCOUNT_RUN, 'S12: RUN_DISCOUNT without the warning rows (dropped whole, marked with …): the build and the crash.'),
    ts('DISCOUNT_CLANG_WARN', DISCOUNT_CLANG_WARN, "S12: clang++ -O2's build of discount.cpp with its warning (the first rows of RUN_DISCOUNT_CLANG)."),
    ts('DISCOUNT_CLANG_RUN', DISCOUNT_CLANG_RUN, 'S12: RUN_DISCOUNT_CLANG without the warning rows (dropped whole, marked with …): the build and the wrong answer.'),
    ts('ADD_O0', ADD_O0, 'S13: add(int, int) at -O0 (output_call_O0.txt).'),
    ts('FIVE_O0', FIVE_O0, 'S13: five() at -O0: the arguments into esi and edi, then the call.'),
    ts('ADD_O2', ADD_O2, 'S13: add(int, int) at -O2 (output_call_O2.txt).'),
    ts('FIVE_O2', FIVE_O2, 'S13: five() at -O2: no call left, only the answer.'),
    ts('FACTORIAL_BT', FACTORIAL_BT, "S14: gdb's backtrace when n is 1 (output_factorial_gdb.txt): #0 is the top of the stack."),
    ts('FACTORIAL_RETURNS', FACTORIAL_RETURNS, 'S14: what factorial(1) to factorial(5) hand back as the frames pop.'),
    ts('DIVE_WARN', DIVE_WARN, 'S15: the build of dive.cpp with its warning (the first rows of RUN_DIVE).'),
    ts('DIVE_RUN', DIVE_RUN, 'S15: `$ ./dive` until the crash (RUN_DIVE).'),
    ts('STACK_KB', STACK_KB, "S15: `ulimit -s`, the stack's size in kilobytes: 8 MB."),
    ts('FITS_SPEED', {k: round(v, 3) for k, v in FITS_SPEED.items()}, 'S08: median of five timed runs each, in seconds (output_fits_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop): 1000 calls with 10,000,000 characters.'),
    ts('FITS_RUNS', fits_runs, 'S08: every timed run, in seconds (output_fits_runs.txt).'),
    ts('FITS_RATIO', round(FITS_RATIO), 'S08: how many times longer the copying version took (the medians).'),
    ts('EUCLID_STEPS', EUCLID_STEPS, "S17: gcd(48, 36)'s steps as [a, b, a % b]: the 36 square and the 12 strip, then three 12 squares and nothing left."),
    ts('GCD_BIG', [BIG_A, BIG_B], 'S17: the big pair in gcd.cpp and gcd_slow.cpp (two Fibonacci numbers in a row, the hardest kind for Euclid).'),
    ts('GCD_STEPS', {'slow': [24, 1_134_903_169], 'euclid': [2, 44]}, "S17: the counted steps, for 48 and 36 and for GCD_BIG (output_gcd.txt)."),
    ts('POWER_DIGITS', POWER_DIGITS, 'S18: how many digits 2 to the power of 1,000,000,000 has.'),
    ts('HALVINGS', HALVINGS, 'S18: the power, halved until it is 0: 30 halvings.'),
    ts('POWER_COUNT', {'slow': EXP, 'fast': 43}, 'S18: the counted multiplications (output_power.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
