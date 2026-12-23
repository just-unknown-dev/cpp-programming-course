#!/usr/bin/env python3
"""CPP08: turn this folder's sources and saved runs into remotion/src/episodes/cpp08/cpp08Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp08_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import itertools
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp08' / 'cpp08Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name, typed=()):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output. `typed` lists, in order, the lines typed at the keyboard (run.sh's `typed`); the
    prompt row that ends with each one gets `input`: the column where the typing starts. An empty string is a bare
    Enter, and '^D' is Ctrl+D (nothing shows): their `input` is the end of the prompt."""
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
        if not todo or r['kind'] != 'out':
            continue
        want = '' if todo[0] in ('', '^D') else todo[0]
        m = re.match(r'^(Your answer:|Pick 1, 2 or 3:) ?(.*)$', r['text'])
        if m and m.group(2) == want:
            if not want:
                r['text'] = m.group(1) + ' '
            r['input'] = len(r['text']) - len(want)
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


def check_range(name, got, lo, hi):
    if not lo <= got < hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'RAND_CPP': 'rand.cpp',
    'STEP1_CPP': 'step1.cpp',
    'PICK_CPP': 'pick.cpp',
    'STEP2_CPP': 'step2.cpp',
    'DICE_SEED_CPP': 'dice_seed.cpp',
    'DICE_CPP': 'dice.cpp',
    'MODULO_CPP': 'modulo.cpp',
    'ENGINE_CPP': 'engine.cpp',
    'FAIR_CPP': 'fair.cpp',
    'STEP4_CPP': 'step4.cpp',
    'STEP5_CPP': 'step5.cpp',
    'STEP5_COPY_CPP': 'step5_copy.cpp',
    'POSITIONS_CPP': 'positions.cpp',
    'QUIZ_CPP': 'quiz.cpp',
    'DICE_TIME_CPP': 'dice_time.cpp',
    'PICK_CLEAR_CPP': 'pick_clear.cpp',
    'SHUFFLES_CPP': 'shuffles.cpp',
    'SHORT_DICE_CPP': 'short_dice.cpp',
}

GAME = ('b', 'a', 'b', 'a', 'a')  # what run.sh types into step5 and quiz
# name -> (file, the lines typed at the keyboard, in order; see run.sh)
SESSIONS = {
    'RUN_RAND': ('output_rand.txt', ()),
    'RUN_STEP1': ('output_step1.txt', ()),
    'RUN_PICK_LOOP': ('output_pick_loop.txt', ('b',)),
    'RUN_STEP2': ('output_step2.txt', ('banana', '9', '', 'b')),
    'RUN_STEP2_EOF': ('output_step2_eof.txt', ('^D',)),
    'RUN_DICE_SEED': ('output_dice_seed.txt', ()),
    'RUN_ENGINE': ('output_engine.txt', ()),
    'RUN_DICE': ('output_dice.txt', ()),
    'RUN_MODULO': ('output_modulo.txt', ()),
    'RUN_FAIR': ('output_fair.txt', ()),
    'RUN_STEP4': ('output_step4.txt', ('a', 'c')),
    'RUN_STEP5': ('output_step5.txt', GAME),
    'RUN_STEP5_COPY': ('output_step5_copy.txt', ('b',) * 5),
    'RUN_STEP5_COPY_CLANG': ('output_step5_copy_clang.txt', ()),
    'RUN_STEP5_DIFF': ('output_step5_diff.txt', ()),
    'RUN_POSITIONS': ('output_positions.txt', ()),
    'RUN_QUIZ_FIRST': ('output_quiz_first.txt', ()),
    'RUN_QUIZ_DIFF': ('output_quiz_diff.txt', ()),
    'RUN_QUIZ': ('output_quiz.txt', GAME),
    'RUN_DICE_TIME': ('output_dice_time.txt', ()),
    'RUN_PICK_CLEAR': ('output_pick_clear.txt', ('b', '9', '2')),
    'RUN_SHUFFLES': ('output_shuffles.txt', ()),
    'RUN_SHORT_RAND': ('output_short_rand.txt', ()),
    'RUN_SHORT_DICE': ('output_short_dice.txt', ()),
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f, t) for k, (f, t) in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(ses[key]) if c == command]


# ── Slices: the parts of a file a card shows, with their real line numbers ──
def cut(key, start, end):
    """Lines from the first one that starts with `start` to the next one equal to or starting with `end`, 1-based."""
    ls = src[key]
    a = next(i for i, l in enumerate(ls) if l.startswith(start))
    b = next(i for i, l in enumerate(ls) if i >= a and l.startswith(end))
    return {'file': SOURCES[key], 'startLine': a + 1, 'lines': ls[a:b + 1]}


SLICES = {
    'STEP1_BODY': {'file': 'step1.cpp', 'startLine': 5, 'lines': src['STEP1_CPP'][4:]},
    'READ_CHOICE': cut('STEP2_CPP', '// Asks for a letter', '}'),
    'ASK_SHOW': cut('STEP4_CPP', 'bool ask(', '    }'),
    'ASK_CHECK': cut('STEP4_CPP', '    const int pick', '}'),
    'STEP4_MAIN': cut('STEP4_CPP', 'int main', '}'),
    'PLAY_SETUP': cut('STEP5_CPP', 'void play(', '    }'),
    'PLAY_LOOP': cut('STEP5_CPP', '    for (const Question& q', '    }'),
    'PLAY_SUMMARY': cut('STEP5_CPP', '    std::println("\\nScore', '}'),
    'COPY_ASK_SHOW': cut('STEP5_COPY_CPP', 'bool ask(', '    }'),
    'REF_ASK_SHOW': cut('STEP5_CPP', 'bool ask(', '    }'),
    'QUIZ_CLOCK_START': cut('QUIZ_CPP', '    const auto start', '    int best'),
    'QUIZ_CLOCK_END': cut('QUIZ_CPP', '    const std::chrono::duration', '}'),
    'QUIZ_MAIN': cut('QUIZ_CPP', 'int main', '}'),
    'QUIZ_TOP': cut('QUIZ_CPP', 'struct Question', '         {"puts 7'),
    'NAIVE': cut('SHUFFLES_CPP', 'void naive', '}'),
    'FISHER_YATES': cut('SHUFFLES_CPP', 'void fisher_yates', '}'),
    'SHORT_DICE_MAIN': cut('SHORT_DICE_CPP', 'int main', '}'),
}
check('slices: at most 16 lines each (a 28 px card)', max(len(s['lines']) for s in SLICES.values()) <= 16, True)
check('step1: the body starts at the struct', SLICES['STEP1_BODY']['lines'][0], 'struct Question {')
check('slices: at most 60 characters wide', max(len(l) for s in SLICES.values() for l in s['lines']) <= 60, True)
check('sources: at most 60 characters wide', max(len(l) for s in src.values() for l in s) <= 60, True)

# ── The steps are the finished program: the same functions, line for line ──
Q = src['QUIZ_CPP']


def block(key, start, end='}'):
    ls = src[key]
    a = next(i for i, l in enumerate(ls) if l.startswith(start))
    b = next(i for i, l in enumerate(ls) if i >= a and l == end)
    return ls[a:b + 1]


for key, start, end in [('STEP1_CPP', 'struct Question', '};'), ('STEP2_CPP', 'int read_choice', '}'),
                        ('STEP4_CPP', 'struct Question', '};'), ('STEP4_CPP', 'int read_choice', '}'),
                        ('STEP4_CPP', 'bool ask(', '}'), ('STEP5_CPP', 'std::vector<Question> load', '}'),
                        ('STEP5_CPP', 'bool ask(', '}'), ('STEP5_CPP', 'int read_choice', '}')]:
    check(f'{key} {start}: the same as in quiz.cpp', block(key, start, end), block('QUIZ_CPP', start, end))
clock = [l for l in block('QUIZ_CPP', 'void play(') if l not in block('STEP5_CPP', 'void play(')]
check('step 6 adds only the clock to play()', [l.strip() for l in clock], [
    'const auto start = std::chrono::steady_clock::now();', 'const std::chrono::duration<double> time =',
    'std::chrono::steady_clock::now() - start;', 'std::println("Time: {:.1f} s", time.count());'])
check('quiz.cpp: "about a hundred and twenty lines"', len(Q), 120)
check('quiz.cpp: main has three lines', len(block('QUIZ_CPP', 'int main')) - 2, 3)
bank = re.findall(r'^ {8}\{"', '\n'.join(block('QUIZ_CPP', 'std::vector<Question> load')), re.M)
check('ten questions', len(bank), 10)
diff = [i for i, (a, b) in enumerate(zip(src['STEP5_CPP'], src['STEP5_COPY_CPP'])) if a != b]
check('step5_copy: one line differs', len(diff), 1)
check('step5_copy: by one &', src['STEP5_CPP'][diff[0]].replace('mt19937&', 'mt19937'), src['STEP5_COPY_CPP'][diff[0]])
check("pick.cpp is episode 5's", src['PICK_CPP'],
      [l.rstrip() for l in (HERE.parents[1] / 'cpp05-loops/code/pick.cpp').read_text(encoding='utf-8').rstrip('\n').split('\n')])

# The finished program as an outline: each part and its line numbers (for the program map).
QUIZ_PARTS = []
for name, start, end in [('#include', '#include <algorithm>', '#include <vector>'), ('Question', 'struct Question', '};'),
                         ('load_questions', 'std::vector<Question> load', '}'), ('read_choice', 'int read_choice', '}'),
                         ('ask', 'bool ask(', '}'), ('play', 'void play(', '}'), ('main', 'int main', '}')]:
    a = next(i for i, l in enumerate(Q) if l.startswith(start))
    b = next(i for i, l in enumerate(Q) if i >= a and l == end)
    QUIZ_PARTS.append({'name': name, 'from': a + 1, 'to': b + 1})

# ── S01: the cold open ──
check('rand', runs('RUN_RAND', './rand'), [['2 5 4 2 6'], ['2 5 4 2 6']])

# ── S05–S08: the question, the loop that never stops, reading a line ──
check('step1', runs('RUN_STEP1', './step1'), [['What is 7 / 2?', '  a) 3', '  b) 3.5', '  c) 4']])
loop = runs('RUN_PICK_LOOP', './pick')[0]
LOOP_MORE = int(re.fullmatch(r'\[\.\.\. (\d+) more prompts \.\.\.\]', loop[2]).group(1))
check('pick loop: the rows', (loop[0], loop[1], loop[3]), ('Pick 1, 2 or 3: b', ' '.join(['Pick 1, 2 or 3:'] * 8), '^C'))
check_range('pick loop: "hundreds of thousands of times"', LOOP_MORE, 200_000, 1_000_000)
check('step2', runs('RUN_STEP2', './step2'), [['Your answer: banana', 'Type one of the letters.', 'Your answer: 9',
                                               'Type one of the letters.', 'Your answer: ', 'Type one of the letters.',
                                               'Your answer: b', 'You picked number 1.']])
check('step2, Ctrl+D', runs('RUN_STEP2_EOF', './step2'), [['Your answer: ', 'No more input.']])
check("'b' - 'a'", ord('b') - ord('a'), 1)

# ── S09–S11: seeds and a fair range ──
seed_runs = runs('RUN_DICE_SEED', './dice_seed')
check('the same seed, the same dice', seed_runs, [['5 4 4 2 3'], ['5 4 4 2 3']])
for key, cmd in [('RUN_DICE', './dice'), ('RUN_SHORT_DICE', './go')]:
    a, b = runs(key, cmd)
    check(f'{key}: five dice, twice', [bool(re.fullmatch(r'[1-6]( [1-6]){4}', x[0])) for x in (a, b)], [True, True])
    check(f'{key}: the two runs differ', a != b, True)
eng_gcc, eng_clang = runs('RUN_ENGINE', './engine')
check('the same seed, two libraries: the same engine numbers', eng_gcc[0], eng_clang[0])
check('the same seed, two libraries: different dice', eng_gcc[1] != eng_clang[1], True)
check('modulo', runs('RUN_MODULO', './modulo'), [['rand() goes up to 2147483647', '65.0% in the low half']])
check('fair', runs('RUN_FAIR', './fair'), [['49.9% in the low half']])
RAND_MAX, N = 2_147_483_647, 1_500_000_000
FOLD = {'randMax': RAND_MAX, 'n': N, 'half': N // 2, 'wrapped': RAND_MAX + 1 - N}
check('fold: 647,483,648 numbers get a second chance', FOLD['wrapped'], 647_483_648)
check('fold: that is 65 percent in the low half', round(100 * (FOLD['half'] + FOLD['wrapped']) / (RAND_MAX + 1)), 65)


# ── S12–S14, S17: the games ──
def game(rows):
    """A run of the game → its questions: text, options, what was typed, the right letter and the replies."""
    qs = []
    for r in rows:
        t = r['text']
        if m := re.match(r'^  ([a-z])\) (.+)$', t):
            qs[-1]['options'].append(m.group(2))
        elif t.startswith('Your answer: '):
            qs[-1]['typed'] = t[len('Your answer: '):]
        elif t == 'Right!':
            qs[-1]['right'] = qs[-1]['typed']
        elif m := re.match(r"^No, it's (.+)\.$", t):
            qs[-1]['right'] = 'abc'[qs[-1]['options'].index(m.group(1))]
        elif m := re.match(r'^(\d) in a row!$', t):
            qs[-1]['streak'] = int(m.group(1))
        elif r['kind'] == 'out' and t and not re.match(r'^(Score|Best streak|Time): ', t):
            qs.append({'text': t, 'options': []})
    return qs


step4 = game(ses['RUN_STEP4'])
check('step4: the options move, the right answer is a, then c', [(q['options'], q['right'], q['typed']) for q in step4],
      [(['3', '4', '3.5'], 'a', 'a'), (['4', '3.5', '3'], 'c', 'c')])
QUIZ_GAME = game(ses['RUN_QUIZ'])
check('the game: the questions', [q['text'] for q in QUIZ_GAME], [
    'Which function does every program need?', 'How many turns? for (int i = 0; i <= 5; ++i)', 'What is 17 % 5?',
    "Which parameter can change the caller's x?", 'How many bytes is an int here?'])
check('the game: typed', [q['typed'] for q in QUIZ_GAME], list(GAME))
check('the game: the right letters', [q['right'] for q in QUIZ_GAME], ['b', 'c', 'b', 'a', 'a'])
check('the game: the answers', [q['options']['abc'.index(q['right'])] for q in QUIZ_GAME], ['main', '6', '2', 'int& x', '4'])
check('the game: "I\'ll say five"', QUIZ_GAME[1]['options'][0], '5')
check('the game: the streaks', [q.get('streak') for q in QUIZ_GAME], [None, None, None, 2, 3])
out = runs('RUN_QUIZ', './quiz')[0]
check('the game: the score', out[-3:-1], ['Score: 4 of 5', 'Best streak: 3'])
QUIZ_TIME = float(re.fullmatch(r'Time: (\d+\.\d) s', out[-1]).group(1))
check_range('the game: "about fourteen seconds"', QUIZ_TIME, 13.5, 14.5)
check('step5 plays the same game, without the clock', runs('RUN_STEP5', './step5')[0], out[:-1])
COPY_GAME = game(ses['RUN_STEP5_COPY'])
check('the copied engine: the right answer is always b', [q['right'] for q in COPY_GAME], ['b'] * 5)
check('the copied engine: the same questions', [q['text'] for q in COPY_GAME], [q['text'] for q in QUIZ_GAME])
check('the copied engine: five of five', runs('RUN_STEP5_COPY', './step5_copy')[0][-2:], ['Score: 5 of 5', 'Best streak: 5'])
# every question's options in the bank's order (the right one first) → where the shuffle put them: the same way each time
bank_options = {t: re.findall(r'"([^"]*)"', o) for t, o in
                re.findall(r'\{"([^"]*)",\s*\{([^}]*)\}\}', '\n'.join(Q))}
COPY_ORDERS = [[bank_options[q['text']].index(o) for o in q['options']] for q in COPY_GAME]
check('the copied engine: every question shuffled the same way', len({tuple(o) for o in COPY_ORDERS}), 1)
check('by reference: not the same way', len({tuple(bank_options[q['text']].index(o) for o in q['options']) for q in QUIZ_GAME}) > 1, True)
check('the copied engine: no warnings (g++ -Wall -Wextra)', outputs(ses['RUN_STEP5_COPY'])[0],
      ['g++ -std=c++23 -Wall -Wextra -o step5_copy step5_copy.cpp', []])
check('the copied engine: no warnings (clang++ -Wall -Wextra)', outputs(ses['RUN_STEP5_COPY_CLANG'])[0][1], [])

POSITIONS = {k: [int(x) for x in l.split(':')[1].split()] for k, l in zip(('copied', 'byReference'), runs('RUN_POSITIONS', './positions')[0])}
check('the copied engine: "the original never moves on"', POSITIONS, {'copied': [5] * 6, 'byReference': [5, 6, 7, 8, 9, 10]})

# ── S15: two starts, two games ──
first = runs('RUN_QUIZ_FIRST', './quiz < /dev/null | head -n 5')
check('two starts: a question and three options each', [len(f) for f in first], [5, 5])
check('two starts: two different first questions (if not, run run.sh again)', first[0] != first[1], True)
check('the recorded game: only the seed line differs', outputs(ses['RUN_QUIZ_DIFF'])[0][1],
      ['118c118', '<     std::mt19937 rng{device()};', '---', '>     std::mt19937 rng{231};'])

# ── S18: in older code ──
a, b = runs('RUN_DICE_TIME', './dice_time')
check('srand(time) twice in a second: the same dice', a == b, True)
check('clear and ignore', runs('RUN_PICK_CLEAR', './pick_clear'),
      [['Pick 1, 2 or 3: b', 'Pick 1, 2 or 3: 9', 'Pick 1, 2 or 3: 2', 'You picked 2.']])

# ── S19–S20: interview corner ──
SHUFFLE_COUNTS = []
for l in runs('RUN_SHUFFLES', './shuffles')[0][1:]:
    o, n, f = l.split()
    SHUFFLE_COUNTS.append({'order': o, 'naive': int(n), 'fisherYates': int(f)})
check('600,000 shuffles each', [sum(c[k] for c in SHUFFLE_COUNTS) for k in ('naive', 'fisherYates')], [600_000, 600_000])
naive = sorted(c['naive'] for c in SHUFFLE_COUNTS)
check('naive: three orders "about eighty-nine thousand"', all(88_000 <= n < 90_000 for n in naive[:3]), True)
check('naive: three orders "about a hundred and eleven thousand"', all(110_500 <= n < 111_500 for n in naive[3:]), True)
check('publish.md: the lowest and highest counts', (naive[0], naive[-1], min(c['fisherYates'] for c in SHUFFLE_COUNTS), max(c['fisherYates'] for c in SHUFFLE_COUNTS)),
      (88_514, 111_236, 99_773, 100_272))
check('Fisher-Yates: "about a hundred thousand" each', all(99_000 <= c['fisherYates'] < 101_000 for c in SHUFFLE_COUNTS), True)


def paths(choices):
    """Every way the swaps can go (`choices[i]` = the slots card i may swap with) → how many end in each order."""
    count = {c['order']: 0 for c in SHUFFLE_COUNTS}
    for picks in itertools.product(*[js for _, js in choices]):
        deck = list('ABC')
        for (i, _), j in zip(choices, picks):
            deck[i], deck[j] = deck[j], deck[i]
        count[''.join(deck)] += 1
    return count


SHUFFLE_PATHS = {'naive': paths([(0, range(3)), (1, range(3)), (2, range(3))]),
                 'fisherYates': paths([(2, range(3)), (1, range(2))])}
check('naive: 27 paths, 4 or 5 per order', (sum(SHUFFLE_PATHS['naive'].values()), sorted(SHUFFLE_PATHS['naive'].values())), (27, [4, 4, 4, 5, 5, 5]))
check('naive: the orders with 5 paths are the common ones', {o for o, n in SHUFFLE_PATHS['naive'].items() if n == 5},
      {c['order'] for c in SHUFFLE_COUNTS if c['naive'] > 100_000})
check('Fisher-Yates: 6 paths, one per order', sorted(SHUFFLE_PATHS['fisherYates'].values()), [1] * 6)

# ── The Short ──
check('short rand', runs('RUN_SHORT_RAND', './go'), [['2 5 4 2 6'], ['2 5 4 2 6']])
for k in ('RAND_CPP', 'SHORT_DICE_CPP'):
    check(f'{k} fits the Short card (40 characters)', max(len(l) for l in src[k]) <= 40, True)

# ── The Act I review set (review/) ──
check('seven review problems', sorted(p.name[0] for p in (HERE / 'review').glob('*.cpp')), list('1234567'))

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp08-project-terminal-quiz-game/code/make_cpp08_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, s in SLICES.items():
    parts.append(ts(k, s, f'Lines {s["startLine"]}-{s["startLine"] + len(s["lines"]) - 1} of code/{s["file"]}: pass `lines` and `startLine` to CppCodeCard.'))
for k, (f, t) in SESSIONS.items():
    note = ' Rows with `input` were typed at the keyboard from that column on.' if t else ''
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).{note}'))
parts += [
    ts('LOOP_MORE', LOOP_MORE, 'pick.cpp with a letter typed in: how many more prompts it printed in 0.3 s, before Ctrl+C (output_pick_loop.txt).'),
    ts('QUIZ_PARTS', QUIZ_PARTS, 'quiz.cpp as an outline: each part and its first and last line.'),
    ts('QUIZ_GAME', QUIZ_GAME, 'The played game (output_quiz.txt): each question, its options as printed (a, b, c), the letter typed, the right letter, and the streak message if one was printed.'),
    ts('QUIZ_TIME', QUIZ_TIME, "The played game's own clock, in seconds (output_quiz.txt; typed by run.sh, one answer every 2.8 s)."),
    ts('COPY_GAME', COPY_GAME, 'The same game with the engine copied into ask() (output_step5_copy.txt): the right letter is always b.'),
    ts('COPY_ORDER', COPY_ORDERS[0], 'How every question of COPY_GAME was shuffled: position a, b, c shows option number … of the bank (0 = the right one).'),
    ts('POSITIONS', POSITIONS, "How many numbers play()'s engine has handed out after the ten questions are shuffled, then after each of five calls that shuffle three options (output_positions.txt): with the engine copied into the function, and by reference."),
    ts('FOLD', FOLD, 'rand() % n: the biggest number from rand() here, n, its half, and how many numbers above n wrap around to the bottom.'),
    ts('SHUFFLE_COUNTS', SHUFFLE_COUNTS, 'shuffles.cpp: how often each order came up in 600,000 shuffles (output_shuffles.txt).'),
    ts('SHUFFLE_PATHS', SHUFFLE_PATHS, 'How many of the equally likely ways the swaps can go end in each order (counted by make_cpp08_data.py): 27 for the naive shuffle, 6 for Fisher-Yates.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SLICES)} slices, {len(SESSIONS)} sessions; every narrated number checked')
