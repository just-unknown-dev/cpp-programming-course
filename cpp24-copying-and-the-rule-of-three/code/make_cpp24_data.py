#!/usr/bin/env python3
"""CPP24: turn this folder's sources and saved runs into remotion/src/episodes/cpp24/cpp24Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp24_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp24' / 'cpp24Data.ts'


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
    'SCORES_CPP': 'scores.cpp',
    'NOISY_CPP': 'noisy.cpp',
    'PLAYER_CPP': 'player.cpp',
    'BACKUP_CPP': 'backup.cpp',
    'BACKUP_DEEP_CPP': 'backup_deep.cpp',
    'BY_VALUE_CPP': 'errors/by_value.cpp',
    'RESTORE_CPP': 'restore.cpp',
    'RESTORE_LEAK_CPP': 'restore_leak.cpp',
    'RESTORE_SELF_CPP': 'restore_self.cpp',
    'NO_COPY_CPP': 'errors/no_copy.cpp',
    'SCORES_VECTOR_CPP': 'scores_vector.cpp',
    'GREET_CPP': 'greet.cpp',
    'GREET_REF_CPP': 'greet_ref.cpp',
    'SPEED_BY_VALUE_CPP': 'speed/by_value.cpp',
    'SPEED_BY_REFERENCE_CPP': 'speed/by_reference.cpp',
    'BYTES_CPP': 'bytes.cpp',
    'OLDER_CPP': 'errors/older.cpp',
    'OLDER_INSIDE_CPP': 'errors/older_inside.cpp',
    'BOARD_CPP': 'quiz/board.cpp',
    'BOARD_FIXED_CPP': 'quiz/board_fixed.cpp',
    'BOARD_STRING_CPP': 'quiz/board_string.cpp',
    'PUSHES_CPP': 'quiz/pushes.cpp',
    'PUSHES_RESERVE_CPP': 'quiz/pushes_reserve.cpp',
    'CRASH_CPP': 'short/crash.cpp',
    'FIXED_CPP': 'short/fixed.cpp',
}

SESSIONS = {
    'RUN_PLAYER': 'output_player.txt',
    'RUN_BACKUP': 'output_backup.txt',
    'RUN_BACKUP_O2': 'output_backup_O2.txt',
    'RUN_BACKUP_O2_CALLS': 'output_backup_O2_calls.txt',
    'RUN_BACKUP_ASAN': 'output_backup_asan.txt',
    'RUN_BACKUP_WARNINGS': 'output_backup_warnings.txt',
    'RUN_BACKUP_DEEP': 'output_backup_deep.txt',
    'RUN_BACKUP_DEEP_ASAN': 'output_backup_deep_asan.txt',
    'RUN_BY_VALUE': 'output_by_value.txt',
    'RUN_RESTORE': 'output_restore.txt',
    'RUN_RESTORE_WARNINGS': 'output_restore_warnings.txt',
    'RUN_RESTORE_LEAK': 'output_restore_leak.txt',
    'RUN_RESTORE_LEAK_ASAN': 'output_restore_leak_asan.txt',
    'RUN_RESTORE_SELF': 'output_restore_self.txt',
    'RUN_RESTORE_SELF_ASAN': 'output_restore_self_asan.txt',
    'RUN_SCORES': 'output_scores.txt',
    'RUN_SCORES_ASAN': 'output_scores_asan.txt',
    'RUN_SCORES_VECTOR': 'output_scores_vector.txt',
    'RUN_SCORES_VECTOR_ASAN': 'output_scores_vector_asan.txt',
    'RUN_NO_COPY': 'output_no_copy.txt',
    'RUN_NOISY': 'output_noisy.txt',
    'RUN_GREET': 'output_greet.txt',
    'RUN_GREET_REF': 'output_greet_ref.txt',
    'RUN_SPEED': 'output_speed.txt',
    'RUN_BYTES_ASM': 'output_bytes_asm.txt',
    'RUN_BYTES_LAYOUT': 'output_bytes_layout.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_OLDER_INSIDE': 'output_older_inside.txt',
    'RUN_BOARD': 'output_board.txt',
    'RUN_BOARD_ASAN': 'output_board_asan.txt',
    'RUN_BOARD_FIXED': 'output_board_fixed.txt',
    'RUN_BOARD_FIXED_ASAN': 'output_board_fixed_asan.txt',
    'RUN_BOARD_STRING': 'output_board_string.txt',
    'RUN_PUSHES': 'output_pushes.txt',
    'RUN_PUSHES_CLANG': 'output_pushes_clang.txt',
    'RUN_PUSHES_RESERVE': 'output_pushes_reserve.txt',
    'RUN_SHORT_CRASH': 'output_short_crash.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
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


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('CRASH_CPP', 'FIXED_CPP'):
    check(f'{k}: fits the Short card', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))

# ── the class is the same everywhere (CPP25 starts from it) ──
FINAL = src['SCORES_CPP'][3:32]
check('scores.hpp: the same class', lines('scores.hpp')[-len(FINAL):], FINAL)
check('scores.cpp: begins and ends', (FINAL[0], FINAL[-1]), ('class Scores {', '};'))
CTOR, COPY, ASSIGN, DTOR, LOOK, DATA = FINAL[2:4], FINAL[5:11], FINAL[12:18], FINAL[19:20], FINAL[21:24], FINAL[25:28]
check('scores.cpp: its parts', [p[0].strip() for p in (CTOR, COPY, ASSIGN, DTOR, LOOK, DATA)],
      ['explicit Scores(int n)', 'Scores(const Scores& other)', 'Scores& operator=(const Scores& other) {', '~Scores() { delete[] data_; }',
       'int size() const { return size_; }', 'private:'])


def has(key, *parts):
    """The class in `key` is built from the same parts, word for word."""
    text = '\n'.join(src[key])
    for p in parts:
        check(f'{key}: the same {p[0].strip()!r}', '\n'.join(p) in text, True)


has('BACKUP_CPP', CTOR, DTOR, LOOK, DATA)
has('BACKUP_DEEP_CPP', CTOR, COPY, DTOR, LOOK, DATA)
has('RESTORE_CPP', CTOR, COPY, DTOR, LOOK, DATA)
has('RESTORE_LEAK_CPP', CTOR, COPY, DTOR, LOOK, DATA)
has('RESTORE_SELF_CPP', CTOR, COPY, DTOR, LOOK, DATA)
has('NO_COPY_CPP', CTOR, DTOR, LOOK, DATA)
has('BY_VALUE_CPP', CTOR, COPY[1:], DTOR, LOOK, DATA)
check('by_value.cpp: only the parameter is different', [(a, b) for a, b in zip(src['BY_VALUE_CPP'], src['BACKUP_DEEP_CPP']) if a != b],
      [('    Scores(Scores other)', '    Scores(const Scores& other)')])
check('restore_self.cpp: one line more', [l for l in src['RESTORE_SELF_CPP'][14:23] if l not in src['RESTORE_LEAK_CPP'][14:22]], ['        delete[] data_;'])
check('backup.cpp has one delete in the whole file', '\n'.join(src['BACKUP_CPP']).count('delete'), 1)

# ── the talking type is the same everywhere, too ──
i = src['NOISY_CPP'].index('struct Noisy {')
TYPE = src['NOISY_CPP'][i:src['NOISY_CPP'].index('};') + 1]
check('noisy.cpp: the new constructor', TYPE[6:9], ['    Noisy(const Noisy& other) : name{other.name} {', '        std::println("{}: copied", name);', '    }'])
for k in ('GREET_CPP', 'GREET_REF_CPP', 'PUSHES_CPP', 'PUSHES_RESERVE_CPP'):
    has(k, TYPE)
OLD = lines('../../cpp23-constructors-and-destructors/code/noisy.cpp')
check("noisy.cpp: CPP23's type, and three lines more", OLD[OLD.index('struct Noisy {'):OLD.index('};') + 1], TYPE[:6] + TYPE[9:])

# ── S01, S05: the backup ──
quiet('RUN_BACKUP')
CRASHED = ['free(): double free detected in tcache 2', 'Aborted (core dumped)']
check('backup: forty, then the crash', runs('RUN_BACKUP', './backup'), [['backup: 40'] + CRASHED])
check('backup, -O2: forty, and no crash', runs('RUN_BACKUP_O2', './backup'), [['backup: 40']])
check('backup, -O2: no new and no delete left', [o for _, o in outputs(ses['RUN_BACKUP_O2_CALLS'])], [['0'], ['0']])
BACKUP_BUILDS = [{'build': p[0], 'rows': p[1:]} for p in (l.split(' | ') for l in lines('output_backup_builds.txt'))]
check('backup: four builds', [(b['build'], b['rows']) for b in BACKUP_BUILDS],
      [('g++', ['backup: 40'] + CRASHED), ('g++ -O2', ['backup: 40']), ('clang++', ['backup: 40'] + CRASHED), ('clang++ -O2', ['backup: 40'])])
check('backup.cpp: the lines the script names', at('BACKUP_CPP', 6, 7, 14, 15, 20, 21, 22, 24),
      [': size_{n}, data_{new int[n]{}} {}', '~Scores() { delete[] data_; }', 'int size_;', 'int* data_;', 'scores.set(0, 95);',
       'Scores backup = scores;', 'scores.set(0, 40);', '}'])
BACKUP_ASAN_SHORT = trim('RUN_BACKUP_ASAN', [
    '$ g++ -std=c++23 -g -fsanitize=address', '$ ./backup', 'backup: 40', 'attempting double-free',
    'in Scores::~Scores() /cpp24/backup.cpp:7', 'in main /cpp24/backup.cpp:24', 'freed by thread T0 here:',
    'in Scores::~Scores() /cpp24/backup.cpp:7', 'in main /cpp24/backup.cpp:24', 'previously allocated by thread T0 here:',
    'in Scores::Scores(int) /cpp24/backup.cpp:6', 'in main /cpp24/backup.cpp:19'])
BACKUP_WARNING_SHORT = trim('RUN_BACKUP_WARNINGS', ['$ g++', 'is deprecated [-Wdeprecated-copy-dtor]', "because 'Scores' has user-provided 'Scores::~Scores()'"])

# ── S03: a copy that's right ──
quiet('RUN_PLAYER')
check('player', runs('RUN_PLAYER', './player'), [['ada: 0 lives', 'backup: 3 lives']])
check('player.cpp: the lines the script names', at('PLAYER_CPP', 4, 11, 12), ['struct Player {', 'Player backup = ada;', 'ada.lives = 0;'])


def clean(key, command):
    """A sanitizer run without a report."""
    check(f'{key}: no report', [l for l in runs(key, command)[0] if 'ERROR' in l or 'leak' in l or 'runtime error' in l], [])
    check(f'{key}: built with the sanitizer', '-fsanitize=address' in ses[key][0]['text'], True)
    return runs(key, command)[0]


# ── S07: the copy constructor ──
quiet('RUN_BACKUP_DEEP')
check('backup, deep', runs('RUN_BACKUP_DEEP', './backup'), [['backup: 95']])
check('backup, deep: the sanitizer is happy', clean('RUN_BACKUP_DEEP_ASAN', './backup'), ['backup: 95'])
BY_VALUE_ROW = check('by value (clang++)', row('RUN_BY_VALUE', 'error:'),
                     'by_value.cpp:8:19: error: copy constructor must pass its first argument by reference')

# ── S08: the other equals sign ──
check('restore: ninety-five, then the crash', runs('RUN_RESTORE', './restore'), [['restored: 95'] + CRASHED])
RESTORE_WARNING_ROW = check('restore: -Wextra knows', row('RUN_RESTORE_WARNINGS', 'warning:'),
                            "restore.cpp:31:14: warning: implicitly-declared 'constexpr Scores& Scores::operator=(const Scores&)' is deprecated [-Wdeprecated-copy]")
check('restore: -Wall alone says nothing', outputs(ses['RUN_RESTORE_WARNINGS'])[1], ['g++ -std=c++23 -Wall -o restore restore.cpp', []])

# ── S09, S10: two tries ──
quiet('RUN_RESTORE_LEAK')
check('restore, leaking', runs('RUN_RESTORE_LEAK', './restore'), [['restored: 95']])
LEAK_ROW = check('restore, leaking: the leak', row('RUN_RESTORE_LEAK_ASAN', 'Direct leak'), 'Direct leak of 12 byte(s) in 1 object(s) allocated from:')
LEAK_SHORT = trim('RUN_RESTORE_LEAK_ASAN', ['$ ./restore', 'restored: 95', 'Direct leak of 12 byte(s)',
                                           'in Scores::Scores(int) /cpp24/restore_leak.cpp:6', 'in main /cpp24/restore_leak.cpp:36'])
quiet('RUN_RESTORE_SELF')
SELF = runs('RUN_RESTORE_SELF', './restore')
check('restore, self: three runs, restored first', [r[0] for r in SELF], ['restored: 95'] * 3)
SELF_NUMBERS = [int(re.fullmatch(r'and again: (-?\d+)', r[1]).group(1)) for r in SELF]
check('restore, self: three different numbers, none of them 95 or 0', (len(set(SELF_NUMBERS)), {95, 0} & set(SELF_NUMBERS)), (3, set()))
check('restore, self: no report and no leak', clean('RUN_RESTORE_SELF_ASAN', './restore')[0], 'restored: 95')
check('restore_self.cpp: the lines the script names', at('RESTORE_SELF_CPP', 16, 20, 41, 44, 45),
      ['delete[] data_;', 'data_[i] = other.data_[i];', 'scores = backup;', 'const Scores& same = scores;', 'scores = same;'])

# ── S11, S13: copy and swap, and no function at all ──
for key in ('RUN_SCORES', 'RUN_SCORES_VECTOR'):
    quiet(key)
    check(f'{key}: ninety-five both times', runs(key, './scores'), [['restored: 95', 'and again: 95']])
    check(f'{key}: the sanitizer is happy', clean(f'{key}_ASAN', './scores'), ['restored: 95', 'and again: 95'])
MAIN = src['SCORES_CPP'][src['SCORES_CPP'].index('int main() {'):]
for k in ('SCORES_VECTOR_CPP', 'RESTORE_SELF_CPP'):
    check(f'{k}: the same main', src[k][src[k].index('int main() {'):], MAIN)
for a, b in (('BACKUP_DEEP_CPP', 'BACKUP_CPP'), ('NO_COPY_CPP', 'BACKUP_CPP')):
    check(f'{a}: the same main', src[a][src[a].index('int main() {'):], src[b][src[b].index('int main() {'):])
check('the three functions: fifteen lines', (src['SCORES_CPP'][8].strip(), src['SCORES_CPP'][22].strip(), 23 - 9 + 1),
      ('Scores(const Scores& other)', '~Scores() { delete[] data_; }', 15))
check('scores.cpp: the three steps', at('SCORES_CPP', 17, 18, 19, 20, 21),
      ['Scores copy = other;', 'std::swap(size_, copy.size_);', 'std::swap(data_, copy.data_);', 'return *this;', '}'])

# ── S12, S16: no copies, today and before C++11 ──
NO_COPY_ROW = check('no copy', row('RUN_NO_COPY', 'error:'), "no_copy.cpp:25:21: error: use of deleted function 'Scores::Scores(const Scores&)'")
OLDER_ROW = check('older', row('RUN_OLDER', 'error:'), "older.cpp:17:21: error: 'Scores::Scores(const Scores&)' is private within this context")
OLDER_LINK_ROW = row('RUN_OLDER_INSIDE', 'undefined reference')
check('older, from the inside: the linker', OLDER_LINK_ROW.endswith("undefined reference to `Scores::Scores(Scores const&)'"), True)

# ── S14: who is copied, and what a copy costs ──
check('noisy', runs('RUN_NOISY', './noisy'), [['Ada: hello', 'Ada: copied', 'main is done', 'Ada: goodbye', 'Ada: goodbye']])


def copied(key, command):
    """The names that say `copied`, in order."""
    return [l.split(':')[0] for l in runs(key, command)[0] if l.endswith(': copied')]


for key in ('RUN_GREET', 'RUN_GREET_REF', 'RUN_PUSHES', 'RUN_PUSHES_RESERVE'):
    quiet(key)
COPIES = {
    'greet': check('greet: four copies', copied('RUN_GREET', './greet'), ['Ada', 'Ada', 'Ben', 'Ben']),
    'greetRef': check('greet, by reference: none', copied('RUN_GREET_REF', './greet_ref'), []),
    'pushes': check('push_back: three copies', copied('RUN_PUSHES', './pushes'), ['Ada', 'Ben', 'Ada']),
    'pushesReserve': check('push_back after reserve: two', copied('RUN_PUSHES_RESERVE', './pushes'), ['Ada', 'Ben']),
}
check('push_back, clang++ and libc++: three as well', copied('RUN_PUSHES_CLANG', './pushes'), COPIES['pushes'])
check('greet: Ada twice, right after the hellos', runs('RUN_GREET', './greet')[0][:5], ['Ada: hello', 'Ben: hello', 'Ada: copied', 'Ada: copied', 'welcome, Ada'])
P = runs('RUN_PUSHES', './pushes')[0]
check('push_back: the old Ada goes right after the third copy', P[2:6], ['Ada: copied', 'Ben: copied', 'Ada: copied', 'Ada: goodbye'])
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, ms = l.split()
    speed_runs.setdefault(name, []).append(float(ms))
check('five runs each', {k: len(v) for k, v in speed_runs.items()}, {'by_value': 5, 'by_reference': 5})
SPEED = {'byValue': statistics.median(speed_runs['by_value']), 'byReference': statistics.median(speed_runs['by_reference'])}
check('by value: more than a second, in every run', min(speed_runs['by_value']) > 1000, True)
check('by reference: less than a tenth of a millisecond, in every run', max(speed_runs['by_reference']) < 0.1, True)
check('ten million scores, a hundred calls', [any(t in l for l in src['SPEED_BY_VALUE_CPP']) for t in ("Scores scores{10'000'000};", 'i < 100;')], [True, True])
check('the two timing programs differ in one line', [i + 1 for i, (a, b) in enumerate(zip(src['SPEED_BY_VALUE_CPP'], src['SPEED_BY_REFERENCE_CPP'])) if a != b], [9])

# ── S15: the copy in machine code ──
ASM = {}
for l in ses['RUN_BYTES_ASM'][2:]:
    m = re.fullmatch(r'<(\w+)\(.*\)>:', l['text'])
    if m:
        name = m.group(1)
    elif l['text'].strip():
        ASM.setdefault(name, []).append(re.sub(r'\s+', ' ', l['text'].strip()))
check('copy_scores: after its ret there is only padding', [l.split()[0] for l in ASM['copy_scores']], ['movdqu', 'mov', 'movups', 'ret', 'nop'])
COPY_SCORES_ASM = check('copy_scores: sixteen in, sixteen out', ASM['copy_scores'][:4],
                        ['movdqu xmm0,XMMWORD PTR [rsi]', 'mov rax,rdi', 'movups XMMWORD PTR [rdi],xmm0', 'ret'])
COPY_LEVEL_ASM = check('copy_level: memcpy, four thousand bytes', ASM['copy_level'],
                       ['sub rsp,0x8', 'mov edx,0xfa0', 'call <memcpy@plt>', 'add rsp,0x8', 'ret'])
check('0xfa0', (int('fa0', 16), 1000 * 4), (4000, 4000))
L = [r['text'] for r in ses['RUN_BYTES_LAYOUT']]
BYTES_LAYOUT = {'size_': {'at': int(L[2].split('|')[0]), 'bytes': 4}, 'padding': {'at': 4, 'bytes': 4}, 'data_': {'at': int(L[3].split('|')[0]), 'bytes': 8},
                'total': int(re.search(r'sizeof=(\d+)', L[4]).group(1))}
check('a Scores: size, padding, pointer', [BYTES_LAYOUT[k]['at'] for k in ('size_', 'padding', 'data_')] + [BYTES_LAYOUT['total']], [0, 4, 8, 16])

# ── S17 to S19: the problems ──
for key in ('RUN_BOARD', 'RUN_BOARD_FIXED', 'RUN_BOARD_STRING'):
    quiet(key)
check('board: the X shows up in the real one', runs('RUN_BOARD', './board'), [['....X....'] + CRASHED])
check('board, fixed', (runs('RUN_BOARD_FIXED', './board'), clean('RUN_BOARD_FIXED_ASAN', './board')), ([['.........']], ['.........']))
check('board, with a string', runs('RUN_BOARD_STRING', './board'), [['.........']])
for k in ('BOARD_FIXED_CPP', 'BOARD_STRING_CPP'):
    check(f'{k}: the same main', src[k][src[k].index('int main() {'):], src['BOARD_CPP'][src['BOARD_CPP'].index('int main() {'):])
check('board: nine characters', [any(t in l for l in src[k]) for k, t in (('BOARD_CPP', 'new char[9]'), ('BOARD_STRING_CPP', '"' + '.' * 9 + '"'))], [True, True])
BOARD_ASAN_SHORT = trim('RUN_BOARD_ASAN', ['$ ./board', '....X....', 'attempting double-free', 'in Board::~Board() /cpp24/board.cpp:9',
                                          'in main /cpp24/board.cpp:25', 'freed by thread T0 here:', 'in Board::~Board() /cpp24/board.cpp:9'])
check('pushes_reserve.cpp: one line more', [l.strip() for l in src['PUSHES_RESERVE_CPP'] if l not in src['PUSHES_CPP']], ['team.reserve(2);'])

# ── the Short ──
check('short: no warnings', outputs(ses['RUN_SHORT_CRASH'])[0], ['g++ -std=c++23 -Wall -o crash crash.cpp', []])
check('short: the crash', runs('RUN_SHORT_CRASH', './crash'), [['so far, so good'] + CRASHED])
check('short: fixed', runs('RUN_SHORT_FIXED', './fixed'), [['so far, so good']])
check('short: the lines the script names', at('CRASH_CPP', 4, 5, 9, 10, 12) + at('FIXED_CPP', 5),
      ['int* data = new int[3]{95, 80, 72};', '~Scores() { delete[] data; }', 'Scores a;', 'Scores b = a;', '}', 'std::vector<int> data{95, 80, 72};'])
check('short: the same main', src['CRASH_CPP'][7:], src['FIXED_CPP'][7:])

# ── the windows into the files ──
CUTS = {
    'BACKUP_MAIN': (cut('BACKUP_CPP', 18, 24, 'int main() {'), 'S01, S05.'),
    'BACKUP_DTOR': (cut('BACKUP_CPP', 7, 7, '~Scores()'), 'S01: the only delete in the file.'),
    'BACKUP_CLASS': (cut('BACKUP_CPP', 3, 16, 'class Scores {'), 'S04.'),
    'BACKUP_LINE': (cut('BACKUP_CPP', 21, 21, 'Scores backup = scores;'), 'S04.'),
    'COPY_CTOR': (cut('BACKUP_DEEP_CPP', 8, 13, 'Scores(const Scores& other)'), 'S07.'),
    'COPY_CTOR_LINE': (cut('BACKUP_DEEP_CPP', 8, 8, 'Scores(const Scores& other)'), 'S07: the parameter, big.'),
    'DEEP_MAIN': (cut('BACKUP_DEEP_CPP', 26, 32, 'int main() {'), 'S07.'),
    'BY_VALUE_LINE': (cut('BY_VALUE_CPP', 8, 8, 'Scores(Scores other)'), 'S07: without the ampersand.'),
    'RESTORE_MAIN': (cut('RESTORE_CPP', 26, 33, 'int main() {'), 'S08.'),
    'RESTORE_LINE': (cut('RESTORE_LEAK_CPP', 40, 40, 'scores = backup;'), 'S09.'),
    'LEAK_ASSIGN': (cut('RESTORE_LEAK_CPP', 15, 22, 'Scores& operator='), 'S09: the first try.'),
    'SELF_ASSIGN': (cut('RESTORE_SELF_CPP', 15, 23, 'Scores& operator='), 'S09, S10: the second try, with one line more.'),
    'SELF_LINES': (cut('RESTORE_SELF_CPP', 44, 46, 'const Scores& same = scores;'), 'S10.'),
    'SWAP_ASSIGN': (cut('SCORES_CPP', 16, 21, 'Scores& operator='), 'S11.'),
    'SCORES_THREE': (cut('SCORES_CPP', 9, 23, 'Scores(const Scores& other)'), 'S13: the copy constructor, the assignment and the destructor.'),
    'NO_COPY_CLASS': (cut('NO_COPY_CPP', 3, 20, 'class Scores {'), 'S12.'),
    'NO_COPY_LINES': (cut('NO_COPY_CPP', 8, 9, 'Scores(const Scores&) = delete;'), 'S16: today.'),
    'VECTOR_CLASS': (cut('SCORES_VECTOR_CPP', 4, 16, 'class Scores {'), 'S13.'),
    'NOISY_COPY': (cut('NOISY_CPP', 10, 12, 'Noisy(const Noisy& other)'), 'S14.'),
    'GREET_PART': (cut('GREET_CPP', 17, 27, 'void greet(Noisy guest) {'), 'S14.'),
    'GREET_REF_PART': (cut('GREET_REF_CPP', 17, 27, 'void greet(const Noisy& guest) {'), 'S14: without copies.'),
    'FIRST_BY_VALUE': (cut('SPEED_BY_VALUE_CPP', 9, 9, 'int first(Scores scores)'), 'S14.'),
    'FIRST_BY_REFERENCE': (cut('SPEED_BY_REFERENCE_CPP', 9, 9, 'int first(const Scores& scores)'), 'S14.'),
    'BYTES_COPY_SCORES': (cut('BYTES_CPP', 16, 16, 'Scores copy_scores('), 'S15.'),
    'BYTES_LEVEL': (cut('BYTES_CPP', 12, 18, 'struct Level {'), 'S15.'),
    'OLDER_CLASS': (cut('OLDER_CPP', 1, 13, 'class Scores {'), 'S16: before C++11.'),
    'OLDER_LINE': (cut('OLDER_CPP', 17, 17, 'Scores backup = scores;'), 'S16.'),
    'BOARD_MAIN': (cut('BOARD_CPP', 20, 25, 'int main() {'), 'S17.'),
    'BOARD_CLASS': (cut('BOARD_CPP', 4, 18, 'class Board {'), 'S17, S18.'),
    'BOARD_COPY': (cut('BOARD_FIXED_CPP', 11, 15, 'Board(const Board& other)'), 'S18: the long way.'),
    'BOARD_ASSIGN': (cut('BOARD_FIXED_CPP', 17, 21, 'Board& operator='), 'S18: the long way.'),
    'BOARD_STRING_CLASS': (cut('BOARD_STRING_CPP', 4, 11, 'class Board {'), 'S18: the short way.'),
    'PUSHES_MAIN': (cut('PUSHES_CPP', 17, 24, 'int main() {'), 'S19.'),
    'PUSHES_RESERVE_MAIN': (cut('PUSHES_RESERVE_CPP', 17, 25, 'int main() {'), 'S19: with room for two.'),
}

# ── nothing left over from a colored terminal ──
for p in HERE.glob('output_*.txt'):
    check(f'{p.name}: no color codes', '\x1b' in p.read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp24-copying-and-the-rule-of-three/code/make_cpp24_data.py from the saved\n'
    '// runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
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
    ts('BACKUP_BUILDS', BACKUP_BUILDS, 'What backup.cpp printed in four builds (output_backup_builds.txt): undefined behavior, on this machine.'),
    ts('BACKUP_ASAN_SHORT', BACKUP_ASAN_SHORT, f'S05: RUN_BACKUP_ASAN, trimmed: {note}.'),
    ts('BACKUP_WARNING_SHORT', BACKUP_WARNING_SHORT, f'Not in a scene (README, cheat sheet): RUN_BACKUP_WARNINGS, trimmed: {note}. Neither -Wall nor -Wextra turns this one on.'),
    ts('BY_VALUE_ROW', BY_VALUE_ROW, 'S07: the error, whole (clang++).'),
    ts('RESTORE_WARNING_ROW', RESTORE_WARNING_ROW, 'S08: the warning, whole (g++ -Wall -Wextra). Long: soft-wrap it, never cut it.'),
    ts('LEAK_ROW', LEAK_ROW, 'S09: LeakSanitizer\'s row, whole.'),
    ts('LEAK_SHORT', LEAK_SHORT, f'S09: RUN_RESTORE_LEAK_ASAN, trimmed: {note}.'),
    ts('SELF_NUMBERS', SELF_NUMBERS, 'S10: the number after `and again:` in three runs. They change with every rerun of run.sh.'),
    ts('NO_COPY_ROW', NO_COPY_ROW, 'S12, S16: the error, whole (g++).'),
    ts('OLDER_ROW', OLDER_ROW, 'S16: the compiler\'s error, whole (g++).'),
    ts('OLDER_LINK_ROW', OLDER_LINK_ROW, 'S16: the linker\'s error, whole (errors/older_inside.cpp). Long: soft-wrap it, never cut it.'),
    ts('COPIES', COPIES, 'S14, S19: who says `copied`, in order, in each program.'),
    ts('SPEED', SPEED, 'S14: median of five timed runs each of speed/*.cpp, in milliseconds, for a hundred calls (output_speed_runs.txt; g++ -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in milliseconds (output_speed_runs.txt).'),
    ts('COPY_SCORES_ASM', COPY_SCORES_ASM, 'S15: copy_scores, g++ -O2, all of it, without the padding after its ret (output_bytes_asm.txt).'),
    ts('COPY_LEVEL_ASM', COPY_LEVEL_ASM, 'S15: copy_level, g++ -O2, all of it (output_bytes_asm.txt).'),
    ts('BYTES_LAYOUT', BYTES_LAYOUT, 'S15: where the members of a Scores are, in bytes (output_bytes_layout.txt).'),
    ts('BOARD_ASAN_SHORT', BOARD_ASAN_SHORT, f'S18: RUN_BOARD_ASAN, trimmed: {note}.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(CUTS)} parts, {len(SESSIONS)} sessions; every narrated number checked')
print(f'S10 numbers: {SELF_NUMBERS}; speed: {SPEED}')
