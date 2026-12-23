#!/usr/bin/env python3
"""CPP11: turn this folder's sources and saved runs into remotion/src/episodes/cpp11/cpp11Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp11_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.

    python make_cpp11_data.py --provisional

writes the file although timings are out of range (everything else must still match), so that scenes can be built
before `run_speed.sh` and `run.sh` had a quiet machine. The file then says TIMINGS_PROVISIONAL = true and lists what
doesn't match. Never narrate or render the final video from a provisional file.
"""
import json
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp11' / 'cpp11Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, or output."""
    return [{'kind': 'cmd', 'text': l[2:]} if l.startswith('$ ') else {'kind': 'out', 'text': l} for l in lines(name)]


def outputs(rows):
    """Output rows grouped by the command before them: [[command, [output lines]]]."""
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


PROVISIONAL = '--provisional' in sys.argv[1:]
UNVERIFIED = []


def check_range(name, got, lo, hi):
    """Only for timings: they depend on the machine."""
    if not lo <= got < hi and PROVISIONAL:
        UNVERIFIED.append(f'{name}: the saved run says {got:.3f}, the scripts assume {lo} to {hi}')
    elif not lo <= got < hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Run run_speed.sh and run.sh on a quiet machine; if it stays like this, change the scripts.')
    return got


SOURCES = {
    'TWO_SUM_CPP': 'toolbox/two_sum.cpp',
    'PRIMES_CPP': 'toolbox/primes.cpp',
    'FRACTION_CPP': 'toolbox/fraction.cpp',
    'MATHX_HPP': 'toolbox/mathx/mathx.hpp',
    'GCD_CPP': 'toolbox/mathx/gcd.cpp',
    'PRIME_CPP': 'toolbox/mathx/prime.cpp',
    'PRIME_BUG_CPP': 'changes/bug/prime.cpp',
    'PRIME_CHANGED_CPP': 'changes/prime.cpp',
    'THREE_LINES': 'steps/1_three_lines/CMakeLists.txt',
    'CXX23_STEP': 'steps/2_cxx23/CMakeLists.txt',
    'LIBRARY_STEP': 'steps/3_library/CMakeLists.txt',
    'PRIVATE_STEP': 'steps/4_private/CMakeLists.txt',
    'TOOLBOX_CMAKE': 'toolbox/CMakeLists.txt',
    'PRESETS_JSON': 'toolbox/CMakePresets.json',
    'GITIGNORE': 'toolbox/.gitignore',
    'TESTS_CMAKE': 'steps/5_tests/CMakeLists.txt',
    'TESTS_CPP': 'steps/5_tests/tests.cpp',
    'CHART_CMAKE': 'steps/6_chart/CMakeLists.txt',
    'CHART_CPP': 'steps/6_chart/chart.cpp',
    'OLDER_CMAKE': 'older/CMakeLists.txt',
    'PROBLEMS_CMAKE': 'problems/CMakeLists.txt',
    'SAVED_CPP': 'interview/saved.cpp',
    'SAVED_FIXED_CPP': 'interview/saved_fixed.cpp',
}

SESSIONS = {
    'RUN_SLOW': 'output_slow.txt',
    'RUN_FAST': 'output_fast.txt',
    'RUN_BUILD_TYPE': 'output_build_type.txt',
    'RUN_PLAN_FLAGS': 'output_plan_flags.txt',
    'RUN_FLAGS': 'output_flags.txt',
    'RUN_HAS_PAIR_SLOW': 'output_has_pair_slow.txt',
    'RUN_HAS_PAIR_FAST': 'output_has_pair_fast.txt',
    'RUN_TYPO': 'output_typo.txt',
    'RUN_BY_HAND': 'output_by_hand.txt',
    'RUN_STALE': 'output_stale.txt',
    'RUN_BY_HAND_FIXED': 'output_by_hand_fixed.txt',
    'RUN_CONFIGURE': 'output_configure.txt',
    'RUN_PRINTLN': 'output_println.txt',
    'RUN_FIRST': 'output_first.txt',
    'RUN_PLAN': 'output_plan.txt',
    'RUN_DISPOSABLE': 'output_disposable.txt',
    'RUN_GITIGNORE': 'output_gitignore.txt',
    'RUN_LIBRARY': 'output_library.txt',
    'RUN_PRIVATE': 'output_private.txt',
    'RUN_PUBLIC': 'output_public.txt',
    'RUN_PLAN_SIZE': 'output_plan_size.txt',
    'RUN_ARROWS': 'output_arrows.txt',
    'RUN_BUILD_ALL': 'output_build_all.txt',
    'RUN_REBUILD_NONE': 'output_rebuild_none.txt',
    'RUN_REBUILD_PRIME': 'output_rebuild_prime.txt',
    'RUN_REBUILD_PRIMES': 'output_rebuild_primes.txt',
    'RUN_REBUILD_HEADER': 'output_rebuild_header.txt',
    'RUN_REBUILD_README': 'output_rebuild_readme.txt',
    'RUN_PRESETS': 'output_presets.txt',
    'RUN_PRESET_RELEASE': 'output_preset_release.txt',
    'RUN_PRESET_DEBUG': 'output_preset_debug.txt',
    'RUN_PRESET_TYPO': 'output_preset_typo.txt',
    'RUN_TESTS': 'output_tests.txt',
    'RUN_FETCH': 'output_fetch.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_PROBLEMS': 'output_problems.txt',
    'RUN_PROBLEMS_RUN': 'output_problems_run.txt',
    'RUN_INTERVIEW': 'output_interview.txt',
    'RUN_INTERVIEW_TEXT': 'output_interview_text.txt',
    'RUN_INTERVIEW_FIXED': 'output_interview_fixed.txt',
    'RUN_SHORT_SLOW': 'output_short_slow.txt',
    'RUN_SHORT_FAST': 'output_short_fast.txt',
    'RUN_SHORT_CHECK': 'output_short_check.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def cmds(key):
    return [r['text'] for r in ses[key] if r['kind'] == 'cmd']


def pick(key, wanted):
    """Whole rows of a session, in order, each found by a piece of its text (or, after `=`, by all of it).
    A `…` row marks every gap between the first and the last row shown."""
    rows, out, i = ses[key], [], 0
    for w in wanted:
        j = next((k for k in range(i, len(rows))
                  if (rows[k]['text'] == w[1:] if w.startswith('=') else w in rows[k]['text'])), None)
        if j is None:
            raise SystemExit(f'{key}: no row with {w!r} after row {i}')
        if out and j > i and any(r['text'] for r in rows[i:j]):
            out.append({'kind': 'out', 'text': '…'})
        out.append(rows[j])
        i = j + 1
    return out


def steps(key, command='cmake --build build', nth=0):
    """Ninja's numbered rows of one build: ([what it built], how many it counted)."""
    built, total = [], 0
    for l in runs(key, command)[nth]:
        m = re.match(r'^\[\d+/(\d+)\] (?:Building CXX object|Linking CXX (?:executable|static library)) (\S+)$', l)
        if m:
            built.append(m.group(2).split('/')[-1])
            total = int(m.group(1))
    return built, total


def real(key, command):
    """The `real` seconds that `time` printed for one command."""
    row = next(l for l in runs(key, command)[0] if l.startswith('real'))
    m = re.match(r'real\s+(\d+)m([\d.]+)s', row)
    return int(m.group(1)) * 60 + float(m.group(2))


# ── S01, S12, S14, S19: the timings ──
def medians(name, want):
    times = {}
    for l in lines(name):
        k, sec = l.split()
        times.setdefault(k, []).append(float(sec))
    check(f'{name}: five runs each', sorted((k, len(v)) for k, v in times.items()), sorted((k, 5) for k in want))
    return times, {k: statistics.median(v) for k, v in times.items()}


SPEED_RUNS, SPEED = medians('output_two_sum_runs.txt', ['none', 'Debug', 'Relase', 'Release'])
check_range('no build type: "about three seconds"', SPEED['none'], 2.6, 3.4)
check_range('Release: "a seventh of a second"', SPEED['Release'], 0.13, 0.156)
check_range('"about twenty times faster"', SPEED['none'] / SPEED['Release'], 18.0, 22.5)
check_range('the typo: "as slow as before"', SPEED['Relase'] / SPEED['none'], 0.85, 1.15)
check_range('Debug is no faster than no build type', SPEED['Debug'] / SPEED['none'], 0.85, 1.2)
PROBLEMS_RUNS, PROBLEMS_SPEED = medians('output_problems_runs.txt', ['one_by_one', 'ninja'])
check_range('Ninja: "several times faster" than one after another', PROBLEMS_SPEED['one_by_one'] / PROBLEMS_SPEED['ninja'], 3.0, 24.0)
CORES = int(lines('output_cores.txt')[0])
check_range('the single run in the slow terminal', real('RUN_SLOW', 'time ./slow/two_sum'), 2.5, 3.5)
check_range('the single run in the fast terminal', real('RUN_FAST', 'time ./fast/two_sum'), 0.12, 0.17)
check_range('the single run of the typo', real('RUN_TYPO', 'time ./typo/two_sum'), 2.5, 3.5)
check_range('the single run of the preset', real('RUN_PRESET_RELEASE', 'time ./build/release/two_sum'), 0.12, 0.17)
check_range('the Short: slow', real('RUN_SHORT_SLOW', 'time ./slow/two_sum'), 2.5, 3.5)
check_range('the Short: fast', real('RUN_SHORT_FAST', 'time ./fast/two_sum'), 0.12, 0.17)
for k, c in (('RUN_SLOW', 'time ./slow/two_sum'), ('RUN_FAST', 'time ./fast/two_sum'), ('RUN_TYPO', 'time ./typo/two_sum')):
    check(f'{k}: the same answer', runs(k, c)[0][0], 'pair found: false')

N = 30_000
PAIRS = check('"four hundred and fifty million pairs"', N * (N - 1) // 2, 449_985_000)
check('two_sum.cpp says thirty thousand', "i < 30'000" in src['TWO_SUM_CPP'][14], True)
check('no pair: even prices, odd total', ('push_back(2 * i)' in src['TWO_SUM_CPP'][14], "99'999" in src['TWO_SUM_CPP'][15]), (True, True))

# ── S03: by hand ──
WITH_NINE = '2 3 4 5 7 9 11 13 17 19 23 25 29'
RIGHT = '2 3 5 7 11 13 17 19 23 29'
check('by hand: five commands, then the program', (len(cmds('RUN_BY_HAND')), cmds('RUN_BY_HAND')[-1]), (6, './primes'))
check('by hand: nine is on the list', runs('RUN_BY_HAND', './primes'), [[WITH_NINE]])
check('the old library: nine is still there', runs('RUN_STALE', './primes'), [[WITH_NINE]])
check('the old library: no warning', [o for c, o in outputs(ses['RUN_STALE']) if c.startswith('g++')], [[]])
check('built again: nine is gone', runs('RUN_BY_HAND_FIXED', './primes'), [[RIGHT]])
check('the bug and the fix', (src['PRIME_BUG_CPP'][4].strip(), src['PRIME_CPP'][4].strip()),
      ('for (long long d = 2; d * d < n; ++d) {', 'for (long long d = 2; d * d <= n; ++d) {'))
check('the bug is the only difference', [i for i, (a, b) in enumerate(zip(src['PRIME_BUG_CPP'], src['PRIME_CPP'])) if a != b], [4])

# ── S05–S07: the smallest CMakeLists.txt ──
check('three lines, then four', (len(src['THREE_LINES']), len(src['CXX23_STEP'])), (3, 4))
check('the first three lines stay', src['CXX23_STEP'][:3], src['THREE_LINES'])
check('println needs C++23', (has('RUN_PRINTLN', "error: 'println' is not a member of 'std'"),
                              has('RUN_PRINTLN', "note: 'std::println' is only available from C++23 onwards")), (True, True))
check('CMake runs again by itself', has('RUN_FIRST', '[0/1] Re-running CMake...'), True)
check('first run', runs('RUN_FIRST', './build/two_sum'), [['pair found: false']])
wc = [l.split() for l in runs('RUN_PLAN', 'wc -l CMakeLists.txt build/build.ninja')[0]]
PLAN_LINES = {'cmakelists': int(wc[0][0]), 'plan': int(wc[1][0])}
check('"our four lines became a plan of a hundred and thirty-eight"', PLAN_LINES, {'cmakelists': 4, 'plan': 138})
check('in the build folder', runs('RUN_PLAN', 'ls build')[0], ['CMakeCache.txt', 'CMakeFiles', 'build.ninja', 'cmake_install.cmake', 'two_sum'])
check('the folder comes back', runs('RUN_DISPOSABLE', './build/two_sum'), [['pair found: false']])
check('.gitignore', src['GITIGNORE'], ['build/'])

# ── S08–S10: a library, PUBLIC and PRIVATE ──
check('the library step keeps the first lines', [l for l in src['LIBRARY_STEP'][:5] if l], src['CXX23_STEP'])
for k in ('RUN_LIBRARY', 'RUN_PRIVATE'):
    check(f'{k}: the header is not found', has(k, '/toolbox/primes.cpp:1:10: fatal error: mathx.hpp: No such file or directory'), True)
check('PRIVATE and PUBLIC, line 8', (src['PRIVATE_STEP'][7], src['TOOLBOX_CMAKE'][7]),
      ('target_include_directories(mathx PRIVATE mathx)', 'target_include_directories(mathx PUBLIC mathx)'))
check('PUBLIC: it builds', (runs('RUN_PUBLIC', './build/primes'), runs('RUN_PUBLIC', './build/fraction')), ([[RIGHT]], [['84/126 = 2/3']]))
arrows = [o for _, o in outputs(ses['RUN_ARROWS'])]
ARROWS = check('what travelled', {'mathx': [l.strip() for l in arrows[0]], 'primes': [l.strip() for l in arrows[1]]},
               {'mathx': ['FLAGS = -std=gnu++23 -Wall -Wextra', 'INCLUDES = -I/toolbox/mathx'],
                'primes': ['FLAGS = -std=gnu++23', 'INCLUDES = -I/toolbox/mathx']})
check('primes asks for nothing but mathx', [l for l in src['TOOLBOX_CMAKE'] if '(primes' in l],
      ['add_executable(primes primes.cpp)', 'target_link_libraries(primes PRIVATE mathx)'])
check('the finished file starts like the library step', src['TOOLBOX_CMAKE'][:7], src['LIBRARY_STEP'][:7])

# ── S11, S20: only what changed ──
BUILD_ALL, n_all = steps('RUN_BUILD_ALL')
OBJECTS = ['gcd.cpp.o', 'prime.cpp.o', 'primes.cpp.o', 'fraction.cpp.o', 'two_sum.cpp.o']
PROGRAMS = ['primes', 'fraction', 'two_sum']
check('nine steps', (n_all, sorted(BUILD_ALL)), (9, sorted(OBJECTS + ['libmathx.a'] + PROGRAMS)))
REBUILD = {}
for name, key, want in (
    ('none', 'RUN_REBUILD_NONE', []),
    ('prime', 'RUN_REBUILD_PRIME', ['prime.cpp.o', 'libmathx.a', 'primes', 'fraction']),
    ('readme', 'RUN_REBUILD_README', []),
    ('primes', 'RUN_REBUILD_PRIMES', ['primes.cpp.o', 'primes']),
    ('header', 'RUN_REBUILD_HEADER', ['gcd.cpp.o', 'prime.cpp.o', 'primes.cpp.o', 'fraction.cpp.o', 'libmathx.a', 'primes', 'fraction']),
):
    built, total = steps(key)
    check(f'rebuild {name}', (sorted(built), total), (sorted(want), len(want)))
    REBUILD[name] = built
    if not want:
        check(f'rebuild {name}: no work', runs(key, 'cmake --build build'), [['ninja: no work to do.']])
check('steps: 0, 4, 0, 2, 7', [len(REBUILD[k]) for k in ('none', 'prime', 'readme', 'primes', 'header')], [0, 4, 0, 2, 7])
check('"four source files include it"', [f for f in ('GCD_CPP', 'PRIME_CPP', 'PRIMES_CPP', 'FRACTION_CPP', 'TWO_SUM_CPP')
                                          if '#include "mathx.hpp"' in src[f]], ['GCD_CPP', 'PRIME_CPP', 'PRIMES_CPP', 'FRACTION_CPP'])
check('the changed prime check still works', runs('RUN_REBUILD_PRIME', './build/primes'), [[RIGHT]])

# ── S12, S14: the missing word ──
check('the build type in the cache', [o for _, o in outputs(ses['RUN_BUILD_TYPE'])], [['CMAKE_BUILD_TYPE:STRING='], ['CMAKE_BUILD_TYPE:STRING=Release']])
check('the options in the plan', [o[0].strip() for _, o in outputs(ses['RUN_PLAN_FLAGS'])],
      ['FLAGS = -std=gnu++23', 'FLAGS = -O3 -DNDEBUG -std=gnu++23'])
BUILD_FLAGS = {}
for l in outputs(ses['RUN_FLAGS'])[0][1]:
    m = re.match(r'^CMAKE_CXX_FLAGS(?:_(\w+))?:STRING=(.*)$', l)
    BUILD_FLAGS[m.group(1) or 'none'] = m.group(2)
check('what each build type adds', BUILD_FLAGS,
      {'none': '', 'DEBUG': '-g', 'MINSIZEREL': '-Os -DNDEBUG', 'RELEASE': '-O3 -DNDEBUG', 'RELWITHDEBINFO': '-O2 -g -DNDEBUG'})
check('the typo: accepted, and nothing added', (cmds('RUN_TYPO')[0], runs('RUN_TYPO', 'grep -m1 " FLAGS" typo/build.ninja')[0][0].strip()),
      ('cmake -B typo -G Ninja -DCMAKE_BUILD_TYPE=Relase', 'FLAGS = -std=gnu++23'))
check('the typo: no error, no warning', any(re.search(r'error|warning', r['text'], re.I) for r in ses['RUN_TYPO']), False)
check('no build type: no warning either', any(re.search(r'error|warning', r['text'], re.I) for r in ses['RUN_SLOW']), False)


# ── S13: under the hood ──
def asm(key):
    """has_pair's instructions, one per row, as objdump prints them (runs of spaces made single)."""
    return [re.sub(r'\s+', ' ', r['text'].strip()) for r in ses[key] if r['kind'] == 'out' and r['text'].startswith(' ')]


HAS_PAIR_SLOW, HAS_PAIR_FAST = asm('RUN_HAS_PAIR_SLOW'), asm('RUN_HAS_PAIR_FAST')
calls = [i for i, t in enumerate(HAS_PAIR_SLOW) if t.startswith('call')]
f0 = next(i for i, t in enumerate(HAS_PAIR_FAST) if t == 'add rax,0x1')
f1 = next(i for i in range(f0, len(HAS_PAIR_FAST)) if HAS_PAIR_FAST[i].startswith('jne'))
INNER_FAST = HAS_PAIR_FAST[f0:f1 + 1]
CALL_NAMES = [re.search(r'::(size|operator\[\])\(', HAS_PAIR_SLOW[i]).group(1) for i in calls]
# The inner loop makes the first three calls: the two prices, then the size. The outer loop asks for the size once more.
check('three calls in the inner loop, one in the outer', CALL_NAMES, ['operator[]', 'operator[]', 'size', 'size'])
i0 = calls[0] - 4
i1 = next(i for i in range(calls[2], len(HAS_PAIR_SLOW)) if HAS_PAIR_SLOW[i].startswith('jne'))
INNER_SLOW = HAS_PAIR_SLOW[i0:i1 + 1]
CALLS = check('"more than a billion calls"', 3 * PAIRS, 1_349_955_000)
check('Release: no call left in has_pair', any(t.startswith('call') for t in HAS_PAIR_FAST), False)
check('"seven instructions for each pair"', [t.split()[0] for t in INNER_FAST], ['add', 'cmp', 'je', 'mov', 'add', 'cmp', 'jne'])

# ── S15–S18 ──
check('two presets', [l.strip() for l in src['PRESETS_JSON'] if '"name"' in l], ['"name": "debug",', '"name": "release",'])
check('preset release: it says so', has('RUN_PRESET_RELEASE', 'CMAKE_BUILD_TYPE="Release"'), True)
check('a misspelled preset is an error', (runs('RUN_PRESET_TYPO', 'cmake --preset relase')[0][0], has('RUN_PRESET_TYPO', '"release"')),
      ('CMake Error: No such preset in /toolbox: "relase"', True))
check('two tests, two passed', has('RUN_TESTS', '[  PASSED  ] 2 tests.'), True)
check('the added lines come after line 16', (src['TESTS_CMAKE'][:16], src['CHART_CMAKE'][:16]), (src['TOOLBOX_CMAKE'], src['TOOLBOX_CMAKE']))
TESTS_LINES, CHART_LINES = src['TESTS_CMAKE'][17:], src['CHART_CMAKE'][17:]
check('line 18', (TESTS_LINES[0], CHART_LINES[0]), ('find_package(GTest REQUIRED)', 'include(FetchContent)'))
CHART = runs('RUN_FETCH', './build/chart')[0]


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))


check('primes per hundred', [int(l.split()[-1]) for l in CHART], [sum(is_prime(n) for n in range(a, a + 100)) for a in range(0, 500, 100)])
check('the bars are as long as the numbers', [l.count('#') for l in CHART], [int(l.split()[-1]) for l in CHART])
check('older: make', (cmds('RUN_OLDER')[:4], runs('RUN_OLDER', './primes')), (['mkdir build', 'cd build', 'cmake ..', 'make'], [[RIGHT]]))

# ── S19: eleven programs ──
PROBLEM_NAMES = [w for l in src['PROBLEMS_CMAKE'][4:9] for w in l.split('#')[0].split()]
check('eleven programs', (len(PROBLEM_NAMES), runs('RUN_PROBLEMS', 'ls *.cpp | wc -l')), (11, [['11']]))
check('every name has its file', [n for n in PROBLEM_NAMES if not (HERE / 'problems' / f'{n}.cpp').exists()], [])
built, total = steps('RUN_PROBLEMS')
check('twenty-two steps', (total, len(built)), (22, 22))
check('they run', runs('RUN_PROBLEMS_RUN', './build/two_sum'), [['35 + 65', 'no pair']])

# ── S21–S22: interview corner ──
check('Debug 2, Release 0', (runs('RUN_INTERVIEW', './debug/saved'), runs('RUN_INTERVIEW', './release/saved')),
      ([['2 scores saved']], [['0 scores saved']]))
check('no warning (built with -Wall -Wextra)', any('warning' in r['text'] for r in ses['RUN_INTERVIEW']), False)
check('fixed: Release 2', runs('RUN_INTERVIEW_FIXED', './release/saved'), [['2 scores saved']])
ASSERT_TEXT = next(r['text'].strip() for r in ses['RUN_INTERVIEW_TEXT'] if '(static_cast<void> (0))' in r['text'])

# ── The Short ──
check('short check', [o[0] for c, o in outputs(ses['RUN_SHORT_CHECK']) if c.startswith('grep')], ['CMAKE_BUILD_TYPE:STRING=', 'CMAKE_BUILD_TYPE:STRING=Release'])
check('short: a command fits two lines at 36 px', max(len(c) for k in ('RUN_SHORT_SLOW', 'RUN_SHORT_FAST', 'RUN_SHORT_CHECK') for c in cmds(k)) <= 80, True)

# ── What the cards can show ──
for k in ('TWO_SUM_CPP', 'TOOLBOX_CMAKE', 'PRESETS_JSON', 'PROBLEMS_CMAKE', 'SAVED_CPP', 'SAVED_FIXED_CPP', 'CHART_CPP', 'TESTS_CPP', 'OLDER_CMAKE'):
    check(f'{k} fits a card (60 × 18)', (max(len(l) for l in src[k]) <= 60, len(src[k]) <= 18), (True, True))

HEADER_NOT_FOUND = ['=cmake --build build', 'fatal error: mathx.hpp', '#include "mathx.hpp"', '^~~~', 'compilation terminated']
TRIMMED = {
    'SLOW_ROWS': pick('RUN_SLOW', ['cmake -B slow', 'cmake --build slow', 'time ./slow/two_sum', 'pair found: false', 'real']),
    'FAST_ROWS': pick('RUN_FAST', ['cmake -B fast', 'cmake --build fast', 'time ./fast/two_sum', 'pair found: false', 'real']),
    'CONFIGURE_ROWS': pick('RUN_CONFIGURE', ['cmake -B build', '-- The CXX compiler identification', '-- Configuring done', '-- Generating done', '-- Build files have been written']),
    'PRINTLN_ROWS': pick('RUN_PRINTLN', ['=cmake --build build', "error: 'println'", 'std::println("pair', '^~~~', "note: 'std::println'"]),
    'FIRST_ROWS': pick('RUN_FIRST', ['=cmake --build build', 'Re-running CMake', './build/two_sum', 'pair found: false']),
    'DISPOSABLE_ROWS': pick('RUN_DISPOSABLE', ['rm -rf build', 'cmake -B build', '-- Build files have been written', '=cmake --build build', '[1/2]', '[2/2]', './build/two_sum', 'pair found: false']),
    'HEADER_ROWS': pick('RUN_LIBRARY', HEADER_NOT_FOUND),
    'PRIVATE_ROWS': pick('RUN_PRIVATE', HEADER_NOT_FOUND),
    'PUBLIC_ROWS': pick('RUN_PUBLIC', ['=cmake --build build', '=./build/primes', RIGHT, '=./build/fraction', '84/126']),
    'TYPO_ROWS': pick('RUN_TYPO', ['cmake -B typo', '-- Configuring done', '-- Generating done', '-- Build files have been written', 'cmake --build typo', 'time ./typo/two_sum', 'pair found: false', 'real', 'grep -m1', 'FLAGS =']),
    'PRESET_ROWS': pick('RUN_PRESET_RELEASE', ['cmake --preset release', 'CMAKE_BUILD_TYPE="Release"', 'cmake --build build/release', 'time ./build/release/two_sum', 'pair found: false', 'real']),
    'TESTS_ROWS': pick('RUN_TESTS', ['=./build/tests', '[       OK ]', '[       OK ]', '[  PASSED  ]']),
    'CHART_ROWS': pick('RUN_FETCH', ['=./build/chart', *CHART]),
    'OLDER_ROWS': pick('RUN_OLDER', ['mkdir build', 'cd build', 'cmake ..', '-- Build files have been written', '=make', '[100%] Built target primes']),
    'PROBLEMS_ROWS': pick('RUN_PROBLEMS', ['=cmake --build build', '[1/22]', '[2/22]', '[21/22]', '[22/22]']),
    'SHORT_SLOW_ROWS': pick('RUN_SHORT_SLOW', ['time ./slow/two_sum', 'pair found: false', 'real']),
    'SHORT_FAST_ROWS': pick('RUN_SHORT_FAST', ['time ./fast/two_sum', 'pair found: false', 'real']),
}

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp11-cmake/code/make_cpp11_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TIMINGS_PROVISIONAL', bool(UNVERIFIED), 'true: some timings below were measured on a busy machine and do NOT match the narration. Run run_speed.sh and run.sh on a quiet one, then this script without --provisional, before narrating or rendering.'),
    ts('TIMINGS_UNVERIFIED', UNVERIFIED, 'The timings that do not match the narration yet (empty when all do).'),
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the versions of every tool.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
parts += [
    ts('TESTS_LINES', TESTS_LINES, 'Lines 18 to 21 of code/steps/5_tests/CMakeLists.txt (startLine 18): what find_package adds to TOOLBOX_CMAKE.'),
    ts('CHART_LINES', CHART_LINES, 'Lines 18 to 25 of code/steps/6_chart/CMakeLists.txt (startLine 18): what FetchContent adds to TOOLBOX_CMAKE.'),
]
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
for k, rows in TRIMMED.items():
    parts.append(ts(k, rows, 'Whole rows picked from the saved session; a `…` row marks rows left out.'))
parts += [
    ts('SPEED', {k: round(v, 3) for k, v in SPEED.items()}, 'two_sum: medians of five runs, in seconds, per build type (output_two_sum_runs.txt; Docker on an Intel Core i7-13700HX laptop). `Relase` is the typo.'),
    ts('SPEED_RUNS', SPEED_RUNS, 'Every timed run, in seconds (output_two_sum_runs.txt).'),
    ts('SPEEDUP', round(SPEED['none'] / SPEED['Release'], 1), 'SPEED.none / SPEED.Release.'),
    ts('PAIRS', PAIRS, 'Pairs in a list of 30,000: 30,000 × 29,999 / 2.'),
    ts('CALLS', CALLS, "Three calls per pair in has_pair's inner loop without optimization (size, and operator[] twice)."),
    ts('PLAN_LINES', PLAN_LINES, 'wc -l of the four-line CMakeLists.txt and of the build.ninja made from it (output_plan.txt).'),
    ts('ARROWS', ARROWS, "The FLAGS and INCLUDES rows for mathx's prime.cpp.o and for primes.cpp.o, from build.ninja (output_arrows.txt)."),
    ts('BUILD_ALL', BUILD_ALL, 'The nine things Ninja built, in the order of the saved run (output_build_all.txt).'),
    ts('REBUILD', REBUILD, 'What each change made Ninja build again, in order: none, prime.cpp, README.md, primes.cpp, mathx.hpp (output_rebuild_*.txt).'),
    ts('BUILD_FLAGS', BUILD_FLAGS, 'The options each build type adds, from the cache (output_flags.txt); `none` is CMAKE_CXX_FLAGS, always added, empty here.'),
    ts('HAS_PAIR_SLOW', HAS_PAIR_SLOW, 'has_pair without a build type, every instruction (output_has_pair_slow.txt).'),
    ts('HAS_PAIR_FAST', HAS_PAIR_FAST, 'has_pair in the Release build, every instruction (output_has_pair_fast.txt).'),
    ts('INNER_SLOW', INNER_SLOW, 'The inner loop of HAS_PAIR_SLOW, with its three calls.'),
    ts('INNER_FAST', INNER_FAST, 'The inner loop of HAS_PAIR_FAST: seven instructions, no call.'),
    ts('CHART', CHART, "chart's five rows (output_fetch.txt)."),
    ts('PROBLEM_NAMES', PROBLEM_NAMES, 'The eleven programs in problems/, in the order of the foreach.'),
    ts('PROBLEMS_SPEED', {k: round(v, 3) for k, v in PROBLEMS_SPEED.items()}, 'The eleven programs built from scratch: medians of five runs, in seconds (output_problems_runs.txt).'),
    ts('PROBLEMS_RUNS', PROBLEMS_RUNS, 'Every timed build, in seconds (output_problems_runs.txt).'),
    ts('CORES', CORES, 'Logical processors in the container (nproc).'),
    ts('ASSERT_TEXT', ASSERT_TEXT, 'What the preprocessor leaves of an assert when NDEBUG is defined (output_interview_text.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions;', end=' ')
if UNVERIFIED:
    print('PROVISIONAL, these timings do not match the narration:', *UNVERIFIED, sep='\n  ')
else:
    print('every narrated number checked')
