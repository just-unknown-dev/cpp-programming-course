#!/usr/bin/env python3
"""CPP09: turn this folder's sources and saved runs into remotion/src/episodes/cpp09/cpp09Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp09_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp09' / 'cpp09Data.ts'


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
    'MAIN_CPP': 'main.cpp',
    'SQUARE_CPP': 'square.cpp',
    'MACRO_CPP': 'macro.cpp',
    'MACRO_FIXED_CPP': 'macro_fixed.cpp',
    'OVERLOADS_CPP': 'overloads.cpp',
    'UTILS_CPP': 'utils.cpp',
    'CUBE_CPP': 'cube.cpp',
    'SQUARE_BUG_CPP': 'square_bug.cpp',
    'HALF_MAIN_CPP': 'half_main.cpp',
    'HALF_CPP': 'half.cpp',
    'TYPO_INCLUDE_CPP': 'errors/typo_include.cpp',
    'WRONG_TYPE_CPP': 'errors/wrong_type.cpp',
    'NO_BODY_CPP': 'errors/no_body.cpp',
    'AREA_MAIN_CPP': 'area_main.cpp',
    'AREA_CPP': 'area.cpp',
    'AREA_MAIN_FIXED_CPP': 'area_main_fixed.cpp',
}

SESSIONS = {
    'RUN_UNDEFINED': 'output_undefined.txt',
    'RUN_COMPILE_ONLY': 'output_compile_only.txt',
    'RUN_DRIVER_TOOLS': 'output_driver_tools.txt',
    'RUN_PREPROCESS': 'output_preprocess.txt',
    'RUN_MACRO': 'output_macro.txt',
    'RUN_MACRO_TEXT': 'output_macro_text.txt',
    'RUN_MACRO_FIXED': 'output_macro_fixed.txt',
    'RUN_ASSEMBLY': 'output_assembly.txt',
    'RUN_OBJECTS': 'output_objects.txt',
    'RUN_MAIN_O': 'output_main_o.txt',
    'RUN_MAIN_O_NOTES': 'output_main_o_notes.txt',
    'RUN_NM': 'output_nm.txt',
    'RUN_NM_READABLE': 'output_nm_readable.txt',
    'RUN_NM_COUNT': 'output_nm_count.txt',
    'RUN_NM_SYSTEM': 'output_nm_system.txt',
    'RUN_MANGLING': 'output_mangling.txt',
    'RUN_LINK': 'output_link.txt',
    'RUN_MAIN_LINKED': 'output_main_linked.txt',
    'RUN_UNDEFINED_O': 'output_undefined_o.txt',
    'RUN_UNDEFINED_G': 'output_undefined_g.txt',
    'RUN_FIXED': 'output_fixed.txt',
    'RUN_MULTIPLE': 'output_multiple.txt',
    'RUN_STATIC': 'output_static.txt',
    'RUN_STATIC_NM': 'output_static_nm.txt',
    'RUN_LIBRARY_FIRST': 'output_library_first.txt',
    'RUN_SHARED': 'output_shared.txt',
    'RUN_LDD': 'output_ldd.txt',
    'RUN_SHARED_FOUND': 'output_shared_found.txt',
    'RUN_RPATH': 'output_rpath.txt',
    'RUN_SWAP': 'output_swap.txt',
    'RUN_SIZES': 'output_sizes.txt',
    'RUN_BUILD': 'output_build.txt',
    'RUN_HALF': 'output_half.txt',
    'RUN_HALF_O': 'output_half_o.txt',
    'RUN_HALF_MAIN_O': 'output_half_main_o.txt',
    'RUN_HALF_LTO': 'output_half_lto.txt',
    'RUN_ERROR_TYPO_INCLUDE': 'output_error_typo_include.txt',
    'RUN_ERROR_WRONG_TYPE': 'output_error_wrong_type.txt',
    'RUN_ERROR_NO_BODY': 'output_error_no_body.txt',
    'RUN_DELETED_LIBRARY': 'output_deleted_library.txt',
    'RUN_AREA': 'output_area.txt',
    'RUN_AREA_NM': 'output_area_nm.txt',
    'RUN_AREA_FIXED': 'output_area_fixed.txt',
    'RUN_SHORT_UNDEFINED': 'output_short_undefined.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return run_outputs(SESSIONS[key], command)


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def silent(key, n=0):
    """The n-th command of a session printed nothing."""
    return outputs(ses[key])[n][1] == []


def symbols(rows):
    """nm's rows as [(letter, name)]: T = defined here (a tab), U = undefined, needed from somewhere (a hole)."""
    res = []
    for r in rows:
        m = re.match(r'^\s*(?:[0-9a-f]+\s+)?([A-Za-z]) (.+)$', r)
        if m:
            res.append((m.group(1), m.group(2)))
    return res


def insns(name):
    """objdump's rows for one function: [{off, bytes, asm, note?}]; `note` is the relocation row under an instruction."""
    res = []
    for l in lines(name):
        m = re.match(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )*[0-9a-f]{2})(?:\s{2,}(.*))?$', l)
        if m:
            res.append({'off': m.group(1), 'bytes': m.group(2).split(), 'asm': re.sub(r'\s+', ' ', (m.group(3) or '').strip())})
            continue
        m = re.match(r'^\s+([0-9a-f]+): (R_X86_64_\w+)\s+(.+)$', l)
        if m:
            res[-1]['note'] = f'{m.group(1)}: {m.group(2)} {m.group(3)}'
    return res


UNDEF = "undefined reference to `square(int)'"
LD_EXIT = 'collect2: error: ld returned 1 exit status'

# ── S01, S11: the cold open ──
u = outputs(ses['RUN_UNDEFINED'])[0][1]
check('cold open: three rows, all from the link', [bool(re.fullmatch(r"/usr/bin/ld: /tmp/cc\w{6}\.o: in function `main':", u[0])), u[1], u[2]],
      [True, f'main.cpp:(.text+0xa): {UNDEF}', LD_EXIT])
check('both compilers accept main.cpp without a word', [o for _, o in outputs(ses['RUN_COMPILE_ONLY'])], [[], ['0'], [], ['0']])
check('main.cpp line 6 is the call', src['MAIN_CPP'][5], '    std::printf("%d\\n", square(7));')
check('main.cpp line 3 is the promise', src['MAIN_CPP'][2], 'int square(int x);')

# ── S03: the tools behind g++ ──
check('g++ runs three tools', outputs(ses['RUN_DRIVER_TOOLS'])[0][1], ['cc1plus', 'as', 'collect2'])
DRIVER_TOOLS = [{'tool': 'cc1plus', 'stages': ['preprocess', 'compile']}, {'tool': 'as', 'stages': ['assemble']}, {'tool': 'collect2', 'stages': ['link']}]

# ── S04: preprocess ──
pp = outputs(ses['RUN_PREPROCESS'])
LINES = {'source': int(pp[0][1][0].split()[0]), 'preprocessed': int(pp[1][1][0])}
check('7 lines become 1,078', LINES, {'source': 7, 'preprocessed': 1078})
check('main.cpp has 7 lines', len(src['MAIN_CPP']), 7)
check('the one line we needed', pp[2][1], ['614:extern int printf (const char *__restrict __format, ...);'])
check('our own lines come last', pp[3][1][1:], src['MAIN_CPP'][2:])

# ── S05: macros ──
check('macro: 11, with no warning', [o for _, o in outputs(ses['RUN_MACRO'])], [[], ['11']])
check('macro: the text it made', runs('RUN_MACRO_TEXT', 'g++ -std=c++23 -E macro.cpp | tail -n 3')[0][1], '    std::println("{}", 2 + 3 * 2 + 3);')
check('macro: the arithmetic', (2 + 3 * 2 + 3, 2 + 6 + 3, (2 + 3) ** 2), (11, 11, 25))
check('macro fixed: 25', runs('RUN_MACRO_FIXED', './macro'), [['25']])

# ── S06: compile ──
asm = runs('RUN_ASSEMBLY', 'cat square.s')[0]
code = [l for l in asm if l.startswith(' ') and not l.strip().startswith('.')]
check('three instructions', [re.sub(r'\s+', ' ', l.strip()) for l in code], ['imul edi, edi', 'mov eax, edi', 'ret'])
label = next(l for l in asm if l == '"_Z6squarei":')
ASM_SHORT = [label, '…', *code, '…']

# ── S07: the object file and its hole ──
MAIN_O = insns('output_main_o_notes.txt')
check('main.o: 11 instructions', len(MAIN_O), 11)
check('objdump -d and -dr agree', [{k: v for k, v in r.items() if k != 'note'} for r in MAIN_O], insns('output_main_o.txt'))
CALL_HOLE = next(r for r in MAIN_O if '_Z6squarei' in r.get('note', ''))
check('the hole: e8, then four zeros', CALL_HOLE['bytes'], ['e8', '00', '00', '00', '00'])
check('the note', CALL_HOLE['note'], 'a: R_X86_64_PLT32 _Z6squarei-0x4')
check('the hole starts at byte ten, where the message points', (int(CALL_HOLE['off'], 16) + 1, int('0xa', 16)), (10, 10))
OBJECT_SIZES = {r.split()[-1]: int(r.split()[4]) for r in outputs(ses['RUN_OBJECTS'])[1][1]}
check('object file sizes', OBJECT_SIZES, {'main.o': 1424, 'square.o': 1096})

# ── S08, S09: tabs, holes and mangled names ──
nmr = outputs(ses['RUN_NM_READABLE'])
check('main.o: one T and two U', symbols(nmr[0][1]), [('U', 'square(int)'), ('T', 'main'), ('U', 'printf')])
check('square.o: one T and no U', symbols(nmr[1][1]), [('T', 'square(int)')])
nmm = outputs(ses['RUN_NM'])
check('the mangled names', (symbols(nmm[0][1]), symbols(nmm[1][1])), ([('U', '_Z6squarei'), ('T', 'main'), ('U', 'printf')], [('T', '_Z6squarei')]))
check('six letters follow', len('square'), 6)
cnt = outputs(ses['RUN_NM_COUNT'])
NM_COUNT = {'printf': int(cnt[1][1][0]), 'println': int(cnt[2][1][0])}
check('three lines, or more than eight hundred', NM_COUNT, {'printf': 3, 'println': 837})
mg = outputs(ses['RUN_MANGLING'])
check('c++filt', mg[0][1], ['square(int)'])
check('overloads: d and i', [n for _, n in symbols(mg[2][1])], ['_Z6squared', '_Z6squarei'])
check('overloads, readable', [n for _, n in symbols(mg[3][1])], ['square(double)', 'square(int)'])
MANGLED = [{'text': '_Z', 'means': 'a C++ name'}, {'text': '6', 'means': 'six letters follow'}, {'text': 'square', 'means': 'the name'}, {'text': 'i', 'means': 'takes an int'}]
check('the parts make the name', ''.join(p['text'] for p in MANGLED), '_Z6squarei')

# ── S10: the link ──
sysnm = outputs(ses['RUN_NM_SYSTEM'])
check('the start-up code needs main', ('U', 'main') in symbols(sysnm[0][1]), True)
check('the C library has printf', symbols(sysnm[1][1]), [('T', 'printf@@GLIBC_2.2.5')])
check('it prints 49', runs('RUN_LINK', './app'), [['49']])
MAIN_LINKED = insns('output_main_linked.txt')
check('linked main: the same 11 instructions', [r['asm'].split()[0] for r in MAIN_LINKED], [r['asm'].split()[0] for r in MAIN_O])
k = MAIN_O.index(CALL_HOLE)
CALL_LINKED = MAIN_LINKED[k]
check('the hole is filled', (CALL_LINKED['bytes'], CALL_LINKED['asm']), (['e8', '18', '00', '00', '00'], 'call 40114c <square(int)>'))
dist = int.from_bytes(bytes(int(b, 16) for b in CALL_LINKED['bytes'][1:]), 'little')
check('twenty-four bytes further on', (dist, int(MAIN_LINKED[k + 1]['off'], 16) + dist), (24, 0x40114C))
CALL_NEXT = MAIN_LINKED[k + 1]
PIECES = {
    'crt1.o': {'tabs': ['_start'], 'holes': ['main']},
    'main.o': {'tabs': ['main'], 'holes': ['square(int)', 'printf']},
    'square.o': {'tabs': ['square(int)'], 'holes': []},
    'libc.so.6': {'tabs': ['printf'], 'holes': []},
}
check('the pieces are nm\'s rows', (PIECES['main.o']['tabs'], PIECES['main.o']['holes']),
      ([n for l, n in symbols(nmr[0][1]) if l == 'T'], [n for l, n in symbols(nmr[0][1]) if l == 'U']))
check('the start-up code has _start', ('T', '_start') in symbols(sysnm[0][1]), True)

# ── S11, S12: the two link errors ──
uo = outputs(ses['RUN_UNDEFINED_O'])[0]
check('undefined reference, from main.o', (uo[0], uo[1]), ('g++ -o app main.o', ["/usr/bin/ld: main.o: in function `main':", f'main.cpp:(.text+0xa): {UNDEF}', LD_EXIT]))
check('with -g: line 6', has('RUN_UNDEFINED_G', f'main.cpp:6:(.text+0xa): {UNDEF}'), True)
check('the fix', [o for _, o in outputs(ses['RUN_FIXED'])], [[], ['49']])
check('the library before the file that needs it', has('RUN_LIBRARY_FIRST', UNDEF), True)
check('multiple definition: each file compiles', silent('RUN_MULTIPLE'), True)
check('multiple definition: both files named', has('RUN_MULTIPLE', "utils.cpp:(.text+0x0): multiple definition of `square(int)'; square.o:square.cpp:(.text+0x0): first defined here"), True)
check('utils.cpp starts with a copy of square.cpp', src['UTILS_CPP'][:3], src['SQUARE_CPP'])

# ── S13: a static library ──
check('the box', runs('RUN_STATIC', 'ar t libpowers.a'), [['square.o', 'cube.o']])
check('static: 49', runs('RUN_STATIC', './app'), [['49']])
st = outputs(ses['RUN_STATIC_NM'])
check('square is in the program, cube is not', (symbols(st[0][1]), st[1]), ([('T', 'square(int)')], ['nm -C app | grep cube', []]))

# ── S14: a shared library ──
LOADER = 'error while loading shared libraries: libpowers.so: cannot open shared object file: No such file or directory'
sh = outputs(ses['RUN_SHARED'])
check('shared: it builds without a word', (sh[0][1], sh[1][1]), ([], []))
check('shared: the loader stops it', sh[2][1], [f'./app: {LOADER}'])
check('shared: exit status', sh[3][1], ['127'])
ldd = outputs(ses['RUN_LDD'])[0][1]
check('ldd: not found', ldd[1].strip(), 'libpowers.so => not found')
LDD_SHORT = [ses['RUN_LDD'][0]] + [{'kind': 'out', 'text': t} for t in
             ['…', ldd[1], next(l for l in ldd if 'libstdc++.so.6' in l), '…', next(l for l in ldd if ' libc.so.6' in l), '…']]
check('found: it runs', runs('RUN_SHARED_FOUND', 'LD_LIBRARY_PATH=. ./app'), [['49']])
check('rpath: it runs', runs('RUN_RPATH', './app'), [['49']])

# ── S15: static or shared ──
APP_SIZES = {r.split()[-1]: int(r.split()[4]) for r in runs('RUN_SIZES', 'ls -l app app_static')[0]}
check('sizes', APP_SIZES, {'app': 15760, 'app_static': 937136})
check_range('"about sixteen thousand"', APP_SIZES['app'], 15500, 16500)
check_range('"about nine hundred and thirty-seven thousand"', APP_SIZES['app_static'], 936500, 937500)
check('needs no other file', (runs('RUN_SIZES', './app_static'), has('RUN_SIZES', 'not a dynamic executable')), ([['49']], True))
sw = outputs(ses['RUN_SWAP'])
check('the same program: 14, then 49', [o for _, o in sw], [[], [], ['14'], [], ['49']])
check('the program is built once, the library twice', ([c.count('-o app') for c, _ in sw], [c.count('-o libpowers.so') for c, _ in sw]), ([0, 1, 0, 0, 0], [1, 0, 0, 1, 0]))

# ── S16: builds in pieces ──
bo = outputs(ses['RUN_BUILD'])
check('21 files', bo[0], ['ls *.cpp | wc -l', ['21']])
check('the changed line runs', bo[-1][1], ['part 7, changed'])
BUILD_RUNS = {}
for l in lines('output_build_runs.txt'):
    name, sec = l.split()
    BUILD_RUNS.setdefault(name, []).append(float(sec))
check('five runs each', sorted((k, len(v)) for k, v in BUILD_RUNS.items()), [('one_change', 5), ('scratch', 5)])
BUILD_SPEED = {k: statistics.median(v) for k, v in BUILD_RUNS.items()}
check_range('everything: "about twenty-four seconds"', BUILD_SPEED['scratch'], 23.5, 24.5)
check_range('one file: "under a second and a half"', BUILD_SPEED['one_change'], 1.0, 1.5)

# ── S17: the linker trusts names ──
ha = outputs(ses['RUN_HALF'])
check('half: no warning, and it links', ha[0][1], [])
check_range('half of seven: "more than four million"', int(ha[1][1][0]), 4_000_001, 4_500_000)
check('the return type is not in the name', symbols(outputs(ses['RUN_HALF_O'])[1][1]), [('T', '_Z4halfi')])
check('half.cpp returns a double, half_main.cpp promises an int', (src['HALF_CPP'][0], src['HALF_MAIN_CPP'][2]), ('double half(int n) {', 'int half(int n);'))
half_asm = insns('output_half_o.txt')
check('the answer is left in xmm0, and eax is never written', (half_asm[-3]['asm'].split()[:2], any(re.search(r'\b[er]ax\b', r['asm']) for r in half_asm)), (['divsd', 'xmm0,xmm1'], False))
check('main reads eax', [r['asm'] for r in insns('output_half_main_o.txt')][1], 'mov DWORD PTR [rbp-0x14],eax')
check('-flto notices', has('RUN_HALF_LTO', "warning: type of 'half' does not match original declaration [-Wlto-type-mismatch]"), True)

# ── S19: which step stops it? ──
WHICH_STAGE = []
for l in lines('output_which_stage.txt'):
    name, *steps = l.split()
    WHICH_STAGE.append({'program': name, 'steps': [dict(zip(('step', 'result'), s.split(':'))) for s in steps]})
check('the four answers', [(r['program'], r['steps'][-1]['step'], r['steps'][-1]['result']) for r in WHICH_STAGE],
      [('typo_include', 'preprocess', 'FAILED'), ('wrong_type', 'compile', 'FAILED'), ('no_body', 'link', 'FAILED'), ('main', 'start', 'FAILED')])
check('every step before the last one passed', all(s['result'] == 'ok' for r in WHICH_STAGE for s in r['steps'][:-1]), True)
check('1: no such file', has('RUN_ERROR_TYPO_INCLUDE', 'typo_include.cpp:1:10: fatal error: pritn: No such file or directory'), True)
check('2: the types', has('RUN_ERROR_WRONG_TYPE', "error: invalid conversion from 'const char*' to 'int' [-fpermissive]"), True)
check('3: a hole', has('RUN_ERROR_NO_BODY', "undefined reference to `cube(int)'"), True)
check('4: the loader', [o for _, o in outputs(ses['RUN_DELETED_LIBRARY'])], [['49'], [], [f'./app: {LOADER}']])

# ── S20: it's right there ──
ar = outputs(ses['RUN_AREA'])
check('area: each file compiles', ar[0][1], [])
check('area: undefined', has('RUN_AREA', "undefined reference to `area(int)'"), True)
an = outputs(ses['RUN_AREA_NM'])
check('area: int needed, double there', (symbols(an[0][1]), symbols(an[1][1])), ([('U', 'area(int)')], [('T', 'area(double)')]))
check('area fixed', runs('RUN_AREA_FIXED', './area'), [['12.57']])

# ── The Short ──
so = outputs(ses['RUN_SHORT_UNDEFINED'])
check('short: compiles without a word, then fails', (so[0], so[1][1]), (['g++ -std=c++23 -Wall -c main.cpp', []], uo[1]))
check('short: fixed', [o for _, o in outputs(ses['RUN_SHORT_FIXED'])], [[], ['49']])
check('MAIN_CPP fits the Short card (40 characters)', max(len(l) for l in src['MAIN_CPP']) <= 40, True)
check('every source fits the code card (60 characters)', max(len(l) for s in src.values() for l in s) <= 60, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp09-compiling-and-linking/code/make_cpp09_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and tool versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
parts += [
    ts('DRIVER_TOOLS', DRIVER_TOOLS, 'The three tools g++ runs (output_driver_tools.txt) and the build stages each one does.'),
    ts('LINES', LINES, 'main.cpp before and after the preprocessor (output_preprocess.txt).'),
    ts('ASM_SHORT', ASM_SHORT, 'square.s, trimmed to whole rows: the label and its three instructions (output_assembly.txt); … marks the rows left out.'),
    ts('MAIN_O', MAIN_O, "main.o's 11 instructions (output_main_o_notes.txt): offset (hex), bytes, instruction, and the linker's note (relocation) under it."),
    ts('CALL_HOLE', CALL_HOLE, 'The call to square in main.o: e8, then the hole (four zero bytes from byte 0xa = 10 on), and its note.'),
    ts('MAIN_LINKED', MAIN_LINKED, "main's 11 instructions in the finished program (output_main_linked.txt)."),
    ts('CALL_LINKED', CALL_LINKED, 'The same call after the link: 0x18 = 24 bytes from the next instruction (CALL_NEXT) to square.'),
    ts('CALL_NEXT', CALL_NEXT, 'The instruction after the call in the finished program: 0x401134 + 24 = 0x40114c.'),
    ts('OBJECT_SIZES', OBJECT_SIZES, 'Object file sizes in bytes (output_objects.txt).'),
    ts('PIECES', PIECES, "The puzzle pieces: tabs (nm's T) and holes (nm's U) of each file, readable names (output_nm_readable.txt, output_nm_system.txt; crt1.o and libc.so.6 have more names, only the ones in the story are listed)."),
    ts('MANGLED', MANGLED, 'The parts of _Z6squarei.'),
    ts('NM_COUNT', NM_COUNT, 'How many lines nm prints for main.o with printf, and with println (output_nm_count.txt).'),
    ts('LDD_SHORT', LDD_SHORT, 'output_ldd.txt trimmed to whole rows; … marks the rows left out.'),
    ts('APP_SIZES', APP_SIZES, 'The same program with shared libraries (app) and with everything copied in (app_static), in bytes (output_sizes.txt).'),
    ts('BUILD_SPEED', {k: round(v, 3) for k, v in BUILD_SPEED.items()}, 'Median of five timed builds, in seconds: 21 files from scratch, and after one change (output_build_runs.txt; Docker on an Intel Core i7-13700HX laptop).'),
    ts('BUILD_RUNS', BUILD_RUNS, 'Every timed build, in seconds (output_build_runs.txt).'),
    ts('WHICH_STAGE', WHICH_STAGE, 'Problem 1: each program taken through the steps one by one, up to the step that fails (output_which_stage.txt, from real exit codes).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
