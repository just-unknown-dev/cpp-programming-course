#!/usr/bin/env python3
"""CPP18: turn this folder's sources and saved runs into remotion/src/episodes/cpp18/cpp18Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp18_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp18' / 'cpp18Data.ts'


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
    'BEST_CPP': 'best.cpp',
    'BEST_FIXED_CPP': 'best_fixed.cpp',
    'BEST_PRINTF_CPP': 'best_printf.cpp',
    'NICKNAME_CPP': 'nickname.cpp',
    'NOT_MOVED_CPP': 'not_moved.cpp',
    'WHERE_CPP': 'where.cpp',
    'MOVED_CPP': 'moved.cpp',
    'UNBORN_CPP': 'errors/unborn.cpp',
    'NOTHING_CPP': 'errors/nothing.cpp',
    'READONLY_CPP': 'errors/readonly.cpp',
    'VIEW_CPP': 'view.cpp',
    'SHOW_CPP': 'show.cpp',
    'TEMPORARY_CPP': 'errors/temporary.cpp',
    'PADLOCKS_CPP': 'errors/padlocks.cpp',
    'TRAVEL_CPP': 'errors/travel.cpp',
    'LOCAL_CPP': 'local.cpp',
    'LOCAL_PLAIN_CPP': 'errors/local.cpp',
    'LOCAL_FIXED_CPP': 'local_fixed.cpp',
    'DIRECT_CPP': 'direct.cpp',
    'BEST_OF_CPP': 'best_of.cpp',
    'AUTOS_CPP': 'autos.cpp',
    'LOOPS_CPP': 'loops.cpp',
    'PARAMS_CPP': 'params.cpp',
    'OLDER_CPP': 'older.cpp',
    'SAME_TYPE_CPP': 'same_type.cpp',
    'QUIZ_DECLARATIONS_CPP': 'quiz/declarations.cpp',
    'QUIZ_SWITCH_CPP': 'quiz/switch.cpp',
    'LONGER_CPP': 'quiz/longer.cpp',
    'LONGER_FIXED_CPP': 'quiz/longer_fixed.cpp',
    'SHORT_REFERENCE_CPP': 'short/reference.cpp',
    'SHORT_POINTER_CPP': 'short/pointer.cpp',
}

SESSIONS = {
    'RUN_BEST_O0': 'output_best_O0.txt',
    'RUN_BEST_O2': 'output_best_O2.txt',
    'RUN_BEST_CLANG': 'output_best_clang.txt',
    'RUN_BEST_WARN': 'output_best_warn.txt',
    'RUN_BEST_WARN_CLANG': 'output_best_warn_clang.txt',
    'RUN_BEST_ASAN': 'output_best_asan.txt',
    'RUN_BEST_FIXED': 'output_best_fixed.txt',
    'RUN_NICKNAME': 'output_nickname.txt',
    'RUN_NOT_MOVED': 'output_not_moved.txt',
    'RUN_WHERE': 'output_where.txt',
    'RUN_MOVED': 'output_moved.txt',
    'RUN_UNBORN': 'output_error_unborn.txt',
    'RUN_NOTHING': 'output_error_nothing.txt',
    'RUN_READONLY': 'output_error_readonly.txt',
    'RUN_VIEW': 'output_view.txt',
    'RUN_SHOW': 'output_show.txt',
    'RUN_TEMPORARY': 'output_error_temporary.txt',
    'RUN_PADLOCKS': 'output_error_padlocks.txt',
    'RUN_TRAVEL': 'output_error_travel.txt',
    'RUN_LOCAL_GCC': 'output_local_gcc.txt',
    'RUN_LOCAL_CLANG': 'output_local_clang.txt',
    'RUN_LOCAL_PLAIN': 'output_error_local.txt',
    'RUN_LOCAL_FIXED': 'output_local_fixed.txt',
    'RUN_DIRECT': 'output_direct.txt',
    'RUN_BEST_OF': 'output_best_of.txt',
    'RUN_AUTOS': 'output_autos.txt',
    'RUN_LOOPS': 'output_loops.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_OLDER_BUILDS': 'output_older_builds.txt',
    'RUN_SAME_TYPE': 'output_same_type.txt',
    'RUN_QUIZ_DECLARATIONS': 'output_quiz_declarations.txt',
    'RUN_QUIZ_SWITCH': 'output_quiz_switch.txt',
    'RUN_LONGER_GCC': 'output_quiz_longer_gcc.txt',
    'RUN_LONGER_ASAN': 'output_quiz_longer_asan.txt',
    'RUN_LONGER_FIXED': 'output_quiz_longer_fixed.txt',
    'RUN_SHORT_REFERENCE': 'output_short_reference.txt',
    'RUN_SHORT_POINTER': 'output_short_pointer.txt',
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
    """The functions of an objdump session: {name: instructions}, without the padding rows (nop, xchg ax,ax)."""
    res, cur = {}, None
    for l in lines(name):
        m = re.fullmatch(r'<(.+)>:', l)
        if m:
            cur = res.setdefault(m.group(1), [])
        elif cur is not None and l.startswith(' ') and not re.search(r'\bnop\b|xchg\s+ax,ax', l):
            cur.append(re.sub(r'\s+', ' ', l.strip()))
    return res


def messages(key, kind):
    """Every `file:line:col: <kind>: …` row of a session, whole, with its line number."""
    res = []
    for r in ses[key]:
        m = re.match(rf'[\w.]+:(\d+):\d+: {kind}: ', r['text'])
        if m:
            res.append({'line': int(m.group(1)), 'text': r['text']})
    return res


def one(key, kind, want):
    """The session has exactly one message of this kind, and it reads `want`."""
    check(f'{key}: the {kind}', [m['text'] for m in messages(key, kind)], [want])
    return want


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('SHORT_REFERENCE_CPP', 'SHORT_POINTER_CPP'):
    check(f'{k}: at most 40 characters and 12 lines', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))

# ── S01, S13: the cold open ──
check('best.cpp: ada 40, ben 50, five more for both', [l.strip() for l in src['BEST_CPP'][4:7]],
      ['int ada = 40;', 'int ben = 50;', 'const int& best = std::max(ada + 5, ben + 5);'])
check('best, g++', runs('RUN_BEST_O0', './best'), [['best: 55']])
check('best, g++ -O2', runs('RUN_BEST_O2', './best'), [['best: 0']])
for k in ('RUN_BEST_O0', 'RUN_BEST_O2'):
    build = outputs(ses[k])[0]
    check(f'{k}: no warning flags, no warnings', ('-W' in build[0], build[1]), (False, []))
check('the only difference is -O2', cmds('RUN_BEST_O2')[0].replace(' -O2', ''), cmds('RUN_BEST_O0')[0])
check('best_printf.cpp: the same line 7', src['BEST_PRINTF_CPP'][6], src['BEST_CPP'][6])
BEST_ASM_O2 = asm('output_best_asm_O2.txt')['main']
check('best_printf -O2 prints 0 too', 'best: 0' in lines('output_best_asm_O2.txt'), True)
check('best -O2: the number to print is a zero, and no 45, 50 or 55 (0x2d, 0x32, 0x37) anywhere',
      (BEST_ASM_O2, [i for i in BEST_ASM_O2 if re.search(r'0x(2d|32|37)\b', i)]),
      (['sub rsp,0x8', 'xor esi,esi', 'mov edi,0x402004', 'xor eax,eax', 'call <printf@plt>', 'xor eax,eax', 'add rsp,0x8', 'ret'], []))

# ── S14: the warnings, clang++, ASan, the fix ──
BEST_WARNING = one('RUN_BEST_WARN', 'warning', 'best.cpp:7:16: warning: possibly dangling reference to a temporary [-Wdangling-reference]')
check('best: with -Wall -Wextra', '-Wall -Wextra' in cmds('RUN_BEST_WARN')[0], True)
check('best, clang++: 55 in both builds', runs('RUN_BEST_CLANG', './best'), [['best: 55'], ['best: 55']])
check('best, clang++: the second build has -O2', ['-O2' in c for c in cmds('RUN_BEST_CLANG') if c.startswith('clang++')], [False, True])
check('best, clang++: warns without any flags', ('-W' in cmds('RUN_BEST_WARN_CLANG')[0], len(messages('RUN_BEST_WARN_CLANG', 'warning'))), (False, 2))
BEST_CLANG_SHORT = trim('RUN_BEST_CLANG', ['$ clang++', '$ ./best', 'best: 55', '$ clang++', '$ ./best', 'best: 55'])
BEST_ASAN_SHORT = trim('RUN_BEST_ASAN', ['$ g++', '$ ./best', 'ERROR: AddressSanitizer: stack-use-after-scope', 'READ of size 4 at',
                                         'in main /cpp18/best.cpp:8', "[48, 52) '<unknown>' <== Memory access at offset 48 is inside this variable"])
check('asan: stops before it prints', has('RUN_BEST_ASAN', 'best: '), False)
check('the fix is one character', src['BEST_FIXED_CPP'], [l.replace('int&', 'int') for l in src['BEST_CPP']])
check('best_fixed: 55 four times, not one other row', [o for _, o in outputs(ses['RUN_BEST_FIXED'])], [[], ['best: 55']] * 4)
check('best_fixed: both compilers, -O2, ASan', [any(all(p in c for p in ps) for c in cmds('RUN_BEST_FIXED')) for ps in
      (('g++', '-Wextra'), ('g++ ', '-O2'), ('clang++', '-O2'), ('g++', '-fsanitize=address'))], [True] * 4)

# ── S03, S04: a second name that can't be moved ──
check('nickname.cpp: lines 9 to 11', [l.strip() for l in src['NICKNAME_CPP'][8:11]], ['int ada = 40;', 'int& points = ada;', 'points += 5;'])
nick = runs('RUN_NICKNAME', './nickname')[0]
check('nickname: ada is 45, both addresses the same', (nick[0], nick[1].split(': ')[0], nick[2].split(': ')[0], nick[1].split(': ')[1] == nick[2].split(': ')[1]),
      ('ada: 45', '&ada', '&points', True))
check('not_moved: lines 6 and 7', [l.strip() for l in src['NOT_MOVED_CPP'][5:7]], ['int& best = ada;', 'best = ben;'])
check('not_moved: fifty and fifty, no warning', [o for _, o in outputs(ses['RUN_NOT_MOVED'])], [[], ['ada: 50, ben: 50']])
where = dict(l.split(': ') for l in runs('RUN_WHERE', './where')[0])
check('where: best is still ada', (where['&best'] == where['&ada'], where['&ben'] != where['&ada']), (True, True))
UNBORN_ERROR = one('RUN_UNBORN', 'error', "unborn.cpp:2:10: error: 'best' declared as reference but not initialized")
NOTHING_ERROR = one('RUN_NOTHING', 'error', "nothing.cpp:2:17: error: invalid initialization of non-const reference of type 'int&' "
                    "from an rvalue of type 'std::nullptr_t'")

# ── S05: the pointer ──
check('moved: lines 6 and 7', [l.strip() for l in src['MOVED_CPP'][5:7]], ['int* best = &ada;', 'best = &ben;'])
check('moved: ada keeps 40, best leads to 50', [o for _, o in outputs(ses['RUN_MOVED'])], [[], ['ada: 40, ben: 50', 'best: 50']])

# ── S06, S07: const references ──
check('readonly.cpp: line 4 sets view to 100', src['READONLY_CPP'][3].strip(), 'view = 100;')
READONLY_ERROR = one('RUN_READONLY', 'error', "readonly.cpp:4:10: error: assignment of read-only reference 'view'")
check('view: 45 after ada += 5', (src['VIEW_CPP'][5].strip(), runs('RUN_VIEW', './view')), ('ada += 5;', [['view: 45']]))
TEMPORARY_ERROR = one('RUN_TEMPORARY', 'error', "temporary.cpp:4:15: error: cannot bind non-const lvalue reference of type 'int&' to an rvalue of type 'int'")
check('show: a variable, a sum, a plain number', ([l.strip() for l in src['SHOW_CPP'][9:12]], runs('RUN_SHOW', './show')),
      (['show(ada);', 'show(ada + 10);', 'show(100);'], [['45', '55', '100']]))

# ── S08, S09: two padlocks ──
check('padlocks.cpp: the four declarations', [l.strip() for l in src['PADLOCKS_CPP'][3:7]],
      ['int* open = &ada;', 'const int* look = &ada;', 'int* const fixed = &ada;', 'const int* const sealed = &ada;'])
PADLOCK_ERRORS = messages('RUN_PADLOCKS', 'error')
check('padlocks: eight tries, four errors', (sum(bool(l.strip()) for l in src['PADLOCKS_CPP'][8:17]), [e['line'] for e in PADLOCK_ERRORS]), (8, [10, 12, 16, 17]))
check('padlocks: location for the locker, variable for the note', [re.search(r'read-only (\w+)', e['text']).group(1) for e in PADLOCK_ERRORS],
      ['location', 'location', 'variable', 'variable'])
bad = {e['line'] for e in PADLOCK_ERRORS}
PADLOCK_GRID = [{'name': n, 'score': 9 + i not in bad, 'ben': 14 + i not in bad} for i, n in enumerate(('open', 'look', 'fixed', 'sealed'))]
check('padlocks: the lines and the names belong together', [src['PADLOCKS_CPP'][8 + i].strip().startswith('*' + g['name'] + ' ')
      and src['PADLOCKS_CPP'][13 + i].strip().startswith(g['name'] + ' ') for i, g in enumerate(PADLOCK_GRID)], [True] * 4)
check('padlocks: who can do what', [(g['score'], g['ben']) for g in PADLOCK_GRID], [(True, True), (False, True), (True, False), (False, False)])

# ── S10: const travels ──
TRAVEL_ERROR = one('RUN_TRAVEL', 'error', "travel.cpp:6:15: error: invalid conversion from 'const int*' to 'int*' [-fpermissive]")

# ── S11: a reference to a local ──
LOCAL_WARN_GCC = one('RUN_LOCAL_GCC', 'warning', "local.cpp:5:12: warning: reference to local variable 'total' returned [-Wreturn-local-addr]")
LOCAL_WARN_CLANG = one('RUN_LOCAL_CLANG', 'warning',
                       "local.cpp:5:12: warning: reference to stack memory associated with local variable 'total' returned [-Wreturn-stack-address]")
check('local: both warn without any flags', ['-W' in cmds(k)[0] for k in ('RUN_LOCAL_GCC', 'RUN_LOCAL_CLANG')], [False, False])
check('local, g++: crashes', runs('RUN_LOCAL_GCC', './local'), [['Segmentation fault (core dumped)']])
LOCAL_ASM = asm('output_local_asm.txt')['with_bonus(int)']
check('local, g++: hands back address zero', LOCAL_ASM[-3:], ['mov eax,0x0', 'pop rbp', 'ret'])
LOCAL_RUNS = [o[0] for o in runs('RUN_LOCAL_CLANG', './local')]
check('local, clang++: three runs, three numbers, never 45', (len(LOCAL_RUNS), len(set(LOCAL_RUNS)), 'ada: 45' in LOCAL_RUNS), (3, 3, False))
check('without the const: an error in C++23', [m['text'].startswith("local.cpp:3:12: error: cannot bind non-const lvalue reference of type 'int&'")
      for m in messages('RUN_LOCAL_PLAIN', 'error')], [True])
check('local_fixed: 45, no warning', [o for _, o in outputs(ses['RUN_LOCAL_FIXED'])], [[], ['ada: 45']])

# ── S12: a temporary bound directly ──
check('direct: 45 in four builds, not one other row', [o for _, o in outputs(ses['RUN_DIRECT'])], [[], ['score: 45']] * 4)
check('direct: the last build has ASan', '-fsanitize=address' in cmds('RUN_DIRECT')[-2], True)

# ── S15, S16: references that are fine; auto ──
check('best_of: 50 becomes 55, ASan has nothing to say', ([o for _, o in outputs(ses['RUN_BEST_OF'])], '-fsanitize=address' in cmds('RUN_BEST_OF')[0]),
      ([[], ['[40, 55, 35]']], True))
check('autos: the copy, then the item', runs('RUN_AUTOS', './autos'), [['[40, 50, 35] copy: 55', '[40, 55, 35] item: 55']])
check('loops: a copy, the items, only looking', runs('RUN_LOOPS', './loops'), [['[40, 50, 35]', '[45, 55, 40]', '45 55 40']])

# ── S17: what it costs ──
params = asm('output_params_asm.txt')
PARAMS_ASM = {k.split('(')[0]: v for k, v in params.items()}
check('params: three functions, the same three instructions', PARAMS_ASM,
      {k: ['mov eax,DWORD PTR [rdi]', 'add eax,0x5', 'ret'] for k in ('by_pointer', 'by_reference', 'without_const')})
check('params, clang++: the same three, too', asm('output_params_asm_clang.txt'), params)

# ── S18: in older code ──
check('same type', runs('RUN_SAME_TYPE', 'g++ -std=c++23 -c same_type.cpp && echo the same type'), [['the same type']])
check('older: 100, 150 in memory, doubled 200', (src['OLDER_CPP'][3].strip(), src['OLDER_CPP'][5].strip(), runs('RUN_OLDER', './older')),
      ('const int limit = 100;', '*p = 150;', [['in memory: 150', 'doubled: 200']]))
check('older: the same in the other builds', runs('RUN_OLDER_BUILDS', './older'), [['in memory: 150', 'doubled: 200']] * 2)

# ── S19: problem 1 ──
QUIZ_ERRORS = messages('RUN_QUIZ_DECLARATIONS', 'error')
QUIZ_SWITCH_ERRORS = messages('RUN_QUIZ_SWITCH', 'error')
names = ('one', 'two', 'three', 'four', 'five')
check('declarations.cpp: the five', [re.search(r'(\w+) = ', l).group(1) for l in src['QUIZ_DECLARATIONS_CPP'][2:7]], list(names))
check('only two can change the score', [n for i, n in enumerate(names) if 9 + i not in {e['line'] for e in QUIZ_ERRORS}], ['two'])
check('the rejected ones', [re.search(r"'(?:.*\W)?(\w+)'$", e['text']).group(1) for e in QUIZ_ERRORS], ['one', 'three', 'four', 'five'])
check('three and four can move', [n for i, n in enumerate(names[1:]) if 9 + i not in {e['line'] for e in QUIZ_SWITCH_ERRORS}], ['three', 'four'])

# ── S20: problem 2 ──
check('longer.cpp: the three calls', [src['LONGER_CPP'][i].strip() for i in (12, 14, 15, 16)],
      ['const std::string& one = longer(ada, grace);', 'std::println("two: {}", longer(ada, "Barbara"));',
       'const std::string& three = longer(ada, "Barbara");', 'std::println("three: {}", three);'])
check('longer: prints the right words', runs('RUN_LONGER_GCC', './longer'), [['one: Grace', 'two: Barbara', 'three: Barbara']])
LONGER_WARNING = one('RUN_LONGER_GCC', 'warning', 'longer.cpp:16:24: warning: possibly dangling reference to a temporary [-Wdangling-reference]')
LONGER_ASAN_SHORT = trim('RUN_LONGER_ASAN', ['$ g++', '$ ./longer', 'one: Grace', 'two: Barbara',
                                             'ERROR: AddressSanitizer: stack-use-after-scope', 'in main /cpp18/longer.cpp:17'])
check('longer: ASan stops before three', has('RUN_LONGER_ASAN', 'three: '), False)
check('longer_fixed: Barbara, no warning, no report', [o for _, o in outputs(ses['RUN_LONGER_FIXED'])], [[], ['three: Barbara']])
check('longer_fixed: a std::string of its own', src['LONGER_FIXED_CPP'][10].strip(), 'std::string three = longer(ada, "Barbara");')

# ── The Short ──
check('short, the reference: ada has 50, no warning', runs('RUN_SHORT_REFERENCE', './best'), [['ada: 50']])
check('short, the pointer: ada keeps 40', runs('RUN_SHORT_POINTER', './best'), [['ada: 40', 'best: 50']])
check('short: no warnings with -Wall -Wextra', [messages(k, 'warning') for k in ('RUN_SHORT_REFERENCE', 'RUN_SHORT_POINTER')], [[], []])

# ── nothing left over from a colored terminal ──
for v in [*SESSIONS.values(), 'output_best_asm_O2.txt', 'output_local_asm.txt', 'output_params_asm.txt', 'output_params_asm_clang.txt']:
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

# The numbers on the drawn lockers: made up and short, as in CPP17. Real addresses are only in the sessions.
LOCKER_NUMBERS = {'ada': '100', 'ben': '104'}
TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp18-references-and-const/code/make_cpp18_data.py from the saved runs in\n'
    '// that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
parts += [
    ts('LOCKER_NUMBERS', LOCKER_NUMBERS, 'Made-up numbers for the drawn lockers, the same in every scene. Never in a terminal.'),
    ts('BEST_ASM_O2', BEST_ASM_O2, 'main of best_printf.cpp, g++ -O2 (output_best_asm_O2.txt, without the nop padding). `xor esi,esi`: the number to print is 0.'),
    ts('BEST_WARNING', BEST_WARNING, "g++'s warning about best.cpp with -Wall -Wextra (output_best_warn.txt)."),
    ts('BEST_CLANG_SHORT', BEST_CLANG_SHORT, f'RUN_BEST_CLANG, trimmed: {note}.'),
    ts('BEST_ASAN_SHORT', BEST_ASAN_SHORT, f'RUN_BEST_ASAN, trimmed: {note}. The rows are long: soft-wrap them, never cut them.'),
    ts('UNBORN_ERROR', UNBORN_ERROR, 'output_error_unborn.txt.'),
    ts('NOTHING_ERROR', NOTHING_ERROR, 'output_error_nothing.txt.'),
    ts('READONLY_ERROR', READONLY_ERROR, 'output_error_readonly.txt.'),
    ts('TEMPORARY_ERROR', TEMPORARY_ERROR, 'output_error_temporary.txt.'),
    ts('PADLOCK_ERRORS', PADLOCK_ERRORS, 'The four errors of errors/padlocks.cpp, with their line numbers (output_error_padlocks.txt).'),
    ts('PADLOCK_GRID', PADLOCK_GRID, 'What each of the four can do (output_error_padlocks.txt): score = change the score (lines 9–12), ben = go to Ben (lines 14–17).'),
    ts('TRAVEL_ERROR', TRAVEL_ERROR, 'output_error_travel.txt.'),
    ts('LOCAL_WARN_GCC', LOCAL_WARN_GCC, "g++'s warning about local.cpp (output_local_gcc.txt)."),
    ts('LOCAL_WARN_CLANG', LOCAL_WARN_CLANG, "clang++'s warning about local.cpp (output_local_clang.txt)."),
    ts('LOCAL_ASM', LOCAL_ASM, 'with_bonus(int) of local.cpp, g++ (output_local_asm.txt). `mov eax,0x0`: it hands back address zero.'),
    ts('LOCAL_RUNS', LOCAL_RUNS, "Three runs of clang++'s local (output_local_clang.txt). They change with every rerun of run.sh."),
    ts('PARAMS_ASM', PARAMS_ASM, 'The three functions of params.cpp, g++ -O2 (output_params_asm.txt, without the nop padding); clang++ makes the same.'),
    ts('QUIZ_ERRORS', QUIZ_ERRORS, 'Problem 1, `= 45` through each of the five (output_quiz_declarations.txt): only line 10, two, compiles.'),
    ts('QUIZ_SWITCH_ERRORS', QUIZ_SWITCH_ERRORS, 'Problem 1, `= &ben` for two to five (output_quiz_switch.txt): lines 10 and 11, three and four, compile.'),
    ts('LONGER_WARNING', LONGER_WARNING, "g++'s warning about call three (output_quiz_longer_gcc.txt)."),
    ts('LONGER_ASAN_SHORT', LONGER_ASAN_SHORT, f'RUN_LONGER_ASAN, trimmed: {note}. The rows are long: soft-wrap them, never cut them.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
