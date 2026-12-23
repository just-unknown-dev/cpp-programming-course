#!/usr/bin/env python3
"""CPP10: turn this folder's sources and saved runs into remotion/src/episodes/cpp10/cpp10Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp10_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp10' / 'cpp10Data.ts'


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


# export name -> file. A changed version of a file lives in a subfolder under the same name; on screen it keeps that name.
SOURCES = {
    'COUNTER_CPP': 'counter.cpp',
    'COUNTER_USING_CPP': 'with_using/counter.cpp',
    'ONE_FILE_CPP': 'one_file.cpp',
    'NO_HEADER_MAIN_CPP': 'split/no_header/main.cpp',
    'SPLIT_MATHX_HPP': 'split/mathx.hpp',
    'SPLIT_MATHX_CPP': 'split/mathx.cpp',
    'SPLIT_MAIN_CPP': 'split/main.cpp',
    'CHANGED_MATHX_CPP': 'split/changed/mathx.cpp',
    'CHANGED_ALONE_MATHX_CPP': 'split/changed_alone/mathx.cpp',
    'SETTINGS_HPP': 'twice/settings.hpp',
    'SETTINGS_FIXED_HPP': 'twice/fixed/settings.hpp',
    'TEAMS_HPP': 'twice/teams.hpp',
    'TEAMS_FIXED_HPP': 'twice/fixed/teams.hpp',
    'TWICE_MAIN_CPP': 'twice/main.cpp',
    'ODR_MATHX_HPP': 'odr/mathx.hpp',
    'ODR_MATHX_INLINE_HPP': 'odr/fixed/mathx.hpp',
    'ODR_MAIN_CPP': 'odr/main.cpp',
    'ODR_REPORT_CPP': 'odr/report.cpp',
    'FLOORS_CPP': 'floors.cpp',
    'VOLUMES_CPP': 'volumes.cpp',
    'HELPERS_HPP': 'using_header/helpers.hpp',
    'USING_HEADER_MAIN_CPP': 'using_header/main.cpp',
    'LETTERS_CPP': 'letters.cpp',
    'LETTERS_USING_CPP': 'with_using/letters.cpp',
    'CHECKS_HPP': 'unnamed/checks.hpp',
    'SCORES_CPP': 'unnamed/scores.cpp',
    'AGES_CPP': 'unnamed/ages.cpp',
    'SCORES_FIXED_CPP': 'unnamed/fixed/scores.cpp',
    'AGES_FIXED_CPP': 'unnamed/fixed/ages.cpp',
    'CHECKS_MAIN_CPP': 'unnamed/main.cpp',
    'HELLO_CPP': 'modules/hello.cpp',
    'MODULE_MATHX_CPPM': 'modules/mathx.cppm',
    'MODULE_MAIN_CPP': 'modules/main.cpp',
    'MODULE_HIDDEN_CPP': 'modules/hidden.cpp',
    'INCLUDE_PRINT_CPP': 'speed/include_print.cpp',
    'INCLUDE_ALL_CPP': 'speed/include_all.cpp',
    'IMPORT_STD_CPP': 'speed/import_std.cpp',
    'OLDER_MATHX_H': 'older/mathx.h',
    'OLDER_MATHX_CPP': 'older/mathx.cpp',
    'OLDER_MAIN_CPP': 'older/main.cpp',
    'KIT_HPP': 'sorting/kit.hpp',
    'KIT_CPP': 'sorting/kit.cpp',
    'KIT_MAIN_CPP': 'sorting/main.cpp',
    'LIB_MATHX_HPP': 'library/mathx.hpp',
    'LIB_GCD_CPP': 'library/gcd.cpp',
    'LIB_PRIME_CPP': 'library/prime.cpp',
    'LIB_PRIMES_CPP': 'library/primes.cpp',
    'LIB_FRACTION_CPP': 'library/fraction.cpp',
    'GREET_HPP': 'interview/greet.hpp',
    'GREET_INLINE_HPP': 'interview/fix_inline/greet.hpp',
    'GREET_SPLIT_HPP': 'interview/fix_split/greet.hpp',
    'GREET_SPLIT_CPP': 'interview/fix_split/greet.cpp',
    'PARTY_CPP': 'interview/party.cpp',
    'GREET_MAIN_CPP': 'interview/main.cpp',
}

SESSIONS = {
    'RUN_COUNTER': 'output_counter.txt',
    'RUN_COUNTER_USING': 'output_counter_using.txt',
    'RUN_COUNTER_CLANG': 'output_counter_clang.txt',
    'RUN_ONE_FILE': 'output_one_file.txt',
    'RUN_NO_HEADER': 'output_no_header.txt',
    'RUN_SPLIT': 'output_split.txt',
    'RUN_PASTED': 'output_pasted.txt',
    'RUN_PASTED_MAIN': 'output_pasted_main.txt',
    'RUN_CHANGED': 'output_changed.txt',
    'RUN_CHANGED_ALONE': 'output_changed_alone.txt',
    'RUN_TWICE': 'output_twice.txt',
    'RUN_TWICE_FIXED': 'output_twice_fixed.txt',
    'RUN_TWICE_EVERY': 'output_twice_every.txt',
    'RUN_ODR': 'output_odr.txt',
    'RUN_ODR_NM': 'output_odr_nm.txt',
    'RUN_ODR_FIXED': 'output_odr_fixed.txt',
    'RUN_ODR_FIXED_NM': 'output_odr_fixed_nm.txt',
    'RUN_FLOORS': 'output_floors.txt',
    'RUN_VOLUMES': 'output_volumes.txt',
    'RUN_USING_HEADER': 'output_using_header.txt',
    'RUN_LETTERS': 'output_letters.txt',
    'RUN_LETTERS_USING': 'output_letters_using.txt',
    'RUN_HELPERS': 'output_helpers.txt',
    'RUN_HELPERS_FIXED': 'output_helpers_fixed.txt',
    'RUN_HELPERS_NM': 'output_helpers_nm.txt',
    'RUN_IMPORT_NOFLAG': 'output_import_noflag.txt',
    'RUN_IMPORT_NOSTD': 'output_import_nostd.txt',
    'RUN_IMPORT_STD': 'output_import_std.txt',
    'RUN_IMPORT_ONEFLAG': 'output_import_oneflag.txt',
    'RUN_IMPORT_STD_CLANG': 'output_import_std_clang.txt',
    'RUN_MODULE_ORDER': 'output_module_order.txt',
    'RUN_MODULE': 'output_module.txt',
    'RUN_MODULE_HIDDEN': 'output_module_hidden.txt',
    'RUN_MODULES_MANUAL': 'output_modules_manual.txt',
    'RUN_LINES': 'output_lines.txt',
    'RUN_COMPILE_SPEED': 'output_compile_speed.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_SORTING': 'output_sorting.txt',
    'RUN_LIBRARY': 'output_library.txt',
    'RUN_INTERVIEW': 'output_interview.txt',
    'RUN_INTERVIEW_SPLIT': 'output_interview_split.txt',
    'RUN_INTERVIEW_INLINE': 'output_interview_inline.txt',
    'RUN_SHORT_COUNTER': 'output_short_counter.txt',
    'RUN_SHORT_USING': 'output_short_using.txt',
    'RUN_SHORT_LETTERS': 'output_short_letters.txt',
    'RUN_SHORT_LETTERS_USING': 'output_short_letters_using.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def silent(key, *starts):
    """Every command that starts with one of `starts` printed nothing (no error, no warning)."""
    return all(not o for c, o in outputs(ses[key]) if c.startswith(starts))


def line_added(before, after, at, text):
    """`after` is `before` with exactly one line, `text`, added as line `at`."""
    return after[at - 1] == text and after[:at - 1] + after[at:] == before


def trim(key, wanted):
    """Whole rows of a session, in order, with a `…` row wherever rows were left out. `wanted` is a list of texts; each
    picks the next row that contains it."""
    rows, res, i = ses[key], [], 0
    for w in wanted:
        j = next((k for k in range(i, len(rows)) if w in rows[k]['text']), None)
        if j is None:
            raise SystemExit(f'{key}: no row with {w!r} after row {i}')
        if j > i:
            res.append({'kind': 'out', 'text': '…'})
        res.append(rows[j])
        i = j + 1
    if i < len(rows):
        res.append({'kind': 'out', 'text': '…'})
    return res


# ── S01 / S11: one line, and `count` is ambiguous ──
check('counter', runs('RUN_COUNTER', './counter'), [['count: 1']])
check('one line added to counter.cpp', line_added(src['COUNTER_CPP'], src['COUNTER_USING_CPP'], 2, 'using namespace std;'), True)
check('counter: only <print> is included', [l for l in src['COUNTER_USING_CPP'] if l.startswith('#include')], ['#include <print>'])
check('counter with using: ambiguous', has('RUN_COUNTER_USING', "counter.cpp:7:7: error: reference to 'count' is ambiguous"), True)
check('counter with using: two candidates', (has('RUN_COUNTER_USING', '• there are 2 candidates'), has('RUN_COUNTER_USING', 'std::count(_IIter, _IIter, const _Tp&)'),
      has('RUN_COUNTER_USING', "• candidate 2: 'int count'")), (True, True, True))
chain = [r['text'].strip() for r in ses['RUN_COUNTER_USING'] if ' from ' in r['text']]
check('through print, which includes format, which includes more',
      [re.sub(r'^.*/', '', c).rstrip(',:') for c in chain], ['unicode.h:39', 'format:62', 'print:43', 'from counter.cpp:1'])
check('clang++ compiles the same file and prints 1', (runs('RUN_COUNTER_CLANG', './counter'), silent('RUN_COUNTER_CLANG', 'clang++')), ([['count: 1']], True))
COUNTER_USING_ROWS = trim('RUN_COUNTER_USING', ['g++ ', "counter.cpp:7:7: error: reference to 'count' is ambiguous", '7 |     ++count;', '|       ^~~~~',
                                                '• there are 2 candidates', '16.2.0/format:62', '16.2.0/print:43', 'from counter.cpp:1:', "• candidate 2: 'int count'"])
check('using_header: main never wrote the line', any('using' in l for l in src['USING_HEADER_MAIN_CPP']), False)
check('using_header: the header did', src['HELPERS_HPP'][2], 'using namespace std;')
check('using_header: main breaks anyway', has('RUN_USING_HEADER', "main.cpp:6:7: error: reference to 'count' is ambiguous"), True)
USING_HEADER_ROWS = trim('RUN_USING_HEADER', ['g++ ', "main.cpp:6:7: error: reference to 'count' is ambiguous", '6 |     ++count;', '|       ^~~~~',
                                              '16.2.0/print:43', 'from helpers.hpp:2,', 'from main.cpp:1:'])

# ── S03–S06: one file, the header, the build, the check ──
check('one file', runs('RUN_ONE_FILE', './one_file'), [['16 64']])
check('no header', has('RUN_NO_HEADER', "main.cpp:4:27: error: 'square' was not declared in this scope"), True)
check('split: sixteen and sixty-four', runs('RUN_SPLIT', './app'), [['16 64']])
check('split: the header never appears in the commands', any('.hpp' in c for c, _ in outputs(ses['RUN_SPLIT'])), False)
decl = ['int square(int x);', 'int cube(int x);']
check('mathx.hpp: the declarations', src['SPLIT_MATHX_HPP'][2:], decl)
check('pasted into mathx.cpp', [l for l in runs('RUN_PASTED', 'g++ -std=c++23 -E -P mathx.cpp')[0] if l][:2], decl)
check('pasted into main.cpp', [l for l in runs('RUN_PASTED_MAIN', 'head -n 3 main.txt')[0] if l], decl)
check('no #include left', any('#include' in r['text'] for k in ('RUN_PASTED', 'RUN_PASTED_MAIN') for r in ses[k]), False)
check('changed: caught', (has('RUN_CHANGED', "mathx.cpp:3:11: error: ambiguating new declaration of 'long long int square(int)'"),
      has('RUN_CHANGED', "mathx.hpp:3:5: note: old declaration 'int square(int)'")), (True, True))
check('changed_alone: the same file without its #include', src['CHANGED_ALONE_MATHX_CPP'], src['CHANGED_MATHX_CPP'][2:])
check('changed_alone: compiles and links without a word, with -Wall -Wextra',
      [(c.split()[0], o) for c, o in outputs(ses['RUN_CHANGED_ALONE'])], [('g++', []), ('g++', []), ('echo', ['0'])])

# ── S07: the same header twice ──
check('twice', has('RUN_TWICE', "settings.hpp:1:15: error: redefinition of 'constexpr const int max_players'"), True)
check('twice: #pragma once is the one line added', line_added(src['SETTINGS_HPP'], src['SETTINGS_FIXED_HPP'], 1, '#pragma once'), True)
check('twice fixed', runs('RUN_TWICE_FIXED', './main'), [['4 players, 2 teams']])
check('every header: teams.hpp gets the same line', line_added(src['TEAMS_HPP'], src['TEAMS_FIXED_HPP'], 1, '#pragma once'), True)
check('every header: the same output', runs('RUN_TWICE_EVERY', './main'), [['4 players, 2 teams']])

# ── S08: the one-definition rule ──
odr = outputs(ses['RUN_ODR'])
check('odr: each file compiles', [o for c, o in odr if ' -c ' in c], [[], []])
check('odr: the link fails', any('multiple definition of `square(int)\'' in l for l in odr[2][1]), True)
check('odr: the header has #pragma once', src['ODR_MATHX_HPP'][0], '#pragma once')
nm = lambda key: [o[0].split()[1:] for _, o in outputs(ses[key])]
check('odr nm: a capital T in each', nm('RUN_ODR_NM'), [['T', 'square(int)']] * 2)
check('odr fixed: `inline` is the only change', [l.replace('inline ', '') for l in src['ODR_MATHX_INLINE_HPP']], src['ODR_MATHX_HPP'])
check('odr fixed', runs('RUN_ODR_FIXED', './app'), [['16', '5 squared is 25']])
check('odr fixed nm: W, and one square in the program', nm('RUN_ODR_FIXED_NM'), [['W', 'square(int)']] * 3)
check('odr fixed nm: one row each', [len(o) for _, o in outputs(ses['RUN_ODR_FIXED_NM'])], [1, 1, 1])

# ── S09–S10: namespaces ──
check('floors', runs('RUN_FLOORS', './floors'), [['US: 0 flights up', 'UK: 1 flight up']])
check('volumes: three and eight', runs('RUN_VOLUMES', './volumes'), [['music:   3', 'effects: 8', 'effects: 8']])

# ── S12: five letters become six ──
check('letters: one line added', line_added(src['LETTERS_CPP'], src['LETTERS_USING_CPP'], 3, 'using namespace std;'), True)
check('letters: five', runs('RUN_LETTERS', './letters'), [['5 letters']])
check('letters: six with g++ and with clang++', runs('RUN_LETTERS_USING', './letters'), [['6 letters'], ['6 letters']])
check('letters: no warning from either, with -Wall -Wextra', (silent('RUN_LETTERS_USING', 'g++', 'clang++'),
      all('-Wall -Wextra' in c for c, _ in outputs(ses['RUN_LETTERS_USING']) if '++' in c)), (True, True))
check('"hello" and its hidden zero', len('hello') + 1, 6)

# ── S13: just for this file ──
check('helpers: multiple definition', has('RUN_HELPERS', 'multiple definition of `is_valid(int)\''), True)
check('helpers: the limits', (src['SCORES_CPP'][3], src['AGES_CPP'][3]), ('    return score >= 0 && score <= 100;', '    return age >= 0 && age <= 150;'))
check('helpers fixed', runs('RUN_HELPERS_FIXED', './app'), [['score 120: false', 'age 120:   true']])
check('helpers nm: a small t', [r['text'].split(' ', 1)[1] for r in ses['RUN_HELPERS_NM'] if r['kind'] == 'out'],
      ['T good_score(int)', 't (anonymous namespace)::is_valid(int)'])

# ── S14–S17: modules ──
hello = [['Hello from a module!']]
check('import std, g++', runs('RUN_IMPORT_STD', './hello'), hello)
check('import std, one flag', runs('RUN_IMPORT_ONEFLAG', './hello'), hello)
check('import std, clang++', runs('RUN_IMPORT_STD_CLANG', './hello'), hello)
check('module: 25 and 20', runs('RUN_MODULE', './app'), [['25 20']])
check('module: the helper stays inside', has('RUN_MODULE_HIDDEN', "error: 'quadruple' was not declared in this scope"), True)
check('module: two exports', sum(l.startswith('export int') for l in src['MODULE_MATHX_CPPM']), 2)
check('module: built first', has('RUN_MODULE_ORDER', 'mathx: note: imports must be built before being imported'), True)
check("GCC's manual: experimental", has('RUN_MODULES_MANUAL', 'C++20 modules support is still experimental'), True)
MODULE_ORDER_ROWS = trim('RUN_MODULE_ORDER', ['g++ ', 'mathx: error: failed to read compiled module', 'imports must be built before being imported', 'compilation terminated.'])
LINES = dict(zip(['include_print', 'include_all', 'import_std'], [int(o[0]) for _, o in outputs(ses['RUN_LINES'])]))
check_range('lines: "about sixty-seven thousand"', LINES['include_print'], 66_500, 67_500)
check_range('lines: "about two hundred thousand"', LINES['include_all'], 195_000, 205_000)
check('lines: eleven', LINES['import_std'], 11)
check('speed: the same main three ways', src['INCLUDE_PRINT_CPP'][1:] == src['INCLUDE_ALL_CPP'][1:] == src['IMPORT_STD_CPP'][1:], True)
COMPILE_RUNS = {}
for l in lines('output_compile_runs.txt'):
    name, sec = l.split()
    COMPILE_RUNS.setdefault(name, []).append(float(sec))
check('five runs each', sorted((k, len(v)) for k, v in COMPILE_RUNS.items()), [('import_std', 5), ('include_all', 5), ('include_print', 5), ('std_module', 5)])
COMPILE_SPEED = {k: round(statistics.median(v), 3) for k, v in COMPILE_RUNS.items()}
# The narration compares, and never says a time: that has to hold in every saved round, busy machine or not. Round 0 is the
# terminal session (its `real` rows, in the order of its commands).
SESSION_TIMES = [float(m) * 60 + float(s) for m, s in re.findall(r'^real\s+(\d+)m([\d.]+)s', '\n'.join(lines('output_compile_speed.txt')), re.M)]
ROUNDS = [dict(zip(['include_print', 'include_all', 'std_module', 'import_std'], SESSION_TIMES))]
ROUNDS += [{k: v[i] for k, v in COMPILE_RUNS.items()} for i in range(5)]
for i, r in enumerate(ROUNDS):
    check(f'compile, round {i}: the import is the fastest', min(r, key=r.get), 'import_std')
    check_range(f'compile, round {i}: "including print took up to twice as long"', r['include_print'] / r['import_std'], 1.25, 2.05)
    check_range(f'compile, round {i}: "including everything, three to four times"', r['include_all'] / r['import_std'], 2.75, 4.25)
    check_range(f'compile, round {i}: the std module, "a few seconds"', r['std_module'], 2.5, 6.0)

# ── S18 ──
check('older', runs('RUN_OLDER', './app'), [['16']])
check('older: included twice on purpose', src['OLDER_MATHX_CPP'][:2], ['#include "mathx.h"'] * 2)

# ── S19–S20: problem time ──
check('sorting', runs('RUN_SORTING', './app'), [['4 36 3']])
check('sorting: two files include kit.hpp', [src[k][0] for k in ('KIT_CPP', 'KIT_MAIN_CPP')], ['#include "kit.hpp"'] * 2)
PRIMES = [int(x) for x in runs('RUN_LIBRARY', './primes')[0][0].split()]
check('library: the primes below thirty', PRIMES, [n for n in range(2, 30) if all(n % d for d in range(2, n))])
check('library: 84/126 is 2/3', runs('RUN_LIBRARY', './fraction'), [['84/126 = 2/3']])
check('library: no errors, no warnings', silent('RUN_LIBRARY', 'g++', 'ar'), True)

# ── S21–S22: interview corner ──
iv = outputs(ses['RUN_INTERVIEW'])
check('interview: both compile, the link fails', (iv[0][1], any('multiple definition of `greet()\'' in l for l in iv[1][1])), ([], True))
check('interview: its first line is pragma once', src['GREET_HPP'][0], '#pragma once')
for k in ('RUN_INTERVIEW_SPLIT', 'RUN_INTERVIEW_INLINE'):
    check(f'{k}: hello three times', runs(k, './app'), [['Hello!'] * 3])

# ── The Short ──
check('short counter', runs('RUN_SHORT_COUNTER', './go'), [['count: 1']])
check('short: ambiguous', has('RUN_SHORT_USING', "error: reference to 'count' is ambiguous"), True)
check('short letters', (runs('RUN_SHORT_LETTERS', './go'), runs('RUN_SHORT_LETTERS_USING', './go')), ([['5 letters']], [['6 letters']]))
check('short letters: no warning', silent('RUN_SHORT_LETTERS_USING', 'g++'), True)
SHORT_USING_ROWS = trim('RUN_SHORT_USING', ['g++ ', "counter.cpp:7:7: error: reference to 'count' is ambiguous", '7 |     ++count;', '|       ^~~~~'])
for k in ('COUNTER_CPP', 'COUNTER_USING_CPP', 'LETTERS_CPP', 'LETTERS_USING_CPP'):
    check(f'{k} fits the Short card (40 characters, 12 lines)', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))

for k, v in src.items():
    if max(len(l) for l in v) > 60 or len(v) > 18:
        raise SystemExit(f'{k}: too big for a code card')

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp10-headers-namespaces-and-modules/code/make_cpp10_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line. On screen its title is `{pathlib.PurePosixPath(v).name}`.'))
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
note = 'whole rows of the saved run, `…` where rows were left out'
parts += [
    ts('COUNTER_USING_ROWS', COUNTER_USING_ROWS, f'RUN_COUNTER_USING, trimmed: {note}. The three `from` rows are the include chain (S11).'),
    ts('USING_HEADER_ROWS', USING_HEADER_ROWS, f'RUN_USING_HEADER, trimmed: {note}.'),
    ts('MODULE_ORDER_ROWS', MODULE_ORDER_ROWS, f'RUN_MODULE_ORDER, trimmed: {note}.'),
    ts('SHORT_USING_ROWS', SHORT_USING_ROWS, f'RUN_SHORT_USING, trimmed: {note}.'),
    ts('LINES', LINES, 'Lines left after the preprocessor for the same three-line main (output_lines.txt).'),
    ts('COMPILE_SPEED', COMPILE_SPEED, 'Median of five compile times each, in seconds (output_compile_runs.txt; g++ -c, no optimization, Docker on an Intel Core i7-13700HX laptop). std_module: building the std module itself, needed once.'),
    ts('COMPILE_RUNS', COMPILE_RUNS, 'Every timed compile, in seconds (output_compile_runs.txt).'),
    ts('PRIMES', PRIMES, "primes.cpp's output as numbers (output_library.txt)."),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
