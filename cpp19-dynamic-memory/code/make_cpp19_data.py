#!/usr/bin/env python3
"""CPP19: turn this folder's sources and saved runs into remotion/src/episodes/cpp19/cpp19Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp19_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp19' / 'cpp19Data.ts'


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
    'QUIZ_STATS_BYHAND_CPP': 'quiz_stats_byhand.cpp',
    'QUIZ_STATS_VECTOR_CPP': 'quiz_stats_vector.cpp',
    'SCORE_CPP': 'score.cpp',
    'MAKE_SCORE_CPP': 'make_score.cpp',
    'PLAYERS_CPP': 'players.cpp',
    'ADDRESSES_CPP': 'addresses.cpp',
    'ONE_BY_ONE_CPP': 'one_by_one.cpp',
    'LATE_CPP': 'late.cpp',
    'TWICE_CPP': 'twice.cpp',
    'BRACKETS_CPP': 'brackets.cpp',
    'BRACKETS_NAMES_CPP': 'brackets_names.cpp',
    'BRACKETS_FAR_CPP': 'brackets_far.cpp',
    'OLDER_CPP': 'older.cpp',
    'OLDER_MIXED_CPP': 'older_mixed.cpp',
    'LEAKS_CPP': 'problems/leaks.cpp',
    'LEAKS_FIXED_CPP': 'problems/leaks_fixed.cpp',
    'SHORT_QUIZ_CPP': 'short/quiz.cpp',
    'SHORT_QUIZ_FIXED_CPP': 'short/quiz_fixed.cpp',
}

SESSIONS = {
    'RUN_QUIZ_STATS': 'output_quiz_stats.txt',
    'RUN_QUIZ_STATS_BUILDS': 'output_quiz_stats_builds.txt',
    'RUN_QUIZ_STATS_ASAN': 'output_quiz_stats_asan.txt',
    'RUN_QUIZ_STATS_LIMIT': 'output_quiz_stats_limit.txt',
    'RUN_QUIZ_STATS_BYHAND': 'output_quiz_stats_byhand.txt',
    'RUN_QUIZ_STATS_VECTOR': 'output_quiz_stats_vector.txt',
    'RUN_QUIZ_STATS_FIXED_ASAN': 'output_quiz_stats_fixed_asan.txt',
    'RUN_SCORE': 'output_score.txt',
    'RUN_MAKE_SCORE': 'output_make_score.txt',
    'RUN_PLAYERS': 'output_players.txt',
    'RUN_CLEAN': 'output_clean.txt',
    'RUN_ADDRESSES': 'output_addresses.txt',
    'RUN_ONE_BY_ONE': 'output_one_by_one.txt',
    'RUN_LATE': 'output_late.txt',
    'RUN_LATE_BUILDS': 'output_late_builds.txt',
    'RUN_LATE_ASAN': 'output_late_asan.txt',
    'RUN_TWICE': 'output_twice.txt',
    'RUN_TWICE_BUILDS': 'output_twice_builds.txt',
    'RUN_TWICE_ASAN': 'output_twice_asan.txt',
    'RUN_BRACKETS': 'output_brackets.txt',
    'RUN_BRACKETS_BUILDS': 'output_brackets_builds.txt',
    'RUN_BRACKETS_NAMES': 'output_brackets_names.txt',
    'RUN_BRACKETS_FAR': 'output_brackets_far.txt',
    'RUN_BRACKETS_FAR_BUILDS': 'output_brackets_far_builds.txt',
    'RUN_BRACKETS_ASAN': 'output_brackets_asan.txt',
    'RUN_BRACKETS_FAR_ASAN': 'output_brackets_far_asan.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_OLDER_MIXED_ASAN': 'output_older_mixed_asan.txt',
    'RUN_LEAKS': 'output_leaks.txt',
    'RUN_LEAKS_ASAN': 'output_leaks_asan.txt',
    'RUN_LEAKS_FIXED': 'output_leaks_fixed.txt',
    'RUN_SHORT': 'output_short.txt',
    'RUN_SHORT_ASAN': 'output_short_asan.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
}
TYPED = {'RUN_PLAYERS': ('30',), 'RUN_CLEAN': ('30',)}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v, TYPED.get(k, ())) for k, v in SESSIONS.items()}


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


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)

# ── S01, S07 to S09, S18: the quiz ──
BEST_OF = window('QUIZ_STATS_CPP', 16, 27)
QUIZ_MAIN = window('QUIZ_STATS_CPP', 29, 36)
MEMORY_MB_FN = window('QUIZ_STATS_CPP', 6, 14)
line('QUIZ_STATS_CPP', 18, 'int* scores = new int[n];')
line('QUIZ_STATS_CPP', 22, 'if (scores[i] == 100) return 100;  // unbeatable')
line('QUIZ_STATS_CPP', 25, 'delete[] scores;')
line('QUIZ_STATS_CPP', 31, "for (int quiz = 1; quiz <= 100'000; ++quiz) {")
line('QUIZ_STATS_CPP', 32, "int best = best_of(1'000);")


def megabytes(rows):
    """The memory column of one quiz run: [start, after 20,000 quizzes, ...]."""
    return [int(re.search(r'(\d+) MB$', l).group(1)) for l in rows if l.endswith(' MB')]


plain = runs('RUN_QUIZ_STATS', './quiz_stats')[0]
check('the quiz: five answers, all right', [l.split(',')[0] for l in plain[1:]], ['best: 100'] * 5)
check('the quiz really has a perfect score', max(i % 101 for i in range(1000)), 100)
mb = megabytes(plain)
check('it starts with three megabytes', mb[0], 3)
check_range('about eighty after 20,000 quizzes', mb[1], 78, 82)
check_range('almost four hundred at the end', mb[5], 380, 395)
check('it only climbs', mb == sorted(mb) and len(set(mb)) == 6, True)
check('no warning, with -Wall -Wextra', outputs(ses['RUN_QUIZ_STATS'])[0],
      ['g++ -std=c++23 -Wall -Wextra -o quiz_stats quiz_stats.cpp', []])
check('no warning in the three other builds', builds('RUN_QUIZ_STATS_BUILDS'), [[], [], []])
for o in runs('RUN_QUIZ_STATS_BUILDS', './quiz_stats'):
    check_range('the three other builds leak the same', megabytes(o)[5], 380, 395)
byhand = megabytes(runs('RUN_QUIZ_STATS_BYHAND', './quiz_stats')[0])
vector = megabytes(runs('RUN_QUIZ_STATS_VECTOR', './quiz_stats')[0])
check('fixed by hand: flat', byhand, [3] * 6)
check('fixed with a vector: flat', vector, [3] * 6)
MEMORY = {'quizzes': [0, 20000, 40000, 60000, 80000, 100000], 'leaking': mb, 'byHand': byhand, 'vector': vector}

INTS, QUIZZES = 1000, 100_000
LEAK = {'ints': INTS, 'bytesPerQuiz': INTS * 4, 'quizzes': QUIZZES, 'bytes': INTS * 4 * QUIZZES}
check('four thousand bytes a quiz, four hundred million in all', (LEAK['bytesPerQuiz'], LEAK['bytes']), (4000, 400_000_000))
LEAK_REPORT = trim('RUN_QUIZ_STATS_ASAN', [
    '$ g++', '$ ./quiz_stats', 'ERROR: LeakSanitizer: detected memory leaks',
    'Direct leak of 400000000 byte(s) in 100000 object(s) allocated from:', 'in operator new[](unsigned long)',
    'in best_of(int) /cpp19/quiz_stats.cpp:18', 'in main /cpp19/quiz_stats.cpp:32',
    'SUMMARY: AddressSanitizer: 400000000 byte(s) leaked in 100000 allocation(s).'])
check('the leak report has ten rows', len(LEAK_REPORT), 10)

limit = runs('RUN_QUIZ_STATS_LIMIT', './quiz_stats')[0]
check('with about 200 MB: right twice, then bad_alloc', [l.split(',')[0] for l in limit], [
    'start: 3 MB', 'best: 100', 'best: 100', "terminate called after throwing an instance of 'std::bad_alloc'",
    '  what():  std::bad_alloc', 'Aborted (core dumped)'])
check('the limit', [r['text'] for r in ses['RUN_QUIZ_STATS_LIMIT'] if r['text'].startswith('ulimit')], ['ulimit -v 200000'])
LIMIT = {'kb': 200000, 'mb': round(200000 / 1024), 'memory': megabytes(limit)}
check_range('the limit is about two hundred megabytes', LIMIT['mb'], 190, 200)
check('under the limit: two answers', len(LIMIT['memory']), 3)

# ── S04 to S06: new, delete, a value that outlives its function, a whole row ──
check('score: 42, then 50', runs('RUN_SCORE', './score'), [['score: 42', 'score: 50']])
line('SCORE_CPP', 4, 'int* score = new int{42};')
line('SCORE_CPP', 6, '*score = 50;')
line('SCORE_CPP', 8, 'delete score;')
check('make_score', runs('RUN_MAKE_SCORE', './make_score'), [['ada: 95']])
line('MAKE_SCORE_CPP', 4, 'int* score = new int{points};')
line('MAKE_SCORE_CPP', 5, 'return score;')
line('MAKE_SCORE_CPP', 9, 'int* ada = make_score(95);')
line('MAKE_SCORE_CPP', 11, 'delete ada;')
check('players: thirty, all zero but the first, an 8-byte pointer', runs('RUN_PLAYERS', './players'),
      [['How many players? 30', 'first: 95', 'last: 0', 'the pointer: 8 bytes']])
line('PLAYERS_CPP', 9, 'int* scores = new int[n]{};')
line('PLAYERS_CPP', 14, 'delete[] scores;')
check('score, make_score and players: nothing to report', has('RUN_CLEAN', 'ERROR'), False)

# ── S10: under the hood ──
ADDRESSES = []
for out in runs('RUN_ADDRESSES', './addresses'):
    at = dict(l.split(': ') for l in out)
    a = {n: int(v, 16) for n, v in at.items()}
    check("bob's locker starts 32 bytes after ada's", a['bob'] - a['ada'], 32)
    check("cleo gets ada's locker", a['cleo'], a['ada'])
    ADDRESSES.append(at)
check('addresses: g++ twice, clang++ once', len(ADDRESSES), 3)
check('addresses: different in every run', len({a['ada'] for a in ADDRESSES}), 3)
line('ADDRESSES_CPP', 13, 'delete ada;')
line('ADDRESSES_CPP', 14, 'int* cleo = new int{70};')
one = [int(l.split()[-2]) for l in runs('RUN_ONE_BY_ONE', './one_by_one')[0]]
check('ten million ints: 38 MB in one block, 305 MB one by one', one, [38, 305])
check('ten million ints: 4 and 32 bytes each', [round(10_000_000 * b / 1024 / 1024) for b in (4, 32)], one)
ONE_BY_ONE = {'ints': 10_000_000, 'blockMb': one[0], 'eachMb': one[1], 'bytesApart': 32}

# ── S11, S12: use after free ──
check('late: bob has zero, no warning', outputs(ses['RUN_LATE']),
      [['g++ -std=c++23 -Wall -Wextra -o late late.cpp', []], ['./late', ['bob: 0']]])
check('late: -O2 says 40, clang++ says 0, no warnings', outputs(ses['RUN_LATE_BUILDS']), [
    ['g++ -std=c++23 -Wall -Wextra -O2 -o late late.cpp', []], ['./late', ['bob: 40']],
    ['clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o late late.cpp', []], ['./late', ['bob: 0']]])
line('LATE_CPP', 3, 'void leave(int* score) { delete score; }')
line('LATE_CPP', 6, 'int* ada = new int{95};')
line('LATE_CPP', 7, 'leave(ada);')
line('LATE_CPP', 8, 'int* bob = new int{40};')
line('LATE_CPP', 9, '*ada = 0;')
line('LATE_CPP', 10, 'std::println("bob: {}", *bob);')
LATE_REPORT = trim('RUN_LATE_ASAN', [
    '$ ./late', 'ERROR: AddressSanitizer: heap-use-after-free on address', 'WRITE of size 4 at', 'in main /cpp19/late.cpp:9',
    'freed by thread T0 here:', 'in leave(int*) /cpp19/late.cpp:3', 'in main /cpp19/late.cpp:7',
    'previously allocated by thread T0 here:', 'in main /cpp19/late.cpp:6',
    'SUMMARY: AddressSanitizer: heap-use-after-free /cpp19/late.cpp:9 in main'])

# ── S13: double free ──
TWICE_MESSAGE = 'free(): double free detected in tcache 2'
check('twice: fine, then the library stops it; no warning', outputs(ses['RUN_TWICE']), [
    ['g++ -std=c++23 -Wall -Wextra -o twice twice.cpp', []],
    ['./twice', ['so far, so good', TWICE_MESSAGE, 'Aborted (core dumped)']]])
check('twice: -O2 says nothing, clang++ is like g++', runs('RUN_TWICE_BUILDS', './twice'),
      [['so far, so good'], ['so far, so good', TWICE_MESSAGE, 'Aborted (core dumped)']])
check('twice: the first of them is the -O2 build', '-O2' in ses['RUN_TWICE_BUILDS'][0]['text'], True)
line('TWICE_CPP', 5, 'int* winner = ada;')
line('TWICE_CPP', 6, 'delete ada;')
line('TWICE_CPP', 7, 'ada = nullptr;')
line('TWICE_CPP', 8, 'delete ada;')
line('TWICE_CPP', 10, 'delete winner;')
TWICE_REPORT = trim('RUN_TWICE_ASAN', [
    '$ ./twice', 'so far, so good', 'ERROR: AddressSanitizer: attempting double-free on', 'in main /cpp19/twice.cpp:10',
    'freed by thread T0 here:', 'in main /cpp19/twice.cpp:6', 'SUMMARY: AddressSanitizer: double-free /cpp19/twice.cpp:10 in main'])

# ── S14: the wrong delete ──
line('BRACKETS_CPP', 4, 'int* scores = new int[5]{};')
line('BRACKETS_CPP', 6, 'delete scores;')
line('BRACKETS_NAMES_CPP', 5, 'auto* names = new std::string[2]{"Ada", "Bob"};')
line('BRACKETS_NAMES_CPP', 7, 'delete names;')
check('brackets: with ints, it looks fine', runs('RUN_BRACKETS', './brackets'), [['first: 0']])
BRACKETS_WARNINGS = [next(l for l in builds(k)[0] if ' warning: ' in l) for k in ('RUN_BRACKETS', 'RUN_BRACKETS_BUILDS')]
check('brackets: both compilers warn', [w.endswith('[-Wmismatched-new-delete]') for w in BRACKETS_WARNINGS], [True, True])
check('brackets: with strings, it crashes', runs('RUN_BRACKETS_NAMES', './brackets_names'),
      [['first: Ada', 'munmap_chunk(): invalid pointer', 'Aborted (core dumped)']])
check('brackets: the delete in another function, no warning from either', builds('RUN_BRACKETS_FAR'), [[], []])
far_o2 = builds('RUN_BRACKETS_FAR_BUILDS')
check('brackets: with -O2, g++ does warn there, clang++ does not', [any('-Wmismatched-new-delete' in l for l in o) for o in far_o2], [True, False])
MISMATCH = 'alloc-dealloc-mismatch (operator new [] vs operator delete)'
BRACKETS_REPORT = trim('RUN_BRACKETS_ASAN', [
    '$ ./brackets', 'first: 0', MISMATCH, 'in main /cpp19/brackets.cpp:6', 'allocated by thread T0 here:', 'in main /cpp19/brackets.cpp:4',
    'SUMMARY: AddressSanitizer: alloc-dealloc-mismatch /cpp19/brackets.cpp:6 in main'])
check('brackets: the sanitizer sees it in another function too', has('RUN_BRACKETS_FAR_ASAN', MISMATCH), True)

# ── S15: the four mistakes, without and with the sanitizer (every message from the runs above) ──
MISTAKES = [
    {'name': 'leak', 'note': 'a lost note', 'file': 'quiz_stats.cpp', 'plain': 'best: 100', 'asan': 'detected memory leaks'},
    {'name': 'use after free', 'note': 'an old note', 'file': 'late.cpp', 'plain': 'bob: 0', 'asan': 'heap-use-after-free'},
    {'name': 'double free', 'note': 'given back twice', 'file': 'twice.cpp', 'plain': TWICE_MESSAGE, 'asan': 'attempting double-free'},
    {'name': 'wrong delete', 'note': 'brackets forgotten', 'file': 'brackets.cpp', 'plain': 'first: 0', 'asan': 'alloc-dealloc-mismatch'},
]
for m, key in zip(MISTAKES, ('RUN_QUIZ_STATS', 'RUN_LATE', 'RUN_TWICE', 'RUN_BRACKETS')):
    check(f"{m['name']}: without the sanitizer", any(r['text'].startswith(m['plain']) for r in ses[key]), True)
    check(f"{m['name']}: with it", any('ERROR: ' in r['text'] and f"Sanitizer: {m['asan']}" in r['text'] for r in ses[key + '_ASAN']), True)

# ── S16: in older code ──
check('older', runs('RUN_OLDER', './older'), [['first: 95']])
line('OLDER_CPP', 5, 'void* block = std::malloc(5 * sizeof(int));')
line('OLDER_CPP', 6, 'int* scores = static_cast<int*>(block);')
line('OLDER_CPP', 7, 'scores[0] = 95;')
line('OLDER_CPP', 9, 'std::free(block);')
line('OLDER_MIXED_CPP', 9, 'delete[] scores;')
MIXED_ROW = next(r['text'] for r in ses['RUN_OLDER_MIXED_ASAN'] if 'ERROR' in r['text'])
check('mixed: the same mismatch', 'alloc-dealloc-mismatch (malloc vs operator delete [])' in MIXED_ROW, True)

# ── S17: problem 1 ──
MAKE_SCORES = window('LEAKS_CPP', 3, 3)
NEW_RECORD = window('LEAKS_CPP', 5, 10)
HAND_OVER = window('LEAKS_CPP', 12, 18)
LAST_PLACE = window('LEAKS_CPP', 20, 23)
check('the three functions and their helper', [w['lines'][0] for w in (MAKE_SCORES, NEW_RECORD, HAND_OVER, LAST_PLACE)],
      ['int* make_scores(int n) { return new int[n]{}; }', 'void new_record() {', 'void hand_over() {', 'void last_place() {'])
line('LEAKS_CPP', 7, 'record = new int{95};')
line('LEAKS_CPP', 17, 'delete winner;')
line('LEAKS_CPP', 21, 'int* scores = make_scores(5);')
check('leaks: what they print', runs('RUN_LEAKS', './leaks'), [['record: 95', 'winner: 95', 'last: 0']])
LEAKS_REPORT = trim('RUN_LEAKS_ASAN', [
    '$ ./leaks', 'ERROR: LeakSanitizer: detected memory leaks', 'Direct leak of 20 byte(s) in 1 object(s) allocated from:',
    'in make_scores(int) /cpp19/leaks.cpp:3', 'in last_place() /cpp19/leaks.cpp:21',
    'Direct leak of 4 byte(s) in 1 object(s) allocated from:', 'in new_record() /cpp19/leaks.cpp:6',
    'SUMMARY: AddressSanitizer: 24 byte(s) leaked in 2 allocation(s).'])
check('hand_over is not in the report', has('RUN_LEAKS_ASAN', 'hand_over'), False)
check('leaks fixed: same output, nothing to report', runs('RUN_LEAKS_FIXED', './leaks'), runs('RUN_LEAKS', './leaks'))

# ── S18: problem 2 ──
BEST_OF_BYHAND = window('QUIZ_STATS_BYHAND_CPP', 16, 30)
BEST_OF_VECTOR = window('QUIZ_STATS_VECTOR_CPP', 17, 27)
line('QUIZ_STATS_BYHAND_CPP', 23, 'delete[] scores;')
line('QUIZ_STATS_BYHAND_CPP', 28, 'delete[] scores;')
line('QUIZ_STATS_VECTOR_CPP', 19, 'std::vector<int> scores(n);')
check('the vector version: no new, no delete', [l for l in src['QUIZ_STATS_VECTOR_CPP'] if re.search(r'\b(new|delete)\b', l)], [])
check('both fixes: exit code 0', runs('RUN_QUIZ_STATS_FIXED_ASAN', 'echo $?'), [['0'], ['0']])
check('both fixes: nothing to report', has('RUN_QUIZ_STATS_FIXED_ASAN', 'ERROR'), False)

# ── The Short ──
SHORT_BEST_OF = window('SHORT_QUIZ_CPP', 19, 30)
SHORT_BEST_OF_FIXED = window('SHORT_QUIZ_FIXED_CPP', 21, 31)
for w in (SHORT_BEST_OF, SHORT_BEST_OF_FIXED):
    check('short: the card fits 40 characters by 12 lines', max(len(l) for l in w['lines']) <= 40 and len(w['lines']) <= 12, True)
line('SHORT_QUIZ_CPP', 20, 'int* scores = new int[n];')
line('SHORT_QUIZ_CPP', 25, 'return 100;')
line('SHORT_QUIZ_CPP', 28, 'delete[] scores;')
line('SHORT_QUIZ_FIXED_CPP', 22, 'std::vector<int> scores(n);')
short = runs('RUN_SHORT', './quiz')[0]
check('short: right every time', [l.split(',')[0] for l in short[1:]], ['best: 100'] * 4)
smb = megabytes(short)
check('short: starts at three megabytes', smb[0], 3)
check_range('short: almost four hundred', smb[4], 380, 395)
check('short: no warning', builds('RUN_SHORT'), [[]])
svec = megabytes(runs('RUN_SHORT_FIXED', './quiz')[0])
check('short: fixed, flat', svec, [3] * 5)
SHORT_MEMORY = {'quizzes': [0, 25000, 50000, 75000, 100000], 'leaking': smb, 'vector': svec}
SHORT_REPORT = trim('RUN_SHORT_ASAN', [
    '$ g++', '-o quiz quiz.cpp', '$ ./quiz', 'Direct leak of 400000000 byte(s) in 100000 object(s) allocated from:',
    'in best_of(int) /cpp19/quiz.cpp:20'])

# ── nothing left over from a colored terminal ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out. The rows are long: soft-wrap them, never cut them'
win = 'a part of the file, `start` is its first line number (CppCodeCard `startLine`)'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp19-dynamic-memory/code/make_cpp19_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    t = ' The row with `input` was typed at the keyboard from that column on.' if k in TYPED else ''
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).{t}'))
parts += [
    ts('BEST_OF', BEST_OF, f'best_of in quiz_stats.cpp, with its comment (lines 16 to 27): {win}.'),
    ts('QUIZ_MAIN', QUIZ_MAIN, f'main of quiz_stats.cpp (lines 29 to 36): {win}.'),
    ts('MEMORY_MB_FN', MEMORY_MB_FN, f'memory_mb in quiz_stats.cpp (lines 6 to 14): {win}.'),
    ts('MEMORY', MEMORY, 'The memory of the quiz in MB, as the program printed it after so many quizzes: leaking (output_quiz_stats.txt), byHand (output_quiz_stats_byhand.txt), vector (output_quiz_stats_vector.txt).'),
    ts('LEAK', LEAK, "What one call of best_of loses, and all of them together (4 bytes an int; the total is also in the sanitizer's report)."),
    ts('LEAK_REPORT', LEAK_REPORT, f'RUN_QUIZ_STATS_ASAN, trimmed: {note}. (The answers are among the rows left out: with the sanitizer in it, the program uses more memory.)'),
    ts('LIMIT', LIMIT, 'The run with a limit (output_quiz_stats_limit.txt): `ulimit -v` in KB, the same in MB, and the memory in MB after 0, 20,000 and 40,000 quizzes. The limit counts address space, the program prints the memory it really uses, so the line stops a little below the limit.'),
    ts('ADDRESSES', ADDRESSES, "Three runs of addresses.cpp: g++, g++ again, clang++ (output_addresses.txt). They change with every run; here, bob is always 32 bytes after ada, and cleo gets ada's."),
    ts('ONE_BY_ONE', ONE_BY_ONE, 'Ten million ints in one block, and with a new for each (output_one_by_one.txt), in MB; and the distance between two small blocks (output_addresses.txt).'),
    ts('LATE_REPORT', LATE_REPORT, f'RUN_LATE_ASAN, trimmed: {note}.'),
    ts('TWICE_MESSAGE', TWICE_MESSAGE, "The library's message about the double free (output_twice.txt)."),
    ts('TWICE_REPORT', TWICE_REPORT, f'RUN_TWICE_ASAN, trimmed: {note}.'),
    ts('BRACKETS_WARNINGS', BRACKETS_WARNINGS, "The two warnings about brackets.cpp: g++'s (output_brackets.txt), then clang++'s (output_brackets_builds.txt)."),
    ts('BRACKETS_REPORT', BRACKETS_REPORT, f'RUN_BRACKETS_ASAN, trimmed: {note}.'),
    ts('MISTAKES', MISTAKES, 'The four mistakes: what each program said without the sanitizer, and what the sanitizer called it (from its ERROR row). `note` is our picture of it.'),
    ts('MIXED_ROW', MIXED_ROW, 'The sanitizer about malloc and delete[] together (output_older_mixed_asan.txt), whole.'),
    ts('MAKE_SCORES', MAKE_SCORES, f'make_scores in problems/leaks.cpp (line 3): {win}.'),
    ts('NEW_RECORD', NEW_RECORD, f'new_record in problems/leaks.cpp (lines 5 to 10): {win}.'),
    ts('HAND_OVER', HAND_OVER, f'hand_over in problems/leaks.cpp (lines 12 to 18): {win}.'),
    ts('LAST_PLACE', LAST_PLACE, f'last_place in problems/leaks.cpp (lines 20 to 23): {win}.'),
    ts('LEAKS_REPORT', LEAKS_REPORT, f'RUN_LEAKS_ASAN, trimmed: {note}.'),
    ts('BEST_OF_BYHAND', BEST_OF_BYHAND, f'best_of in quiz_stats_byhand.cpp, with its comment (lines 16 to 30): {win}.'),
    ts('BEST_OF_VECTOR', BEST_OF_VECTOR, f'best_of in quiz_stats_vector.cpp, with its comment (lines 17 to 27): {win}.'),
    ts('SHORT_BEST_OF', SHORT_BEST_OF, f'The Short: best_of in short/quiz.cpp (lines 19 to 30): {win}.'),
    ts('SHORT_BEST_OF_FIXED', SHORT_BEST_OF_FIXED, f'The Short: best_of in short/quiz_fixed.cpp (lines 21 to 31): {win}.'),
    ts('SHORT_MEMORY', SHORT_MEMORY, 'The Short: the memory in MB after so many quizzes (output_short.txt, output_short_fixed.txt).'),
    ts('SHORT_REPORT', SHORT_REPORT, f'RUN_SHORT_ASAN, trimmed: {note}.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
print(f'memory: leaking {mb}, by hand {byhand}, with a vector {vector}')
