#!/usr/bin/env python3
"""CPP25: turn this folder's sources and saved runs into remotion/src/episodes/cpp25/cpp25Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp25_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp25' / 'cpp25Data.ts'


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
    'TWO_STRINGS_CPP': 'two_strings.cpp',
    'TAKE_CPP': 'take.cpp',
    'ARCHIVE_LABEL_CPP': 'archive_label.cpp',
    'ARCHIVE_CPP': 'archive.cpp',
    'ARCHIVE_FORGOT_CPP': 'archive_forgot.cpp',
    'SCORES_CPP': 'scores.cpp',
    'SCORES_VECTOR_CPP': 'scores_vector.cpp',
    'SAME_BLOCK_CPP': 'same_block.cpp',
    'NOISY_CPP': 'noisy.cpp',
    'GROW_MAYBE_CPP': 'grow_maybe.cpp',
    'GROW_CPP': 'grow.cpp',
    'WINNER_CPP': 'winner.cpp',
    'WINNER_MOVED_CPP': 'winner_moved.cpp',
    'TEAM_EMPTY_CPP': 'team_empty.cpp',
    'TEAM_CPP': 'team.cpp',
    'MACHINE_CPP': 'machine.cpp',
    'OLDER_CPP': 'older.cpp',
    'NEWER_CPP': 'newer.cpp',
    'SPEED_COPY_CPP': 'speed/copy.cpp',
    'SPEED_MOVE_CPP': 'speed/move.cpp',
    'MILLION_CPP': 'speed/million.cpp',
    'MILLION_MAYBE_CPP': 'speed/million_maybe.cpp',
    'BOARD_CPP': 'quiz/board.cpp',
    'BOARD_MOVES_CPP': 'quiz/board_moves.cpp',
    'BOARD_STRING_CPP': 'quiz/board_string.cpp',
    'CALLS_CPP': 'quiz/calls.cpp',
    'STRINGS_CPP': 'short/strings.cpp',
}

SESSIONS = {
    'RUN_TWO_STRINGS': 'output_two_strings.txt',
    'RUN_TWO_STRINGS_CLANG': 'output_two_strings_clang.txt',
    'RUN_TWO_STRINGS_TIDY': 'output_two_strings_tidy.txt',
    'RUN_TAKE': 'output_take.txt',
    'RUN_ARCHIVE_LABEL': 'output_archive_label.txt',
    'RUN_ARCHIVE': 'output_archive.txt',
    'RUN_ARCHIVE_ASAN': 'output_archive_asan.txt',
    'RUN_ARCHIVE_FORGOT': 'output_archive_forgot.txt',
    'RUN_ARCHIVE_FORGOT_O2': 'output_archive_forgot_O2.txt',
    'RUN_ARCHIVE_FORGOT_ASAN': 'output_archive_forgot_asan.txt',
    'RUN_SCORES': 'output_scores.txt',
    'RUN_SCORES_ASAN': 'output_scores_asan.txt',
    'RUN_SCORES_VECTOR': 'output_scores_vector.txt',
    'RUN_SCORES_VECTOR_ASAN': 'output_scores_vector_asan.txt',
    'RUN_SAME_BLOCK': 'output_same_block.txt',
    'RUN_NOISY': 'output_noisy.txt',
    'RUN_GROW_MAYBE': 'output_grow_maybe.txt',
    'RUN_GROW_MAYBE_CLANG': 'output_grow_maybe_clang.txt',
    'RUN_GROW': 'output_grow.txt',
    'RUN_GROW_CLANG': 'output_grow_clang.txt',
    'RUN_WINNER': 'output_winner.txt',
    'RUN_WINNER_MOVED': 'output_winner_moved.txt',
    'RUN_TEAM_EMPTY': 'output_team_empty.txt',
    'RUN_TEAM': 'output_team.txt',
    'RUN_MACHINE': 'output_machine.txt',
    'RUN_UNIQUE_PTR': 'output_unique_ptr.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_NEWER': 'output_newer.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_BOARD': 'output_board.txt',
    'RUN_BOARD_MOVES': 'output_board_moves.txt',
    'RUN_BOARD_MOVES_ASAN': 'output_board_moves_asan.txt',
    'RUN_BOARD_STRING': 'output_board_string.txt',
    'RUN_CALLS': 'output_calls.txt',
    'RUN_CALLS_CLANG': 'output_calls_clang.txt',
    'RUN_SHORT_STRINGS': 'output_short_strings.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(v) for k, v in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


def row(key, text):
    """The one row of a session that contains `text`, whole."""
    found = [r['text'] for r in ses[key] if text in r['text']]
    check(f'{key}: exactly one row with {text!r}', len(found), 1)
    return found[0]


def quiet(key):
    """The first command of a session was built with -Wall -Wextra, and printed nothing."""
    cmd, out = outputs(ses[key])[0]
    check(f'{key}: no warnings', ('-Wall -Wextra' in cmd, out), (True, []))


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


def cut(key, first, last, starts):
    """Lines `first` to `last` of a source, with their real numbers. `starts` is how line `first` begins."""
    part = src[key][first - 1:last]
    check(f'{SOURCES[key]} line {first}', part[0].strip().startswith(starts), True)
    check(f'{SOURCES[key]} line {last}: not empty', bool(part[-1]), True)
    return {'file': SOURCES[key].split('/')[-1], 'startLine': first, 'lines': part}


def at(key, *numbers):
    """Lines of a source by number, without their indentation."""
    return [src[key][n - 1].strip() for n in numbers]


def has(key, *parts):
    """The file `key` contains each of the parts, word for word."""
    text = '\n'.join(src[key])
    for p in parts:
        check(f'{key}: the same {p[0].strip()!r}', '\n'.join(p) in text, True)


def main(ls):
    return ls[ls.index('int main() {'):]


def block(ls, first):
    """A class, from its first line to its `};`."""
    i = ls.index(first)
    return ls[i:ls.index('};', i) + 1]


def clean(key, command):
    """A sanitizer run without a report."""
    check(f'{key}: no report', [l for l in runs(key, command)[0] if 'ERROR' in l or 'leak' in l or 'runtime error' in l], [])
    check(f'{key}: built with the sanitizer', '-fsanitize=address' in ses[key][0]['text'], True)
    return runs(key, command)[0]


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
check('STRINGS_CPP: fits the Short card', (max(len(l) for l in src['STRINGS_CPP']) <= 40, len(src['STRINGS_CPP']) <= 12), (True, True))

# ── the class is CPP24's, with two functions more ──
CPP24 = '../../cpp24-copying-and-the-rule-of-three/code/'
OLD = block(lines(CPP24 + 'scores.hpp'), 'class Scores {')
FINAL = block(src['SCORES_CPP'], 'class Scores {')
check('scores.hpp: the same class', block(lines('scores.hpp'), 'class Scores {'), FINAL)
MOVES = FINAL[19:32]
check('scores.cpp: the two moves', (MOVES[0].strip(), MOVES[6].strip(), MOVES[-1]),
      ('Scores(Scores&& other) noexcept', 'Scores& operator=(Scores&& other) noexcept {', ''))
check("scores.cpp: CPP24's class, and the two moves", FINAL[:19] + FINAL[32:], OLD)
check("archive_label.cpp: exactly CPP24's class", '\n'.join(OLD) in '\n'.join(src['ARCHIVE_LABEL_CPP']), True)
A = block(src['ARCHIVE_CPP'], 'class Scores {')
check('archive.cpp: the final class, without noexcept and without the move assignment', A,
      [l.replace(' noexcept', '') for l in FINAL[:25]] + FINAL[32:])
F = block(src['ARCHIVE_FORGOT_CPP'], 'class Scores {')
check('archive_forgot.cpp: only the two lines are missing', '\n'.join(F).replace('data_{other.data_} {}', 'data_{other.data_} {\n        other.size_ = 0;\n        other.data_ = nullptr;\n    }'),
      '\n'.join(A))
for k in ('ARCHIVE_LABEL_CPP', 'ARCHIVE_FORGOT_CPP'):
    check(f'{k}: the same main', main(src[k]), main(src['ARCHIVE_CPP']))
check('scores_vector.cpp: the same main', main(src['SCORES_VECTOR_CPP']), main(src['SCORES_CPP']))
check('the five functions: twenty-eight lines', (at('SCORES_CPP', 9, 36), 36 - 9 + 1), (['Scores(const Scores& other)', '~Scores() { delete[] data_; }'], 28))

# ── the talking type is CPP24's, with a move constructor ──
TYPE = block(src['NOISY_CPP'], 'struct Noisy {')
check('noisy.cpp: the new constructor', TYPE[9:13],
      ['    Noisy(Noisy&& other) noexcept', '        : name{std::move(other.name)} {', '        std::println("{}: moved", name);', '    }'])
check("noisy.cpp: CPP24's type, and four lines more", TYPE[:9] + TYPE[13:], block(lines(CPP24 + 'noisy.cpp'), 'struct Noisy {'))
for k in ('GROW_CPP', 'WINNER_CPP', 'WINNER_MOVED_CPP', 'TEAM_EMPTY_CPP', 'TEAM_CPP', 'CALLS_CPP'):
    has(k, TYPE)
check('grow_maybe.cpp: only noexcept is missing', [(a.strip(), b.strip()) for a, b in zip(src['GROW_MAYBE_CPP'], src['GROW_CPP']) if a != b],
      [('Noisy(Noisy&& other)', 'Noisy(Noisy&& other) noexcept')])
check("grow.cpp: CPP24's main", main(src['GROW_CPP']), main(lines(CPP24 + 'quiz/pushes.cpp')))

# ── S01, S09: two strings ──
for key in ('RUN_TWO_STRINGS', 'RUN_TWO_STRINGS_CLANG'):
    quiet(key)
    check(f'{key}: one empty, one not', runs(key, './two_strings'), [["ada: ''", "ben: 'Ben has eighty points'"]])
check('two_strings.cpp: the lines the script names', at('TWO_STRINGS_CPP', 6, 7, 9, 10),
      ['std::string ada = "Ada has ninety-five points";', 'const std::string ben = "Ben has eighty points";',
       'std::string first = std::move(ada);', 'std::string second = std::move(ben);'])
TIDY_ROW = check('clang-tidy does say something', row('RUN_TWO_STRINGS_TIDY', 'warning:'),
                 "/cpp25/two_strings.cpp:10:26: warning: std::move of the const variable 'ben' has no effect; "
                 'remove std::move() or make the variable non-const [performance-move-const-arg]')

# ── S05, S09: who may take ──
quiet('RUN_TAKE')
check('take', runs('RUN_TAKE', './take'), [['I only look', 'I may take it', 'I may take it', 'I only look']])
check('take.cpp: the lines the script names', at('TAKE_CPP', 5, 6, 8, 9, 14, 16, 17, 18, 19),
      ['void take(const std::string&) {', 'std::println("I only look");', 'void take(std::string&&) {', 'std::println("I may take it");',
       'const std::string ben = "Ben";', 'take(ada);', 'take(std::string{"Cleo"});', 'take(std::move(ada));', 'take(std::move(ben));'])

# ── S06 to S08: the archive ──
for key in ('RUN_ARCHIVE_LABEL', 'RUN_ARCHIVE', 'RUN_ARCHIVE_FORGOT'):
    quiet(key)
check('archive, only the sticker: copied', runs('RUN_ARCHIVE_LABEL', './archive'), [['archive: 95', 'scores: 3 left']])
check('archive, moved', runs('RUN_ARCHIVE', './archive'), [['archive: 95', 'scores: 0 left']])
check('archive: the sanitizer is happy', clean('RUN_ARCHIVE_ASAN', './archive'), ['archive: 95', 'scores: 0 left'])
CRASHED = ['free(): double free detected in tcache 2', 'Aborted (core dumped)']
check('archive, two lines forgotten', runs('RUN_ARCHIVE_FORGOT', './archive'), [['archive: 95', 'scores: 3 left'] + CRASHED])
check('archive, two lines forgotten, -O2: no crash', runs('RUN_ARCHIVE_FORGOT_O2', './archive'), [['archive: 95', 'scores: 3 left']])
check('archive.cpp: the lines the script names', at('ARCHIVE_CPP', 23, 24, 25, 26, 43),
      ['Scores(Scores&& other)', ': size_{other.size_}, data_{other.data_} {', 'other.size_ = 0;', 'other.data_ = nullptr;', 'Scores archive = std::move(scores);'])
check('archive_label.cpp: the line the script names', at('ARCHIVE_LABEL_CPP', 37), ['Scores archive = std::move(scores);'])
FORGOT_ASAN_SHORT = trim('RUN_ARCHIVE_FORGOT_ASAN', [
    '$ g++ -std=c++23 -g -fsanitize=address', '$ ./archive', 'archive: 95', 'scores: 3 left', 'attempting double-free',
    'in Scores::~Scores() /cpp25/archive_forgot.cpp:26', 'in main /cpp25/archive_forgot.cpp:43', 'freed by thread T0 here:',
    'in Scores::~Scores() /cpp25/archive_forgot.cpp:26', 'in main /cpp25/archive_forgot.cpp:43', 'previously allocated by thread T0 here:',
    'in Scores::Scores(int) /cpp25/archive_forgot.cpp:7', 'in main /cpp25/archive_forgot.cpp:38'])

# ── S10, S15: all five, and none ──
for key in ('RUN_SCORES', 'RUN_SCORES_VECTOR'):
    quiet(key)
    check(key, runs(key, './scores'), [['archive: 95', 'scores: 0 left', 'next quiz: 5 players']])
    check(f'{key}: the sanitizer is happy', clean(f'{key}_ASAN', './scores'), ['archive: 95', 'scores: 0 left', 'next quiz: 5 players'])
check('scores.cpp: the lines the script names', at('SCORES_CPP', 29, 30, 31, 32, 34, 54, 55),
      ['Scores& operator=(Scores&& other) noexcept {', 'Scores taken = std::move(other);', 'std::swap(size_, taken.size_);', 'std::swap(data_, taken.data_);',
       '}', 'scores = Scores{5};', 'std::println("next quiz: {} players", scores.size());'])
check('scores_vector.cpp: the line the script names', at('SCORES_VECTOR_CPP', 16), ['std::vector<int> data_;'])
quiet('RUN_SAME_BLOCK')
SAME = [re.fullmatch(r'(before|after): +(0x[0-9a-f]+)', l).groups() for l in runs('RUN_SAME_BLOCK', './same_block')[0]]
check('the same block', ([w for w, _ in SAME], len({a for _, a in SAME})), (['before', 'after'], 1))
BLOCK = SAME[0][1]
UNIQUE_PTR = [r['text'].strip() for r in ses['RUN_UNIQUE_PTR'][1:]]
check('unique_ptr: no copy, but a move', UNIQUE_PTR, ['unique_ptr(const unique_ptr&) = delete;', 'unique_ptr(unique_ptr&&) = default;'])


# ── S11, S13, S14, S20: who says what ──
def said(key, command):
    """The rows that say `copied` or `moved`, in order."""
    return [l for l in runs(key, command)[0] if l.endswith((': copied', ': moved'))]


for key in ('RUN_NOISY', 'RUN_GROW_MAYBE', 'RUN_GROW', 'RUN_WINNER', 'RUN_TEAM_EMPTY', 'RUN_TEAM', 'RUN_CALLS'):
    quiet(key)
check('noisy', runs('RUN_NOISY', './noisy'), [['Ada: hello', 'Ada: moved', 'main is done', 'Ada: goodbye', ': goodbye']])
SAID = {
    'growMaybe': check('grow, without noexcept: three copies', said('RUN_GROW_MAYBE', './grow_maybe'), ['Ada: copied', 'Ben: copied', 'Ada: copied']),
    'grow': check('grow, with noexcept: the third one moves', said('RUN_GROW', './grow'), ['Ada: copied', 'Ben: copied', 'Ada: moved']),
    'winner': check('winner: built in place', said('RUN_WINNER', './winner'), []),
    'winnerMoved': check('winner, with std::move: a move', said('RUN_WINNER_MOVED', './winner_moved'), ['Ada: moved']),
    'teamEmpty': check('team, with an empty destructor', said('RUN_TEAM_EMPTY', './team_empty'), ['Ada: copied']),
    'team': check('team', said('RUN_TEAM', './team'), ['Ada: moved']),
    'calls': check('six lines: two of them move', said('RUN_CALLS', './calls'), ['Ada: copied', 'Ada: moved', 'Ben: copied', 'Dan: moved']),
}
check('the same with clang++', [said(f'{k}_CLANG', c) for k, c in (('RUN_GROW_MAYBE', './grow_maybe'), ('RUN_GROW', './grow'), ('RUN_CALLS', './calls'))],
      [SAID['growMaybe'], SAID['grow'], SAID['calls']])
G = runs('RUN_GROW', './grow')[0]
check('grow: the old Ada, right after her move, has no name', G[G.index('Ada: moved') + 1], ': goodbye')
check('winner: one hello, one goodbye', runs('RUN_WINNER', './winner'), [['Ada: hello', 'main is done', 'Ada: goodbye']])
check('winner, with std::move: one goodbye more', runs('RUN_WINNER_MOVED', './winner_moved'), [['Ada: hello', 'Ada: moved', ': goodbye', 'main is done', 'Ada: goodbye']])
check('winner_moved.cpp: one line is different', [(i + 1, b.strip()) for i, (a, b) in enumerate(zip(src['WINNER_CPP'], src['WINNER_MOVED_CPP'])) if a != b],
      [(23, 'return std::move(ada);')])
PESSIMIZING_ROW = check('winner, with std::move: the warning', row('RUN_WINNER_MOVED', 'warning:'),
                        'winner_moved.cpp:23:21: warning: moving a local object in a return statement prevents copy elision [-Wpessimizing-move]')
check('team_empty.cpp: one line more', (at('TEAM_EMPTY_CPP', 22, 23, 28), src['TEAM_EMPTY_CPP'][:22] + src['TEAM_EMPTY_CPP'][23:]),
      (['Noisy captain{"Ada"};', '~Team() {}', 'Team next = std::move(team);'], src['TEAM_CPP']))
check('calls.cpp: the six lines', at('CALLS_CPP', 22, 25, 26, 29, 30, 31, 32, 33, 34),
      ['Noisy make(const std::string& who) { return Noisy{who}; }', 'Noisy ada{"Ada"};', 'const Noisy ben{"Ben"};', 'Noisy one = ada;', 'Noisy two = std::move(ada);',
       'Noisy three = std::move(ben);', 'Noisy four = make("Cleo");', 'team.push_back(make("Dan"));', 'Noisy&& six = std::move(two);'])
check('calls: what main prints before it ends', runs('RUN_CALLS', './calls')[0][:10],
      ['Ada: hello', 'Ben: hello', 'Ada: copied', 'Ada: moved', 'Ben: copied', 'Cleo: hello', 'Dan: hello', 'Dan: moved', ': goodbye', 'six: Ada'])

# ── S03, S07, S12: how long, and how many copies ──
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, ms = l.split()
    speed_runs.setdefault(name, []).append(float(ms))
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'copy': 5, 'move': 5, 'million_maybe': 5, 'million': 5})
SPEED = {'copy': statistics.median(speed_runs['copy']), 'move': statistics.median(speed_runs['move']),
         'millionMaybe': statistics.median(speed_runs['million_maybe']), 'million': statistics.median(speed_runs['million'])}
check('a copy: around seventeen milliseconds', 16 <= SPEED['copy'] < 18, True)
check('a move: less than a thousandth of a millisecond, in every run', max(speed_runs['move']) < 0.001, True)
check('one push_back: several times faster with noexcept', SPEED['millionMaybe'] / SPEED['million'] >= 3, True)
MILLION_COPIES = {'maybe': int(runs('RUN_SPEED', './million_maybe')[0][0].split()[0]), 'noexcept': int(runs('RUN_SPEED', './million')[0][0].split()[0])}
check('one push_back: a million copies, or none', MILLION_COPIES, {'maybe': 1_000_000, 'noexcept': 0})
check('copy.cpp and move.cpp add up the same', [runs('RUN_SPEED', f'./{p}')[0][0] for p in ('copy', 'move')], ['total: 950'] * 2)
check('ten million scores', at('SPEED_COPY_CPP', 10), ["Scores scores{10'000'000};"])
for a, b, n in (('SPEED_COPY_CPP', 'SPEED_MOVE_CPP', 14), ('MILLION_CPP', 'MILLION_MAYBE_CPP', 16)):
    check(f'{a}, {b}: they differ in one line', [i + 1 for i, (x, y) in enumerate(zip(src[a], src[b])) if x != y], [n])
check('million.cpp: the lines the script names', at('MILLION_CPP', 16, 21, 24),
      ['Player(Player&& other) noexcept', "std::vector<Player> players(1'000'000);", 'players.push_back(Player{});'])


def one_run(command):
    """One program of RUN_SPEED without its time (the bars show the median): the command, its first row, and a `…` row."""
    rows = ses['RUN_SPEED']
    i = rows.index({'kind': 'cmd', 'text': command})
    return rows[i:i + 2] + [{'kind': 'out', 'text': '…'}]


# ── S06, S16: machine code ──
ASM = {}
for l in ses['RUN_MACHINE'][2:]:
    m = re.fullmatch(r'<(\w+)\(.*\)>:', l['text'])
    if m:
        name = m.group(1)
    elif l['text'].strip():
        ASM.setdefault(name, []).append(re.sub(r'\s+', ' ', l['text'].strip()))


def body(name):
    """A function up to its ret (what follows is padding)."""
    return ASM[name][:ASM[name].index('ret') + 1]


SAY_MOVE_ASM = check('say_move: two rows', body('say_move'), ['mov rax,rdi', 'ret'])
SAY_NOTHING_ASM = check('say_nothing: the same two rows', body('say_nothing'), SAY_MOVE_ASM)
MOVE_SCORES_ASM = check('move_scores: eight rows, no call and no jump', body('move_scores'),
                        ['mov edx,DWORD PTR [rsi]', 'mov rax,rdi', 'mov DWORD PTR [rsi],0x0', 'mov DWORD PTR [rdi],edx', 'mov rdx,QWORD PTR [rsi+0x8]',
                         'mov QWORD PTR [rsi+0x8],0x0', 'mov QWORD PTR [rdi+0x8],rdx', 'ret'])
COPY_ASM = ASM['copy_scores']
call = next(i for i, l in enumerate(COPY_ASM) if l.startswith('call'))
jump = next(i for i, l in enumerate(COPY_ASM) if l.startswith('jne'))
COPY_SCORES_SHORT = ['…', COPY_ASM[call], '…'] + COPY_ASM[jump - 4:jump + 1] + ['…']
check('copy_scores: a new, then a loop', [l.split()[0] for l in COPY_SCORES_SHORT], ['…', 'call', '…', 'mov', 'mov', 'add', 'cmp', 'jne', '…'])
check('copy_scores: it calls new[]', COPY_ASM[call], 'call <operator new[](unsigned long)@plt>')

# ── S17: in older code ──
for key, cmd in (('RUN_OLDER', './older'), ('RUN_NEWER', './newer')):
    quiet(key)
    check(key, runs(key, cmd), [['archive: 2 scores', 'scores: 0 left']])
check('older.cpp, newer.cpp: the lines the script names', at('OLDER_CPP', 4, 10, 11, 13, 14) + at('NEWER_CPP', 9, 13, 15),
      ['void read_scores(std::vector<int>& out) {', 'std::vector<int> scores;', 'read_scores(scores);', 'std::vector<int> archive;', 'archive.swap(scores);',
       'return scores;', 'std::vector<int> scores = read_scores();', 'std::vector<int> archive = std::move(scores);'])

# ── S18, S19: the board ──
for key in ('RUN_BOARD', 'RUN_BOARD_MOVES', 'RUN_BOARD_STRING'):
    quiet(key)
NINE, X = 'nine cells copied', '....X....'
check('board: copied twice', runs('RUN_BOARD', './board'), [[NINE, NINE, X]])
check('board, with moves: copied once', (runs('RUN_BOARD_MOVES', './board'), clean('RUN_BOARD_MOVES_ASAN', './board')), ([[NINE, X]], [NINE, X]))
check('board, with a string', runs('RUN_BOARD_STRING', './board'), [[X]])
for k in ('BOARD_MOVES_CPP', 'BOARD_STRING_CPP'):
    check(f'{k}: the same main', main(src[k]), main(src['BOARD_CPP']))
BOARD = block(src['BOARD_CPP'], 'class Board {')
check("board.cpp: CPP24's class, and one line more", [l for l in BOARD if l.strip() != 'std::println("nine cells copied");'],
      block(lines(CPP24 + 'quiz/board_fixed.cpp'), 'class Board {'))
WITH_MOVES = block(src['BOARD_MOVES_CPP'], 'class Board {')
check('board_moves.cpp: the same class, and the two moves', (WITH_MOVES[:19] + WITH_MOVES[29:], len(WITH_MOVES) - len(BOARD)), (BOARD, 10))
check('board.cpp: the lines the script names', at('BOARD_CPP', 15, 37, 38, 39),
      ['std::println("nine cells copied");', 'Board next = board;', "next.play(4, 'X');", 'board = std::move(next);'])
check('board_moves.cpp: the lines the script names', at('BOARD_MOVES_CPP', 24, 25, 28, 29, 30),
      ['Board(Board&& other) noexcept : cells_{other.cells_} {', 'other.cells_ = nullptr;', 'Board& operator=(Board&& other) noexcept {',
       'Board taken = std::move(other);', 'std::swap(cells_, taken.cells_);'])

# ── the Short ──
check('short: no warnings', outputs(ses['RUN_SHORT_STRINGS'])[0], ['g++ -std=c++23 -Wall -o strings strings.cpp', []])
check('short: one empty, one not', runs('RUN_SHORT_STRINGS', './strings'), [["a: ''", "b: 'Ada has 95 points'"]])
check('short: the lines the script names', at('STRINGS_CPP', 6, 7, 8, 9),
      ['std::string a = "Ada has 95 points";', 'const std::string b = a;', 'std::string x = std::move(a);', 'std::string y = std::move(b);'])
# GCC's string keeps up to 15 characters inside itself, Clang's 22 (64-bit). The pictures show a locker, so the texts are longer.
check('the texts live in a block of their own (GCC)', [len(s) > 15 for s in ('Ada has 95 points', 'Ada has ninety-five points', 'Ben has eighty points')], [True] * 3)

# ── the windows into the files ──
CUTS = {
    'TWO_STRINGS_LINES': (cut('TWO_STRINGS_CPP', 6, 10, 'std::string ada'), 'S09.'),
    'ARCHIVE_COPY_LINE': (cut('SPEED_COPY_CPP', 14, 14, 'Scores archive = scores;'), 'S03.'),
    'TAKE_FUNCTIONS': (cut('TAKE_CPP', 5, 10, 'void take(const std::string&)'), 'S05, S09.'),
    'TAKE_CALLS': (cut('TAKE_CPP', 16, 19, 'take(ada);'), 'S05 (lines 16 and 17), S09 (lines 18 and 19).'),
    'SAY_MOVE': (cut('MACHINE_CPP', 3, 5, 'Scores&& say_move('), 'S06.'),
    'SAY_NOTHING': (cut('MACHINE_CPP', 6, 8, 'Scores& say_nothing('), 'S06.'),
    'ARCHIVE_LABEL_MAIN': (cut('ARCHIVE_LABEL_CPP', 34, 40, 'int main() {'), 'S06.'),
    'MOVE_CTOR': (cut('ARCHIVE_CPP', 23, 27, 'Scores(Scores&& other)'), 'S07.'),
    'ARCHIVE_MAIN': (cut('ARCHIVE_CPP', 40, 46, 'int main() {'), 'S07.'),
    'FORGOT_CTOR': (cut('ARCHIVE_FORGOT_CPP', 23, 24, 'Scores(Scores&& other)'), 'S08.'),
    'NEXT_LINES': (cut('SCORES_CPP', 54, 55, 'scores = Scores{5};'), 'S10.'),
    'MOVE_ASSIGN': (cut('SCORES_CPP', 29, 34, 'Scores& operator=(Scores&& other)'), 'S10, S12.'),
    'SCORES_MOVE_CTOR': (cut('SCORES_CPP', 23, 27, 'Scores(Scores&& other) noexcept'), 'S12: with noexcept.'),
    'NOISY_MOVE_MAYBE': (cut('GROW_MAYBE_CPP', 15, 18, 'Noisy(Noisy&& other)'), 'S11: without the promise.'),
    'NOISY_MOVE': (cut('GROW_CPP', 15, 18, 'Noisy(Noisy&& other) noexcept'), 'S11.'),
    'GROW_MAIN': (cut('GROW_CPP', 22, 29, 'int main() {'), 'S11.'),
    'MILLION_MAIN': (cut('MILLION_CPP', 20, 29, 'int main() {'), 'S12.'),
    'WINNER_PART': (cut('WINNER_CPP', 21, 29, 'Noisy make_winner() {'), 'S13.'),
    'WINNER_MOVED_LINE': (cut('WINNER_MOVED_CPP', 23, 23, 'return std::move(ada);'), 'S13.'),
    'TEAM_EMPTY_PART': (cut('TEAM_EMPTY_CPP', 21, 30, 'struct Team {'), 'S14.'),
    'TEAM_PART': (cut('TEAM_CPP', 21, 29, 'struct Team {'), 'S14: without the empty destructor.'),
    'SCORES_FIVE': (cut('SCORES_CPP', 9, 36, 'Scores(const Scores& other)'), 'S15: all five functions.'),
    'VECTOR_CLASS': (cut('SCORES_VECTOR_CPP', 5, 17, 'class Scores {'), 'S15.'),
    'MOVE_SCORES': (cut('MACHINE_CPP', 10, 12, 'Scores move_scores('), 'S16.'),
    'NEWER_PART': (cut('NEWER_CPP', 5, 18, 'std::vector<int> read_scores() {'), 'S17.'),
    'BOARD_MAIN': (cut('BOARD_CPP', 35, 41, 'int main() {'), 'S18.'),
    'BOARD_COPY_CTOR': (cut('BOARD_CPP', 11, 16, 'Board(const Board& other)'), 'S18.'),
    'BOARD_MOVE_CTOR': (cut('BOARD_MOVES_CPP', 24, 26, 'Board(Board&& other) noexcept'), 'S19.'),
    'BOARD_MOVE_ASSIGN': (cut('BOARD_MOVES_CPP', 28, 32, 'Board& operator=(Board&& other)'), 'S19.'),
    'BOARD_STRING_CLASS': (cut('BOARD_STRING_CPP', 5, 12, 'class Board {'), 'S19: the short way.'),
    'CALLS_SIX': (cut('CALLS_CPP', 22, 37, 'Noisy make('), 'S20.'),
}

# ── nothing left over from a colored terminal ──
for p in HERE.glob('output_*.txt'):
    check(f'{p.name}: no color codes', '\x1b' in p.read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp25-move-semantics/code/make_cpp25_data.py from the saved runs in that\n'
    '// folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (value, comment) in CUTS.items():
    n = len(value['lines'])
    where = f'Line {value["startLine"]}' if n == 1 else f'Lines {value["startLine"]} to {value["startLine"] + n - 1}'
    parts.append(ts(k, value, f'{comment} {where} of {value["file"]}.'))
for k, v in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
parts += [
    ts('TIDY_ROW', TIDY_ROW, 'S09, for the label: clang-tidy\'s warning, whole (output_two_strings_tidy.txt). The compilers say nothing.'),
    ts('FORGOT_ASAN_SHORT', FORGOT_ASAN_SHORT, f'Not in a scene (spare for S08): RUN_ARCHIVE_FORGOT_ASAN, trimmed: {note}.'),
    ts('PESSIMIZING_ROW', PESSIMIZING_ROW, 'S13: the warning, whole (g++ -Wall). Long: soft-wrap it, never cut it.'),
    ts('SAID', SAID, 'S11, S13, S14, S20: every row with `copied` or `moved`, in order, in each program.'),
    ts('BLOCK', BLOCK, 'S15: the address in output_same_block.txt, before and after the move. It changes with every rerun of run.sh.'),
    ts('UNIQUE_PTR_LINES', UNIQUE_PTR, 'S15: two lines of GCC\'s own unique_ptr (output_unique_ptr.txt), without their indentation.'),
    ts('SPEED', SPEED, 'S03, S07, S12: median of five timed runs each of speed/*.cpp, in milliseconds (output_speed_runs.txt; g++ -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in milliseconds (output_speed_runs.txt).'),
    ts('MILLION_COPIES', MILLION_COPIES, 'S12: how many copies the one push_back makes. This number doesn\'t depend on the machine.'),
    ts('RUN_MILLION_MAYBE', one_run('./million_maybe'), 'S12: without noexcept. One run from RUN_SPEED; … stands for its time (the bars show the median).'),
    ts('RUN_MILLION', one_run('./million'), 'S12: with noexcept. One run from RUN_SPEED; … stands for its time (the bars show the median).'),
    ts('SAY_MOVE_ASM', SAY_MOVE_ASM, 'S06: say_move, g++ -O2, all of it, without the padding after its ret (output_machine.txt).'),
    ts('SAY_NOTHING_ASM', SAY_NOTHING_ASM, 'S06: say_nothing, the same two rows.'),
    ts('MOVE_SCORES_ASM', MOVE_SCORES_ASM, 'S16: move_scores, g++ -O2, all of it, without the padding after its ret (output_machine.txt).'),
    ts('COPY_SCORES_SHORT', COPY_SCORES_SHORT, f'S16: copy_scores, g++ -O2, trimmed: {note}.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(CUTS)} parts, {len(SESSIONS)} sessions; every narrated number checked')
print(f'S15 address: {BLOCK}; speed: {SPEED}')
