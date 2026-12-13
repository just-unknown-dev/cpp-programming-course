#!/usr/bin/env python3
"""CPP02: turn this folder's sources and saved runs into remotion/src/episodes/cpp02/cpp02Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp02_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp02' / 'cpp02Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def raw_lines(name):
    """A file's lines exactly as saved (tabs kept), for parsing."""
    return (HERE / name).read_text(encoding='utf-8').rstrip('\n').split('\n')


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


def run_output(name, command):
    """The output lines of the last `command` in a session."""
    return [o for c, o in outputs(session(name)) if c == command][-1]


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


SOURCES = {
    'VARIABLES_CPP': 'variables.cpp',
    'SIZES_CPP': 'sizes.cpp',
    'LIMITS_CPP': 'limits.cpp',
    'CHAR_DOUBLE_CPP': 'char_double.cpp',
    'MEMORY_CPP': 'memory.cpp',
    'PEEK_GDB': 'peek.gdb',
    'TRUNCATE_CPP': 'truncate.cpp',
    'NARROWING_CPP': 'errors/narrowing.cpp',
    'UNINITIALIZED_CPP': 'errors/uninitialized.cpp',
    'AUTO_CPP': 'auto.cpp',
    'CONSTANTS_CPP': 'constants.cpp',
    'CONST_ASSIGN_CPP': 'errors/const_assign.cpp',
    'CONSTEXPR_RUNTIME_CPP': 'errors/constexpr_runtime.cpp',
    'OVERFLOW_CPP': 'overflow.cpp',
    'BITS_CPP': 'bits.cpp',
    'UB_CPP': 'ub.cpp',
    'WIDER_CPP': 'wider.cpp',
    'OLDER_CPP': 'older.cpp',
    'SWAP_WRONG_CPP': 'swap_wrong.cpp',
    'SWAP_CPP': 'swap.cpp',
    'MIDPOINT_CPP': 'midpoint.cpp',
    'FIXED_WIDTH_CPP': 'fixed_width.cpp',
}

SESSIONS = {
    'RUN_VARIABLES': 'output_variables.txt',
    'RUN_SIZES': 'output_sizes.txt',
    'RUN_SIZES_CLANG': 'output_sizes_clang.txt',
    'RUN_LIMITS': 'output_limits.txt',
    'RUN_CHAR_DOUBLE': 'output_char_double.txt',
    'RUN_MEMORY': 'output_memory.txt',
    'RUN_MEMORY_GDB': 'output_memory_gdb.txt',
    'RUN_TRUNCATE': 'output_truncate.txt',
    'RUN_ERROR_NARROWING': 'output_error_narrowing.txt',
    'RUN_ERROR_UNINITIALIZED': 'output_error_uninitialized.txt',
    'RUN_AUTO': 'output_auto.txt',
    'RUN_CONSTANTS': 'output_constants.txt',
    'RUN_CONSTANTS_MACHINE_CODE': 'output_constants_machine_code.txt',
    'RUN_ERROR_CONST_ASSIGN': 'output_error_const_assign.txt',
    'RUN_ERROR_CONSTEXPR_RUNTIME': 'output_error_constexpr_runtime.txt',
    'RUN_OVERFLOW': 'output_overflow.txt',
    'RUN_BITS': 'output_bits.txt',
    'RUN_UB': 'output_ub.txt',
    'RUN_UB_CLANG': 'output_ub_clang.txt',
    'RUN_UBSAN': 'output_ubsan.txt',
    'RUN_WIDER': 'output_wider.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_SWAP_WRONG': 'output_swap_wrong.txt',
    'RUN_SWAP': 'output_swap.txt',
    'RUN_MIDPOINT': 'output_midpoint.txt',
    'RUN_MIDPOINT_UBSAN': 'output_midpoint_ubsan.txt',
    'RUN_FIXED_WIDTH': 'output_fixed_width.txt',
    'RUN_SHORT_OVERFLOW': 'output_short_overflow.txt',
    'RUN_SHORT_UB': 'output_short_ub.txt',
    'RUN_SHORT_UBSAN': 'output_short_ubsan.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}

# ── S04 ──
check('variables', run_output('output_variables.txt', './variables'), ['21 9.99 A true 8000000000'])

# ── S05: sizes, both compilers ──
SIZES = []
for l in run_output('output_sizes.txt', './sizes'):
    m = re.match(r'^(.+?)\s+(\d+)$', l)
    SIZES.append({'type': m.group(1), 'bytes': int(m.group(2))})
check('sizes', [(s['type'], s['bytes']) for s in SIZES],
      [('char', 1), ('bool', 1), ('short', 2), ('int', 4), ('long', 8), ('long long', 8), ('float', 4), ('double', 8)])
check('sizes (clang)', run_output('output_sizes_clang.txt', './sizes-clang'), run_output('output_sizes.txt', './sizes'))

# ── S06–S07: addresses (two runs) and gdb's bytes ──
def mem_run(out):
    res = {}
    for l in out:
        m = re.match(r'^(\w+)\s+(0x[0-9a-f]+)\s+size (\d+)$', l)
        res[m.group(1)] = {'addr': m.group(2), 'size': int(m.group(3))}
    return res


mem_outs = [o for c, o in outputs(session('output_memory.txt')) if c == './memory']
MEMORY_RUNS = [mem_run(o) for o in mem_outs]
check('memory runs', len(MEMORY_RUNS), 2)
for run in MEMORY_RUNS:
    age, price, grade = (int(run[k]['addr'], 16) for k in ('age', 'price', 'grade'))
    check('padding between price and age', age - (price + 8), 4)
    check('grade right below price', price - grade, 1)
check('addresses change', MEMORY_RUNS[0]['age']['addr'] != MEMORY_RUNS[1]['age']['addr'], True)

GDB = {}
for l, var in zip([l for l in raw_lines('output_memory_gdb.txt') if re.match(r'^0x[0-9a-f]+:\t', l)], ('age', 'price', 'grade')):
    addr, *cells = l.split('\t')
    GDB[var] = {'addr': addr.rstrip(':'), 'bytes': [c[2:] for c in cells]}
check('gdb age bytes', GDB['age']['bytes'], ['15', '00', '00', '00'])
check('gdb price bytes', GDB['price']['bytes'], ['7b', '14', 'ae', '47', 'e1', 'fa', '23', '40'])
check('gdb grade byte', GDB['grade']['bytes'], ['41'])
check('gdb padding', int(GDB['age']['addr'], 16) - (int(GDB['price']['addr'], 16) + 8), 4)

# ── S08 ──
LIMITS = run_output('output_limits.txt', './limits')
check('limits', LIMITS, ['2147483647', '-2147483648', '9223372036854775807', '4294967295'])
check('char and double', run_output('output_char_double.txt', './char_double'), ['A 65 66', '0.30000000000000004'])

# ── S09–S11 ──
check('truncate', run_output('output_truncate.txt', './truncate'), ['3'])
check('auto', run_output('output_auto.txt', './auto'), ['4 8 8 1 1'])
check('constants', run_output('output_constants.txt', './constants'), ['100 86400'])
CONST_ROWS = []
for l in lines('output_constants_machine_code.txt'):
    m = re.match(r'^\s+((?:[0-9a-f]{2} )+)\s*(mov\s+DWORD PTR \[rbp-0x[0-9a-f]+\],0x[0-9a-f]+)$', l)
    if m:
        CONST_ROWS.append({'bytes': m.group(1).split(), 'asm': m.group(2)})
check('constants machine code', [r['asm'].split(',')[-1] for r in CONST_ROWS], ['0x64', '0x15180'])
check('0x15180', int('15180', 16), 24 * 60 * 60)

# ── S12–S13 ──
BITS = [l.split(' ') for l in run_output('output_bits.txt', './bits')[:2]]
check('bits', BITS, [['0' + '1' * 31, '2147483647'], ['1' + '0' * 31, '-2147483648']])
check('unsigned wraps', run_output('output_bits.txt', './bits')[2], '0')
check('overflow', run_output('output_overflow.txt', './overflow'), ['-2147483648'])
UB = {'clang': [o[0] for c, o in outputs(session('output_ub_clang.txt')) if c == './ub'],
      'gcc': [o[0] for c, o in outputs(session('output_ub.txt')) if c == './ub']}
check('ub', UB, {'clang': ['false', 'true'], 'gcc': ['true', 'true']})
UBSAN = run_output('output_ubsan.txt', './overflow')
check('ubsan', UBSAN, ["overflow.cpp:5:19: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'", '-2147483648'])
check('wider', run_output('output_wider.txt', './wider'), ['2147483648'])
check('older', run_output('output_older.txt', './older'), ['86400 5 5 5'])

# ── S15–S18 ──
check('swap wrong', run_output('output_swap_wrong.txt', './swap_wrong'), ['a = 7, b = 7'])
check('swap', run_output('output_swap.txt', './swap'), ['a = 7, b = 3', 'a = 3, b = 7'])
MIDPOINT = run_output('output_midpoint.txt', './midpoint')
check('midpoint', MIDPOINT, ['-97483648', '2050000000', '2050000000'])
check('midpoint math', (2_000_000_000 + 2_100_000_000 - 2**32) // 2, -97483648)
check('midpoint ubsan', run_output('output_midpoint_ubsan.txt', './midpoint')[0],
      "midpoint.cpp:6:29: runtime error: signed integer overflow: 2000000000 + 2100000000 cannot be represented in type 'int'")
check('fixed width', run_output('output_fixed_width.txt', './fixed_width'), ['int32_t 4', 'int64_t 8', 'uint8_t 1'])

# ── The Short ──
check('short overflow', run_output('output_short_overflow.txt', './overflow'), ['-2147483648'])
check('short ub', [o[0] for c, o in outputs(session('output_short_ub.txt')) if c == './ub'], ['false', 'true'])

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp02-variables-types-and-sizeof/code/make_cpp02_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler, gdb and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = a command continued after a backslash, out = output).'))
parts += [
    ts('SIZES', SIZES, 'sizeof of each type in bytes (output_sizes.txt; output_sizes_clang.txt is identical).'),
    ts('MEMORY_RUNS', MEMORY_RUNS, "memory.cpp's two runs (output_memory.txt): each variable's address and size. The addresses change every run; the gaps don't (price + 8 + 4 unused bytes = age, grade = price - 1)."),
    ts('GDB', GDB, "gdb's x/ output (output_memory_gdb.txt): each variable's address and its bytes in memory order (lowest address first)."),
    ts('LIMITS', LIMITS, 'output_limits.txt: int max, int min, long long max, unsigned int max.'),
    ts('CONST_ROWS', CONST_ROWS, "The two stores in constants' main (output_constants_machine_code.txt): 0x64 = 100 and 0x15180 = 86,400."),
    ts('BITS', BITS, "bits.cpp's first two lines (output_bits.txt): 32 bits, then the value as an int; the third line (unsigned max + 1) is 0."),
    ts('UB', UB, 'ub.cpp at -O0 then -O2 (output_ub_clang.txt, output_ub.txt).'),
    ts('UBSAN', UBSAN, 'overflow.cpp built with -fsanitize=undefined (output_ubsan.txt).'),
    ts('MIDPOINT', MIDPOINT, 'midpoint.cpp: (low + high) / 2, low + (high - low) / 2, std::midpoint (output_midpoint.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
