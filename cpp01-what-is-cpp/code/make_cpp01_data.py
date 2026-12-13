#!/usr/bin/env python3
"""CPP01: turn this folder's sources and saved runs into remotion/src/episodes/cpp01/cpp01Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` (or `speed/run_speed.sh`) changes a saved output:

    python make_cpp01_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp01' / 'cpp01Data.ts'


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


def ls_sizes(rows):
    """{file name: bytes} from `ls -l` output rows."""
    sizes = {}
    for r in rows:
        m = re.match(r'^[-dlrwx]{10}\s+\d+\s+\S+\s+\S+\s+(\d+)\s+\w{3}\s+\d+\s+[\d:]+\s+(\S+)$', r['text'])
        if r['kind'] == 'out' and m:
            sizes[m.group(2)] = int(m.group(1))
    return sizes


def out_after(rows, command):
    """The output rows of one command in a session."""
    i = next(i for i, r in enumerate(rows) if r['kind'] == 'cmd' and r['text'] == command)
    res = []
    for r in rows[i + 1:]:
        if r['kind'] == 'cmd':
            break
        if r['kind'] == 'out':
            res.append(r['text'])
    return res


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


SOURCES = {
    'HELLO_CPP': 'hello.cpp',
    'HELLO_COUT_CPP': 'hello_cout.cpp',
    'EMPTY_CPP': 'empty.cpp',
    'PRINT_VS_PRINTLN_CPP': 'print_vs_println.cpp',
    'NAME_CARD_CPP': 'name_card.cpp',
    'EXIT_CODE_CPP': 'exit_code.cpp',
    'MISSING_SEMICOLON_CPP': 'errors/missing_semicolon.cpp',
    'MISSING_INCLUDE_CPP': 'errors/missing_include.cpp',
    'MISSPELLED_MAIN_CPP': 'errors/misspelled_main.cpp',
    'PRIMES_CPP': 'speed/primes.cpp',
    'PRIMES_PY': 'speed/primes.py',
}
SESSIONS = {
    'RUN_HELLO': 'output_hello.txt',
    'RUN_HELLO_CLANG': 'output_hello_clang.txt',
    'RUN_STAGES': 'output_stages.txt',
    'RUN_SIZES': 'output_sizes.txt',
    'RUN_HELLO_COUT': 'output_hello_cout.txt',
    'RUN_PRINT_VS_PRINTLN': 'output_print_vs_println.txt',
    'RUN_NAME_CARD': 'output_name_card.txt',
    'RUN_EXIT_CODE': 'output_exit_code.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_ERROR_MISSING_SEMICOLON': 'output_error_missing_semicolon.txt',
    'RUN_ERROR_MISSING_INCLUDE': 'output_error_missing_include.txt',
    'RUN_ERROR_MISSPELLED_MAIN': 'output_error_misspelled_main.txt',
    'RUN_ELF_MAGIC': 'output_elf_magic.txt',
    'RUN_MAIN_MACHINE_CODE': 'output_main_machine_code.txt',
    'RUN_SHORT': 'output_short.txt',
    'RUN_HEADERS': 'output_headers.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}

# ── the four stages (output_stages.txt)
st = ses['RUN_STAGES']
wc = {m.group(2): int(m.group(1)) for t in out_after(st, 'wc -l hello.ii hello.s') if (m := re.match(r'^\s*(\d+)\s+(\S+)$', t))}
size = ls_sizes(st)
STAGES = {
    'cppLines': check('hello.cpp lines', int(out_after(st, 'wc -l hello.cpp')[0].split()[0]), 5),
    'cppBytes': check('hello.cpp bytes', size['hello.cpp'], 68),
    'iiLines': check('hello.ii lines', wc['hello.ii'], 67225),
    'iiBytes': check('hello.ii bytes', size['hello.ii'], 1773953),
    'sLines': check('hello.s lines', wc['hello.s'], 40650),
    'sBytes': check('hello.s bytes', size['hello.s'], 1147127),
    'oBytes': check('hello.o bytes', size['hello.o'], 471104),
    'exeBytes': check('hello bytes', size['hello'], 246744),
    'iiNonBlank': int(out_after(st, 'g++ -std=c++23 -E -P hello.cpp | grep -c .')[0]),
    'clangLines': check('clang -E lines', int(out_after(st, 'clang++ -std=c++23 -stdlib=libc++ -E hello.cpp | wc -l')[0]), 44510),
    'fileLine': out_after(st, 'file hello')[0],
}

# ── executable sizes (output_sizes.txt)
sz = ls_sizes(ses['RUN_SIZES'])
SIZES = {
    'empty': check('empty bytes', sz['empty'], 15504),
    'helloCout': check('hello_cout bytes', sz['hello_cout'], 15856),
    'hello': check('hello bytes (sizes)', sz['hello'], 246744),
}

# ── the speed race (output_speed.txt)
sp = ses['RUN_SPEED']


def real_sec(command):
    t = next(x for x in out_after(sp, command) if x.startswith('real'))
    m = re.match(r'^real\s+(\d+)m([\d.]+)s$', t)
    return int(m.group(1)) * 60 + float(m.group(2))


SPEED = {
    'cppSec': check('C++ time', real_sec('time ./primes'), 0.245),
    'pySec': check('Python time', real_sec('time python3 speed/primes.py'), 12.646),
    'cppResult': out_after(sp, 'time ./primes')[0],
    'pyResult': out_after(sp, 'time python3 speed/primes.py')[0],
}
check('both find the same primes', SPEED['cppResult'], SPEED['pyResult'])
check('prime count', SPEED['cppResult'], '148933 primes below 2,000,000')
SPEED['ratio'] = round(SPEED['pySec'] / SPEED['cppSec'], 1)
check('ratio', SPEED['ratio'], 51.6)

# ── main's machine code (output_main_machine_code.txt): one row per objdump line; continuation rows hold bytes only
MAIN_ROWS, MAIN_INSNS = [], []
for t in out_after(ses['RUN_MAIN_MACHINE_CODE'], ses['RUN_MAIN_MACHINE_CODE'][0]['text']):
    if not t or t == '<main>:':
        continue
    m = re.match(r'^\s+((?:[0-9a-f]{2} )+)\s*(.*)$', t + ' ')
    if not m:
        raise SystemExit(f'machine code: cannot read {t!r}')
    byts, asm = m.group(1).split(), m.group(2).strip()
    MAIN_ROWS.append({'bytes': byts, 'asm': asm})
    if asm:
        MAIN_INSNS.append({'bytes': list(byts), 'asm': re.sub(r'\s+', ' ', asm, count=1)})
    else:
        MAIN_INSNS[-1]['bytes'] += byts
check('main instructions', len(MAIN_INSNS), 13)
check('main bytes', sum(len(i['bytes']) for i in MAIN_INSNS), 50)
check('the 0xd row', MAIN_INSNS[3]['asm'], 'mov QWORD PTR [rbp-0x10],0xd')
check('the return row', MAIN_INSNS[10]['asm'], 'mov eax,0x0')
check('Hello, world! has 13 characters', len('Hello, world!'), 0xd)

# ── ELF magic (output_elf_magic.txt)
magic = out_after(ses['RUN_ELF_MAGIC'], ses['RUN_ELF_MAGIC'][0]['text'])
ELF = {'hex': magic[0].split(), 'chars': magic[1].split()}
check('ELF magic', ELF['hex'], ['7f', '45', '4c', '46'])

# ── the Short (output_short.txt, output_headers.txt, output_header_tree.txt)
sh = ses['RUN_SHORT']
SHORT = {
    'cppLines': int(out_after(sh, 'wc -l hello.cpp')[0].split()[0]),
    'gccLines': check('Short g++ -E lines', int(out_after(sh, 'g++ -std=c++23 -E hello.cpp | wc -l')[0]), 67225),
    'clangLines': check('Short clang -E lines', int([r for r in sh if r['kind'] == 'out'][-1]['text']), 44510),
    'headers': check('header files', int(out_after(ses['RUN_HEADERS'], ses['RUN_HEADERS'][0]['text'])[0]), 235),
}
tree = [l for l in lines('output_header_tree.txt')[1:]]
HEADER_TREE = []
for t in tree:
    m = re.match(r'^(\.+) (\S+)$', t)
    HEADER_TREE.append({'depth': len(m.group(1)), 'path': m.group(2)})


def short_name(p):
    for pre in ('/usr/local/include/c++/16.2.0/x86_64-linux-gnu/', '/usr/local/include/c++/16.2.0/', '/usr/include/x86_64-linux-gnu/', '/usr/include/'):
        if p.startswith(pre):
            return p[len(pre):]
    return p


seen, HEADER_NAMES = set(), []
for h in HEADER_TREE:
    if h['path'] not in seen:
        seen.add(h['path'])
        HEADER_NAMES.append(short_name(h['path']))
check('unique headers in the tree', len(HEADER_NAMES), SHORT['headers'])

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp01-what-is-cpp/code/make_cpp01_data.py from the saved runs in that\n'
    '// folder (series image justknown/cpp-course:1). Do not edit by hand: re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = a command continued after a backslash, out = output).'))
parts += [
    ts('STAGES', STAGES, 'The four build stages (output_stages.txt): line counts and sizes in bytes.'),
    ts('SIZES', SIZES, 'Executable sizes in bytes (output_sizes.txt).'),
    ts('SPEED', SPEED, 'The speed race (output_speed.txt): `real` times in seconds, the printed results, Python ÷ C++.'),
    ts('MAIN_ROWS', MAIN_ROWS, "main's machine code as objdump printed it (output_main_machine_code.txt): a row with no asm holds the previous instruction's last bytes."),
    ts('MAIN_INSNS', MAIN_INSNS, "main's 13 instructions with all their bytes (50 in all); [3] stores 0xd = 13, [10] is the return value 0."),
    ts('ELF', ELF, "The executable's first four bytes (output_elf_magic.txt): hex and od's characters."),
    ts('SHORT', SHORT, "The Short's numbers (output_short.txt, output_headers.txt)."),
    ts('HEADER_NAMES', HEADER_NAMES, 'Every header file `#include <print>` opens, first-seen order, paths shortened (output_header_tree.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('\n'.join(parts), encoding='utf-8')
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions, {len(MAIN_INSNS)} instructions, {len(HEADER_NAMES)} headers')
