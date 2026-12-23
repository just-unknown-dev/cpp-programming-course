#!/usr/bin/env python3
"""CPP07: turn this folder's sources and saved runs into remotion/src/episodes/cpp07/cpp07Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp07_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp07' / 'cpp07Data.ts'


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


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


SOURCES = {
    'SIXTH_CPP': 'sixth.cpp',
    'SCORES_CPP': 'scores.cpp',
    'NAMES_CPP': 'names.cpp',
    'MONTHS_CPP': 'months.cpp',
    'ARRAY_PUSH_CPP': 'errors/array_push.cpp',
    'CURVE_CPP': 'curve.cpp',
    'GET_CPP': 'get.cpp',
    'PAST_CPP': 'past.cpp',
    'AT_CPP': 'at.cpp',
    'EMPTY_CPP': 'empty.cpp',
    'AVERAGE_CPP': 'average.cpp',
    'GRID_CPP': 'grid.cpp',
    'GROWTH_CPP': 'growth.cpp',
    'RESERVE_CPP': 'reserve.cpp',
    'TEXT_CPP': 'text.cpp',
    'SURPRISES_CPP': 'surprises.cpp',
    'SPLIT_CPP': 'split.cpp',
    'VIEW_CPP': 'view.cpp',
    'DANGLING_CPP': 'dangling.cpp',
    'OLDER_CPP': 'older.cpp',
    'REVERSE_CPP': 'reverse.cpp',
    'PALINDROME_CPP': 'palindrome.cpp',
    'TWO_SUM_CPP': 'two_sum.cpp',
    'INT_INDEX_CPP': 'errors/int_index.cpp',
    'MOVES_CPP': 'moves.cpp',
    'MOVES_BY_ONE_CPP': 'moves_by_one.cpp',
    'SIX_CPP': 'six.cpp',
    'SAFE_CPP': 'safe.cpp',
}

PALINDROMES = ('Never odd or even', 'A man, a plan, a canal: Panama', 'Almost a palindrome')

# name -> (file, the lines typed at the keyboard, in order; see run.sh)
SESSIONS = {
    'RUN_SIXTH_O0': ('output_sixth_O0.txt', ()),
    'RUN_SIXTH_O2': ('output_sixth_O2.txt', ()),
    'RUN_SIXTH_CLANG': ('output_sixth_clang.txt', ()),
    'RUN_SCORES': ('output_scores.txt', ()),
    'RUN_NAMES': ('output_names.txt', ()),
    'RUN_MONTHS': ('output_months.txt', ()),
    'RUN_ERROR_ARRAY_PUSH': ('output_error_array_push.txt', ()),
    'RUN_CURVE': ('output_curve.txt', ()),
    'RUN_CURVE_CLANG': ('output_curve_clang.txt', ()),
    'RUN_GET_O2': ('output_get_O2.txt', ()),
    'RUN_PAST': ('output_past.txt', ()),
    'RUN_AT': ('output_at.txt', ()),
    'RUN_AT_OTHER_BUILDS': ('output_at_other_builds.txt', ()),
    'RUN_EMPTY': ('output_empty.txt', ()),
    'RUN_AVERAGE': ('output_average.txt', ()),
    'RUN_GRID': ('output_grid.txt', ()),
    'RUN_GROWTH': ('output_growth.txt', ()),
    'RUN_GROWTH_CLANG': ('output_growth_clang.txt', ()),
    'RUN_RESERVE': ('output_reserve.txt', ()),
    'RUN_TEXT': ('output_text.txt', ()),
    'RUN_SURPRISES': ('output_surprises.txt', ()),
    'RUN_SPLIT': ('output_split.txt', ()),
    'RUN_VIEW': ('output_view.txt', ()),
    'RUN_DANGLING': ('output_dangling.txt', ()),
    'RUN_DANGLING_CLANG': ('output_dangling_clang.txt', ()),
    'RUN_OLDER': ('output_older.txt', ()),
    'RUN_REVERSE': ('output_reverse.txt', ()),
    'RUN_PALINDROME': ('output_palindrome.txt', PALINDROMES),
    'RUN_TWO_SUM': ('output_two_sum.txt', ()),
    'RUN_INT_INDEX': ('output_int_index.txt', ()),
    'RUN_MOVES': ('output_moves.txt', ()),
    'RUN_MOVES_BY_ONE': ('output_moves_by_one.txt', ()),
    'RUN_SHORT_SIX': ('output_short_six.txt', ()),
    'RUN_SHORT_SAFE': ('output_short_safe.txt', ()),
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f, t) for k, (f, t) in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


def line(key, n, text):
    """The script names line n of a source: check it's the line it says."""
    check(f'{key} line {n}', src[key][n - 1].strip(), text)


# ── The scores, everywhere the same five ──
SCORES = [72, 85, 90, 64, 78]
for k in ('SIXTH_CPP', 'SCORES_CPP', 'CURVE_CPP', 'PAST_CPP', 'AT_CPP'):
    line(k, 5, 'std::vector<int> scores{72, 85, 90, 64, 78};')

# ── S01, S09: the sixth of five ──
ASSERTION_END = "Assertion '__n < this->size()' failed."
o0 = runs('RUN_SIXTH_O0', './sixth')[0]
check('sixth -O0: the assertion, then aborted', (len(o0), o0[0].endswith(ASSERTION_END), o0[1]), (2, True, 'Aborted (core dumped)'))
ASSERTION_ROW = o0[0]
check('sixth -O2: a sixth score, no warning', outputs(ses['RUN_SIXTH_O2']),
      [['g++ -std=c++23 -Wall -O2 -o sixth sixth.cpp', []], ['./sixth', ['sixth score: 0']]])
check('sixth clang: 0 both times', runs('RUN_SIXTH_CLANG', './sixth'), [['sixth score: 0'], ['sixth score: 0']])
OUT_OF_RANGE = ["terminate called after throwing an instance of 'std::out_of_range'",
                '  what():  vector::_M_range_check: __n (which is 5) >= this->size() (which is 5)',
                'Aborted (core dumped)']
check('at -O2: the message', runs('RUN_AT', './at'), [OUT_OF_RANGE])
others = outputs(ses['RUN_AT_OTHER_BUILDS'])
check('at: the other three builds stop too', [(c.split()[0], '-O2' in c, o[-1]) for (c, _), (_, o) in zip(others[::2], others[1::2])],
      [('g++', False, 'Aborted (core dumped)'), ('clang++', False, 'Aborted (core dumped)'), ('clang++', True, 'Aborted (core dumped)')])
BOUNDS_TABLE = [{'build': b, 'brackets': x, 'at': 'stopped'}
                for b, x in (('g++', 'stopped'), ('g++ -O2', '0'), ('clang++', '0'), ('clang++ -O2', '0'))]
line('SIXTH_CPP', 6, 'std::println("sixth score: {}", scores[5]);')

# ── S03–S06 ──
check('scores', runs('RUN_SCORES', './scores'), [['first: 72', 'last: 78', '[72, 88, 90, 64, 78]']])
line('SCORES_CPP', 8, 'scores[1] = 88;')
check('names', runs('RUN_NAMES', './names'), [['["Ada", "Grace", "Linus"]', '3 names', 'Ada to Linus', '["Ada", "Grace"]']])
line('NAMES_CPP', 6, 'std::vector<std::string> names;')
line('NAMES_CPP', 13, 'names.pop_back();')
check('months', runs('RUN_MONTHS', './months'), [['February: 28 days', '12 items', '48 bytes']])
check('months: 12 x 4 bytes', 12 * 4, 48)
check('array_push', has('RUN_ERROR_ARRAY_PUSH', "error: 'struct std::array<int, 3>' has no member named 'push_back'"), True)
check('curve', runs('RUN_CURVE', './curve'), [['[72, 85, 90, 64, 78]', '[77, 90, 95, 69, 83]', 'total 414']])
check('curve: plus five each', ([s + 5 for s in SCORES], sum(s + 5 for s in SCORES)), ([77, 90, 95, 69, 83], 414))
check('curve: both compilers warn', [has(k, "warning: variable 's' set but not used") for k in ('RUN_CURVE', 'RUN_CURVE_CLANG')], [True, True])
line('CURVE_CPP', 6, 'for (int s : scores) { s += 5; }')
line('CURVE_CPP', 8, 'for (int& s : scores) { s += 5; }')
line('CURVE_CPP', 11, 'for (const auto& s : scores) { total += s; }')


# ── S07, S09: under the hood ──
def asm_funcs(name):
    """objdump's functions → {name: [instructions]}. A jump's long target `<get_checked(…)+0x17>` is shortened to
    `<get_checked+0x17>`."""
    funcs, cur = {}, None
    for l in lines(name):
        m = re.match(r'^<(.+)>:$', l)
        if m:
            key = m.group(1).split('(')[0] + ('.cold' if '.cold' in m.group(1) else '')
            cur = funcs.setdefault(key, [])
        elif cur is not None and l.startswith(' ') and l.strip():
            i = re.sub(r'\s+', ' ', l.strip())
            cur.append(re.sub(r'\(.*\)', '', i) if i.startswith('j') else i)
    return funcs


asm = asm_funcs('output_get_O2.txt')
GET_O2 = asm['get'][:3]  # what follows `ret` is padding (a nop), never run
check('get: two instructions and ret', GET_O2, ['mov rax,QWORD PTR [rdi]', 'mov eax,DWORD PTR [rax+rsi*4]', 'ret'])
check('get: the rest is padding', [i.split()[0] for i in asm['get'][3:]], ['nop'])
GET_CHECKED_O2 = asm['get_checked']
check('get_checked: eight instructions, one check', (len(GET_CHECKED_O2), GET_CHECKED_O2[4:6]), (8, ['cmp rsi,rdx', 'jae <get_checked+0x17>']))
check('index 3 is twelve bytes along, index 5 twenty', (3 * 4, 5 * 4), (12, 20))

# ── S08: past the end ──
PINS = [4071, 9630, 2558]
line('PAST_CPP', 6, 'std::vector<int> pins{4071, 9630, 2558};')
line('PAST_CPP', 7, 'for (int i = 4; i < 9; ++i) {')
check('past', runs('RUN_PAST', './past'), [['scores[4] = 78', 'scores[5] = 0', 'scores[6] = 33', 'scores[7] = 0', 'scores[8] = 4071']])
MEMORY_STRIP = ([{'index': i, 'value': v, 'what': 'scores'} for i, v in enumerate(SCORES)]
                + [{'index': 5, 'value': 0, 'what': 'padding'}, {'index': 6, 'value': 33, 'what': 'notes'}, {'index': 7, 'value': 0, 'what': 'notes'}]
                + [{'index': 8 + i, 'value': v, 'what': 'pins'} for i, v in enumerate(PINS)])

# ── S10, S11 ──
check('empty', runs('RUN_EMPTY', './empty'), [['0', '18446744073709551615', 'true']])
check('empty: 0 - 1 as a 64-bit unsigned, twenty digits', (2**64 - 1, len(str(2**64 - 1))), (18446744073709551615, 20))
line('EMPTY_CPP', 7, 'std::println("{}", scores.size() - 1);')
check('average', runs('RUN_AVERAGE', './average'), [['77.8', '0']])
check('average: 389 / 5', sum(SCORES) / 5, 77.8)
line('AVERAGE_CPP', 4, 'double average(const std::vector<int>& scores) {')
line('AVERAGE_CPP', 5, 'if (scores.empty()) { return 0.0; }')
check('grid', runs('RUN_GRID', './grid'), [['row 1, column 2: 81', '  72  85  90', '  64  78  81']])
line('GRID_CPP', 7, 'std::println("row 1, column 2: {}", grid[1][2]);')

# ── S12, S13: growth ──
GROWTH = [[int(x) for x in re.findall(r'\d+', l)] for l in runs('RUN_GROWTH', './growth')[0]]
check('growth: doubles, eleven changes, up to 1,024', ([c for _, c in GROWTH], len(GROWTH)), ([2**k for k in range(11)], 11))
check('growth: each change comes one item after full', [s for s, _ in GROWTH], [1] + [2**k + 1 for k in range(10)])
check("growth: clang's library prints the same", runs('RUN_GROWTH_CLANG', './growth'), runs('RUN_GROWTH', './growth'))
check('reserve: one row', runs('RUN_RESERVE', './reserve'), [['size 1, capacity 1000']])
line('GROWTH_CPP', 8, 'v.push_back(i);')
line('RESERVE_CPP', 7, 'v.reserve(1000);')

# ── S14–S17: strings ──
check('text', runs('RUN_TEXT', './text'), [['6 letters', 'Vectors!', 'true']])
line('TEXT_CPP', 7, "word[0] = 'V';")
line('TEXT_CPP', 8, 'word += "s!";')
check('surprises', runs('RUN_SURPRISES', './surprises'), [['true', '5']])
CHAR_CODES = {'Z': ord('Z'), 'a': ord('a')}
check('Z is 90, a is 97', CHAR_CODES, {'Z': 90, 'a': 97})
CAFE_BYTES = [[c, len(c.encode('utf-8'))] for c in 'caf\u00e9']
check('café: five bytes, two for the last letter', [n for _, n in CAFE_BYTES], [1, 1, 1, 2])
check('split', runs('RUN_SPLIT', './split'), [['3', 'Ada', 'Lovelace', 'true']])
check('split: by hand', ('Ada Lovelace'.find(' '), 'Ada Lovelace'[:3], 'Ada Lovelace'[4:]), (3, 'Ada', 'Lovelace'))
line('SPLIT_CPP', 6, "std::size_t space = name.find(' ');")
check('view', runs('RUN_VIEW', './view'), [['Ada', 'Grace', '16 bytes']])
dang = outputs(ses['RUN_DANGLING'])
check('dangling: g++ -Wall -Wextra says nothing', dang[0], ['g++ -std=c++23 -Wall -Wextra -o dangling dangling.cpp', []])
check('dangling: garbage', (len(dang[1][1]), dang[1][1][0].startswith('Grace Brewster')), (1, False))
check('dangling: clang++ warns', has('RUN_DANGLING_CLANG', 'dangling.cpp:10:29: warning: object backing the pointer will be destroyed at the end of the full-expression [-Wdangling-gsl]'), True)
line('DANGLING_CPP', 10, 'std::string_view view = full_name();')
check('older', runs('RUN_OLDER', './older'), [['5', 'cat 4', '99 97 116 0']])
check('older: 20 / 4, and c a t as numbers', (5 * 4 // 4, [ord(c) for c in 'cat']), (5, [99, 97, 116]))

# ── S18–S20: problem time ──
check('reverse', runs('RUN_REVERSE', './reverse'), [['desserts']])
check('stressed: eight letters, four swaps', ('stressed'[::-1], len('stressed'), len('stressed') // 2), ('desserts', 8, 4))
line('REVERSE_CPP', 7, 'int right = static_cast<int>(s.size()) - 1;')
line('REVERSE_CPP', 9, 'std::swap(s[left], s[right]);')
check('palindrome', runs('RUN_PALINDROME', './palindrome'), [[PALINDROMES[0], 'true'], [PALINDROMES[1], 'true'], [PALINDROMES[2], 'false']])
line('PALINDROME_CPP', 13, 'if (!std::isalnum(a)) { ++left; continue; }')
line('PALINDROME_CPP', 15, 'if (std::tolower(a) != std::tolower(b)) {')
check('two sum', runs('RUN_TWO_SUM', './two_sum'), [['35 + 65', 'no pair']])
COSTS = [35, 20, 45, 65, 10]
line('TWO_SUM_CPP', 17, 'find_pair({35, 20, 45, 65, 10}, 100);')


def two_sum_steps(total):
    """Every pair the loops try, in order, until one adds up."""
    steps = []
    for i in range(len(COSTS)):
        for j in range(i + 1, len(COSTS)):
            steps.append({'i': i, 'j': j, 'sum': COSTS[i] + COSTS[j]})
            if COSTS[i] + COSTS[j] == total:
                return steps
    return steps


TWO_SUM_STEPS = two_sum_steps(100)
check('two sum: 55, 80, 100', [s['sum'] for s in TWO_SUM_STEPS], [55, 80, 100])
check('two sum: no pair makes 50 (all ten tried)', (len(two_sum_steps(50)), 50 in [s['sum'] for s in two_sum_steps(50)]), (10, False))
check('int index: g++ warns', has('RUN_INT_INDEX', 'warning: comparison of integer expressions of different signedness'), True)

# ── S22: the answer ──
moved = {k: int(runs(k, c)[0][0].split()[0]) for k, c in (('RUN_MOVES', './moves'), ('RUN_MOVES_BY_ONE', './moves_by_one'))}
check('moves', moved, {'RUN_MOVES': 1023, 'RUN_MOVES_BY_ONE': 499500})


def push_costs(n, grow):
    """How many items each push_back moves: all of them when the block is full, otherwise none."""
    cap, res = 0, []
    for size in range(n):
        full = size == cap
        res.append(size if full else 0)
        if full:
            cap = grow(cap)
    return res


GROW = {'doubling': lambda c: max(1, 2 * c), 'byOne': lambda c: c + 1}
check('push costs add up to the saved counts', {k: sum(push_costs(1000, g)) for k, g in GROW.items()}, {'doubling': 1023, 'byOne': 499500})
PUSH_COSTS = {k: push_costs(64, g) for k, g in GROW.items()}

# ── The Short ──
check('short six: no warning with -Wall', outputs(ses['RUN_SHORT_SIX']), [['g++ -std=c++23 -Wall -O2 -o go six.cpp', []], ['./go', ['sixth: 0']]])
check('short safe', outputs(ses['RUN_SHORT_SAFE']), [['g++ -std=c++23 -Wall -O2 -o go safe.cpp', []], ['./go', OUT_OF_RANGE]])
line('SIX_CPP', 8, 'scores[5]);')
line('SAFE_CPP', 8, 'scores.at(5));')
for k in ('SIX_CPP', 'SAFE_CPP'):
    check(f'{k} fits the Short (40 characters, 12 lines)', (max(map(len, src[k])) <= 40, len(src[k]) <= 12), (True, True))
for k in SOURCES:
    check(f'{k} fits the code card (60 characters)', max(map(len, src[k])) <= 60, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp07-arrays-vectors-and-strings/code/make_cpp07_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (f, t) in SESSIONS.items():
    note = ' Rows with `input` were typed at the keyboard from that column on.' if t else ''
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).{note}'))
parts += [
    ts('SCORES', SCORES, 'The five scores of sixth, scores, curve, past and at: the tile row.'),
    ts('ASSERTION_ROW', ASSERTION_ROW, "g++'s assertion message in output_sixth_O0.txt, whole: one long row (S01)."),
    ts('ASSERTION_END', ASSERTION_END, 'The end of ASSERTION_ROW, the part to light (S01).'),
    ts('BOUNDS_TABLE', BOUNDS_TABLE, 'What each build does with scores[5] and scores.at(5) (output_sixth_O0 / _O2 / _clang.txt, output_at.txt, output_at_other_builds.txt).'),
    ts('GET_O2', GET_O2, '`v[i]` at -O2 with g++ (output_get_O2.txt): load the start, read start + 4 * index, return. The padding after `ret` is left out.'),
    ts('GET_CHECKED_O2', GET_CHECKED_O2, '`v.at(i)` at -O2 with g++ (output_get_O2.txt): the same read after a cmp and a jae. The jump target is shortened to <get_checked+0x17> (the part that reports the error, left out).'),
    ts('MEMORY_STRIP', MEMORY_STRIP, 'S08: eleven ints of memory from the start of `scores`. Values 4-8 are printed by past.cpp (output_past.txt); 0-3 are the scores, and 9 and 10 the rest of `pins` (past.cpp line 6), which the program does not print.'),
    ts('GROWTH', GROWTH, "growth.cpp's rows as [size, capacity] (output_growth.txt)."),
    ts('CHAR_CODES', CHAR_CODES, "S14: the characters' codes."),
    ts('CAFE_BYTES', CAFE_BYTES, 'S14: the letters of café and their UTF-8 bytes (5 in all, as surprises.cpp prints).'),
    ts('COSTS', COSTS, "S20: two_sum.cpp's costs (lines 17 and 18)."),
    ts('TWO_SUM_STEPS', TWO_SUM_STEPS, 'S20: the pairs two_sum.cpp tries for a total of 100, in order.'),
    ts('MOVED', {'doubling': moved['RUN_MOVES'], 'byOne': moved['RUN_MOVES_BY_ONE']}, 'S22: items moved during 1,000 push_backs (output_moves.txt, output_moves_by_one.txt).'),
    ts('PUSH_COSTS', PUSH_COSTS, 'S22: items moved by each of the first 64 push_backs, from the two rules (over 1,000 pushes they add up to MOVED).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
