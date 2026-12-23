#!/usr/bin/env python3
"""CPP15: turn this folder's sources and saved runs into remotion/src/episodes/cpp15/cpp15Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` or `run_speed.sh` changes a saved output:

    python make_cpp15_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics
import string

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp15' / 'cpp15Data.ts'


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
    'FIRST_CPP': 'first.cpp',
    'ARGS_CPP': 'args.cpp',
    'READ_CPP': 'read.cpp',
    'OLDER_CPP': 'older.cpp',
    'JARS_WALK_CPP': 'jars_walk.cpp',
    'JARS_MAP_CPP': 'jars_map.cpp',
    'STATS_HPP': 'textstats/stats.hpp',
    'STATS_CPP': 'textstats/stats.cpp',
    'MAIN_CPP': 'textstats/main.cpp',
    'STATS_TEST_CPP': 'textstats/tests/stats_test.cpp',
    'CMAKELISTS': 'textstats/CMakeLists.txt',
    'PRESETS_JSON': 'textstats/CMakePresets.json',
    'BEFORE_HPP': 'stages/2_before_longest/stats.hpp',
    'BEFORE_CPP': 'stages/2_before_longest/stats.cpp',
    'BEFORE_MAIN': 'stages/2_before_longest/main.cpp',
    'BEFORE_TEST': 'stages/2_before_longest/tests/stats_test.cpp',
    'FIRST_WASH_CPP': 'stages/1_first_wash/stats.cpp',
    'VIEW_HPP': 'stages/3_longest_view/stats.hpp',
    'GO_CPP': 'go.cpp',
    'SHORT_SUM_CPP': 'short_sum.cpp',
    'LIGHTHOUSE': 'textstats/stories/lighthouse.txt',
}

SESSIONS = {
    'RUN_FIRST': 'output_first.txt',
    'RUN_FINAL_LIGHTHOUSE': 'output_final_lighthouse.txt',
    'RUN_FINAL_FOLDER': 'output_final_folder.txt',
    'RUN_FINAL_MISSING': 'output_final_missing.txt',
    'RUN_WC': 'output_wc.txt',
    'RUN_ARGS': 'output_args.txt',
    'RUN_READ': 'output_read.txt',
    'RUN_MISSING': 'output_missing.txt',
    'RUN_BUILD': 'output_build.txt',
    'RUN_COUNT': 'output_count.txt',
    'RUN_NO_END': 'output_no_end.txt',
    'RUN_WASH_RED': 'output_wash_red.txt',
    'RUN_WASH_GREEN': 'output_wash_green.txt',
    'RUN_CTEST': 'output_ctest.txt',
    'RUN_FOLDER': 'output_folder.txt',
    'RUN_LONGEST_BUILD': 'output_longest_build.txt',
    'RUN_LONGEST': 'output_longest.txt',
    'RUN_LONGEST_WARNINGS': 'output_longest_warnings.txt',
    'RUN_SANITIZE_TESTS': 'output_sanitize_tests.txt',
    'RUN_SANITIZE': 'output_sanitize.txt',
    'RUN_FIXED': 'output_fixed.txt',
    'RUN_RELEASE': 'output_release.txt',
    'RUN_OLDER': 'output_older.txt',
    'RUN_BIG': 'output_big.txt',
    'RUN_BIG_STATS': 'output_big_stats.txt',
    'RUN_JARS': 'output_jars.txt',
    'RUN_SHORT_ARGS': 'output_short_args.txt',
    'RUN_SHORT_QUOTES': 'output_short_quotes.txt',
    'RUN_SHORT_SUM': 'output_short_sum.txt',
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


# The name a stage's file has on screen.
SHOWN = {'stages/1_first_wash/stats.cpp': 'stats.cpp', 'stages/2_before_longest/stats.hpp': 'stats.hpp',
         'stages/2_before_longest/stats.cpp': 'stats.cpp', 'stages/2_before_longest/main.cpp': 'main.cpp',
         'stages/3_longest_view/stats.hpp': 'stats.hpp'}


def cut(key, first, last, starts, ends):
    """Lines first to last of a source, with their real line numbers. The first and the last line are checked."""
    line(key, first, starts)
    line(key, last, ends)
    file = SHOWN.get(SOURCES[key], SOURCES[key].removeprefix('textstats/'))
    return {'file': file, 'startLine': first, 'lines': src[key][first - 1:last]}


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


def without(key, number, count=1):
    """A source's lines without `count` lines from `number` on."""
    return src[key][:number - 1] + src[key][number - 1 + count:]


# ── The stages differ from the finished project only where the scripts say so ──
line('STATS_HPP', 13, 'std::string longest;')
check('stats.hpp without the longest word', without('STATS_HPP', 13), src['BEFORE_HPP'])
line('STATS_CPP', 49, 'if (word.size() > stats.longest.size()) {')
line('STATS_CPP', 50, 'stats.longest = word;')
line('STATS_CPP', 51, '}')
check('stats.cpp without the longest word', without('STATS_CPP', 49, 3), src['BEFORE_CPP'])
line('MAIN_CPP', 26, 'std::println("longest  {}", stats.longest);')
check('main.cpp without the longest word', without('MAIN_CPP', 26), src['BEFORE_MAIN'])
check('the tests without the longest word', src['STATS_TEST_CPP'][:len(src['BEFORE_TEST'])], src['BEFORE_TEST'])
check('the first washer differs in line 9 only',
      [(i + 1, a.strip(), b.strip()) for i, (a, b) in enumerate(zip(src['FIRST_WASH_CPP'], src['BEFORE_CPP'])) if a != b],
      [(9, 'return !std::isalnum(c);', 'return std::ispunct(c);')])
line('VIEW_HPP', 5, '#include <string_view>')
line('VIEW_HPP', 14, 'std::string_view longest;')
check('the planted bug is two lines: the include and the type',
      without('VIEW_HPP', 5)[:12] + ['    std::string longest;'] + without('VIEW_HPP', 5)[13:], src['STATS_HPP'])

# ── The stories, counted here again, without C++ ──
STORIES = ('bakery', 'express', 'lighthouse')


def pieces(story):
    return lines(f'textstats/stories/{story}.txt'), ' '.join(lines(f'textstats/stories/{story}.txt')).split()


def wash(piece):
    return piece.strip(string.punctuation).lower()


def top(words, n):
    counts = {}
    for w in words:
        if w:
            counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda e: (-e[1], e[0]))[:n]


def rows_of(words):
    return [f'{c:7}  {w}' for w, c in top(words, 5)]


story_lines, story_pieces = pieces('lighthouse')
story = [wash(p) for p in story_pieces]
check('the story: lines, words', (len(story_lines), len(story_pieces)), (29, 203))

# ── S01: the first version, and the finished tool ──
line('FIRST_CPP', 21, 'while (std::cin >> word) ++counts[word];')
first = out('RUN_FIRST', './first < stories/lighthouse.txt')
check('first version', first, [' 19  the', '  5  a', '  4  light.', '  4  of', '  3  Mara'])
check('first version, counted here again', first, [f'{c:3}  {w}' for w, c in top(story_pieces, 5)])
SPELLINGS = [{'text': w, 'count': c} for w, c in top([p for p in story_pieces if wash(p) == 'light'], 9)]
check('five spellings of light', {s['text']: s['count'] for s in SPELLINGS},
      {'light.': 4, 'light': 3, 'light,': 2, 'light,"': 1, 'LIGHT': 1})
check('light: eleven', sum(s['count'] for s in SPELLINGS), 11)
LIGHT_SPOTS = [{'line': n + 1, 'column': m.start(), 'text': m.group(0)} for n, l in enumerate(story_lines)
               for m in re.finditer(r'\S+', l) if wash(m.group(0)) == 'light']
check('light: eleven places in the story', len(LIGHT_SPOTS), 11)
final = out('RUN_FINAL_LIGHTHOUSE')
check('the finished tool', final, ['lines    29', 'words    203', 'bytes    1096', 'longest  thunderstorm', '     22  the',
                                   '     11  light', '      6  a', '      5  dark', '      4  mara'])
check('its top five, counted here again', final[4:], rows_of(story))
check('light is in the top five of the story', max((c, w) for w, c in top(story, 99) if w not in ('the',)), (11, 'light'))

# ── S03: wc ──
check('wc', out('RUN_WC'), ['  29  203 1096 stories/lighthouse.txt'])

# ── S05: the files, and the build ──
HPP_FUNCTIONS = cut('BEFORE_HPP', 21, 29, '// "Light," becomes "light", and "--" becomes "".', 'std::size_t n);')
line('BEFORE_HPP', 22, 'std::string clean_word(std::string word);')
line('BEFORE_HPP', 25, 'void add(Stats& stats, std::istream& in);')
line('BEFORE_HPP', 28, 'std::vector<Entry> top_words(const Stats& stats,')
for n, t in ((4, 'add_library(stats stats.cpp)'), (9, 'add_executable(textstats main.cpp)'),
             (10, 'target_link_libraries(textstats PRIVATE stats)'), (16, 'add_executable(tests tests/stats_test.cpp)'),
             (17, 'target_link_libraries(tests PRIVATE stats GTest::gtest_main)')):
    line('CMAKELISTS', n, t)
check('build: six steps', [l[:5] for l in out('RUN_BUILD')], [f'[{i}/6]' for i in range(1, 7)])
check('build: no warnings', any('warning' in l for l in out('RUN_BUILD')), False)
BUILD_ROWS = trim('RUN_BUILD', ['cmake --preset debug', '-- Configuring done', 'cmake --build build/debug'] +
                  [f'[{i}/6]' for i in range(1, 7)])
TREE = ['textstats/', '  stats.hpp', '  stats.cpp', '  main.cpp', '  tests/', '    stats_test.cpp', '  CMakeLists.txt',
        '  CMakePresets.json', '  stories/']
for t, f in (('stats_test.cpp', 'tests/stats_test.cpp'), ('CMakePresets.json', 'CMakePresets.json')):
    check(f'the tree: {t}', (HERE / 'textstats' / f).is_file(), True)

# ── S06: argc and argv ──
line('ARGS_CPP', 3, 'int main(int argc, char* argv[]) {')
check('args', out('RUN_ARGS', './args stories 42 "two words"'),
      ['argc = 4', '0: ./args', '1: stories', '2: 42', '3: two words'])
check('args: alone', out('RUN_ARGS', './args'), ['argc = 1', '0: ./args'])
line('OLDER_CPP', 3, 'int main(int argc, char** argv) {')
USAGE_CHECK = cut('BEFORE_MAIN', 31, 35, 'int main(int argc, char* argv[]) {', '}')
line('BEFORE_MAIN', 32, 'if (argc < 2) {')
line('BEFORE_MAIN', 33, 'std::println(stderr, "usage: textstats <file>...");')

# ── S07–S08: read a file, and the file that isn't there ──
READ_LOOP = cut('READ_CPP', 10, 19, 'std::ifstream in{argv[1]};', '}')
OPEN_CHECK = cut('READ_CPP', 10, 14, 'std::ifstream in{argv[1]};', '}')
line('READ_CPP', 11, 'if (!in) {')
line('READ_CPP', 12, 'std::println(stderr, "can\'t open {}", argv[1]);')
line('READ_CPP', 13, 'return 1;')
line('READ_CPP', 17, 'while (std::getline(in, line)) {')
check('read', out('RUN_READ'), [f'{i + 1:2}  {l}'.rstrip() for i, l in enumerate(lines('textstats/stories/express.txt')[:5])])
line('OLDER_CPP', 5, 'std::FILE* in = std::fopen(argv[1], "r");')
line('OLDER_CPP', 15, 'std::fclose(in);')
check('older.cpp counts the lines too', out('RUN_OLDER', './older stories/lighthouse.txt'), ['29 lines'])
check('missing', outputs(ses['RUN_MISSING']),
      [['./read nowhere.txt', ["can't open nowhere.txt"]], ['echo $?', ['1']],
       ['./read nowhere.txt > lines.txt', ["can't open nowhere.txt"]], ['wc -c lines.txt', ['0 lines.txt']],
       ['./read nowhere.txt && echo "all good"', ["can't open nowhere.txt"]]])
MISSING_ROWS = trim('RUN_MISSING', ['./read nowhere.txt', "can't open nowhere.txt", 'echo $?', '1', './read nowhere.txt && echo',
                                    "can't open nowhere.txt"])

# ── S09: count like wc ──
ADD_LOOP = cut('BEFORE_CPP', 36, 51, 'void text::add(Stats& stats, std::istream& in) {', '}')
line('BEFORE_CPP', 39, '++stats.lines;')
line('BEFORE_CPP', 40, 'stats.bytes += line.size();')
line('BEFORE_CPP', 41, "if (!in.eof()) ++stats.bytes;  // the line's end")
line('BEFORE_CPP', 42, 'std::istringstream pieces{line};')
line('BEFORE_CPP', 44, 'while (pieces >> piece) {')
line('BEFORE_CPP', 45, '++stats.words;')
check('count: wc', out('RUN_COUNT', 'wc stories/lighthouse.txt'), out('RUN_WC'))
check('count: ours', out('RUN_COUNT')[:3], ['lines    29', 'words    203', 'bytes    1096'])
COUNT_ROWS = trim('RUN_COUNT', ['wc stories/lighthouse.txt', '  29  203 1096', 'build/debug/textstats', 'lines', 'words', 'bytes'])
check('no line end: wc', out('RUN_NO_END', 'wc note.txt'), [' 0  3 13 note.txt'])
check('no line end: ours', out('RUN_NO_END')[:3], ['lines    1', 'words    3', 'bytes    13'])
check('é takes two bytes', len('é'.encode()), 2)

# ── S10–S11: the washer ──
CLEAN_WORD = cut('BEFORE_CPP', 23, 34, 'std::string text::clean_word(std::string word) {', '}')
line('BEFORE_CPP', 24, 'while (!word.empty() && is_mark(word.back())) {')
line('BEFORE_CPP', 28, 'while (first < word.size() && is_mark(word[first])) {')
line('BEFORE_CPP', 32, 'for (char& c : word) c = to_lower(c);')
WASH_CARDS = []
for l in src['BEFORE_TEST']:
    m = re.match(r'\s*\{"((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\},$', l)
    if m:
        WASH_CARDS.append({'piece': m.group(1).replace('\\"', '"'), 'expected': m.group(2)})
check('the washer: eight cards', [(c['piece'], c['expected']) for c in WASH_CARDS],
      [('light', 'light'), ('Light,', 'light'), ('light,"', 'light'), ('(and)', 'and'), ("didn't", "didn't"), ('--', ''),
       ('', ''), ('café.', 'café')])
check('the washer: every card is right', all(wash(c['piece']) == c['expected'] for c in WASH_CARDS), True)
line('BEFORE_TEST', 22, 'EXPECT_EQ(text::clean_word(c.piece), c.expected);')
WASH_FIRST = cut('FIRST_WASH_CPP', 8, 14, 'bool is_mark(unsigned char c) {', '}')
WASH_FIXED = cut('BEFORE_CPP', 8, 14, 'bool is_mark(unsigned char c) {', '}')
BRIEF = 'build/debug/tests --gtest_brief=1'
red = out('RUN_WASH_RED', BRIEF)
at = red.index('/textstats/tests/stats_test.cpp:22: Failure')
check('red: the report', red[at:at + 7],
      ['/textstats/tests/stats_test.cpp:22: Failure', 'Expected equality of these values:', '  text::clean_word(c.piece)',
       '    Which is: "caf"', '  c.expected', '    Which is: "caf\\xC3\\xA9"', '    As Text: "café"'])
check('red: only one card', red.count('/textstats/tests/stats_test.cpp:22: Failure'), 1)
check('red: the other three pass', '[  PASSED  ] 3 tests.' in red, True)
check('green', '[  PASSED  ] 4 tests.' in out('RUN_WASH_GREEN', BRIEF), True)
WASH_RED_ROWS = trim('RUN_WASH_RED', [BRIEF, '/textstats/tests', 'Expected equality', '  text::clean_word', '    Which is: "caf"',
                                      '    As Text: "café"', '[  FAILED  ] CleanWord.WholeDeck'])
WASH_GREEN_ROWS = trim('RUN_WASH_GREEN', [BRIEF, '[  PASSED  ] 4 tests.'])
E_BYTES = [{'hex': f'{b:02X}', 'asChar': b - 256, 'asUnsignedChar': b} for b in 'é'.encode()]
check('the two bytes of é, as a char and as an unsigned char', E_BYTES,
      [{'hex': 'C3', 'asChar': -61, 'asUnsignedChar': 195}, {'hex': 'A9', 'asChar': -87, 'asUnsignedChar': 169}])

# ── S12–S13: the shelf ──
JARS_WALK_PUT = cut('JARS_WALK_CPP', 6, 19, 'struct Jar {', '}')
line('JARS_WALK_CPP', 12, 'for (Jar& jar : shelf) {')
line('JARS_WALK_CPP', 18, 'shelf.push_back({word, 1});')
JARS_MAP = cut('JARS_MAP_CPP', 6, 14, 'int main(int argc, char* argv[]) {', '}')
line('JARS_MAP_CPP', 11, 'while (in >> word) ++shelf[word];')
line('BEFORE_CPP', 48, '++stats.counts[word];')
big = out('RUN_BIG', 'wc big.txt')[0].split()
BIG = {'lines': check('big: a hundred thousand lines', int(big[0]), 100_000),
       'words': check('big: words', int(big[1]), 1_073_013), 'bytes': int(big[2]),
       'jars': check('big: jars', int(out('RUN_JARS', 'time ./jars_walk big.txt')[0].split()[0]), 26_615)}
check('big: the same jars with the map', out('RUN_JARS', 'time ./jars_map big.txt')[0], '26615 jars')
looks = lines('output_looks.txt')
check('looks: the same text', looks[1], '1073013 words, 26615 jars')
LOOKS = {'walk': check('looks: walking', float(looks[2].split()[1]), 1250.0),
         'map': check('looks: the map, about fifteen', float(looks[3].split()[1]), 14.6)}
NAMES = {'./jars_walk': 'walk', './jars_map': 'map', 'build/debug/textstats': 'debug', 'build/release/textstats': 'release'}
speed_runs = {}
for l in lines('output_speed_runs.txt'):
    name, sec = l.split()
    speed_runs.setdefault(NAMES[name], []).append(float(sec))
check('speed: five runs each', {k: len(v) for k, v in sorted(speed_runs.items())}, {'debug': 5, 'map': 5, 'release': 5, 'walk': 5})
SPEED = {k: round(statistics.median(v), 3) for k, v in speed_runs.items()}
LOOKS['walkTotal'] = check('looks: more than a billion', round(BIG['words'] * LOOKS['walk']), 1_341_266_250)
# The narration must hold in every saved run, not only for the medians: the slowest of one against the fastest of the other.
check_range('speed: any walk / any map, "more than ten times as fast"', min(speed_runs['walk']) / max(speed_runs['map']), 10, 1000)
check('speed: every release run, "a second at most"', max(speed_runs['release']) <= 1, True)
check_range('speed: any debug / any release, "more than twice as long"', min(speed_runs['debug']) / max(speed_runs['release']), 2, 100)
check('big: the finished tool agrees with wc', out('RUN_BIG_STATS')[:3],
      [f'lines    {BIG["lines"]}', f'words    {BIG["words"]}', f'bytes    {BIG["bytes"]}'])

# ── S14: the podium ──
TOP_WORDS = cut('BEFORE_CPP', 53, 62, 'std::vector<text::Entry> text::top_words(const Stats& stats,', '}')
line('BEFORE_CPP', 56, 'for (const auto& [word, count] : stats.counts) {')
line('BEFORE_CPP', 59, 'std::ranges::sort(list, before);')
line('BEFORE_CPP', 60, 'if (list.size() > n) list.resize(n);')
BEFORE = cut('BEFORE_CPP', 16, 19, 'bool before(const text::Entry& a, const text::Entry& b) {', '}')
line('BEFORE_CPP', 17, 'if (a.count != b.count) return a.count > b.count;')
line('BEFORE_CPP', 18, 'return a.word < b.word;')
TOP_JARS = [{'word': w, 'count': c} for w, c in top(story, 6)]
check('the podium: two jars with four', TOP_JARS[4:], [{'word': 'mara', 'count': 4}, {'word': 'of', 'count': 4}])
check('the podium: the tool agrees', out('RUN_COUNT')[3:], rows_of(story))
REPORT_ROWS = trim('RUN_COUNT', ['build/debug/textstats', '     22  the', '     11  light', '      6  a', '      5  dark',
                                 '      4  mara'])

# ── S15: a folder ──
TEXT_FILES = cut('BEFORE_MAIN', 7, 20, 'namespace fs = std::filesystem;', '}')
line('BEFORE_MAIN', 11, 'if (!fs::is_directory(where)) return {where};')
line('BEFORE_MAIN', 13, 'for (const auto& item : fs::directory_iterator{where}) {')
line('BEFORE_MAIN', 14, 'if (item.path().extension() == ".txt") {')
line('BEFORE_MAIN', 18, 'std::ranges::sort(files);')
check('the folder: three stories and a file with ideas', out('RUN_FOLDER', 'ls stories'),
      ['bakery.txt', 'express.txt', 'ideas.md', 'lighthouse.txt'])
folder = out('RUN_FOLDER', 'build/debug/textstats stories')
check('the folder: our numbers', folder[:3], ['lines    69', 'words    515', 'bytes    2719'])
check("the folder: wc's numbers", out('RUN_FOLDER')[-1], '  69  515 2719 total')
everything = [wash(p) for s in STORIES for p in pieces(s)[1]]
check('the folder: the top five, counted here again', folder[3:], rows_of(everything))

# ── S16: the longest word, as a view ──
LONGEST_LOOP = cut('STATS_CPP', 44, 52, 'while (pieces >> piece) {', '}')
LONGEST_VIEW_HPP = cut('VIEW_HPP', 10, 16, 'struct Stats {', '};')
check('the bug: no warnings', [(c, o) for c, o in outputs(ses['RUN_LONGEST_WARNINGS'])],
      [('g++ -std=c++23 -Wall -Wextra -I. -c stats.cpp main.cpp', []),
       ('clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -I. -c stats.cpp main.cpp', [])])
GREEN4 = '100% tests passed, 0 tests failed out of 4'
check('the bug: all four tests pass', GREEN4 in out('RUN_LONGEST_BUILD'), True)
LONGEST_CTEST_ROWS = trim('RUN_LONGEST_BUILD', ['ctest --test-dir build/debug', '1/4 Test', '2/4 Test', '3/4 Test', '4/4 Test', GREEN4])
longest = out('RUN_LONGEST')
check('the bug: what it prints', longest, folder[:3] + ['longest  lightedem'] + folder[3:])
check('nobody ever wrote it', 'lightedem' in everything, False)
LONGEST_ROWS = trim('RUN_LONGEST', ['build/debug/textstats stories', 'longest'])

# ── S17: the sanitizers ──
SANITIZE_PRESET = cut('PRESETS_JSON', 10, 17, '{', '},')
line('PRESETS_JSON', 11, '"name": "sanitize",')
line('PRESETS_JSON', 15, '"CMAKE_CXX_FLAGS": "-fsanitize=address,undefined"')
check('sanitizers: the tests still pass', GREEN4 in out('RUN_SANITIZE_TESTS'), True)
SANITIZE_CTEST_ROWS = trim('RUN_SANITIZE_TESTS', ['ctest --test-dir build/sanitize', '1/4 Test', '2/4 Test', '3/4 Test', '4/4 Test',
                                                  GREEN4])
report = out('RUN_SANITIZE')


def report_row(*parts):
    """The one row of the sanitizer's report that has all of these parts."""
    found = [l for l in report if all(p in l for p in parts)]
    check(f'the report has one row with {parts}', len(found), 1)
    return found[0]


ASAN_ROWS = trim('RUN_SANITIZE', [
    'build/sanitize/textstats stories',
    report_row('==ERROR: AddressSanitizer: stack-use-after-return'),
    report_row('READ of size 12'),
    report_row('#19 ', 'in report(text::Stats const&) /textstats/main.cpp:26'),
    report_row('#20 ', 'in main /textstats/main.cpp:49'),
    report_row('is located in stack of thread T0', 'in frame'),
    report_row('#0 ', 'in text::add(text::Stats&, std::istream&) /textstats/stats.cpp:36'),
    report_row("'word' (line 46)", 'is inside this variable'),
])
line('STATS_CPP', 46, 'const std::string word = clean_word(piece);')
line('STATS_CPP', 36, 'void text::add(Stats& stats, std::istream& in) {')
check('twelve letters', len('thunderstorm'), 12)

# ── S18: what happened to the word, played again here ──
# Every word lands in the same place, one character each, and an empty one behind it. After the last word of the last
# story, the twelve places that the view still points at must be exactly what the saved run printed.
PLACES = 12
slot, owner, SLOT_STEPS, longest_word = [''] * 16, [''] * 16, [], ''
for w in everything:
    for i, c in enumerate(w + '\0'):
        slot[i], owner[i] = c, w
    if len(w.encode()) > len(longest_word.encode()):
        longest_word, SLOT_STEPS = w, []
    if longest_word == 'thunderstorm':
        SLOT_STEPS.append({'word': w, 'slot': ''.join('·' if c == '\0' else c for c in slot[:PLACES])})
check('the longest word', longest_word, 'thunderstorm')
shown = next(l for l in lines('output_longest_bytes.txt') if l.startswith('longest'))
check('the slot is what the run printed', 'longest  ' + ''.join(slot[:PLACES]).replace('\0', '^@'), shown)
check('without the empty places', 'longest  ' + ''.join(slot[:PLACES]).replace('\0', ''), 'longest  lightedem')
SLOT_END = [{'letter': '' if c == '\0' else c, 'from': o} for c, o in zip(slot[:PLACES], owner[:PLACES])]
check('whose letters they are', [(o, ''.join(s['letter'] for s in SLOT_END if s['from'] == o)) for o in
                                 ('light', 'switched', 'ninety-one', 'thunderstorm')],
      [('light', 'light'), ('switched', 'ed'), ('ninety-one', 'e'), ('thunderstorm', 'm')])
check('light is the last word of the last story', everything[-1], 'light')
SLOT_STEPS_COUNT = len(SLOT_STEPS)
LONGEST_HPP = cut('STATS_HPP', 9, 15, 'struct Stats {', '};')
LONGEST_TEST = cut('STATS_TEST_CPP', 53, 58, 'TEST(Add, RemembersTheLongestWord) {', '}')
line('STATS_TEST_CPP', 57, 'EXPECT_EQ(stats.longest, "thunderstorm");')
GREEN5 = '100% tests passed, 0 tests failed out of 5'
check('the fix: five tests pass', GREEN5 in out('RUN_FIXED', 'ctest --test-dir build/sanitize'), True)
fixed = folder[:3] + ['longest  thunderstorm'] + folder[3:]
check('the fix: the tool, with the sanitizers', out('RUN_FIXED'), fixed)
FIXED_ROWS = trim('RUN_FIXED', ['ctest --test-dir build/sanitize', GREEN5, 'build/sanitize/textstats stories', 'longest'])

# ── S19: release ──
check('release: the folder', out('RUN_RELEASE'), fixed)
check('release: the same run as the cold open', out('RUN_FINAL_FOLDER'), fixed)
RELEASE_ROWS = trim('RUN_RELEASE', ['cmake --preset release', '  CMAKE_BUILD_TYPE="Release"', 'cmake --build build/release', '[6/6]'])
check('a file that isn\'t there', outputs(ses['RUN_FINAL_MISSING']),
      [['build/release/textstats nowhere.txt', ["can't open nowhere.txt"]], ['echo $?', ['1']],
       ['build/release/textstats', ['usage: textstats <file>...']], ['echo $?', ['1']]])
FINAL_MISSING_ROWS = ses['RUN_FINAL_MISSING'][:4]
LINE_COUNTS = {}
for l in lines('output_lines.txt')[1:-1]:
    count, name = l.split()
    LINE_COUNTS[name] = int(count)
check('147 lines without the tests', sum(LINE_COUNTS[f] for f in ('stats.hpp', 'stats.cpp', 'main.cpp')), 147)

# ── S20: the review set ──
REVIEW = []
for n, (episode, what) in enumerate((('CPP09', 'the function is there, and the linker can\'t find it'),
                                     ('CPP10', 'one file becomes a header, a library and a program'),
                                     ('CPP11', 'its CMakeLists.txt'),
                                     ('CPP12', 'a search that misses numbers'),
                                     ('CPP13', 'tests for Roman numerals'),
                                     ('CPP14', 'the right answer, and a hidden bug'),
                                     ('CPP15', 'find: a tool that searches in files')), 1):
    folder_name = [p.name for p in (HERE / 'review').iterdir() if p.name.startswith(f'{n}_')]
    check(f'review set {n}', len(folder_name), 1)
    REVIEW.append({'episode': episode, 'folder': folder_name[0], 'what': what})
review = lines('output_review.txt')
for t in ('main.cpp:(.text+0xe): undefined reference to `minutes(int)\'', '0000000000000000 t minutes(int)', 'a day has 1440 minutes',
          '0 -1 2 -1 4 -1', '0 1 2 3 4 5', '[  PASSED  ] 1 test.'):
    check(f'review: {t}', t in review, True)
check('review: the hidden bug', any('AddressSanitizer: heap-buffer-overflow' in l for l in review), True)

# ── The Short ──
check('short: args', out('RUN_SHORT_ARGS', './go hello 42'), ['argc = 3', './go', 'hello', '42'])
check('short: two words', outputs(ses['RUN_SHORT_QUOTES']),
      [['./go two words', ['argc = 3', './go', 'two', 'words']], ['./go "two words"', ['argc = 2', './go', 'two words']]])
check('short: the sum', out('RUN_SHORT_SUM', './sum 40 2'), ['sum: 42'])
line('SHORT_SUM_CPP', 7, 'sum += std::stoi(argv[i]);')
SHORT_SUM_MAIN = cut('SHORT_SUM_CPP', 4, 10, 'int main(int argc, char* argv[]) {', '}')
check('short: fits the card (40 characters)', max(len(l) for l in src['GO_CPP'] + src['SHORT_SUM_CPP']) <= 40, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')
check('toolchain', (TOOLCHAIN[0], TOOLCHAIN[2], TOOLCHAIN[3]), ('g++ (GCC) 16.2.0', 'cmake version 3.31.6', 'ninja 1.12.1'))


# ── Write the data file ──
def ts(name, value, note=None):
    head = f'/** {note} */\n' if note else ''
    return f'{head}export const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = ['// Generated by series/09-cpp-programming-course/cpp15-project-text-stats-cli/code/make_cpp15_data.py. Do not edit.\n']
for k in SOURCES:
    parts.append(ts(k, src[k], SOURCES[k]))
for k in SESSIONS:
    parts.append(ts(k, ses[k], SESSIONS[k]))
for name, note in {
    'HPP_FUNCTIONS': 'S05: what the factory can do', 'USAGE_CHECK': 'S06', 'READ_LOOP': 'S07', 'OPEN_CHECK': 'S08',
    'ADD_LOOP': 'S09', 'CLEAN_WORD': 'S10', 'WASH_FIRST': 'S11: the first washer', 'WASH_FIXED': 'S11: the fixed washer',
    'JARS_WALK_PUT': 'S12', 'JARS_MAP': 'S13', 'BEFORE': 'S14: which jar comes first', 'TOP_WORDS': 'S14', 'TEXT_FILES': 'S15',
    'LONGEST_LOOP': 'S16', 'LONGEST_VIEW_HPP': 'S16: the planted bug (line 14)', 'SANITIZE_PRESET': 'S17',
    'LONGEST_HPP': 'S18: the fix (line 13)', 'LONGEST_TEST': 'S18: the new card', 'SHORT_SUM_MAIN': 'The Short, S04',
}.items():
    parts.append(ts(name, globals()[name], f'{note}. A slice: real line numbers from startLine.'))
for name, note in {
    'BUILD_ROWS': 'S05', 'MISSING_ROWS': 'S08', 'COUNT_ROWS': 'S09', 'WASH_RED_ROWS': 'S11', 'WASH_GREEN_ROWS': 'S11', 'REPORT_ROWS': 'S14',
    'LONGEST_CTEST_ROWS': 'S16', 'LONGEST_ROWS': 'S16', 'SANITIZE_CTEST_ROWS': 'S17', 'ASAN_ROWS': 'S17', 'FIXED_ROWS': 'S18',
    'RELEASE_ROWS': 'S19', 'FINAL_MISSING_ROWS': 'S19',
}.items():
    parts.append(ts(name, globals()[name], f'{note}: whole rows of the saved run, a … row where rows were left out'))
parts += [
    ts('SPELLINGS', SPELLINGS, 'S01: how "light" is written in the story, and how often'),
    ts('LIGHT_SPOTS', LIGHT_SPOTS, 'S01: every "light" in LIGHTHOUSE: line from 1, column from 0'),
    ts('TREE', TREE, 'S05: the project, two spaces per level'),
    ts('WASH_CARDS', WASH_CARDS, 'S10–S11: the cards for clean_word, from the test file'),
    ts('E_BYTES', E_BYTES, 'S11: the two bytes of é'),
    ts('BIG', BIG, 'S12: the big text'),
    ts('LOOKS', LOOKS, 'S12–S13, S22: labels read per word, on average (output_looks.txt)'),
    ts('SPEED', SPEED, 'S13, S19: seconds, medians of five runs (output_speed_runs.txt)'),
    ts('SPEED_RUNS', speed_runs, 'Every run behind SPEED'),
    ts('TOP_JARS', TOP_JARS, 'S14: the six fullest jars of the story, in order'),
    ts('SLOT_STEPS', SLOT_STEPS, 'S18: the twelve places after each word, from thunderstorm to the end; · is an empty place'),
    ts('SLOT_END', SLOT_END, 'S18: the twelve places at the end, and which word each letter is from'),
    ts('LINE_COUNTS', LINE_COUNTS, 'S19'),
    ts('REVIEW', REVIEW, 'S20: the Act II review set'),
    ts('TOOLCHAIN', TOOLCHAIN, 'TOOLCHAIN.txt'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes('\n'.join(parts).encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(parts) - 1} exports; {SLOT_STEPS_COUNT} slot steps; speed {SPEED}')
