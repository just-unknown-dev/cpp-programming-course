#!/usr/bin/env python3
"""CPP03: turn this folder's sources and saved runs into remotion/src/episodes/cpp03/cpp03Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `speed/run_speed.sh` changes a saved output:

    python make_cpp03_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp03' / 'cpp03Data.ts'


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
    'SCORE_CPP': 'score.cpp',
    'SCORE_FIXED_CPP': 'score_fixed.cpp',
    'CASTS_CPP': 'casts.cpp',
    'ARITH_CPP': 'arith.cpp',
    'NEGATIVE_CPP': 'negative.cpp',
    'DIVZERO_CPP': 'divzero.cpp',
    'PRECEDENCE_CPP': 'precedence.cpp',
    'COMPOUND_CPP': 'compound.cpp',
    'INCR_CPP': 'incr.cpp',
    'UNSEQUENCED_CPP': 'unsequenced.cpp',
    'FORMATS_CPP': 'formats.cpp',
    'RECEIPT_CPP': 'receipt.cpp',
    'GREET_CPP': 'greet.cpp',
    'GETLINE_TRAP_CPP': 'getline_trap.cpp',
    'GETLINE_CPP': 'getline.cpp',
    'OLDER_CPP': 'older.cpp',
    'HMS_FIRST_CPP': 'hms_first.cpp',
    'HMS_CPP': 'hms.cpp',
    'PARITY_CPP': 'parity.cpp',
    'PARITY_BUG_CPP': 'parity_bug.cpp',
    'INCR_ASM_CPP': 'incr_asm.cpp',
    'SUM_CPP': 'speed/sum.cpp',
    'SUM_FAST_CPP': 'speed/sum_fast.cpp',
    'LINES_ENDL_CPP': 'speed/lines_endl.cpp',
    'LINES_NEWLINE_CPP': 'speed/lines_newline.cpp',
}

# name -> (file, the lines typed at the keyboard, in order; see run.sh)
SESSIONS = {
    'RUN_SCORE': ('output_score.txt', ()),
    'RUN_SCORE_FIXED': ('output_score_fixed.txt', ()),
    'RUN_CASTS': ('output_casts.txt', ()),
    'RUN_ARITH': ('output_arith.txt', ()),
    'RUN_NEGATIVE': ('output_negative.txt', ()),
    'RUN_DIVZERO': ('output_divzero.txt', ('4', '0')),
    'RUN_PRECEDENCE': ('output_precedence.txt', ()),
    'RUN_COMPOUND': ('output_compound.txt', ()),
    'RUN_INCR': ('output_incr.txt', ()),
    'RUN_UNSEQUENCED': ('output_unsequenced.txt', ()),
    'RUN_FORMATS': ('output_formats.txt', ()),
    'RUN_RECEIPT': ('output_receipt.txt', ()),
    'RUN_GREET': ('output_greet.txt', ('21', 'Ada Lovelace', 'twenty')),
    'RUN_GETLINE_TRAP': ('output_getline_trap.txt', ('21',)),
    'RUN_GETLINE': ('output_getline.txt', ('21', 'Ada Lovelace')),
    'RUN_OLDER': ('output_older.txt', ()),
    'RUN_HMS_FIRST': ('output_hms_first.txt', ('3725',)),
    'RUN_HMS': ('output_hms.txt', ('3725', '86399')),
    'RUN_PARITY': ('output_parity.txt', ()),
    'RUN_PARITY_BUG': ('output_parity_bug.txt', ()),
    'RUN_INCR_ASM_O2': ('output_incr_asm_O2.txt', ()),
    'RUN_INCR_ASM_O0': ('output_incr_asm_O0.txt', ()),
    'RUN_SPEED': ('output_speed.txt', ()),
    'RUN_SHORT_SCORE': ('output_short_score.txt', ()),
    'RUN_SHORT_FIXED': ('output_short_fixed.txt', ()),
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f, t) for k, (f, t) in SESSIONS.items()}


def out1(key, command):
    """The output lines of the last `command` in a session."""
    f, t = SESSIONS[key]
    return run_outputs(f, command, t)[-1]


# ── S01 / S05: the score ──
check('score', out1('RUN_SCORE', './score'), ['You scored 0%'])
check('score fixed', out1('RUN_SCORE_FIXED', './score_fixed'), ['You scored 90%'])
check('45 / 50 in ints', 45 // 50, 0)
check('casts', out1('RUN_CASTS', './casts'), ['3', '-3', '66', 'B'])

# ── S03–S04: arithmetic ──
check('arith', out1('RUN_ARITH', './arith'), ['22 12 85', '3 2', '2', '3.4'])
check('negative', out1('RUN_NEGATIVE', './negative'), ['-3 -2', '-3 2'])
check('divzero', run_outputs('output_divzero.txt', './divzero', ('4', '0')),
      [['How many people? 4', 'Each slice: 3'], ['How many people? 0', 'Floating point exception (core dumped)']])

# ── S06–S08 ──
check('precedence', out1('RUN_PRECEDENCE', './precedence'), ['14', '20', '50', '3'])
COMPOUND = [int(l.split('->')[1]) for l in out1('RUN_COMPOUND', './compound')]
check('compound', COMPOUND, [15, 30, 24, 6, 2])
check('incr', out1('RUN_INCR', './incr'), ['a = 5, i = 6', 'b = 6, j = 6'])
uns = outputs(ses['RUN_UNSEQUENCED'])
check('unsequenced prints', [o for c, o in uns if c == './unsequenced'], [['12'], ['12']])
check('g++ warns', any('[-Wsequence-point]' in l for c, o in uns for l in o), True)
check('clang++ warns', any('[-Wunsequenced]' in l for c, o in uns for l in o), True)

# ── S09: output ──
check('formats', out1('RUN_FORMATS', './formats'), ['3.14159265', '3.14', '[    42]', '[42    ]', '[  42  ]', '[000042]', 'ff 101'])
RECEIPT = out1('RUN_RECEIPT', './receipt')
check('receipt', RECEIPT, ['Coffee     3.50', 'Bagel      2.25', 'Total      5.75'])
check('receipt: the decimal points line up', len({l.index('.') for l in RECEIPT}), 1)

# ── S10–S11: input ──
greet = run_outputs('output_greet.txt', './greet', ('21', 'Ada Lovelace', 'twenty'))
check('greet', greet, [['Age? 21', 'Name? Ada Lovelace', "Hi Ada! Next year you'll be 22."],
                       ['Age? twenty', "Name? Hi ! Next year you'll be 1."]])
check('getline trap', out1('RUN_GETLINE_TRAP', './getline_trap'), ['Age? 21', "Name? Hi ! Next year you'll be 22."])
check('getline', out1('RUN_GETLINE', './getline'), ['Age? 21', 'Name? Ada Lovelace', "Hi Ada Lovelace! Next year you'll be 22."])

# ── S12: fast I/O (medians of five runs; the narration rounds them) ──
runs = {}
for l in lines('output_speed_runs.txt'):
    name, sec = l.split()
    runs.setdefault(name, []).append(float(sec))
check('five runs each', sorted((k, len(v)) for k, v in runs.items()),
      [('lines_endl', 5), ('lines_newline', 5), ('sum', 5), ('sum_fast', 5)])
SPEED = {k: statistics.median(v) for k, v in runs.items()}
check_range('sum: "almost a second"', SPEED['sum'], 0.75, 1.0)
check_range('sum_fast: "about a fifth of a second"', SPEED['sum_fast'], 0.15, 0.25)
check_range('sum: "more than four times faster"', SPEED['sum'] / SPEED['sum_fast'], 4.0, 5.0)
check_range('endl: "half a second"', SPEED['lines_endl'], 0.4, 0.6)
check_range('newline: "four hundredths of a second"', SPEED['lines_newline'], 0.035, 0.05)
check_range('"about 12x faster"', SPEED['lines_endl'] / SPEED['lines_newline'], 10.5, 13.5)
SPEED_LINES = int(lines('output_speed_lines.txt')[0])
check('a million lines', SPEED_LINES, 1_000_000)
spd = outputs(ses['RUN_SPEED'])
check('sums', [o[0] for c, o in spd if c.startswith('time ./sum')], ['12500002500000', '12500002500000'])
check('the sum', 5_000_000 * 5_000_001 // 2, 12500002500000)

# ── S13 ──
check('older', out1('RUN_OLDER', './older'), ['3.50', '3.50', '3.50', '90'])

# ── S14–S15: problem time ──
check('hms first try', out1('RUN_HMS_FIRST', './hms_first'), ['3725', '01:62:05'])
check('hms', run_outputs('output_hms.txt', './hms', ('3725', '86399')), [['3725', '01:02:05'], ['86399', '23:59:59']])
check('3725 % 3600 / 60', 3725 % 3600 // 60, 2)
PARITY = out1('RUN_PARITY', './parity')
check('parity', PARITY[:4], ['1 -1', 'true false', 'true true', 'true true'])
check('-7 in bits', PARITY[4], format(-7 & 0xFFFFFFFF, 'b'))
check('parity bug', out1('RUN_PARITY_BUG', './parity_bug'), ['false'])
check('parity bug warns', any('[-Wparentheses]' in r['text'] for r in ses['RUN_PARITY_BUG']), True)


# ── S16–S17: i++ and ++i in machine code ──
def asm_funcs(name):
    """objdump's functions → {name: [instructions]}, without the alignment padding between functions."""
    funcs, cur = {}, None
    for l in lines(name):
        m = re.match(r'^<(.+)>:$', l)
        if m:
            cur = funcs.setdefault(m.group(1), [])
        elif cur is not None and l.startswith(' ') and l.strip():
            insn = re.sub(r'\s+', ' ', l.strip())
            if 'nop' in insn and insn != 'nop' or (insn == 'nop' and name.endswith('O2.txt')):
                continue  # padding (in -O2 code; -O0 keeps its own `nop` inside the function, before `pop`)
            cur.append(insn)
    return funcs


ASM_O2 = asm_funcs('output_incr_asm_O2.txt')
ASM_O0 = asm_funcs('output_incr_asm_O0.txt')
check('O2: same code', ASM_O2['post(int&)'], ASM_O2['pre(int&)'])
check('O2: one add', ASM_O2['pre(int&)'], ['add DWORD PTR [rdi],0x1', 'ret'])
check('O0: same code', ASM_O0['post(int&)'], ASM_O0['pre(int&)'])
check('O0: eleven instructions', len(ASM_O0['pre(int&)']), 11)

# ── The Short ──
check('short score', out1('RUN_SHORT_SCORE', './score'), ['You scored 0%'])
check('short fixed', out1('RUN_SHORT_FIXED', './fixed'), ['You scored 90%'])
for k in ('SCORE_CPP', 'SCORE_FIXED_CPP'):
    check(f'{k} fits the Short (40 characters)', max(len(l) for l in src[k]) <= 40, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp03-operators-input-and-output/code/make_cpp03_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (f, t) in SESSIONS.items():
    note = ' Rows with `input` were typed at the keyboard from that column on.' if t else ''
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).{note}'))
parts += [
    ts('COMPOUND', COMPOUND, "x's value after each line of compound.cpp (output_compound.txt), starting from 10."),
    ts('RECEIPT', RECEIPT, "receipt.cpp's three rows (output_receipt.txt)."),
    ts('PARITY', PARITY, "parity.cpp's output (output_parity.txt): a % 2 and b % 2 for 7 and -7, the three tests, then -7's 32 bits."),
    ts('SPEED', {k: round(v, 3) for k, v in SPEED.items()}, 'Median of five timed runs each, in seconds (output_speed_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop). sum = std::cin as is, sum_fast = with the two lines; lines_* = a million lines with std::endl or a newline.'),
    ts('SPEED_RUNS', runs, 'Every timed run, in seconds (output_speed_runs.txt).'),
    ts('SPEED_LINES', SPEED_LINES, 'Lines the output programs wrote (output_speed_lines.txt).'),
    ts('ASM_O2', ASM_O2, "post(int&) and pre(int&) at -O2 (output_incr_asm_O2.txt), each function's instructions; the alignment padding after post is left out."),
    ts('ASM_O0', ASM_O0, 'The same two functions at -O0 (output_incr_asm_O0.txt): identical, 11 instructions each.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
