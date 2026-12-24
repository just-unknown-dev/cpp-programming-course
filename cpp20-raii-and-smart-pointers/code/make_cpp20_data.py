#!/usr/bin/env python3
"""CPP20: turn this folder's sources and saved runs into remotion/src/episodes/cpp20/cpp20Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp20_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp20' / 'cpp20Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name, typed=()):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output. `typed` lists what was typed at the keyboard, in order: the next output row that ends
    with each one gets `input`, the column where the typing starts."""
    rows, cont, todo = [], False, list(typed)
    for l in lines(name):
        if l.startswith('$ ') and not cont:
            r = {'kind': 'cmd', 'text': l[2:]}
            cont = l.endswith('\\')
        elif cont:
            r = {'kind': 'cont', 'text': l}
            cont = l.endswith('\\')
        else:
            r = {'kind': 'out', 'text': l}
            if todo and l.endswith(todo[0]):
                r['input'] = len(l) - len(todo.pop(0))
        rows.append(r)
    if todo:
        raise SystemExit(f'{name}: typed input {todo!r} not found in the saved run')
    return rows


def outputs(rows):
    """Output rows grouped by the command before them: [[command, [output lines]]]."""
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


def check_range(name, got, lo, hi):
    if not lo <= got <= hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'QUIZ_STATS_CPP': 'quiz_stats.cpp',
    'QUIZ_STATS_RAW_CPP': 'quiz_stats_raw.cpp',
    'CLEANUP_CPP': 'cleanup.cpp',
    'SCORE_CPP': 'score.cpp',
    'SCORE_BY_HAND_CPP': 'score_by_hand.cpp',
    'COPY_CPP': 'errors/copy.cpp',
    'HAND_OVER_CPP': 'hand_over.cpp',
    'FUNCTIONS_CPP': 'functions.cpp',
    'KEPT_CPP': 'kept.cpp',
    'SHARED_CPP': 'shared.cpp',
    'SIZES_CPP': 'sizes.cpp',
    'ALLOCATIONS_CPP': 'allocations.cpp',
    'PARTNERS_CPP': 'partners.cpp',
    'PARTNERS_WEAK_CPP': 'partners_weak.cpp',
    'BEST_BY_HAND_CPP': 'cost/best_by_hand.cpp',
    'BEST_UNIQUE_CPP': 'cost/best_unique.cpp',
    'NO_COPIES_CPP': 'speed/no_copies.cpp',
    'COPIES_CPP': 'speed/copies.cpp',
    'TWO_THREADS_CPP': 'speed/two_threads.cpp',
    'OLDER_CPP': 'older.cpp',
    'OWNER_CPP': 'owner.cpp',
    'OWNER_FIXED_CPP': 'owner_fixed.cpp',
    'OWNER_COPY_CPP': 'errors/owner_copy.cpp',
    'WHICH_CPP': 'problems/which.cpp',
    'UPGRADE_CPP': 'upgrade.cpp',
    'SHORT_QUIZ_CPP': 'short/quiz.cpp',
    'SHORT_QUIZ_RAW_CPP': 'short/quiz_raw.cpp',
}

SESSIONS = {
    'RUN_ALLOCATIONS': 'output_allocations.txt',
    'RUN_CLEAN': 'output_clean.txt',
    'RUN_CLEANUP': 'output_cleanup.txt',
    'RUN_COPY': 'output_copy.txt',
    'RUN_COPY_CLANG': 'output_copy_clang.txt',
    'RUN_COST_CLANG': 'output_cost_clang.txt',
    'RUN_COST_GCC': 'output_cost_gcc.txt',
    'RUN_FUNCTIONS': 'output_functions.txt',
    'RUN_HAND_OVER': 'output_hand_over.txt',
    'RUN_KEPT': 'output_kept.txt',
    'RUN_KEPT_ASAN': 'output_kept_asan.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_OLDER_REMOVED': 'output_older_removed.txt',
    'RUN_OWNER': 'output_owner.txt',
    'RUN_OWNER_ASAN': 'output_owner_asan.txt',
    'RUN_OWNER_COPY': 'output_owner_copy.txt',
    'RUN_OWNER_FIXED': 'output_owner_fixed.txt',
    'RUN_PARTNERS': 'output_partners.txt',
    'RUN_PARTNERS_ASAN': 'output_partners_asan.txt',
    'RUN_PARTNERS_WEAK': 'output_partners_weak.txt',
    'RUN_QUIZ_STATS': 'output_quiz_stats.txt',
    'RUN_QUIZ_STATS_ASAN': 'output_quiz_stats_asan.txt',
    'RUN_QUIZ_STATS_BUILDS': 'output_quiz_stats_builds.txt',
    'RUN_QUIZ_STATS_RAW': 'output_quiz_stats_raw.txt',
    'RUN_SCORE': 'output_score.txt',
    'RUN_SCORE_BY_HAND': 'output_score_by_hand.txt',
    'RUN_SHARED': 'output_shared.txt',
    'RUN_SHORT': 'output_short.txt',
    'RUN_SHORT_ASAN': 'output_short_asan.txt',
    'RUN_SHORT_RAW': 'output_short_raw.txt',
    'RUN_SIZES': 'output_sizes.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_UPGRADE': 'output_upgrade.txt',
    'RUN_WHICH': 'output_which.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def builds(key):
    """What the compiler said to every compile command of a session."""
    return [o for c, o in outputs(ses[key]) if '++ ' in c]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def trim(key, wanted):
    """Whole rows of a session, in order: for each entry of `wanted` the next row that contains it (a command row if the
    entry starts with `$ `). A `…` row marks every gap, and the end if rows were left out there; a gap of empty rows only
    isn't marked."""
    rows, res, at = ses[key], [], 0

    def gap(lo, hi):
        if any(r['text'] for r in rows[lo:hi]):
            res.append({'kind': 'out', 'text': '…'})

    for w in wanted:
        cmd = w.startswith('$ ')
        i = next((i for i in range(at, len(rows)) if (w[2:] if cmd else w) in rows[i]['text']
                  and (rows[i]['kind'] == 'cmd') == cmd), None)
        if i is None:
            raise SystemExit(f'{key}: no row with {w!r} after row {at}')
        if at:
            gap(at, i)
        res.append(rows[i])
        at = i + 1
    gap(at, len(rows))
    return res


def window(key, first, last):
    """Lines `first` to `last` of a file, with the line number to start the code card at."""
    return {'start': first, 'lines': src[key][first - 1:last]}


def line(key, n, want):
    """Line n of a source, as the scripts name it."""
    return check(f'{SOURCES[key]}, line {n}', src[key][n - 1].strip(), want)


def rows_with(key, *wanted):
    """The first row that contains each entry, as plain text (whole rows)."""
    return [next(r['text'] for r in ses[key] if w in r['text']) for w in wanted]


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)

# ── S01, S06: the quiz, before and after ──
raw19 = HERE.parents[1] / 'cpp19-dynamic-memory' / 'code'
if raw19.is_dir():  # not in the companion repo's copy
    for mine, theirs in (('quiz_stats_raw.cpp', 'quiz_stats.cpp'), ('score_by_hand.cpp', 'score.cpp'), ('short/quiz_raw.cpp', 'short/quiz.cpp')):
        check(f'{mine} is the file of CPP19', (HERE / mine).read_bytes() == (raw19 / theirs).read_bytes(), True)
BEST_OF = window('QUIZ_STATS_CPP', 17, 27)
BEST_OF_RAW = window('QUIZ_STATS_RAW_CPP', 16, 27)
line('QUIZ_STATS_CPP', 19, 'auto scores = std::make_unique<int[]>(n);')
line('QUIZ_STATS_CPP', 23, 'if (scores[i] == 100) return 100;  // unbeatable')
line('QUIZ_STATS_CPP', 26, 'return best;')
line('QUIZ_STATS_RAW_CPP', 18, 'int* scores = new int[n];')
line('QUIZ_STATS_RAW_CPP', 22, 'if (scores[i] == 100) return 100;  // unbeatable')
line('QUIZ_STATS_RAW_CPP', 25, 'delete[] scores;')
old = [l for l in src['QUIZ_STATS_RAW_CPP'] if l not in ('    int* scores = new int[n];', '    delete[] scores;')]
new = [l for l in src['QUIZ_STATS_CPP'] if l not in ('    auto scores = std::make_unique<int[]>(n);', '#include <memory>')]
check('the quiz: one line changed, one include more, one delete less', new, old)
check('the quiz: no new and no delete', [l for l in src['QUIZ_STATS_CPP'] if re.search(r'\b(new|delete)\b', l)], [])
check('the quiz: grep counts no delete', runs('RUN_QUIZ_STATS', 'grep -c delete quiz_stats.cpp'), [['0']])
check('the quiz builds without a warning', builds('RUN_QUIZ_STATS'), [[]])


def megabytes(rows):
    return [int(re.search(r'(\d+) MB$', l)[1]) for l in rows]


quiz = runs('RUN_QUIZ_STATS', './quiz_stats')[0]
raw = runs('RUN_QUIZ_STATS_RAW', './quiz_stats')[0]
check('right every time', [l.split(',')[0] for l in quiz[1:] + raw[1:]], ['best: 100'] * 10)
mb, raw_mb = megabytes(quiz), megabytes(raw)
check('three megabytes, from start to end', mb, [3] * 6)
check('the old one starts at three', raw_mb[0], 3)
check_range('the old one: almost four hundred', raw_mb[5], 380, 395)
for r in runs('RUN_QUIZ_STATS_BUILDS', './quiz_stats'):
    check('flat in every build', len(set(megabytes(r))), 1)
MEMORY = {'quizzes': [0, 20000, 40000, 60000, 80000, 100000], 'raw': raw_mb, 'unique': mb}
check('the sanitizer: exit code 0', runs('RUN_QUIZ_STATS_ASAN', 'echo $?'), [['0']])
check('the sanitizer: nothing to report', has('RUN_QUIZ_STATS_ASAN', 'ERROR'), False)

# ── S03: cleanup on every way out ──
LOCKER_TYPE = window('CLEANUP_CPP', 3, 5)
line('CLEANUP_CPP', 4, '~Locker() { std::println("locker given back"); }')
line('CLEANUP_CPP', 8, 'Locker locker;')
line('CLEANUP_CPP', 9, 'if (score == 100) return;  // unbeatable')
line('CLEANUP_CPP', 11, '}')
line('CLEANUP_CPP', 14, 'play(100);')
line('CLEANUP_CPP', 15, 'play(60);')
check('cleanup', runs('RUN_CLEANUP', './cleanup'), [['locker given back', 'played to the end', 'locker given back']])

# ── S05: unique_ptr ──
line('SCORE_CPP', 5, 'std::unique_ptr<int> score = std::make_unique<int>(42);')
line('SCORE_CPP', 6, 'std::println("score: {}", *score);')
line('SCORE_CPP', 7, '*score = 50;')
line('SCORE_BY_HAND_CPP', 8, 'delete score;')
SCORE_DELETE = window('SCORE_BY_HAND_CPP', 7, 9)
check('score', runs('RUN_SCORE', './score'), [['score: 42', 'score: 50']])
check('score by hand: the same', runs('RUN_SCORE_BY_HAND', './score'), runs('RUN_SCORE', './score'))

# ── S07: it can't be copied ──
line('COPY_CPP', 5, 'auto ada = std::make_unique<int>(95);')
line('COPY_CPP', 6, 'auto winner = ada;')
COPY_ERROR = trim('RUN_COPY', ['$ g++', 'copy.cpp:6:19: error: use of deleted function', '    6 |     auto winner = ada;', '      |                   ^~~',
                               'unique_ptr.h:543:7: note: declared here', 'unique_ptr(const unique_ptr&) = delete;'])
COPY_LIBRARY = rows_with('RUN_COPY', 'unique_ptr(const unique_ptr&) = delete;')[0]
check('the library row', COPY_LIBRARY, '  543 |       unique_ptr(const unique_ptr&) = delete;')
check('clang refuses as well', has('RUN_COPY_CLANG', "copy.cpp:6:10: error: call to implicitly-deleted copy constructor of 'unique_ptr<int>'"), True)

# ── S08: handing over ──
line('HAND_OVER_CPP', 7, 'auto winner = std::move(ada);')
line('HAND_OVER_CPP', 10, 'winner.reset();')
check('hand_over', runs('RUN_HAND_OVER', './hand_over'), [['winner: 95', 'ada is empty: true', 'winner is empty: true']])

# ── S09: into and out of functions ──
JOIN = window('FUNCTIONS_CPP', 8, 10)
SHOW = window('FUNCTIONS_CPP', 12, 15)
RETIRE = window('FUNCTIONS_CPP', 17, 19)
FUNCTIONS_MAIN = window('FUNCTIONS_CPP', 21, 27)
line('FUNCTIONS_CPP', 12, 'void show(const Player* p) {')
line('FUNCTIONS_CPP', 17, 'void retire(std::unique_ptr<Player> player) {')
line('FUNCTIONS_CPP', 22, 'auto grace = join("Grace");')
line('FUNCTIONS_CPP', 24, 'show(grace.get());')
line('FUNCTIONS_CPP', 25, 'retire(std::move(grace));')
line('FUNCTIONS_CPP', 26, 'show(grace.get());')
check('functions', runs('RUN_FUNCTIONS', './functions'), [['Grace: 85', 'bye, Grace', 'nobody']])
KEPT_LINES = window('KEPT_CPP', 6, 8)
line('KEPT_CPP', 8, 'std::println("grace: {}", *kept);')
KEPT_REPORT = trim('RUN_KEPT_ASAN', ['$ ./kept', 'ERROR: AddressSanitizer: heap-use-after-free', 'in main /cpp20/kept.cpp:8'])
check('kept: no warning', builds('RUN_KEPT'), [[]])

# ── S10, S11: shared_ptr ──
LIGHT = window('SHARED_CPP', 4, 6)
SHARED_MAIN = window('SHARED_CPP', 8, 21)
for n, want in ((9, 'auto ada = std::make_shared<Light>();'), (11, 'auto ben = ada;'), (13, 'auto cleo = ada;'), (15, 'cleo.reset();'), (17, 'ben.reset();'), (19, 'ada.reset();')):
    line('SHARED_CPP', n, want)
shared = check('shared', runs('RUN_SHARED', './shared')[0], ['ada comes in: 1', 'ben comes in: 2', 'cleo comes in: 3', 'cleo leaves: 2', 'ben leaves: 1',
                                                            'light off', 'ada leaves: 0'])
COUNTS = [int(l.split(': ')[1]) for l in shared if ': ' in l]
sizes = check('the sizes', runs('RUN_SIZES', './sizes'), [['int*:       8', 'unique_ptr: 8', 'shared_ptr: 16']] * 2)
SIZES = {'plain': 8, 'unique': 8, 'shared': 16, 'playground': {'plain': 4, 'unique': 4, 'shared': 8}}
SIZES_SHORT = trim('RUN_SIZES', ['$ g++', '$ ./sizes', 'int*:', 'unique_ptr:', 'shared_ptr:'])[:5]
ALLOCATIONS_MAIN = window('ALLOCATIONS_CPP', 19, 26)
line('ALLOCATIONS_CPP', 21, 'std::shared_ptr<Light> by_hand{new Light};')
line('ALLOCATIONS_CPP', 24, 'auto together = std::make_shared<Light>();')
check('two lockers, or one', runs('RUN_ALLOCATIONS', './allocations'), [['new Light:   2 lockers', 'make_shared: 1 locker']] * 2)

# ── S12, S13: the cycle ──
line('PARTNERS_CPP', 7, 'std::shared_ptr<Player> partner;')
line('PARTNERS_CPP', 14, 'ada->partner = ben;')
line('PARTNERS_CPP', 15, 'ben->partner = ada;')
check('partners: nobody says bye', runs('RUN_PARTNERS', './partners'), [['end of main']])
PARTNERS_REPORT = trim('RUN_PARTNERS_ASAN', ['$ ./partners', 'end of main', 'ERROR: LeakSanitizer: detected memory leaks', 'Indirect leak of 64 byte(s) in 1 object(s)',
                                             'Indirect leak of 64 byte(s) in 1 object(s)', 'SUMMARY: AddressSanitizer: 128 byte(s) leaked in 2 allocation(s).'])
WEAK_PLAYER = window('PARTNERS_WEAK_CPP', 5, 9)
FIND_PARTNER = window('PARTNERS_WEAK_CPP', 11, 15)
WEAK_MAIN = window('PARTNERS_WEAK_CPP', 17, 26)
line('PARTNERS_WEAK_CPP', 7, 'std::weak_ptr<Player> partner;')
line('PARTNERS_WEAK_CPP', 12, 'auto partner = player.partner.lock();')
line('PARTNERS_WEAK_CPP', 22, 'find_partner(*ada);')
line('PARTNERS_WEAK_CPP', 23, 'ben.reset();')
line('PARTNERS_WEAK_CPP', 24, 'find_partner(*ada);')
check('partners, weak', runs('RUN_PARTNERS_WEAK', './partners'), [['Ben is there', 'bye, Ben', 'nobody there', 'end of main', 'bye, Ada']])

# ── none of the good ones has anything to report ──
check('the sanitizer: exit code 0 every time', runs('RUN_CLEAN', 'echo $?'), [['0']] * 9)
check('the sanitizer: no report', has('RUN_CLEAN', 'Sanitizer'), False)

# ── S15: what it costs ──
line('BEST_BY_HAND_CPP', 9, 'delete[] scores;')
line('BEST_BY_HAND_CPP', 14, 'delete[] scores;')
line('BEST_UNIQUE_CPP', 5, 'auto scores = std::make_unique<int[]>(n);')
check('clang: the same machine code', runs('RUN_COST_CLANG', 'cmp by_hand.text unique.text && echo same machine code'), [['same machine code']])
check('no delete in the source', runs('RUN_COST_CLANG', 'grep -c delete best_unique.cpp'), [['0']])
COST_SAME = trim('RUN_COST_CLANG', ['$ clang++', '$ cmp by_hand.text', 'same machine code', '$ grep -c delete', '0', '$ nm -C', 'U operator delete[](void*)'])
COST = {'clang': int(runs('RUN_COST_CLANG', 'wc -c < unique.text')[0][0]),
        'gccByHand': int(runs('RUN_COST_GCC', 'wc -c < by_hand.text')[0][0]), 'gccUnique': int(runs('RUN_COST_GCC', 'wc -c < unique.text')[0][0])}
check_range('gcc: a little shorter', COST['gccByHand'] - COST['gccUnique'], 1, 60)
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, sec = l.split()
    speed_runs.setdefault(name, []).append(float(sec))
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'no_copies': 5, 'copies': 5, 'two_threads': 5})
SPEED = {k: statistics.median(v) for k, v in speed_runs.items()}
SPEED_SPREAD = {k: (max(v) - min(v)) / SPEED[k] for k, v in speed_runs.items()}
COPY_NS = {'oneThread': round((SPEED['copies'] - SPEED['no_copies']) * 10, 1), 'twoThreads': round((SPEED['two_threads'] - SPEED['no_copies']) * 10, 1)}
check_range('a copy: one or two nanoseconds', COPY_NS['oneThread'], 0.8, 2.4)
check_range('a copy, with a second thread: around sixteen', COPY_NS['twoThreads'], 15, 17.5)

# ── S16: auto_ptr ──
line('OLDER_CPP', 5, 'std::auto_ptr<int> ada(new int(95));')
line('OLDER_CPP', 6, 'std::auto_ptr<int> winner = ada;')
check('auto_ptr: ada is empty', runs('RUN_OLDER', './older'), [['winner: 95', 'ada: 0']])
OLDER_REMOVED_ROW = rows_with('RUN_OLDER_REMOVED', "older.cpp:5:10: error: no template named 'auto_ptr' in namespace 'std'")[0]

# ── S17, S18: a tiny unique_ptr ──
OWNER_TYPE = window('OWNER_CPP', 3, 7)
OWNER_MAIN = window('OWNER_CPP', 9, 13)
OWNER_FIXED_TYPE = window('OWNER_FIXED_CPP', 3, 9)
line('OWNER_CPP', 5, 'Owner(int value) { note = new int{value}; }')
line('OWNER_CPP', 6, '~Owner() { delete note; }')
line('OWNER_CPP', 10, 'Owner ada{95};')
line('OWNER_CPP', 11, 'Owner winner = ada;')
line('OWNER_FIXED_CPP', 7, 'Owner(const Owner&) = delete;')
line('OWNER_FIXED_CPP', 8, 'Owner& operator=(const Owner&) = delete;')
check('owner: no warning', builds('RUN_OWNER'), [[]])
check('owner: twice', runs('RUN_OWNER', './owner'), [['winner: 95', 'free(): double free detected in tcache 2', 'Aborted (core dumped)']])
check('owner: the sanitizer agrees', has('RUN_OWNER_ASAN', 'attempting double-free'), True)
OWNER_COPY_ERROR = trim('RUN_OWNER_COPY', ['$ g++', "owner_copy.cpp:13:20: error: use of deleted function 'Owner::Owner(const Owner&)'", '   13 |     Owner winner = ada;', '^~~'])
check('owner: no assignment either', has('RUN_OWNER_COPY', "owner_copy.cpp:15:11: error: use of deleted function 'Owner& Owner::operator=(const Owner&)'"), True)
check('owner, fixed', runs('RUN_OWNER_FIXED', './owner'), [['ada: 95']])

# ── S19: which one? ──
WHICH_SCORES = window('WHICH_CPP', 25, 25)
WHICH_LEVEL = window('WHICH_CPP', 30, 30)
WHICH_NAME = window('WHICH_CPP', 18, 18)
WHICH_ALBUM = window('WHICH_CPP', 15, 15)
line('WHICH_CPP', 25, 'std::vector<int> scores(n);')
line('WHICH_CPP', 30, 'level = std::make_unique<Level>(2);')
line('WHICH_CPP', 18, 'void print_name(const std::string& name) {')
line('WHICH_CPP', 15, 'struct Album { std::shared_ptr<Photo> photo; };')
check('which', runs('RUN_WHICH', './which'), [['30 scores', 'level 1 is gone', 'Grace', 'owners: 3', 'the photo is gone', 'level 2 is gone']])

# ── S21: one owner can become several ──
UPGRADE_LINES = window('UPGRADE_CPP', 6, 8)
line('UPGRADE_CPP', 7, 'std::shared_ptr<int> many = std::move(one);')
check('upgrade', runs('RUN_UPGRADE', './upgrade'), [['95, owners: 1']])

# ── The Short ──
SHORT_BEST_OF = window('SHORT_QUIZ_CPP', 20, 31)
SHORT_BEST_OF_RAW = window('SHORT_QUIZ_RAW_CPP', 19, 30)
for w in (SHORT_BEST_OF, SHORT_BEST_OF_RAW):
    check('short: the card fits 40 characters by 12 lines', max(len(l) for l in w['lines']) <= 40 and len(w['lines']) <= 12, True)
line('SHORT_QUIZ_CPP', 21, 'auto scores =')
line('SHORT_QUIZ_CPP', 22, 'std::make_unique<int[]>(n);')
line('SHORT_QUIZ_CPP', 27, 'return 100;')
line('SHORT_QUIZ_RAW_CPP', 20, 'int* scores = new int[n];')
line('SHORT_QUIZ_RAW_CPP', 25, 'return 100;')
line('SHORT_QUIZ_RAW_CPP', 28, 'delete[] scores;')
check('short: no new and no delete', [l for l in src['SHORT_QUIZ_CPP'] if re.search(r'\b(new|delete)\b', l)], [])
check('short: grep counts no delete', runs('RUN_SHORT', 'grep -c delete quiz.cpp'), [['0']])
smb, sraw = megabytes(runs('RUN_SHORT', './quiz')[0]), megabytes(runs('RUN_SHORT_RAW', './quiz')[0])
check('short: three megabytes, start to end', smb, [3] * 5)
check('short: the raw one starts at three', sraw[0], 3)
check_range('short: almost four hundred', sraw[4], 380, 395)
check('short: no warnings', builds('RUN_SHORT') + builds('RUN_SHORT_RAW'), [[], []])
check('short: the sanitizer, exit code 0', runs('RUN_SHORT_ASAN', 'echo $?'), [['0']])
check('short: nothing to report', has('RUN_SHORT_ASAN', 'ERROR'), False)
SHORT_MEMORY = {'quizzes': [0, 25000, 50000, 75000, 100000], 'raw': sraw, 'unique': smb}

# ── nothing left over from a colored terminal ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out. The rows are long: soft-wrap them, never cut them'
win = 'a part of the file, `start` is its first line number (CppCodeCard `startLine`)'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp20-raii-and-smart-pointers/code/make_cpp20_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
WINDOWS = {
    'BEST_OF': 'best_of in quiz_stats.cpp, with its comment (lines 17 to 27)',
    'BEST_OF_RAW': 'best_of in quiz_stats_raw.cpp, CPP19\'s, with its comment (lines 16 to 27)',
    'LOCKER_TYPE': 'the struct in cleanup.cpp (lines 3 to 5)',
    'SCORE_DELETE': 'the end of score_by_hand.cpp, CPP19\'s score.cpp (lines 7 to 9)',
    'JOIN': 'join in functions.cpp (lines 8 to 10)',
    'SHOW': 'show in functions.cpp (lines 12 to 15)',
    'RETIRE': 'retire in functions.cpp (lines 17 to 19)',
    'FUNCTIONS_MAIN': 'main of functions.cpp (lines 21 to 27)',
    'KEPT_LINES': 'the three lines that matter in kept.cpp (lines 6 to 8)',
    'LIGHT': 'the struct in shared.cpp (lines 4 to 6)',
    'SHARED_MAIN': 'main of shared.cpp (lines 8 to 21)',
    'ALLOCATIONS_MAIN': 'main of allocations.cpp (lines 19 to 26)',
    'WEAK_PLAYER': 'the struct in partners_weak.cpp (lines 5 to 9)',
    'FIND_PARTNER': 'find_partner in partners_weak.cpp (lines 11 to 15)',
    'WEAK_MAIN': 'main of partners_weak.cpp (lines 17 to 26)',
    'OWNER_TYPE': 'the struct in owner.cpp (lines 3 to 7)',
    'OWNER_MAIN': 'main of owner.cpp (lines 9 to 13)',
    'OWNER_FIXED_TYPE': 'the struct in owner_fixed.cpp (lines 3 to 9)',
    'WHICH_SCORES': 'line 25 of problems/which.cpp',
    'WHICH_LEVEL': 'line 30 of problems/which.cpp',
    'WHICH_NAME': 'line 18 of problems/which.cpp',
    'WHICH_ALBUM': 'line 15 of problems/which.cpp',
    'UPGRADE_LINES': 'upgrade.cpp, lines 6 to 8',
    'SHORT_BEST_OF': 'The Short: best_of in short/quiz.cpp (lines 20 to 31)',
    'SHORT_BEST_OF_RAW': 'The Short: best_of in short/quiz_raw.cpp (lines 19 to 30)',
}
for k, c in WINDOWS.items():
    parts.append(ts(k, globals()[k], f'{c}: {win}.'))
parts += [
    ts('MEMORY', MEMORY, 'The memory of the quiz in MB, as the program printed it after so many quizzes: raw (CPP19\'s leaking one, output_quiz_stats_raw.txt), unique (output_quiz_stats.txt).'),
    ts('COPY_ERROR', COPY_ERROR, f'RUN_COPY, trimmed: {note}.'),
    ts('COPY_LIBRARY', COPY_LIBRARY, "The library's own line in that error (unique_ptr.h, line 543)."),
    ts('KEPT_REPORT', KEPT_REPORT, f'RUN_KEPT_ASAN, trimmed: {note}. The addresses change with every run.'),
    ts('COUNTS', COUNTS, 'use_count in shared.cpp, in the order printed.'),
    ts('SIZES', SIZES, 'Bytes, from output_sizes.txt (g++ and clang++ agree). `playground`: the website playground builds for a 32-bit machine, so every pointer is 4 bytes there.'),
    ts('SIZES_SHORT', SIZES_SHORT, 'RUN_SIZES, its g++ half.'),
    ts('PARTNERS_REPORT', PARTNERS_REPORT, f'RUN_PARTNERS_ASAN, trimmed: {note}.'),
    ts('COST_SAME', COST_SAME, f'RUN_COST_CLANG, trimmed: {note}.'),
    ts('COST', COST, "best_of's machine code in bytes at -O2: clang++ (both versions), g++ by hand, g++ with a unique_ptr (output_cost_clang.txt, output_cost_gcc.txt)."),
    ts('SPEED', SPEED, 'Median of five timed runs each of speed/*.cpp, in seconds, for a hundred million calls (output_speed_runs.txt; g++ -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in seconds (output_speed_runs.txt).'),
    ts('COPY_NS', COPY_NS, 'What one copy of a shared_ptr adds to a call, in nanoseconds, from the medians: in a program with one thread, and with a second one.'),
    ts('OLDER_REMOVED_ROW', OLDER_REMOVED_ROW, 'The first row clang++ prints for older.cpp in C++23 (output_older_removed.txt).'),
    ts('OWNER_COPY_ERROR', OWNER_COPY_ERROR, f'RUN_OWNER_COPY, trimmed: {note}.'),
    ts('SHORT_MEMORY', SHORT_MEMORY, 'The Short: the memory in MB after so many quizzes (output_short_raw.txt, output_short.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
print(f'memory: raw {raw_mb}, unique {mb}; machine code in bytes: {COST}')
print('speed: ' + ', '.join(f'{k} {SPEED[k]:.3f} s (spread {SPEED_SPREAD[k]:.0%})' for k in SPEED) + f'; one copy: {COPY_NS} ns')
