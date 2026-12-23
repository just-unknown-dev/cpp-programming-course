#!/usr/bin/env python3
"""CPP13: turn this folder's sources and saved runs into remotion/src/episodes/cpp13/cpp13Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp13_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp13' / 'cpp13Data.ts'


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


SOURCES = {
    'HAND_CHECKS_CPP': 'hand_checks.cpp',
    'ASSERTS_CPP': 'asserts.cpp',
    'BIGGEST_HPP': 'biggest/biggest.hpp',
    'BIGGEST_ZERO_CPP': 'biggest/biggest.cpp',
    'BIGGEST_TEST_CPP': 'biggest/biggest_test.cpp',
    'BIGGEST_FIXED_CPP': 'biggest_fixed/biggest.cpp',
    'CMAKELISTS': 'biggest_fixed/CMakeLists.txt',
    'BIGGEST_DECK_CPP': 'biggest_deck/biggest.cpp',
    'DECK_TEST_CPP': 'biggest_deck/biggest_test.cpp',
    'DIGITS_HPP': 'digits/digits.hpp',
    'DIGITS_FIXED_HPP': 'digits/fixed/digits.hpp',
    'EXPECT_TEST_CPP': 'digits/expect_test.cpp',
    'ASSERT_TEST_CPP': 'digits/assert_test.cpp',
    'BUG_FROM_ZERO_CPP': 'bugs/from_zero.cpp',
    'BUG_FROM_MINUS_1000_CPP': 'bugs/from_minus_1000.cpp',
    'BUG_FROM_ONE_CPP': 'bugs/from_one.cpp',
    'BUG_STOPS_EARLY_CPP': 'bugs/stops_early.cpp',
    'BUG_NEIGHBOUR_CPP': 'bugs/neighbour.cpp',
    'DOUBLES_TEST_CPP': 'doubles_test.cpp',
    'ANAGRAM_HPP': 'anagram/anagram.hpp',
    'ANAGRAM_TEST_CPP': 'anagram/anagram_test.cpp',
    'ANAGRAM_STUB_CPP': 'anagram/1_stub/anagram.cpp',
    'ANAGRAM_SORTED_CPP': 'anagram/2_sorted/anagram.cpp',
    'ANAGRAM_COUNT_CPP': 'anagram/3_count/anagram.cpp',
    'ANAGRAM_LEFTOVERS_CPP': 'anagram/4_leftovers/anagram.cpp',
    'ANAGRAM_FIXED_CPP': 'anagram/5_fixed/anagram.cpp',
    'ANAGRAM_TEST_Z_CPP': 'anagram/5_fixed/anagram_test.cpp',
    'SLOW_CPP': 'anagram/random/slow.cpp',
    'RANDOM_TEST_CPP': 'anagram/random/random_test.cpp',
    'POSITION_CHECKS_CPP': 'position_checks.cpp',
    'SHORT_THREE_CPP': 'short/three.cpp',
    'SHORT_FOUR_CPP': 'short/four.cpp',
    'SHORT_FIXED_CPP': 'short/fixed.cpp',
}

SESSIONS = {
    'RUN_HAND_CHECKS': 'output_hand_checks.txt',
    'RUN_ASSERTS': 'output_asserts.txt',
    'RUN_RED': 'output_red.txt',
    'RUN_LIST': 'output_list.txt',
    'RUN_GREEN': 'output_green.txt',
    'RUN_EXPECT': 'output_expect.txt',
    'RUN_ASSERT': 'output_assert.txt',
    'RUN_DIGITS_FIXED': 'output_digits_fixed.txt',
    'RUN_CONFIGURE': 'output_configure.txt',
    'RUN_CTEST': 'output_ctest.txt',
    'RUN_CTEST_RED': 'output_ctest_red.txt',
    'RUN_DECK': 'output_deck.txt',
    'RUN_DOUBLES': 'output_doubles.txt',
    'RUN_ANAGRAM_STUB': 'output_anagram_1_stub.txt',
    'RUN_ANAGRAM_SORTED': 'output_anagram_2_sorted.txt',
    'RUN_ANAGRAM_COUNT': 'output_anagram_3_count.txt',
    'RUN_ANAGRAM_LEFTOVERS': 'output_anagram_4_leftovers.txt',
    'RUN_COVERAGE': 'output_coverage.txt',
    'RUN_RANDOM_RED': 'output_random_red.txt',
    'RUN_ANAGRAM_Z_RED': 'output_anagram_5_red.txt',
    'RUN_ANAGRAM_FIXED': 'output_anagram_5_fixed.txt',
    'RUN_RANDOM_GREEN': 'output_random_green.txt',
    'RUN_POSITION': 'output_position.txt',
    'RUN_SHORT_THREE': 'output_short_three.txt',
    'RUN_SHORT_FOUR': 'output_short_four.txt',
    'RUN_SHORT_FIXED': 'output_short_fixed.txt',
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f) for k, f in SESSIONS.items()}


def out(key, command=None):
    """The output lines of one command in a session (the last command, if it isn't named)."""
    groups = outputs(ses[key])
    return next(o for c, o in groups if c == command) if command else groups[-1][1]


def line(key, number, text):
    """Line `number` of a source (counted from 1, as on screen) is exactly `text`, apart from its indent."""
    check(f'{SOURCES[key]}:{number}', src[key][number - 1].strip(), text)


def trim(key, wanted):
    """Whole rows of a session, in order: the first row after the previous one that starts with each `wanted` text.
    A `…` row stands where rows were left out."""
    rows, res, at = ses[key], [], 0
    for w in wanted:
        i = next((i for i in range(at, len(rows)) if rows[i]['text'].startswith(w)), None)
        if i is None:
            raise SystemExit(f'{key}: no row starts with {w!r} after row {at}')
        if i > at and any(r['text'] for r in rows[at:i]):
            res.append({'kind': 'out', 'text': '…'})
        res.append(rows[i])
        at = i + 1
    if any(r['text'] for r in rows[at:]):
        res.append({'kind': 'out', 'text': '…'})
    return res


def passed(key, n):
    """How many tests a GoogleTest run says passed."""
    want = f'[  PASSED  ] {n} test{"" if n == 1 else "s"}.'
    check(f'{key}: {want}', any(r['text'] == want for r in ses[key]), True)


BUILD = 'g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest'
BRIEF = './tests --gtest_brief=1'

# ── S01: three checks by hand, and a fourth ──
check('hand checks', out('RUN_HAND_CHECKS', './hand_checks'), ['9', '5', '30', '0'])
check('hand checks: no warning', outputs(ses['RUN_HAND_CHECKS'])[0],
      ['g++ -std=c++23 -Wall -Wextra -o hand_checks hand_checks.cpp', []])
for n, t in ((13, 'std::println("{}", biggest({3, 9, 2}));'), (14, 'std::println("{}", biggest({5}));'),
             (15, 'std::println("{}", biggest({10, 20, 30}));'), (16, 'std::println("{}", biggest({-3, -7, -1}));')):
    line('HAND_CHECKS_CPP', n, t)
check('zero is not in the list, and minus one is the biggest', (0 in (-3, -7, -1), max(-3, -7, -1)), (False, -1))

# ── S04: asserts ──
check('asserts', out('RUN_ASSERTS'),
      ["asserts: asserts.cpp:7: int main(): Assertion `biggest({-3, -7, -1}) == -1' failed.", 'Aborted (core dumped)'])
for n, t in ((6, 'assert(biggest({3, 9, 2}) == 9);'), (7, 'assert(biggest({-3, -7, -1}) == -1);'),
             (8, 'assert(biggest({5}) == 5);')):
    line('ASSERTS_CPP', n, t)

# ── S05–S07: GoogleTest, red and green ──
line('BIGGEST_TEST_CPP', 4, 'TEST(Biggest, NormalList) {')
line('BIGGEST_TEST_CPP', 8, 'TEST(Biggest, AllNegative) {')
line('BIGGEST_TEST_CPP', 9, 'EXPECT_EQ(biggest({-3, -7, -1}), -1);')
line('BIGGEST_ZERO_CPP', 4, 'int best = 0;')
line('BIGGEST_FIXED_CPP', 4, 'int best = numbers[0];')
check('the build command', [r['text'] for r in ses['RUN_RED'] if r['kind'] == 'cmd'], [BUILD, './tests', 'echo $?'])
check('the list', out('RUN_LIST')[1:], ['Biggest.', '  NormalList', '  AllNegative', '  OneNumber'])
red = out('RUN_RED', './tests')
at = red.index('biggest_test.cpp:9: Failure')
check('red: the report', red[at:at + 5], ['biggest_test.cpp:9: Failure', 'Expected equality of these values:',
                                          '  biggest({-3, -7, -1})', '    Which is: 0', '  -1'])
passed('RUN_RED', 2)
check('red: one failed', '[  FAILED  ] 1 test, listed below:' in red, True)
check('red: exit code', out('RUN_RED', 'echo $?'), ['1'])
passed('RUN_GREEN', 3)
check('green: exit code', out('RUN_GREEN', 'echo $?'), ['0'])
MAIN_ROW = 'Running main() from ./googletest/src/gtest_main.cc'
RED_SHORT = trim('RUN_RED', ['./tests', MAIN_ROW, '[==========] Running 3 tests', '[ RUN      ] Biggest.NormalList',
                             '[       OK ] Biggest.NormalList', '[ RUN      ] Biggest.AllNegative',
                             'biggest_test.cpp:9: Failure', 'Expected equality', '  biggest({-3, -7, -1})',
                             '    Which is: 0', '  -1', '[  FAILED  ] Biggest.AllNegative', '[ RUN      ] Biggest.OneNumber',
                             '[       OK ] Biggest.OneNumber', '[  PASSED  ] 2 tests.', '[  FAILED  ] 1 test, listed below:',
                             '[  FAILED  ] Biggest.AllNegative'])
GREEN_SHORT = trim('RUN_GREEN', ['./tests', '[       OK ] Biggest.NormalList', '[       OK ] Biggest.AllNegative',
                                 '[       OK ] Biggest.OneNumber', '[  PASSED  ] 3 tests.'])

# ── S08: EXPECT carries on, ASSERT leaves the test ──
line('EXPECT_TEST_CPP', 6, 'EXPECT_EQ(result.size(), 1);')
line('EXPECT_TEST_CPP', 7, 'EXPECT_EQ(result[0], 0);')
line('ASSERT_TEST_CPP', 6, 'ASSERT_EQ(result.size(), 1);')
check('expect_test and assert_test differ in line 6 only',
      [i + 1 for i, (a, b) in enumerate(zip(src['EXPECT_TEST_CPP'], src['ASSERT_TEST_CPP'])) if a != b], [6])
exp = out('RUN_EXPECT')
ASSERTION_END = "Assertion '__n < this->size()' failed."
ASSERTION_ROW = next(l for l in exp if l.endswith(ASSERTION_END))
check('expect: crashes', exp[-1], 'Aborted (core dumped)')
check('expect: the second card is never played', any('FourHundredAndSeven' in l for l in exp), False)
EXPECT_SHORT = trim('RUN_EXPECT', ['./tests', '[ RUN      ] Digits.Zero', 'expect_test.cpp:6: Failure', 'Expected equality',
                                   '  result.size()', '    Which is: 0', '  1', ASSERTION_ROW, 'Aborted (core dumped)'])
ASSERT_SHORT = trim('RUN_ASSERT', ['./tests', '[ RUN      ] Digits.Zero', 'assert_test.cpp:6: Failure', 'Expected equality',
                                   '  result.size()', '    Which is: 0', '  1', '[  FAILED  ] Digits.Zero',
                                   '[ RUN      ] Digits.FourHundredAndSeven', '[       OK ] Digits.FourHundredAndSeven'])
passed('RUN_ASSERT', 1)
passed('RUN_DIGITS_FIXED', 2)
line('DIGITS_FIXED_HPP', 7, 'do {')
line('DIGITS_FIXED_HPP', 10, '} while (n > 0);')

# ── S09: CMake and CTest ──
for n, t in ((7, 'enable_testing()'), (9, 'include(GoogleTest)'), (13, 'gtest_discover_tests(tests)')):
    line('CMAKELISTS', n, t)
check('ctest: green', '100% tests passed, 0 tests failed out of 3' in out('RUN_CTEST', 'ctest --test-dir build'), True)
check('ctest: exit codes', (out('RUN_CTEST', 'echo $?'), out('RUN_CTEST_RED', 'echo $?')), (['0'], ['8']))
CTEST_SHORT = trim('RUN_CTEST', ['cmake --build build', '[4/4]', 'ctest --test-dir build', '1/3 Test', '2/3 Test', '3/3 Test',
                                 '100% tests passed'])
CTEST_RED_SHORT = trim('RUN_CTEST_RED', ['ctest --test-dir build', '1/3 Test',
                                         '2/3 Test #2: Biggest.AllNegative ..............***Failed', '3/3 Test',
                                         '67% tests passed, 1 tests failed out of 3', 'echo $?', '8'])

# ── S10–S11: the deck, and which card catches which bug ──
passed('RUN_DECK', 2)
line('BIGGEST_DECK_CPP', 5, 'assert(!numbers.empty());')
line('DECK_TEST_CPP', 13, 'const std::vector<Card> cards = {')
line('DECK_TEST_CPP', 24, '<< card.name;')
line('DECK_TEST_CPP', 29, 'EXPECT_DEATH(biggest({}), "empty");')
DECK = []
for l in src['DECK_TEST_CPP']:
    m = re.match(r'\s*\{"([^"]+)", (\{.*?\}), (.+)\},$', l)
    if m:
        DECK.append({'name': m.group(1), 'numbers': m.group(2), 'expected': m.group(3)})
check('the deck: seven cards', [(c['numbers'], c['expected']) for c in DECK],
      [('{3, 9, 2}', '9'), ('{5}', '5'), ('{4, 4, 4}', '4'), ('{-3, -7, -1}', '-1'), ('{9, 5, 1}', '9'), ('{1, 5, 9}', '9'),
       ('{INT_MIN}', 'INT_MIN')])
CARD_TESTS = ['NormalList', 'OneNumber', 'AllTheSame', 'AllNegative', 'BiggestFirst', 'BiggestLast', 'SmallestInt']
grid = {}
for l in lines('output_grid.txt'):
    bug, card, status = l.split()
    grid.setdefault(bug, {})[card] = check_range(f'grid {bug} {card}: passed or failed', int(status), 0, 2) == 1
check('the grid', {bug: [c for c in CARD_TESTS if row[c]] for bug, row in grid.items()}, {
    'from_zero': ['AllNegative', 'SmallestInt'],
    'from_minus_1000': ['SmallestInt'],
    'from_one': ['OneNumber', 'BiggestFirst'],
    'stops_early': ['AllNegative', 'BiggestLast'],
    'neighbour': [],  # the pinned comment's quiz: no card catches it
})
GRID = [{'bug': label, 'code': code, 'caught': [grid[bug][c] for c in CARD_TESTS]} for bug, label, code in (
    ('from_zero', 'starts at 0', 'int best = 0;'),
    ('from_minus_1000', 'starts at -1000', 'int best = -1000;'),
    ('from_one', 'starts the loop at 1', 'std::size_t i = 1'),
    ('stops_early', 'stops one early', 'i < numbers.size() - 1'))]
for g, key in zip(GRID, ('BUG_FROM_ZERO_CPP', 'BUG_FROM_MINUS_1000_CPP', 'BUG_FROM_ONE_CPP', 'BUG_STOPS_EARLY_CPP')):
    check(f'{key}: its telling code', any(g['code'] in l for l in src[key]), True)
check('the normal list catches none of the four', any(g['caught'][0] for g in GRID), False)
DECK_SHORT = trim('RUN_DECK', ['./tests', '[       OK ] BiggestDeathTest.EmptyList', '[       OK ] Biggest.WholeDeck',
                               '[  PASSED  ] 2 tests.'])

# ── S12: doubles ──
line('DOUBLES_TEST_CPP', 4, 'EXPECT_EQ(0.1 + 0.2, 0.3);')
line('DOUBLES_TEST_CPP', 8, 'EXPECT_NEAR(0.1 + 0.2, 0.3, 0.000001);')
check('0.1 + 0.2', '    Which is: 0.30000000000000004' in out('RUN_DOUBLES'), True)
check('the 4 is the seventeenth decimal', len('0.30000000000000004'.split('.')[1]), 17)
passed('RUN_DOUBLES', 1)
DOUBLES_SHORT = trim('RUN_DOUBLES', ['./tests', '[ RUN      ] Doubles.Exact', 'doubles_test.cpp:4: Failure', 'Expected equality',
                                     '  0.1 + 0.2', '    Which is: 0.30000000000000004', '  0.3', '[  FAILED  ] Doubles.Exact',
                                     '[ RUN      ] Doubles.CloseEnough', '[       OK ] Doubles.CloseEnough'])


# ── S13–S16: the anagram, test first ──
def anagram_cards(key):
    res = []
    for l in src[key]:
        m = re.match(r'\s*\{"([^"]*)", "([^"]*)", (true|false)\},$', l)
        if m:
            res.append({'a': m.group(1), 'b': m.group(2), 'expected': m.group(3) == 'true'})
    return res


def letters(text):
    return sorted(c for c in text.lower() if 'a' <= c <= 'z')


ANAGRAM_DECK = anagram_cards('ANAGRAM_TEST_CPP')
check('the anagram deck', [(c['a'], c['b'], c['expected']) for c in ANAGRAM_DECK], [
    ('listen', 'silent', True), ('hello', 'world', False), ('Dormitory', 'dirty room', True), ('off', 'foo', False),
    ('cars', 'car', False), ('car', 'cars', False), ('', '', True)])
check('every card is right', all((letters(c['a']) == letters(c['b'])) == c['expected'] for c in ANAGRAM_DECK), True)
check('off and foo use the same letters', set('off') == set('foo'), True)
check('listen, sorted', ' '.join(letters('listen')), 'e i l n s t')
check('no card has a z', any('z' in letters(c['a'] + c['b']) for c in ANAGRAM_DECK), False)
check('the deck with the z card', anagram_cards('ANAGRAM_TEST_Z_CPP'), ANAGRAM_DECK + [{'a': '', 'b': 'z', 'expected': False}])
line('ANAGRAM_TEST_CPP', 14, '{"listen", "silent", true},')
line('ANAGRAM_TEST_CPP', 20, '{"", "", true},')
line('ANAGRAM_TEST_Z_CPP', 21, '{"", "z", false},')


def failed_cards(key):
    """The messages of the failed cards: the row right before each empty line."""
    rows = out(key)
    return [rows[i - 1] for i, r in enumerate(rows) if r == '' and rows[i - 1] != '']


line('ANAGRAM_STUB_CPP', 4, 'return false;  // not written yet')
check('stub: three red cards', failed_cards('RUN_ANAGRAM_STUB'), ['listen / silent', 'Dormitory / dirty room', ' /'])
check('stub: the other four say no', sum(not c['expected'] for c in ANAGRAM_DECK), 4)
line('ANAGRAM_SORTED_CPP', 11, 'std::ranges::sort(letters);')
line('ANAGRAM_SORTED_CPP', 16, 'return sorted_letters(a) == sorted_letters(b);')
passed('RUN_ANAGRAM_SORTED', 1)
line('ANAGRAM_COUNT_CPP', 18, 'if (counts[slot(c)] == 0) return false;')
check('counting, first try: cars / car', failed_cards('RUN_ANAGRAM_COUNT'), ['cars / car'])
check('counting, first try: says yes', out('RUN_ANAGRAM_COUNT')[3:7],
      ['  is_anagram(card.a, card.b)', '    Which is: true', '  card.expected', '    Which is: false'])
line('ANAGRAM_LEFTOVERS_CPP', 20, 'if (count != 0) return false;')
passed('RUN_ANAGRAM_LEFTOVERS', 1)

# ── S17: coverage ──
check('coverage', out('RUN_COVERAGE', 'gcov -r tests-anagram.gcda')[:2], ["File 'anagram.cpp'", 'Lines executed:100.00% of 13'])
COVERAGE_COUNTS = []
for l in lines('output_coverage_lines.txt'):
    count, number, _ = (p.strip() for p in l.split(':', 2))
    if number != '0':
        COVERAGE_COUNTS.append(None if count == '-' else int(count))
check('coverage: one count per line of anagram.cpp', len(COVERAGE_COUNTS), len(src['ANAGRAM_LEFTOVERS_CPP']))
ran = [c for c in COVERAGE_COUNTS if c is not None]
check('coverage: 13 lines of code, and every one ran', (len(ran), min(ran) > 0), (13, True))
check('coverage: line 7 ran 121 times', COVERAGE_COUNTS[6], 121)

# ── S18–S19: random tests ──
line('ANAGRAM_LEFTOVERS_CPP', 7, "if (letter >= 'a' && letter < 'z') return letter - 'a';")
line('ANAGRAM_FIXED_CPP', 7, "if (letter >= 'a' && letter <= 'z') return letter - 'a';")
check('the fix is one line',
      [i + 1 for i, (a, b) in enumerate(zip(src['ANAGRAM_LEFTOVERS_CPP'], src['ANAGRAM_FIXED_CPP'])) if a != b], [7])
check('the slow version is the sorted one',
      [l.replace('slow.hpp', 'anagram.hpp').replace('slow_anagram', 'is_anagram') for l in src['SLOW_CPP']],
      src['ANAGRAM_SORTED_CPP'])
line('RANDOM_TEST_CPP', 22, 'ASSERT_EQ(is_anagram(a, b), slow_anagram(a, b))')
check('random: a million pairs', any("i <= 1'000'000" in l for l in src['RANDOM_TEST_CPP']), True)
check('random: what it found', out('RUN_RANDOM_RED')[1:8],
      ['random_test.cpp:22: Failure', 'Expected equality of these values:', '  is_anagram(a, b)', '    Which is: true',
       '  slow_anagram(a, b)', '    Which is: false', "pair 446: '' 'z'"])
RANDOM_PAIR = {'pair': 446, 'a': '', 'b': 'z', 'slow': False, 'ours': True}
RANDOM_SHORT = trim('RUN_RANDOM_RED', [BRIEF, 'random_test.cpp:22: Failure', 'Expected equality', '  is_anagram(a, b)',
                                       '    Which is: true', '  slow_anagram(a, b)', '    Which is: false', "pair 446: '' 'z'"])
SEEDS = [int(re.match(r'seed \d+: pair (\d+): ', l).group(1)) for l in lines('output_seeds.txt')]
check('seeds 1 to 20: seed 13 is the run on screen', (len(SEEDS), SEEDS[12]), (20, 446))
check_range('seeds: every one finds it within 500 pairs', max(SEEDS), 1, 500)
check('the new card is red with the bug', failed_cards('RUN_ANAGRAM_Z_RED'), [' / z'])
passed('RUN_ANAGRAM_FIXED', 1)
passed('RUN_RANDOM_GREEN', 1)
RANDOM_GREEN_SHORT = trim('RUN_RANDOM_GREEN', ['./tests', '[ RUN      ] Anagram.SameAsTheSlowOne',
                                               '[       OK ] Anagram.SameAsTheSlowOne', '[  PASSED  ] 1 test.'])
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, answer, sec = l.split()
    check(f'speed {name}: the answer', answer, 'true')
    speed_runs.setdefault(name, []).append(float(sec))
check('speed: five runs each', sorted((k, len(v)) for k, v in speed_runs.items()), [('count', 5), ('sorted', 5)])
SPEED = {k: round(statistics.median(v), 3) for k, v in speed_runs.items()}
SPEED_RATIO = check_range('speed: "roughly ten to twenty times faster", the medians', SPEED['sorted'] / SPEED['count'], 10, 20)
check_range('speed: the slowest counting run against the fastest sorting run', min(speed_runs['sorted']) / max(speed_runs['count']), 9.5, 21.5)
check_range('speed: the fastest counting run against the slowest sorting run', max(speed_runs['sorted']) / min(speed_runs['count']), 9.5, 21.5)

# ── S22: interview corner ──
check('position', out('RUN_POSITION'), ['7 cards, 0 failed'])
check('position: the cards named', re.findall(r'^\s*\{"([^"]+)"', '\n'.join(src['POSITION_CHECKS_CPP']), re.M),
      ['in the middle', 'first', 'last', 'not there', 'there twice', 'one number', 'empty'])
line('POSITION_CHECKS_CPP', 22, 'const std::vector<Card> cards = {')

# ── The Short ──
passed('RUN_SHORT_THREE', 3)
passed('RUN_SHORT_FOUR', 3)
passed('RUN_SHORT_FIXED', 4)
SHORT_FN = src['SHORT_THREE_CPP'][3:10]
SHORT_TESTS = src['SHORT_THREE_CPP'][11:20]
SHORT_NEW_TEST = src['SHORT_FOUR_CPP'][20:23]
SHORT_FN_FIXED = src['SHORT_FIXED_CPP'][3:10]
check('short: the same function in both files', src['SHORT_FOUR_CPP'][3:10], SHORT_FN)
check('short: line 2', (SHORT_FN[1].strip(), SHORT_FN_FIXED[1].strip()), ('int best = 0;', 'int best = v[0];'))
check('short: the three tests', [l.strip() for l in SHORT_TESTS if 'EXPECT' in l],
      ['EXPECT_EQ(biggest({3, 9, 2}), 9);', 'EXPECT_EQ(biggest({5}), 5);', 'EXPECT_EQ(biggest({1, 2, 3}), 3);'])
check('short: the new test', SHORT_NEW_TEST, ['TEST(Biggest, Negative) {', '    EXPECT_EQ(biggest({-3, -7}), -3);', '}'])
check('short: fits the card (40 characters)', max(len(l) for l in SHORT_FN + SHORT_TESTS + SHORT_NEW_TEST + SHORT_FN_FIXED) <= 40, True)
SHORT_RED = trim('RUN_SHORT_FOUR', ['four.cpp:22: Failure', 'Expected equality', '  biggest({-3, -7})', '    Which is: 0', '  -3'])

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp13-testing/code/make_cpp13_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, f in SESSIONS.items():
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).'))
TRIMMED = 'whole rows, `…` where rows were left out.'
parts += [
    ts('RED_SHORT', RED_SHORT, f'S06, from output_red.txt: {TRIMMED}'),
    ts('GREEN_SHORT', GREEN_SHORT, f'S07, from output_green.txt: {TRIMMED}'),
    ts('EXPECT_SHORT', EXPECT_SHORT, f'S08, from output_expect.txt: {TRIMMED}'),
    ts('ASSERTION_ROW', ASSERTION_ROW, "S08: the C++ library's assertion message, one long row (soft-wrap it, muted, with ASSERTION_END lit)."),
    ts('ASSERTION_END', ASSERTION_END, 'S08: the end of ASSERTION_ROW, the part to light.'),
    ts('ASSERT_SHORT', ASSERT_SHORT, f'S08, from output_assert.txt: {TRIMMED}'),
    ts('CTEST_SHORT', CTEST_SHORT, f'S09, from output_ctest.txt: {TRIMMED}'),
    ts('CTEST_RED_SHORT', CTEST_RED_SHORT, f'S09, from output_ctest_red.txt: {TRIMMED}'),
    ts('DECK', DECK, "S10, S11: the seven cards of biggest_deck/biggest_test.cpp's table."),
    ts('DECK_SHORT', DECK_SHORT, f'S10, from output_deck.txt: {TRIMMED}'),
    ts('GRID', GRID, 'S11: four wrong versions of biggest; caught[i] is true if card i of DECK failed (output_grid.txt).'),
    ts('DOUBLES_SHORT', DOUBLES_SHORT, f'S12, from output_doubles.txt: {TRIMMED}'),
    ts('ANAGRAM_DECK', ANAGRAM_DECK, "S13–S17: the seven cards of anagram_test.cpp's table (S19 adds an empty text and z)."),
    ts('COVERAGE_COUNTS', COVERAGE_COUNTS, 'S17, S19: how often each line of ANAGRAM_LEFTOVERS_CPP ran; null = not code (output_coverage_lines.txt).'),
    ts('RANDOM_PAIR', RANDOM_PAIR, 'S18: the pair that found the bug (output_random_red.txt).'),
    ts('RANDOM_SHORT', RANDOM_SHORT, f'S18, from output_random_red.txt: {TRIMMED}'),
    ts('RANDOM_GREEN_SHORT', RANDOM_GREEN_SHORT, f'S19, from output_random_green.txt: {TRIMMED}'),
    ts('SEEDS', SEEDS, 'For the seeds 1 to 20: the first pair that shows the bug (output_seeds.txt). Seed 13 is the run on screen.'),
    ts('SPEED', SPEED, 'S19: median of five runs each, in seconds: is_anagram on two texts of ten million letters (output_speed_runs.txt; -O2, Docker on an Intel Core i7-13700HX laptop).'),
    ts('SPEED_RUNS', speed_runs, 'Every timed run, in seconds (output_speed_runs.txt).'),
    ts('SHORT_FN', SHORT_FN, 'The Short, S01 and S04: the function, short/three.cpp lines 4–10.'),
    ts('SHORT_TESTS', SHORT_TESTS, 'The Short, S02: its three tests, short/three.cpp lines 12–20.'),
    ts('SHORT_NEW_TEST', SHORT_NEW_TEST, 'The Short, S03: the fourth test, short/four.cpp lines 21–23.'),
    ts('SHORT_RED', SHORT_RED, f'The Short, S03, from output_short_four.txt: {TRIMMED}'),
    ts('SHORT_FN_FIXED', SHORT_FN_FIXED, 'The Short, S04: the fixed function, short/fixed.cpp lines 4–10.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked '
      f'(counting is {SPEED_RATIO:.1f} times faster)')
