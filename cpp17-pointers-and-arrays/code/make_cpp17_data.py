#!/usr/bin/env python3
"""CPP17: turn this folder's sources and saved runs into remotion/src/episodes/cpp17/cpp17Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp17_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp17' / 'cpp17Data.ts'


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


SOURCES = {
    'AVERAGE_CPP': 'average.cpp',
    'NOTE_CPP': 'note.cpp',
    'SIZES_CPP': 'sizes.cpp',
    'FOLLOW_CPP': 'follow.cpp',
    'SYMBOLS_CPP': 'symbols.cpp',
    'PAIR_CPP': 'pair.cpp',
    'EMPTY_CPP': 'empty.cpp',
    'EMPTY_CHECKED_CPP': 'empty_checked.cpp',
    'FIND_CPP': 'find.cpp',
    'STEPS_CPP': 'steps.cpp',
    'BRACKETS_CPP': 'brackets.cpp',
    'AVERAGE_COUNT_CPP': 'average_count.cpp',
    'AVERAGE_SPAN_CPP': 'average_span.cpp',
    'WALK_CPP': 'walk.cpp',
    'LOOPS_CPP': 'loops.cpp',
    'WILD_CPP': 'wild.cpp',
    'TOO_FAR_CPP': 'too_far.cpp',
    'WORDS_CPP': 'words.cpp',
    'REVERSE_CPP': 'problems/reverse.cpp',
    'TWO_SUM_CPP': 'problems/two_sum.cpp',
    'TWO_SUM_STEPS_CPP': 'problems/two_sum_steps.cpp',
    'INTERVIEW_CPP': 'interview.cpp',
    'FORGOT_CPP': 'forgot.cpp',
    'FORGOT_SPAN_CPP': 'forgot_span.cpp',
}

SESSIONS = {
    'RUN_AVERAGE': 'output_average.txt',
    'RUN_AVERAGE_CLANG': 'output_average_clang.txt',
    'RUN_NOTE': 'output_note.txt',
    'RUN_SIZES': 'output_sizes.txt',
    'RUN_FOLLOW': 'output_follow.txt',
    'RUN_SYMBOLS': 'output_symbols.txt',
    'RUN_PAIR': 'output_pair.txt',
    'RUN_EMPTY': 'output_empty.txt',
    'RUN_EMPTY_CLANG_O2': 'output_empty_clang_O2.txt',
    'RUN_EMPTY_ASAN': 'output_empty_asan.txt',
    'RUN_EMPTY_CHECKED': 'output_empty_checked.txt',
    'RUN_FIND': 'output_find.txt',
    'RUN_STEPS': 'output_steps.txt',
    'RUN_BRACKETS': 'output_brackets.txt',
    'RUN_AVERAGE_COUNT': 'output_average_count.txt',
    'RUN_AVERAGE_SPAN': 'output_average_span.txt',
    'RUN_AVERAGE_SPAN_CLANG': 'output_average_span_clang.txt',
    'RUN_WALK': 'output_walk.txt',
    'RUN_WILD': 'output_wild.txt',
    'RUN_TOO_FAR': 'output_too_far.txt',
    'RUN_TOO_FAR_CLANG_O2': 'output_too_far_clang_O2.txt',
    'RUN_TOO_FAR_ASAN': 'output_too_far_asan.txt',
    'RUN_WORDS': 'output_words.txt',
    'RUN_REVERSE': 'output_reverse.txt',
    'RUN_TWO_SUM': 'output_two_sum.txt',
    'RUN_TWO_SUM_STEPS': 'output_two_sum_steps.txt',
    'RUN_INTERVIEW': 'output_interview.txt',
    'RUN_SHORT_FORGOT': 'output_short_forgot.txt',
    'RUN_SHORT_SPAN': 'output_short_span.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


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


def warnings(key):
    return [r['text'] for r in ses[key] if ' warning: ' in r['text']]


def code_line(key, n, want):
    """Line `n` of a source is what the script says it is."""
    check(f'{SOURCES[key]}, line {n}', src[key][n - 1].strip(), want)


# ── every source fits its card, and the lines the visuals name are where they say ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('FORGOT_CPP', 'FORGOT_SPAN_CPP'):
    check(f'{k}: fits the Short card', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))
SCORES = [90, 72, 85, 64, 99]
SCORES_LINE = 'int scores[5] = {90, 72, 85, 64, 99};'
for k, n in (('AVERAGE_CPP', 12), ('AVERAGE_SPAN_CPP', 13), ('AVERAGE_COUNT_CPP', 10), ('BRACKETS_CPP', 4), ('WALK_CPP', 4), ('TOO_FAR_CPP', 4), ('STEPS_CPP', 9),
             ('INTERVIEW_CPP', 4), ('REVERSE_CPP', 17)):
    code_line(k, n, SCORES_LINE)
for k, n, want in (
    ('AVERAGE_CPP', 3, 'int average(int scores[]) {'),
    ('AVERAGE_CPP', 4, 'std::println("in average: {} bytes", sizeof(scores));'),
    ('AVERAGE_CPP', 5, 'int count = sizeof(scores) / sizeof(int);'),
    ('AVERAGE_CPP', 13, 'std::println("in main: {} bytes", sizeof(scores));'),
    ('AVERAGE_CPP', 14, 'std::println("average: {}", average(scores));'),
    ('NOTE_CPP', 10, 'int* p = &score;'),
    ('FOLLOW_CPP', 7, 'std::println("*p: {}", *p);'),
    ('FOLLOW_CPP', 9, '*p = 95;'),
    ('FOLLOW_CPP', 10, 'std::println("score: {}", score);'),
    ('FOLLOW_CPP', 12, 'p = &other;'),
    ('SYMBOLS_CPP', 5, 'int* p = &score;'),
    ('SYMBOLS_CPP', 6, 'int& r = score;'),
    ('SYMBOLS_CPP', 7, 'int twice = *p * 2;'),
    ('EMPTY_CPP', 4, 'int* p = nullptr;'),
    ('EMPTY_CPP', 6, 'int score = *p;'),
    ('EMPTY_CHECKED_CPP', 5, 'if (p != nullptr) {'),
    ('FIND_CPP', 4, 'struct Player { std::string name; int score; };'),
    ('FIND_CPP', 8, 'for (Player& player : team) {'),
    ('FIND_CPP', 9, 'if (player.name == name) return &player;'),
    ('FIND_CPP', 11, 'return nullptr;'),
    ('FIND_CPP', 15, 'Player* p = find("Grace");'),
    ('FIND_CPP', 16, 'if (p != nullptr) p->score += 10;'),
    ('BRACKETS_CPP', 6, 'std::println("*(p + 3): {}", *(p + 3));'),
    ('BRACKETS_CPP', 7, 'std::println("p[3]: {}", p[3]);'),
    ('BRACKETS_CPP', 8, 'std::println("scores[3]: {}", scores[3]);'),
    ('AVERAGE_COUNT_CPP', 3, 'int average(int* scores, int count) {'),
    ('AVERAGE_COUNT_CPP', 12, 'std::println("average: {}", average(scores, 50));'),
    ('AVERAGE_SPAN_CPP', 6, 'int average(std::span<int> scores) {'),
    ('AVERAGE_SPAN_CPP', 8, 'for (int score : scores) total += score;'),
    ('AVERAGE_SPAN_CPP', 14, 'std::array<int, 3> team = {70, 80, 90};'),
    ('AVERAGE_SPAN_CPP', 15, 'std::vector<int> more = {88, 92};'),
    ('AVERAGE_SPAN_CPP', 16, 'std::println("average: {}", average(scores));'),
    ('WALK_CPP', 6, 'int* end = scores + 5;'),
    ('WALK_CPP', 10, 'while (p != end) {'),
    ('WALK_CPP', 11, 'total += *p;'),
    ('WALK_CPP', 12, '++p;'),
    ('LOOPS_CPP', 4, 'int by_index(int* scores, std::size_t n) {'),
    ('LOOPS_CPP', 10, 'int by_pointer(int* scores, std::size_t n) {'),
    ('LOOPS_CPP', 17, 'int by_range(std::span<int> scores) {'),
    ('WILD_CPP', 4, 'int* p;'),
    ('TOO_FAR_CPP', 7, 'for (int i = 0; i <= 5; ++i) {'),
    ('TOO_FAR_CPP', 8, 'total += *p;'),
    ('WORDS_CPP', 3, 'int length(char* word) {'),
    ('WORDS_CPP', 5, "while (*word != '\\0') {"),
    ('WORDS_CPP', 12, 'int main(int argc, char* argv[]) {'),
    ('REVERSE_CPP', 6, 'if (scores.empty()) return;'),
    ('REVERSE_CPP', 7, 'int* left = scores.data();'),
    ('REVERSE_CPP', 8, 'int* right = left + scores.size() - 1;'),
    ('REVERSE_CPP', 9, 'while (left < right) {'),
    ('REVERSE_CPP', 10, 'std::swap(*left, *right);'),
    ('REVERSE_CPP', 11, '++left;'),
    ('REVERSE_CPP', 12, '--right;'),
    ('TWO_SUM_CPP', 12, 'if (sum < total) ++left;'),
    ('TWO_SUM_CPP', 13, 'else --right;'),
    ('INTERVIEW_CPP', 6, 'std::println("{}", *p++);'),
    ('INTERVIEW_CPP', 7, 'std::println("{}", (*p)++);'),
    ('INTERVIEW_CPP', 8, 'std::println("{}", *p);'),
    ('FORGOT_CPP', 3, 'void look(int nums[]) {'),
    ('FORGOT_CPP', 4, 'std::println("{}", sizeof(nums));'),
    ('FORGOT_CPP', 8, 'int nums[5] = {90, 72, 85, 64, 99};'),
    ('FORGOT_CPP', 9, 'std::println("{}", sizeof(nums));'),
    ('FORGOT_CPP', 10, 'look(nums);'),
    ('FORGOT_SPAN_CPP', 4, 'void look(std::span<int> nums) {'),
    ('FORGOT_SPAN_CPP', 10, 'look(nums);'),
):
    code_line(k, n, want)

# ── S01, S10: twenty bytes, then eight; two scores of five ──
for k in ('RUN_AVERAGE', 'RUN_AVERAGE_CLANG'):
    check(f'{k}: 20, 8, 81', runs(k, './average'), [['in main: 20 bytes', 'in average: 8 bytes', 'average: 81']])
check('five ints, four bytes each', len(SCORES) * 4, 20)
check('eight divided by four is two', 8 // 4, 2)
check('ninety and seventy-two: eighty-one', (SCORES[:2], sum(SCORES[:2]) // 2), ([90, 72], 81))
check('all five: eighty-two', (sum(SCORES), sum(SCORES) // 5, sum(SCORES) % 5), (410, 82, 0))
AVERAGE_SHORT = trim('RUN_AVERAGE', ['$ g++', '$ ./average', 'in main:', 'in average:', 'average: 81'])
WARNING_SHORT = trim('RUN_AVERAGE', ['$ g++', "In function 'int average(int*)':", 'warning:', 'sizeof(scores));', '~^~~~~~~'])
check('g++ writes the function with int*, and warns without any option', [r['text'] for r in WARNING_SHORT[:3]], [
    'g++ -std=c++23 -o average average.cpp', "average.cpp: In function 'int average(int*)':",
    "average.cpp:4:49: warning: 'sizeof' on array function parameter 'scores' will return size of 'int*' [-Wsizeof-array-argument]"])
check('clang++ warns too', len(warnings('RUN_AVERAGE_CLANG')) >= 1, True)

# ── S03: the address, twice; the pointer's own size ──
note = runs('RUN_NOTE', './note')
check('note: two runs', len(note), 2)
NOTE_ADDRESSES = [r[0].split(': ')[1] for r in note]
check('note: &score and p are the same, 8 bytes', [(r[0] == f'&score: {a}', r[1] == f'p: {a}', r[2]) for r, a in zip(note, NOTE_ADDRESSES)],
      [(True, True, 'size of p: 8 bytes')] * 2)
check('note: the address changes from run to run', NOTE_ADDRESSES[0] != NOTE_ADDRESSES[1], True)

# ── S04, S05: following it, changing it ──
check('follow', runs('RUN_FOLLOW', './follow'), [['*p: 90', 'score: 95', '*p: 72', 'score: 95']])
check('symbols: a hundred and eighty', runs('RUN_SYMBOLS', './symbols'), [['90 90 180']])
check('pair: one pointer and one int (cheat sheet)', runs('RUN_PAIR', './pair'), [['a: 8 bytes', 'b: 4 bytes']])

# ── S06: nullptr ──
check('empty, g++: a segmentation fault', runs('RUN_EMPTY', './empty'), [['p is empty: true', 'Segmentation fault (core dumped)']])
check('empty, clang++ -O2: a score of zero', (runs('RUN_EMPTY_CLANG_O2', './empty'), '-O2' in ses['RUN_EMPTY_CLANG_O2'][0]['text']),
      ([['p is empty: true', 'score: 0']], True))
EMPTY_ASAN_SHORT = trim('RUN_EMPTY_ASAN', ['$ g++', '$ ./empty', 'p is empty: true', 'ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000',
                                           'Hint: address points to the zero page.', 'in main /cpp17/empty.cpp:6'])
check('empty, checked', runs('RUN_EMPTY_CHECKED', './empty_checked'), [['no score']])

# ── S07: a note to a player ──
check('find: 85 + 10', (runs('RUN_FIND', './find'), 85 + 10), ([['Grace: 95', 'Bob: false']], 95))

# ── S08: one step further ──
steps = {r.split(':')[0].strip(): int(r.split(': ')[1], 16) for r in runs('RUN_STEPS', './steps')[0]}
check('steps: ints 4 bytes apart, doubles 8', (steps['p + 1'] - steps['p'], steps['p + 2'] - steps['p + 1'], steps['d + 1'] - steps['d']), (4, 4, 8))
LOCKER_NUMBERS = [str(100 + 4 * i) for i in range(6)]
check('the made-up locker numbers', LOCKER_NUMBERS, ['100', '104', '108', '112', '116', '120'])

# ── S09: the square brackets ──
check('brackets: sixty-four, three ways', runs('RUN_BRACKETS', './brackets'), [['*(p + 3): 64', 'p[3]: 64', 'scores[3]: 64']])

# ── S10, S11: how big a note is; the count; the span ──
check('sizes: eight bytes, whatever it points to; a span is sixteen', runs('RUN_SIZES', './sizes'),
      [['int*: 8', 'double*: 8', 'std::string*: 8', 'std::span: 16']])
count = runs('RUN_AVERAGE_COUNT', './average_count')[0]
check('count: eighty-two with five', count[0], 'average: 82')
COUNT_NONSENSE = count[1]
check('count: nonsense with fifty', COUNT_NONSENSE != 'average: 82' and not 0 <= int(COUNT_NONSENSE.split(': ')[1]) <= 100, True)
check('count: nobody complains', warnings('RUN_AVERAGE_COUNT'), [])
for k in ('RUN_AVERAGE_SPAN', 'RUN_AVERAGE_SPAN_CLANG'):
    check(f'{k}: a C array, a std::array, a vector', runs(k, './average_span'), [['average: 82', '80, 90']])

# ── S12: walking ──
check('walk', runs('RUN_WALK', './walk'), [['end - p: 5', 'total: 410', 'end - p: 0']])
WALK_TOTALS = [sum(SCORES[:i + 1]) for i in range(5)]
check('walk: the running total', WALK_TOTALS, [90, 162, 247, 311, 410])

# ── S13: the same loop in machine code ──
loop_sessions = outputs(session('output_loops_asm.txt'))
check('loops: -O2', loop_sessions[0], ['g++ -std=c++23 -O2 -c loops.cpp', []])


def loop_of(fn):
    """The loop of one function: from the row that adds a number to the jump back, without the padding (nop) rows."""
    code = next(o for c, o in loop_sessions if fn in c)
    ins = [re.sub(r'\s+', ' ', l.strip()) for l in code if l.startswith(' ')]
    at = ins.index('add eax,DWORD PTR [rdi]')
    end = next(i for i in range(at, len(ins)) if ins[i].startswith('jne '))
    return ins[at:end + 1]


LOOP_INDEX, LOOP_POINTER, LOOP_RANGE = loop_of('by_index'), loop_of('by_pointer'), loop_of('by_range')
check('loops: add the number, four bytes on, at the end?, again', [i.split()[0] for i in LOOP_INDEX], ['add', 'add', 'cmp', 'jne'])
check('loops: the first two rows are the same in all three', [l[:2] for l in (LOOP_INDEX, LOOP_POINTER, LOOP_RANGE)],
      [['add eax,DWORD PTR [rdi]', 'add rdi,0x4']] * 3)
# the comparison is the same one with its two sides swapped: which of the two registers comes first makes no difference
check('loops: the same comparison', [set(l[2].removeprefix('cmp ').split(',')) for l in (LOOP_INDEX, LOOP_POINTER, LOOP_RANGE)], [{'rdi', 'rdx'}] * 3)
check('loops: the same jump back', [l[3].endswith('+0x10>') for l in (LOOP_INDEX, LOOP_POINTER, LOOP_RANGE)], [True] * 3)

# ── S14: traps ──
WILD_SHORT = trim('RUN_WILD', ['$ g++', "warning: 'p' is used uninitialized [-Wuninitialized]", '$ ./wild', 'Segmentation fault (core dumped)'])
check('wild: built with -Wall', '-Wall' in WILD_SHORT[0]['text'], True)
check('too far, g++: the right total, by luck (the sixth place held a zero)', (runs('RUN_TOO_FAR', './too_far'), warnings('RUN_TOO_FAR')),
      ([['total: 410']], []))
hundred = [r.split(None, 1) for r in runs('RUN_TOO_FAR_CLANG_O2', 'for i in {1..100}; do ./too_far; done | sort | uniq -c')[0]]
TOO_FAR_CLANG_COUNTS = {text.removeprefix('total: '): int(n) for n, text in hundred}
check('too far, clang++ -O2: zero in some runs, two in others, never the right total', (sorted(TOO_FAR_CLANG_COUNTS), sum(TOO_FAR_CLANG_COUNTS.values()),
      '-O2' in ses['RUN_TOO_FAR_CLANG_O2'][0]['text']), (['0', '2'], 100, True))
TOO_FAR_ASAN_SHORT = trim('RUN_TOO_FAR_ASAN', ['$ g++', '$ ./too_far', 'ERROR: AddressSanitizer: stack-buffer-overflow', 'READ of size 4 at',
                                               'in main /cpp17/too_far.cpp:8', "[96, 116) 'scores' (line 4) <== Memory access at offset 116 overflows this variable"])
check('too far: scores is twenty bytes, the read starts right behind it', (116 - 96, has('RUN_TOO_FAR_ASAN', 'at offset 116 in frame')), (20, True))
check('too far, ASan: stops before the total', has('RUN_TOO_FAR_ASAN', 'total: '), False)

# ── S15: in older code ──
check('words: three and five steps', runs('RUN_WORDS', './words Ada Grace'), [['Ada: 3', 'Grace: 5']])

# ── S16, S17: problem time ──
check('reverse', (runs('RUN_REVERSE', './reverse'), SCORES[::-1]), ([['[99, 64, 85, 72, 90]']], [99, 64, 85, 72, 90]))
left, right, SWAPS = 0, 4, 0
while left < right:
    left, right, SWAPS = left + 1, right - 1, SWAPS + 1
check('reverse: two swaps, the notes meet in the middle', (SWAPS, left, right), (2, 2, 2))
check('two sum', runs('RUN_TWO_SUM', './two_sum'), [['10 + 65 = 75', '20 + 65 = 85', '35 + 65 = 100']])
check('two sum: looks for a thousand costs without a match', runs('RUN_TWO_SUM_STEPS', './two_sum_steps'),
      [['every pair: 499500 looks', 'two pointers: 999 looks']])
LOOKS = {'everyPair': 499500, 'twoPointers': 999}
check('every pair of a thousand', 1000 * 999 // 2, LOOKS['everyPair'])

# ── S18, S19: interview ──
check('interview: 90, 72, 73', runs('RUN_INTERVIEW', './interview'), [['90', '72', '73']])

# ── The Short ──
SHORT_FORGOT = trim('RUN_SHORT_FORGOT', ['$ g++', '$ ./forgot', '20', '8'])
check('short: 20, then 8', [r['text'] for r in SHORT_FORGOT], ['g++ -std=c++23 -o forgot forgot.cpp', '…', './forgot', '20', '8'])
check('short: the span knows all five', runs('RUN_SHORT_SPAN', './span'), [['5']])

# ── nothing left over from a colored terminal; every program that isn't broken on purpose builds without a warning ──
for v in SESSIONS.values():
    check(f'{v}: no color codes', '\x1b' in (HERE / v).read_text(encoding='utf-8'), False)
check('programs with a warning', [k for k in SESSIONS if warnings(k)], ['RUN_AVERAGE', 'RUN_AVERAGE_CLANG', 'RUN_WILD', 'RUN_SHORT_FORGOT'])

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note_txt = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp17-pointers-and-arrays/code/make_cpp17_data.py from the saved runs in\n'
    '// that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
parts += [
    ts('SCORES', SCORES, 'The five scores of the whole episode, in order (average.cpp, line 12).'),
    ts('LOCKER_NUMBERS', LOCKER_NUMBERS, 'The made-up locker numbers of the drawings (illustration): five scores, then one past the end. Never use them in a terminal.'),
    ts('AVERAGE_SHORT', AVERAGE_SHORT, f"RUN_AVERAGE without g++'s warning: {note_txt} (S01)."),
    ts('WARNING_SHORT', WARNING_SHORT, f"RUN_AVERAGE, g++'s first warning: {note_txt} (S10). The warning row is long: soft-wrap it, never cut it."),
    ts('NOTE_ADDRESSES', NOTE_ADDRESSES, 'The address of score in the two runs of note.cpp (output_note.txt). They change every time run.sh runs.'),
    ts('EMPTY_ASAN_SHORT', EMPTY_ASAN_SHORT, f'RUN_EMPTY_ASAN, trimmed: {note_txt}. Soft-wrap the long rows.'),
    ts('COUNT_NONSENSE', COUNT_NONSENSE, 'average_count.cpp with 50 instead of 5 (output_average_count.txt): different in every run.'),
    ts('WALK_TOTALS', WALK_TOTALS, 'The running total while p walks through the five scores (S12; worked out from SCORES, the last one is in output_walk.txt).'),
    ts('LOOP_INDEX', LOOP_INDEX, "by_index's loop, g++ -O2 (output_loops_asm.txt): no index left."),
    ts('LOOP_POINTER', LOOP_POINTER, "by_pointer's loop, g++ -O2 (output_loops_asm.txt): the same four steps (the comparison has its two sides swapped)."),
    ts('LOOP_RANGE', LOOP_RANGE, "by_range's loop, a range-for over a std::span, g++ -O2 (output_loops_asm.txt)."),
    ts('WILD_SHORT', WILD_SHORT, f'RUN_WILD, trimmed: {note_txt}.'),
    ts('TOO_FAR_ASAN_SHORT', TOO_FAR_ASAN_SHORT, f'RUN_TOO_FAR_ASAN, trimmed: {note_txt}. Soft-wrap the long rows.'),
    ts('TOO_FAR_CLANG_COUNTS', TOO_FAR_CLANG_COUNTS, 'too_far.cpp with clang++ -O2, a hundred runs: total → how often (output_too_far_clang_O2.txt). The counts change every time run.sh runs.'),
    ts('SWAPS', SWAPS, 'Swaps to reverse five scores (worked out like problems/reverse.cpp).'),
    ts('LOOKS', LOOKS, 'Looks for 1,000 sorted costs without a match (output_two_sum_steps.txt).'),
    ts('SHORT_FORGOT', SHORT_FORGOT, f"RUN_SHORT_FORGOT without g++'s warning: {note_txt}."),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
