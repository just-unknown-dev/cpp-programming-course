#!/usr/bin/env python3
"""CPP12: turn this folder's sources and saved runs into remotion/src/episodes/cpp12/cpp12Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp12_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp12' / 'cpp12Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def typed_from(row):
    """The column where a person's typing starts in a debugger row (after its prompt), or None."""
    for prompt in ('(gdb) ', '(lldb) '):
        if row.startswith(prompt) and len(row) > len(prompt):
            return len(prompt)
    if row.endswith('(y or n) y') or row.endswith('[Y/n] y'):
        return len(row) - 1
    if row == '^C':
        return 0
    return None


def session(name):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, or output. A row typed into a debugger
    is an output row with `input`: the column where the typing starts."""
    rows = []
    for l in lines(name):
        if l.startswith('$ '):
            rows.append({'kind': 'cmd', 'text': l[2:]})
            continue
        row = {'kind': 'out', 'text': l}
        col = typed_from(l)
        if col is not None:
            row['input'] = col
        rows.append(row)
    return rows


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


SOURCES = {
    'LOCKERS_CPP': 'lockers.cpp',
    'LOCKERS_FIXED_CPP': 'lockers_fixed.cpp',
    'TOTAL_CPP': 'errors/total.cpp',
    'TOTAL_FIXED_CPP': 'total_fixed.cpp',
    'PLAYERS_CPP': 'errors/players.cpp',
    'PLAYERS_FIXED_CPP': 'players_fixed.cpp',
    'AVERAGE_CPP': 'average.cpp',
    'AVERAGE_PRINT_CPP': 'average_print.cpp',
    'AVERAGE_FIXED_CPP': 'average_fixed.cpp',
    'AVERAGE_ASSERT_CPP': 'average_assert.cpp',
    'LIVES_CPP': 'lives.cpp',
    'LIVES_FIXED_CPP': 'lives_fixed.cpp',
    'OLDER_CPP': 'older.cpp',
    'ABOVE_CPP': 'above.cpp',
    'ABOVE_FIXED_CPP': 'above_fixed.cpp',
    'COINS_CPP': 'coins.cpp',
    'COINS_ASSERT_CPP': 'coins_assert.cpp',
    'COINS_FIXED_CPP': 'coins_fixed.cpp',
    'STEPS_CPP': 'steps.cpp',
    'STEPS_FIXED_CPP': 'steps_fixed.cpp',
    'CODES_CPP': 'short/codes.cpp',
    'CODES_FIXED_CPP': 'short/codes_fixed.cpp',
}

SESSIONS = {
    'RUN_LOCKERS': 'output_lockers.txt',
    'RUN_LOCKERS_GDB': 'output_lockers_gdb.txt',
    'RUN_SAME_CODE': 'output_same_code.txt',
    'RUN_LOST_LINE': 'output_lost_line.txt',
    'RUN_LOCKERS_CHECKED': 'output_lockers_checked.txt',
    'RUN_LOCKERS_FIXED': 'output_lockers_fixed.txt',
    'RUN_TOTAL': 'output_total.txt',
    'RUN_TOTAL_FIXED': 'output_total_fixed.txt',
    'RUN_PLAYERS': 'output_players.txt',
    'RUN_PLAYERS_FIXED': 'output_players_fixed.txt',
    'RUN_AVERAGE': 'output_average.txt',
    'RUN_AVERAGE_PRINT': 'output_average_print.txt',
    'RUN_AVERAGE_GDB': 'output_average_gdb.txt',
    'RUN_AVERAGE_FIXED': 'output_average_fixed.txt',
    'RUN_LIVES': 'output_lives.txt',
    'RUN_LIVES_GDB': 'output_lives_gdb.txt',
    'RUN_LIVES_FIXED': 'output_lives_fixed.txt',
    'RUN_LIVES_WARN': 'output_lives_warn.txt',
    'RUN_BREAK_FILE': 'output_break_file.txt',
    'RUN_BREAK_GDB': 'output_break_gdb.txt',
    'RUN_BREAK_MEMORY': 'output_break_memory.txt',
    'RUN_AVERAGE_ASSERT': 'output_average_assert.txt',
    'RUN_AVERAGE_LLDB': 'output_average_lldb.txt',
    'RUN_LIVES_LLDB': 'output_lives_lldb.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_ABOVE': 'output_above.txt',
    'RUN_ABOVE_FIXED': 'output_above_fixed.txt',
    'RUN_COINS': 'output_coins.txt',
    'RUN_COINS_ASSERT': 'output_coins_assert.txt',
    'RUN_COINS_FIXED': 'output_coins_fixed.txt',
    'RUN_STEPS_GDB': 'output_steps_gdb.txt',
    'RUN_STEPS_FIXED': 'output_steps_fixed.txt',
    'RUN_SHORT_CODES': 'output_short_codes.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}
MORE = {'kind': 'out', 'text': '…'}


def shown(row):
    """A session row as it reads in a terminal, with its `$ ` prompt."""
    return ('$ ' if row['kind'] == 'cmd' else '') + row['text']


def pick(key, *parts):
    """Whole rows of a session, in order, with a `…` row where rows were left out. Each part is (first row's text,
    how many rows to take); the text is looked up after the part before it."""
    rows, res, at = ses[key], [], 0
    for first, n in parts:
        i = next((j for j in range(at, len(rows)) if shown(rows[j]).startswith(first)), None)
        if i is None:
            raise SystemExit(f'{key}: no row starting {first!r} after row {at}')
        if i > at and res:
            res.append(MORE)
        res += rows[i:i + n]
        at = i + n
    return res


def after(key, command, n=1, nth=0):
    """The n rows printed after a debugger command (its nth use)."""
    rows = ses[key]
    hits = [i for i, r in enumerate(rows) if 'input' in r and r['text'][r['input']:] == command]
    i = hits[nth]
    return [r['text'] for r in rows[i + 1:i + 1 + n]]


def out(key, n=0):
    """The output of the n-th `$ ` command of a session."""
    return outputs(ses[key])[n][1]


# ── S01, S06: the crash ──
check('the locker program compiles without a warning, and crashes on the second search', outputs(ses['RUN_LOCKERS']),
      [['g++ -std=c++23 -Wall -Wextra -O2 -o lockers lockers.cpp', []],
       ['./lockers', ['2206: index 2', 'Segmentation fault (core dumped)']]])
check('lockers.cpp line 6', src['LOCKERS_CPP'][5], '    while (codes[i] != wanted) {')
check('lockers.cpp line 15 is the second search', src['LOCKERS_CPP'][14].strip(), 'std::println("7777: index {}", find_code(codes, 7777));')
CODES = [int(n) for n in re.search(r'codes\{([\d, ]+)\}', src['LOCKERS_CPP'][12]).group(1).split(',')]
check('four codes, and 7777 is not one of them', (CODES, 7777 in CODES), ([4071, 1180, 2206, 9513], False))
bt = after('RUN_LOCKERS_GDB', 'bt', 3)
check('frame zero: find_code, line six', bool(re.fullmatch(r'#0  0x[0-9a-f]{16} in find_code \(codes=\.\.\., wanted=<optimized out>\)', bt[0])) and bt[1].strip(), 'at lockers.cpp:6')
check('frame one: main, line fifteen', bt[2], '#1  main () at lockers.cpp:15')
CRASH_I = int(after('RUN_LOCKERS_GDB', 'print i')[0].split()[-1])
check_range('"more than fifteen thousand", "fifteen thousand steps later"', CRASH_I, 15_000, 16_000)
check('print codes', after('RUN_LOCKERS_GDB', 'print codes'), ['$2 = <optimized out>'])
check('-g leaves the machine code alone', out('RUN_SAME_CODE'), ['same machine code'])
GDB_CRASH = pick('RUN_LOCKERS_GDB', ('$ g++', 3), ('(gdb) run', 1), ('2206', 6), ('(gdb) bt', 4))
GDB_LOOK = pick('RUN_LOCKERS_GDB', ('(gdb) print i', 4))
check('the crash session is whole', [shown(r) for r in GDB_CRASH][3:8],
      ['(gdb) run', '…', '2206: index 2', '', 'Program received signal SIGSEGV, Segmentation fault.'])

# ── S07: the same bug in a debug build ──
CHECKED_RUN = pick('RUN_LOCKERS_CHECKED', ('$ g++', 5))
check('the library stops it', (CHECKED_RUN[0]['text'], CHECKED_RUN[3]['text'].endswith("Assertion '__n < this->size()' failed."), CHECKED_RUN[4]['text']),
      ('g++ -std=c++23 -Wall -Wextra -g -o lockers lockers.cpp', True, 'Aborted (core dumped)'))
GDB_CHECKED = pick('RUN_LOCKERS_CHECKED', ('(gdb) bt', 12), ('(gdb) up 5', 9))
bt7 = after('RUN_LOCKERS_CHECKED', 'bt', 11)
FRAMES = []
for l in bt7:
    m = re.match(r'#(\d)\s+(?:0x[0-9a-f]+ in )?(.*)', l)
    if m:
        FRAMES.append({'n': int(m.group(1)), 'text': m.group(2)})
    else:
        FRAMES[-1]['text'] += ' ' + l.strip()
for f in FRAMES:
    f['ours'] = 'at lockers.cpp:' in f['text']
check('seven frames, the first five from the libraries', [f['ours'] for f in FRAMES], [False] * 5 + [True] * 2)
check('frame five is find_code, line six', (FRAMES[5]['text'].startswith('find_code '), FRAMES[5]['text'].endswith('wanted=7777) at lockers.cpp:6')), (True, True))
check('up five, then i is four', (after('RUN_LOCKERS_CHECKED', 'up 5')[0][:2], after('RUN_LOCKERS_CHECKED', 'print i')), ('#5', ['$1 = 4']))
check('the first index past the end', len(CODES), 4)
check('lockers fixed: minus one', out('RUN_LOCKERS_FIXED', 1), ['2206: index 2', '7777: index -1'])

# ── S04: the first error ──
TOTAL_ERRORS = [m.groups() for l in out('RUN_TOTAL') if (m := re.match(r'total\.cpp:(\d+):(\d+): error: (.*)', l))]
TOTAL_ERRORS = [{'line': int(a), 'column': int(b), 'message': c} for a, b, c in TOTAL_ERRORS]
check('three errors', [(e['line'], e['column'], e['message']) for e in TOTAL_ERRORS],
      [(6, 5, "expected ',' or ';' before 'int'"), (8, 9, "'total' was not declared in this scope"), (10, 31, "'total' was not declared in this scope")])
check('line five has no semicolon, line six is fine', (src['TOTAL_CPP'][4], src['TOTAL_CPP'][5]), ('    std::vector<int> scores{72, 85, 90, 64}', '    int total = 0;'))
check('one semicolon fixes all three', ([i for i, (a, b) in enumerate(zip(src['TOTAL_CPP'], src['TOTAL_FIXED_CPP'])) if a != b], src['TOTAL_FIXED_CPP'][4][-1]), ([4], ';'))
check('total fixed', out('RUN_TOTAL_FIXED', 1), ['total: 311'])

# ── S05: the wall ──
wall = (HERE / 'output_players_wall.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
WALL_LINES = int(out('RUN_PLAYERS', 1)[0].split()[0])
check('1,373 lines', (WALL_LINES, len(wall)), (1373, 1373))
WALL_OURS = [i for i, l in enumerate(wall) if re.search(r'(^|\s)players\.cpp:\d+', l)]
WALL_BARS = [min(len(l.expandtabs(8)), 160) for l in wall]
here = out('RUN_PLAYERS', 2)
check('required from here, line ten', here, ['players.cpp:10:14:   required from here', '   10 |     std::sort(players.begin(), players.end());'])
check('it is the sort', src['PLAYERS_CPP'][9], '    std::sort(players.begin(), players.end());')
check('two different messages', [re.sub(r'^\s+', '', l) for l in out('RUN_PLAYERS', 3)],
      ["9 error: no match for 'operator<' (operand types are 'Player' and 'Player')",
       "9 error: no match for call to '(std::less<void>) (Player&, Player&)'"])
check('players fixed', out('RUN_PLAYERS_FIXED', 1), ['first: Ada'])
check('the compare function is lines 8 to 10', src['PLAYERS_FIXED_CPP'][7], 'bool higher(const Player& a, const Player& b) {')

# ── S08, S09, S10: the wrong average ──
SCORES = [int(n) for n in re.search(r'scores\{([\d, ]+)\}', src['AVERAGE_CPP'][12]).group(1).split(',')]
check('the four scores', SCORES, [72, 85, 90, 64])
check('59.75 is the sum without the first score, over four', (out('RUN_AVERAGE', 1), sum(SCORES[1:]) / 4), (['average: 59.75'], 59.75))
check('an average below the lowest score', 59.75 < min(SCORES), True)
check('the average', (out('RUN_AVERAGE_FIXED', 1), sum(SCORES) / 4), (['average: 77.75'], 77.75))
check('the print: 85, 90, 64', out('RUN_AVERAGE_PRINT', 1), ['adding 85', 'adding 90', 'adding 64', 'average: 59.75'])
check('stderr stays on the screen', (out('RUN_AVERAGE_PRINT', 2), out('RUN_AVERAGE_PRINT', 3)), (['adding 85', 'adding 90', 'adding 64'], ['average: 59.75']))
check('a crash throws the buffer away', [o for _, o in outputs(ses['RUN_LOST_LINE'])], [['Segmentation fault (core dumped)'], ['0 out.txt']])
GDB_AVERAGE = pick('RUN_AVERAGE_GDB', ('(gdb) break main', 3), ('Breakpoint 1, main', 21))
check('the stepping session ends with the average', GDB_AVERAGE[-1]['text'], 'average: 59.75')
check('it stops at line thirteen', after('RUN_AVERAGE_GDB', 'run', 6)[-2:], ['Breakpoint 1, main () at average.cpp:13', '13          std::vector<int> scores{72, 85, 90, 64};'])
check('next, step, next, next', [int(re.match(r'(\d+) ', l).group(1)) for l in
      (after('RUN_AVERAGE_GDB', 'next')[0], after('RUN_AVERAGE_GDB', 'step', 2)[1], after('RUN_AVERAGE_GDB', 'next', 1, 1)[0], after('RUN_AVERAGE_GDB', 'next', 1, 2)[0])], [14, 5, 6, 7])
check('info locals', after('RUN_AVERAGE_GDB', 'info locals', 2), ['i = 1', 'total = 0'])
check('index one and index zero', (after('RUN_AVERAGE_GDB', 'print scores[i]'), after('RUN_AVERAGE_GDB', 'print scores[0]')), (['$1 = 85'], ['$2 = 72']))
STEP_LINES = [13, 14, 5, 6, 7]

# ── S11, S12: who changed my variable? ──
check('250 lives, and no warning', outputs(ses['RUN_LIVES']), [['g++ -std=c++23 -Wall -Wextra -g -o lives lives.cpp', []], ['./lives', ['lives: 250']]])
check('the three rounds', [re.search(r'\(ada, (\d), (\d+)\)', l).groups() for l in src['LIVES_CPP'][13:16]], [('1', '120'), ('2', '80'), ('3', '250')])
check('the word lives: line 5 sets it, line 17 prints it', [i + 1 for i, l in enumerate(src['LIVES_CPP']) if re.search(r'\blives\b', l)], [5, 17])
check('the alarm', after('RUN_LIVES_GDB', 'continue', 8), ['Continuing.', '', 'Hardware watchpoint 2: ada.lives', '', 'Old value = 3', 'New value = 250',
      'save_score (p=..., round=3, points=250) at lives.cpp:10', '10      }'])
check('line nine did it', src['LIVES_CPP'][8], '    p.scores[round] = points;')
check('round three, called from line 16', after('RUN_LIVES_GDB', 'bt', 2)[1].endswith('in main () at lives.cpp:16'), True)
m = re.search(r'\{scores = \{(\d+), (\d+), (\d+)\}, lives = (\d+)\}', after('RUN_LIVES_GDB', 'print p')[0])
LIVES_MEMORY = {'scores': [int(m.group(i)) for i in (1, 2, 3)], 'lives': int(m.group(4))}
check('the memory', LIVES_MEMORY, {'scores': [0, 120, 80], 'lives': 250})
ll = '\n'.join(r['text'] for r in ses['RUN_LIVES_LLDB'])
start, lives_at = int(re.search(r'save_score\(p=(0x[0-9a-f]+)', ll).group(1), 16), int(re.search(r'Watchpoint 1: addr = (0x[0-9a-f]+)', ll).group(1), 16)
check('lives sits right behind three four-byte scores', lives_at - start, 3 * 4)
GDB_LIVES = pick('RUN_LIVES_GDB', ('(gdb) break 14', 3), ('Breakpoint 1, main', 18))
check('the watch session ends with print p', GDB_LIVES[-1]['text'].startswith('$1 = (Player &)'), True)
check('lives fixed', out('RUN_LIVES_FIXED', 1), ['lives: 3'])
check('with -O2, g++ does warn', any('array subscript 3 is above array bounds' in l for l in out('RUN_LIVES_WARN')), True)

# ── S06, S13: the table from -g, and how a breakpoint works ──
table = [l.split() for l in lines('output_line_table.txt')[1:]]
LINE_TABLE = []
for want in (5, 6, 7):
    LINE_TABLE.append({'line': want, 'address': next(r[2] for r in table if r[1] == str(want))})
BREAK_ADDRESS = LINE_TABLE[0]['address']
m = re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} ?)+?)\s{2,}(.*)', out('RUN_BREAK_FILE')[0])
BREAK_BYTES = {'address': '0x' + m.group(1), 'line': 5, 'file': m.group(2).split(), 'memory': out('RUN_BREAK_MEMORY')[0].split(), 'asm': re.sub(r'\s+', ' ', m.group(3))}
check('line five starts there', BREAK_BYTES['address'], BREAK_ADDRESS)
check('gdb puts the breakpoint there', after('RUN_BREAK_GDB', 'break average'), [f'Breakpoint 1 at {BREAK_ADDRESS}: file average.cpp, line 5.'])
check('66 becomes CC, and the other bytes stay', (BREAK_BYTES['file'], BREAK_BYTES['memory']), (['66', '0f', 'ef', 'c0'], ['cc', '0f', 'ef', 'c0']))
check('average.cpp line 5', src['AVERAGE_CPP'][4], '    double total = 0;')

# ── S14: assert ──
check('the assert', out('RUN_AVERAGE_ASSERT', 1), ["average: average_assert.cpp:6: double average(const std::vector<int>&): Assertion `!scores.empty()' failed.", 'Aborted (core dumped)'])
check('-DNDEBUG leaves it out', (outputs(ses['RUN_AVERAGE_ASSERT'])[2][0], out('RUN_AVERAGE_ASSERT', 3)), ('g++ -std=c++23 -Wall -Wextra -DNDEBUG -o average average_assert.cpp', ['average: -nan']))
check('average_assert.cpp line 6 and line 15', (src['AVERAGE_ASSERT_CPP'][5].strip(), src['AVERAGE_ASSERT_CPP'][14].strip()), ('assert(!scores.empty());', 'std::vector<int> none;'))

# ── S15: lldb, the buttons, older code ──
check('lldb: the same stops', (after('RUN_AVERAGE_LLDB', 'v i total', 2), after('RUN_AVERAGE_LLDB', 'p scores[0]')[0].split()[-1]), (['(std::size_t) i = 1', '(double) total = 0'], '72'))
check('lldb: the same alarm', after('RUN_LIVES_LLDB', 'c', 5)[2:], ['Watchpoint 1 hit:', 'old value: 3', 'new value: 250'])
LLDB_LIVES = [next(r for r in ses['RUN_LIVES_LLDB'] if r['text'] == '(lldb) watchpoint set variable ada.lives'), MORE]
i = next(i for i, r in enumerate(ses['RUN_LIVES_LLDB']) if r['text'] == '(lldb) c')
LLDB_LIVES += ses['RUN_LIVES_LLDB'][i:i + 6]
DEBUGGERS = [
    {'button': 'break', 'gdb': 'break main', 'lldb': 'b main', 'ide': 'click beside the line · F9'},
    {'button': 'next', 'gdb': 'next', 'lldb': 'n', 'ide': 'Step Over · F10'},
    {'button': 'step', 'gdb': 'step', 'lldb': 's', 'ide': 'Step Into · F11'},
    {'button': 'continue', 'gdb': 'continue', 'lldb': 'c', 'ide': 'Continue · F5'},
    {'button': 'bt', 'gdb': 'bt', 'lldb': 'bt', 'ide': 'Call Stack'},
    {'button': 'print', 'gdb': 'print i', 'lldb': 'p i', 'ide': 'hover, or Watch'},
    {'button': 'watch', 'gdb': 'watch x', 'lldb': 'watchpoint set variable x', 'ide': 'break when the value changes'},
]
used = {r['text'][r['input']:] for k in ('RUN_AVERAGE_LLDB', 'RUN_LIVES_LLDB') for r in ses[k] if 'input' in r}
check('every lldb command of the table is in a saved run', [d['lldb'] for d in DEBUGGERS if not any(u.split()[0] == d['lldb'].split()[0] for u in used)], [])
check('older code: cut out, then built in', (out('RUN_OLDER', 1), out('RUN_OLDER', 3)), (['average: 77.75'], ['total = 72', 'total = 157', 'total = 247', 'total = 311', 'average: 77.75']))
check('older.cpp lines 7 to 9', [l.strip().split()[0] for l in src['OLDER_CPP'][6:9]], ['#ifdef', 'std::cerr', '#endif'])

# ── S16, S17, S18: the three problems ──
check('problem 1: zero, then a warning', (out('RUN_ABOVE', 1), out('RUN_ABOVE', 2)[1]), (['0 scores above 80'], 'above.cpp:7:19: warning: statement has no effect [-Wunused-value]'))
check('problem 1: two', (out('RUN_ABOVE_FIXED', 1), [s for s in SCORES if s > 80]), (['2 scores above 80'], [85, 90]))
check('problem 2: three coins, no warning', [o for _, o in outputs(ses['RUN_COINS'])], [[], ['87 cents: 3 coins']])
COIN_STEPS, left = [], 87
for coin in (50, 25, 10):
    COIN_STEPS.append({'left': left, 'coin': coin, 'after': left - coin})
    left -= coin
check('problem 2: two cents left, no fives in it', (left, left // 5), (2, 0))
check('problem 2: the assert', out('RUN_COINS_ASSERT', 1), ["coins: coins_assert.cpp:10: int main(): Assertion `left == 0' failed.", 'Aborted (core dumped)'])
check('problem 2: five coins', (out('RUN_COINS_FIXED', 1), len(COIN_STEPS) + left), (['87 cents: 5 coins'], 5))
X_PAUSED = after('RUN_STEPS_GDB', 'print x')[0].split()[-1]
check_range('problem 3: "in the millions"', float(X_PAUSED), 1_000_000, 1_000_000_000)
X_TENTH = after('RUN_STEPS_GDB', 'print x', 1, 1)[0].split()[-1]
x = 0.0
for _ in range(10):
    x += 0.1
check('problem 3: nearly one', (X_TENTH, float(X_TENTH) == x, x != 1.0), ('0.99999999999999989', True, True))
check('problem 3: the condition', bool(after('RUN_STEPS_GDB', 'break 6 if steps == 10')), True)
check('problem 3: ten steps', out('RUN_STEPS_FIXED', 1), ['10 steps'])
GDB_STEPS = pick('RUN_STEPS_GDB', ('$ gdb', 3), ('^C', 11), ('Breakpoint 1, main', 4))
check('problem 3: the session ends with x', GDB_STEPS[-1]['text'], '$2 = 0.99999999999999989')

# ── The Short ──
SHORT_CRASH = pick('RUN_SHORT_CODES', ('$ ./codes', 2))
SHORT_BUILD = pick('RUN_SHORT_CODES', ('$ g++ -std=c++23 -O2 -g', 2))
SHORT_GDB = pick('RUN_SHORT_CODES', ('(gdb) run', 1), ('Program received', 5))
SHORT_PRINT = pick('RUN_SHORT_CODES', ('(gdb) print i', 2))
check('short: compiles without a word, then crashes', (out('RUN_SHORT_CODES', 0), SHORT_CRASH[1]['text']), ([], 'Segmentation fault (core dumped)'))
check('short: line seven', bool(re.fullmatch(r'#0  0x[0-9a-f]{16} in main \(\) at codes\.cpp:7', SHORT_GDB[-1]['text'])), True)
check('short: line 7 is the loop', src['CODES_CPP'][6], '    while (codes[i] != 7777) {')
check_range('short: "over fifteen thousand"', int(SHORT_PRINT[1]['text'].split()[-1]), 15_000, 16_000)
check('short: two codes', src['CODES_CPP'][4], '    std::vector<int> codes{4071, 1180};')
check('short: fixed', [o for _, o in outputs(ses['RUN_SHORT_FIXED'])], [[], ['stopped at 2']])
check('the Short programs fit its card (40 characters)', max(len(l) for k in ('CODES_CPP', 'CODES_FIXED_CPP') for l in src[k]) <= 40, True)
check('every source fits the code card (60 characters)', [k for k, s in src.items() if max(len(l) for l in s) > 60], [])

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp12-debugging/code/make_cpp12_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and tool versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output; `input` = the column where typing into the debugger starts).'))
TRIM = 'whole rows, … where rows were left out'
parts += [
    ts('CODES', CODES, 'The four locker codes (lockers.cpp line 13).'),
    ts('CRASH_I', CRASH_I, 'Where the loop was when it crashed: `print i` (output_lockers_gdb.txt).'),
    ts('GDB_CRASH', GDB_CRASH, f'S01, S06: build with -g, run, bt (output_lockers_gdb.txt; {TRIM}).'),
    ts('GDB_LOOK', GDB_LOOK, 'S06, S07: print i, print codes (output_lockers_gdb.txt).'),
    ts('CHECKED_RUN', CHECKED_RUN, "S07: the build without -O2, stopped by the library's index check (output_lockers_checked.txt; whole rows)."),
    ts('GDB_CHECKED', GDB_CHECKED, f'S07: the seven-frame backtrace, up 5, print i, print codes (output_lockers_checked.txt; {TRIM}).'),
    ts('FRAMES', FRAMES, "S07: the same seven frames, one entry each; `ours` = it's in lockers.cpp."),
    ts('TOTAL_ERRORS', TOTAL_ERRORS, "S04: the three errors of errors/total.cpp (output_total.txt)."),
    ts('WALL_LINES', WALL_LINES, 'S05: how many lines of errors one wrong line gives (output_players.txt).'),
    ts('WALL_BARS', WALL_BARS, 'S05: the length of every line of the wall in characters, cut at 160 (output_players_wall.txt): one bar each.'),
    ts('WALL_OURS', WALL_OURS, 'S05: which of those lines name players.cpp (0-based).'),
    ts('SCORES', SCORES, 'The four scores of average.cpp, total.cpp and above.cpp.'),
    ts('GDB_AVERAGE', GDB_AVERAGE, f'S10: the stepping session (output_average_gdb.txt; {TRIM}).'),
    ts('STEP_LINES', STEP_LINES, "S10: the lines of average.cpp the program is paused at, in order (the film's pictures)."),
    ts('GDB_LIVES', GDB_LIVES, f'S12, S13: the watchpoint session (output_lives_gdb.txt; {TRIM}).'),
    ts('LIVES_MEMORY', LIVES_MEMORY, "S12: Ada's memory after round three (`print p`, output_lives_gdb.txt)."),
    ts('LINE_TABLE', LINE_TABLE, "S06, S13: where average.cpp's lines 5 to 7 start (output_line_table.txt, the first row of each line)."),
    ts('BREAK_BYTES', BREAK_BYTES, 'S13: the four bytes at line 5, in the file (objdump) and in the running program with the breakpoint set (peek.sh).'),
    ts('DEBUGGERS', DEBUGGERS, 'S15: the same button in gdb, lldb, and VS Code / Visual Studio (third column: default keys and names from their documentation).'),
    ts('LLDB_LIVES', LLDB_LIVES, f'S15: the same watchpoint in lldb (output_lives_lldb.txt; {TRIM}).'),
    ts('COIN_STEPS', COIN_STEPS, 'S17: 87 cents, coin by coin; the last `after` is what is left over.'),
    ts('GDB_STEPS', GDB_STEPS, f'S18: Ctrl+C, then a breakpoint with a condition (output_steps_gdb.txt; {TRIM}).'),
    ts('X_PAUSED', X_PAUSED, 'S18: x when Ctrl+C arrived (different in every run).'),
    ts('X_TENTH', X_TENTH, 'S18: x after ten steps of 0.1.'),
    ts('SHORT_CRASH', SHORT_CRASH, 'Short S01: the crash (output_short_codes.txt).'),
    ts('SHORT_BUILD', SHORT_BUILD, 'Short S02: build with -g, open gdb (output_short_codes.txt).'),
    ts('SHORT_GDB', SHORT_GDB, f'Short S03: run, bt (output_short_codes.txt; {TRIM}).'),
    ts('SHORT_PRINT', SHORT_PRINT, 'Short S04: print i (output_short_codes.txt).'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
