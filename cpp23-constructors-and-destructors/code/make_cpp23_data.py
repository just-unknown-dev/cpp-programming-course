#!/usr/bin/env python3
"""CPP23: turn this folder's sources and saved runs into remotion/src/episodes/cpp23/cpp23Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp23_data.py

It also checks that the numbers and messages the scripts narrate still match the saved runs, and stops if one moved.
Trimmed outputs drop whole rows only (a `…` row marks each gap); nothing inside a row is ever changed.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp23' / 'cpp23Data.ts'


def lines(name):
    """A file's lines, tabs expanded the way a terminal shows them, trailing spaces dropped."""
    text = (HERE / name).read_text(encoding='utf-8')
    return [l.expandtabs(8).rstrip() for l in text.rstrip('\n').split('\n')]


def session(name):
    """A saved terminal session as typed rows: a command after its `$ ` prompt, a command's continuation line (after a
    trailing backslash), or output."""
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
    'NOISY_CPP': 'noisy.cpp',
    'CART_CPP': 'cart.cpp',
    'CART_FIXED_CPP': 'cart_fixed.cpp',
    'DEFAULTS_CPP': 'defaults.cpp',
    'NO_DEFAULT_CPP': 'errors/no_default.cpp',
    'DELETED_CPP': 'errors/deleted.cpp',
    'PARENS_CPP': 'errors/parens.cpp',
    'CAPTAIN_BODY_CPP': 'captain_body.cpp',
    'CAPTAIN_LIST_CPP': 'captain_list.cpp',
    'CAPTAIN_NONE_CPP': 'errors/captain_none.cpp',
    'TICKET_CPP': 'errors/ticket.cpp',
    'CHECKOUT_CPP': 'checkout.cpp',
    'CHECKOUT_EXPLICIT_CPP': 'errors/checkout_explicit.cpp',
    'SCOPES_CPP': 'scopes.cpp',
    'VISIT_CPP': 'visit.cpp',
    'TEMPORARY_CPP': 'temporary.cpp',
    'HOST_CPP': 'host.cpp',
    'HEAP_CPP': 'heap.cpp',
    'HOUSE_CPP': 'house.cpp',
    'STOPWATCH_CPP': 'stopwatch.cpp',
    'GUESTS_CPP': 'guests.cpp',
    'DOOR_CPP': 'door.cpp',
    'DOOR_MAIN_CPP': 'door_main.cpp',
    'OLDER_CPP': 'older.cpp',
    'OLDER_NOW_CPP': 'older_now.cpp',
    'OLDER_MOVES_CPP': 'older_moves.cpp',
    'TAG_CPP': 'quiz/tag.cpp',
    'BOX_CPP': 'quiz/box.cpp',
    'BOX_FIXED_CPP': 'quiz/box_fixed.cpp',
    'TITLE_CPP': 'quiz/title.cpp',
    'TITLE_FIXED_CPP': 'quiz/title_fixed.cpp',
    'SCORES_CPP': 'quiz/scores.cpp',
    'SCORES_FIXED_CPP': 'quiz/scores_fixed.cpp',
    'DUO_CPP': 'interview/duo.cpp',
    'FOUR_CPP': 'interview/four.cpp',
    'TOTAL_CPP': 'short/total.cpp',
    'TOTAL_FIXED_CPP': 'short/total_fixed.cpp',
}

SESSIONS = {
    'RUN_CART': 'output_cart.txt',
    'RUN_CART_O2': 'output_cart_O2.txt',
    'RUN_CART_CLANG_O2': 'output_cart_clang_O2.txt',
    'RUN_CART_WARNINGS': 'output_cart_warnings.txt',
    'RUN_CART_FIXED': 'output_cart_fixed.txt',
    'RUN_NO_DEFAULT': 'output_no_default.txt',
    'RUN_DEFAULTS': 'output_defaults.txt',
    'RUN_DELETED': 'output_deleted.txt',
    'RUN_PARENS': 'output_parens.txt',
    'RUN_CAPTAIN_BODY': 'output_captain_body.txt',
    'RUN_CAPTAIN_LIST': 'output_captain_list.txt',
    'RUN_CAPTAIN_NONE': 'output_captain_none.txt',
    'RUN_TICKET': 'output_ticket.txt',
    'RUN_CHECKOUT': 'output_checkout.txt',
    'RUN_CHECKOUT_EXPLICIT': 'output_checkout_explicit.txt',
    'RUN_NOISY': 'output_noisy.txt',
    'RUN_SCOPES': 'output_scopes.txt',
    'RUN_VISIT': 'output_visit.txt',
    'RUN_TEMPORARY': 'output_temporary.txt',
    'RUN_HOST': 'output_host.txt',
    'RUN_HEAP': 'output_heap.txt',
    'RUN_HEAP_ASAN': 'output_heap_asan.txt',
    'RUN_HOUSE': 'output_house.txt',
    'RUN_STOPWATCH': 'output_stopwatch.txt',
    'RUN_GUESTS': 'output_guests.txt',
    'RUN_DOOR_ASM': 'output_door_asm.txt',
    'RUN_OLDER_MOVES': 'output_older_moves.txt',
    'RUN_TAG': 'output_tag.txt',
    'RUN_BOX': 'output_box.txt',
    'RUN_BOX_FIXED': 'output_box_fixed.txt',
    'RUN_TITLE': 'output_title.txt',
    'RUN_TITLE_FIXED': 'output_title_fixed.txt',
    'RUN_SCORES': 'output_scores.txt',
    'RUN_SCORES_FIXED': 'output_scores_fixed.txt',
    'RUN_DUO': 'output_duo.txt',
    'RUN_FOUR': 'output_four.txt',
    'RUN_SHORT_TOTAL': 'output_short_total.txt',
    'RUN_SHORT_WARNINGS': 'output_short_warnings.txt',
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


FOREVER = 10 ** 6


def place(bars):
    """Each bar's column next to the output: 0 is next to the text. A shorter life sits inside a longer one."""
    end = lambda b: FOREVER if b['to'] is None else b['to']
    done = []
    for b in sorted(bars, key=lambda b: (end(b) - b['from'], b['from'])):
        b['column'] = max((d['column'] for d in done if d['from'] <= end(b) and b['from'] <= end(d)), default=-1) + 1
        done.append(b)
    return bars


def lives(key, command, bars=None):
    """The life bars of a run: its output rows, and one bar per object, from the row it says hello in to the row it says
    goodbye in (`to` is null if it never does). Rows count from 0. Pass `bars` where a name changes on the way."""
    rows = runs(key, command)[0]
    if bars is None:
        bars, alive = [], []
        for i, r in enumerate(rows):
            m = re.fullmatch(r'(\w+): (hello|open|goodbye|closed)', r)
            if not m:
                continue
            if m.group(2) in ('hello', 'open'):
                alive.append({'name': m.group(1), 'from': i, 'to': None})
                bars.append(alive[-1])
            else:
                one = next(b for b in reversed(alive) if b['name'] == m.group(1))
                one['to'] = i
                alive.remove(one)
    return {'rows': rows, 'bars': place(bars)}


def crossing(life):
    """Pairs of bars where the first one ends in the middle of the second one."""
    b = [x for x in life['bars'] if x['to'] is not None]
    return [(x['name'], y['name']) for x in b for y in b if x['from'] < y['from'] < x['to'] < y['to']]


# ── every source fits its card ──
for k, ls in src.items():
    check(f'{k}: at most 60 characters a line', max(len(l) for l in ls) <= 60, True)
for k in ('TOTAL_CPP', 'TOTAL_FIXED_CPP'):
    check(f'{k}: fits the Short card', (max(len(l) for l in src[k]) <= 40, len(src[k]) <= 12), (True, True))

# ── the talking type is the same everywhere (CPP24 and CPP25 copy it, too) ──
TYPE = src['NOISY_CPP'][:11]
check('noisy.cpp: the type', (TYPE[3], TYPE[6], TYPE[9], TYPE[10]),
      ('struct Noisy {', '    explicit Noisy(const std::string& who) : name{who} {', '    ~Noisy() { std::println("{}: goodbye", name); }', '};'))
for k in ('CAPTAIN_NONE_CPP', 'SCOPES_CPP', 'VISIT_CPP', 'TEMPORARY_CPP', 'HOST_CPP', 'HEAP_CPP', 'HOUSE_CPP', 'DUO_CPP', 'FOUR_CPP'):
    check(f'{k}: the same Noisy', src[k][:11], TYPE)
DELEGATES = '    Noisy() : Noisy{"blank"} {}'
for k in ('CAPTAIN_BODY_CPP', 'CAPTAIN_LIST_CPP'):
    check(f'{k}: Noisy with one line more', (src[k][6], [l for i, l in enumerate(src[k][:12]) if i != 6]), (DELEGATES, TYPE))

# ── S01, S06: the cart ──
check('cart: three, and minus five', runs('RUN_CART', './cart'), [['count: 3', 'total: -5']])
check('cart: g++ says nothing without -Wall', outputs(ses['RUN_CART'])[0], ['g++ -std=c++23 -o cart cart.cpp', []])
check('cart, g++ -O2: zero', runs('RUN_CART_O2', './cart'), [['count: 3', 'total: 0']])
check('cart, clang++ -O2: fifteen', runs('RUN_CART_CLANG_O2', './cart'), [['count: 3', 'total: 15']])
check('cart: total is declared first, count is listed first', [src['CART_CPP'][n - 1].strip() for n in (4, 5, 7, 11)],
      ['int total;', 'int count;', 'Cart(int n) : count{n}, total{count * 5} {}', 'Cart cart{3};'])


def builds(name):
    return [{'build': b.strip(), 'totals': t.split()} for b, t in (l.split('|') for l in lines(name))]


CART_BUILDS = builds('output_cart_builds.txt')
check('cart: six builds', [b['build'] for b in CART_BUILDS], ['g++', 'g++ -O1', 'g++ -O2', 'clang++', 'clang++ -O1', 'clang++ -O2'])
check('cart: the three builds the episode shows, three runs each', [CART_BUILDS[i]['totals'] for i in (0, 2, 5)], [['-5'] * 3, ['0'] * 3, ['15'] * 3])
FIXED_BUILDS = builds('output_cart_fixed_builds.txt')
check('cart fixed: fifteen in every build', (len(FIXED_BUILDS), {t for b in FIXED_BUILDS for t in b['totals']}), (6, {'15'}))
# What count's memory held: in 32 bits, exactly one int gives -5 when it's multiplied by 5.
LEFTOVER = (-5 * pow(5, -1, 2 ** 32)) % 2 ** 32
LEFTOVER = LEFTOVER - 2 ** 32 if LEFTOVER >= 2 ** 31 else LEFTOVER
check('the leftover value was minus one', LEFTOVER, -1)
CART_CLANG_SHORT = trim('RUN_CART_CLANG_O2', ['$ clang++', "warning: field 'count' is uninitialized", '$ ./cart', 'count: 3', 'total: 15'])
CART_WARNINGS_SHORT = trim('RUN_CART_WARNINGS', ['$ g++', "warning: 'Cart::count' will be initialized after", "warning:   'int Cart::total'", "warning: member 'Cart::count' is used uninitialized"])
check('cart: the warnings', [r['text'] for r in CART_WARNINGS_SHORT if ' warning: ' in r['text']],
      ["cart.cpp:5:9: warning: 'Cart::count' will be initialized after [-Wreorder]", "cart.cpp:4:9: warning:   'int Cart::total' [-Wreorder]",
       "cart.cpp:7:35: warning: member 'Cart::count' is used uninitialized [-Wuninitialized]"])
quiet('RUN_CART_FIXED')
check('cart fixed', runs('RUN_CART_FIXED', './cart'), [['count: 3', 'total: 15']])
check('cart_fixed.cpp: two lines swapped', (src['CART_FIXED_CPP'][3:5], [l for i, l in enumerate(src['CART_FIXED_CPP']) if i not in (3, 4)]),
      ([src['CART_CPP'][4], src['CART_CPP'][3]], [l for i, l in enumerate(src['CART_CPP']) if i not in (3, 4)]))

# ── S03: a cart made from nothing ──
NO_DEFAULT_ROW = row('RUN_NO_DEFAULT', ' error: ')
check('no default constructor', NO_DEFAULT_ROW, "no_default.cpp:11:10: error: no matching function for call to 'Cart::Cart()'")
quiet('RUN_DEFAULTS')
check('defaults: zero and fifteen', runs('RUN_DEFAULTS', './cart'), [['empty: 0', 'full:  15']])
DELETED_ROW = row('RUN_DELETED', ' error: ')
check('deleted', DELETED_ROW, "deleted.cpp:12:10: error: use of deleted function 'Cart::Cart()'")
PARENS_ROW = row('RUN_PARENS', ' warning: ')
check('parentheses', PARENS_ROW, 'parens.cpp:9:15: warning: empty parentheses were disambiguated as a function declaration [-Wvexing-parse]')

# ── S04: the captain ──
quiet('RUN_CAPTAIN_BODY')
quiet('RUN_CAPTAIN_LIST')
check('captain in the body', runs('RUN_CAPTAIN_BODY', './team'), [['blank: hello', 'Ada: hello', 'Ada: goodbye', 'the team is ready', 'Ada: goodbye']])
check('captain in the list', runs('RUN_CAPTAIN_LIST', './team'), [['Ada: hello', 'the team is ready', 'Ada: goodbye']])
check('captain: one line changed', [(i + 1, a.strip(), b.strip()) for i, (a, b) in enumerate(zip(src['CAPTAIN_BODY_CPP'], src['CAPTAIN_LIST_CPP'])) if a != b],
      [(17, 'Team() { captain = Noisy{"Ada"}; }', 'Team() : captain{"Ada"} {}')])
LIFE_CAPTAIN_BODY = lives('RUN_CAPTAIN_BODY', './team', [{'name': 'captain', 'from': 0, 'to': 4}, {'name': 'the second one', 'from': 1, 'to': 2}])
LIFE_CAPTAIN_LIST = lives('RUN_CAPTAIN_LIST', './team', [{'name': 'captain', 'from': 0, 'to': 2}])

# ── S05: only in the list ──
TICKET_ROW = row('RUN_TICKET', 'assignment of read-only')
check('ticket', TICKET_ROW, "ticket.cpp:4:28: error: assignment of read-only member 'Ticket::number'")
CAPTAIN_NONE_ROW = row('RUN_CAPTAIN_NONE', ' error: ')
check('captain without a default constructor', CAPTAIN_NONE_ROW,
      "captain_none.cpp:16:5: error: constructor for 'Team' must explicitly initialize the member 'captain' which does not have a default constructor")
check('captain_none: clang++', outputs(ses['RUN_CAPTAIN_NONE'])[0][0].startswith('clang++ '), True)

# ── S07: explicit ──
quiet('RUN_CHECKOUT')
check('checkout: fifteen items at five', (runs('RUN_CHECKOUT', './checkout'), 15 * 5), ([['please pay 75']], 75))
EXPLICIT_ROW = row('RUN_CHECKOUT_EXPLICIT', ' error: ')
check('explicit', EXPLICIT_ROW, "checkout_explicit.cpp:15:14: error: could not convert '15' from 'int' to 'Cart'")
check('checkout: one word added', [(i + 1, b.strip()) for i, (a, b) in enumerate(zip(src['CHECKOUT_CPP'], src['CHECKOUT_EXPLICIT_CPP'])) if a != b],
      [(7, 'explicit Cart(int n) : count{n}, total{n * 5} {}')])

# ── S08 to S12: lives ──
for k in ('NOISY', 'SCOPES', 'VISIT', 'TEMPORARY', 'HOST', 'HEAP', 'HOUSE', 'FOUR'):
    quiet(f'RUN_{k}')
check('noisy', runs('RUN_NOISY', './noisy'), [['Ada: hello', 'Ben: hello', 'main is done', 'Ben: goodbye', 'Ada: goodbye']])
check('scopes', runs('RUN_SCOPES', './scopes'),
      [['Ada: hello', 'Ben: hello', 'Cleo: hello', 'Cleo: goodbye', 'Ben: goodbye', 'Dan: hello', 'main is done', 'Dan: goodbye', 'Ada: goodbye']])
check('visit', runs('RUN_VISIT', './visit'), [['guest: hello', 'guest: goodbye', 'guest: hello', 'a cup of tea', 'guest: goodbye']])
check('temporary', runs('RUN_TEMPORARY', './temporary'), [['Ada: hello', 'Ada: goodbye', 'next line']])
check('host', runs('RUN_HOST', './host'), [['main starts', 'host: hello', 'welcome', 'welcome', 'main is done', 'host: goodbye']])
check('heap: Ben never says goodbye', runs('RUN_HEAP', './heap'), [['Ada: hello', 'Ben: hello', 'Ada, meet Ben', 'Ada: goodbye', 'main is done']])
HEAP_LEAK_ROW = row('RUN_HEAP_ASAN', 'Direct leak')
check('heap: one object leaked, line 15 is Ben', (HEAP_LEAK_ROW, row('RUN_HEAP_ASAN', 'heap.cpp:15').split()[-1], src['HEAP_CPP'][14].strip()),
      ('Direct leak of 32 byte(s) in 1 object(s) allocated from:', '/cpp23/heap.cpp:15', 'Noisy* ben = new Noisy{"Ben"};'))
check('house', runs('RUN_HOUSE', './house'),
      [['kitchen: hello', 'garden: hello', 'house: open', 'dinner', 'house: closed', 'garden: goodbye', 'kitchen: goodbye']])
LIFE = {k: lives(f'RUN_{k}', f'./{k.lower()}') for k in ('NOISY', 'SCOPES', 'VISIT', 'TEMPORARY', 'HOST', 'HEAP', 'HOUSE', 'DUO', 'FOUR')}
check('local variables and members never cross', [crossing(LIFE[k]) for k in ('NOISY', 'SCOPES', 'VISIT', 'HOUSE', 'DUO')], [[]] * 5)
check('Ben is the only one who never closes', [(k, b['name']) for k, l in LIFE.items() for b in l['bars'] if b['to'] is None], [('HEAP', 'Ben')])

# ── S13: the stopwatch ──
quiet('RUN_STOPWATCH')
STOPWATCH_MS = [int(m.group(1)) for l in runs('RUN_STOPWATCH', './stopwatch')[0] if (m := re.fullmatch(r'search: (\d+) ms', l))]
check('stopwatch: zero, then a real wait', (len(STOPWATCH_MS), STOPWATCH_MS[0], STOPWATCH_MS[1] >= 20), (2, 0, True))
check('fifty million numbers', any("zeros(50'000'000)" in l for l in src['STOPWATCH_CPP']), True)

# ── S14: guests ──
quiet('RUN_GUESTS')
check('guests: zero, two, one', runs('RUN_GUESTS', './guests'), [['0', '2', '1']])

# ── S15: the machine code ──
check('visit(bool) runs', runs('RUN_DOOR_ASM', './visit'), [['the door opens', 'the door closes', '1', 'the door opens', 'a cup of tea', 'the door closes', '2']])
ls = lines('output_door_asm.txt')
DOOR_ASM = [re.sub(r'\s+', ' ', l.strip()) for l in ls[ls.index('<visit(bool)>:') + 1:] if l.strip()]
DOOR_ASM = [l for l in DOOR_ASM if not l.startswith('nop')]
CLOSES = 'call <Door::~Door()>'
check('two calls of the destructor, none in the source', (DOOR_ASM.count(CLOSES), any('~Door()' in l for l in src['DOOR_CPP'][7:])), (2, False))
addr = [l.split(':', 1) for l in lines('output_door_addresses.txt')[2:] if ':' in l]
addr = [(int(a, 16), re.sub(r'\s+', ' ', i.strip())) for a, i in addr]
check('the same instructions with addresses', [re.sub(r'^(call|je|jmp) [0-9a-f]+ ', r'\1 ', i) for _, i in addr if not i.startswith('nop')], DOOR_ASM)


def target(text):
    """The row a jump lands on: the instruction at <visit(bool)+0x…>."""
    at = addr[0][0] + int(re.search(r'\+0x([0-9a-f]+)>', text).group(1), 16)
    return [a for a, _ in addr].index(at)


je = next(i for i, l in enumerate(DOOR_ASM) if l.startswith('je '))
jmp = next(i for i, l in enumerate(DOOR_ASM) if l.startswith('jmp '))
JUMPS = {'je': (je, target(DOOR_ASM[je])), 'jmp': (jmp, target(DOOR_ASM[jmp]))}
ROWS = {
    'opens': DOOR_ASM.index('call <Door::Door()>'), 'returnsOne': DOOR_ASM.index('mov r14d,0x1'), 'closes': DOOR_ASM.index(CLOSES), 'ret': DOOR_ASM.index('ret'),
    'talks': DOOR_ASM.index('call <talk()>'), 'returnsTwo': DOOR_ASM.index('mov r14d,0x2'), 'closesAgain': len(DOOR_ASM) - 1 - DOOR_ASM[::-1].index(CLOSES),
}
check('not in a hurry: jump to talk; after it: jump back to the destructor', (JUMPS['je'][1], JUMPS['jmp'][1]), (ROWS['talks'], ROWS['closes'] - 1))
check('the second call belongs to the exception', DOOR_ASM[ROWS['closesAgain'] + 2], 'call <_Unwind_Resume@plt>')
# Without the rows that make room and clean up (whole rows only, … where rows were left out).
KEEP = [*range(ROWS['opens'] - 1, ROWS['closes'] + 2), *range(ROWS['ret'], JUMPS['jmp'][0] + 1), ROWS['closesAgain']]
DOOR_SHORT, SHORT_AT, last = [], {}, -1
for i in KEEP:
    if i > last + 1:
        DOOR_SHORT.append('…')
    SHORT_AT[i] = len(DOOR_SHORT)
    DOOR_SHORT.append(DOOR_ASM[i])
    last = i
DOOR_SHORT.append('…')
DOOR_ROWS = {k: SHORT_AT[i] for k, i in ROWS.items()}
DOOR_JUMPS = {k: {'from': SHORT_AT[f], 'to': SHORT_AT[t]} for k, (f, t) in JUMPS.items()}

# ── S16: in older code ──
check('older: both build, no warnings', [o for _, o in outputs(session('output_older.txt'))], [[], []])
check('an empty destructor switches moving off', runs('RUN_OLDER_MOVES', './moves'), [['without: left behind 0', 'with:    left behind 34']])

# ── S17, S18: the tags ──
quiet('RUN_TAG')
PAGE = check('tags', runs('RUN_TAG', './page')[0],
             ['<body>', '<header>', 'Just Known', '</header>', '<footer>', 'see you next time', '</footer>', '</body>'])
LIFE['TAG'] = {'rows': PAGE, 'bars': place([{'name': n, 'from': PAGE.index(f'<{n}>'), 'to': PAGE.index(f'</{n}>')} for n in ('body', 'header', 'footer')])}
check('no closing tag in main', any('</' in l for l in src['TAG_CPP'][14:]), False)

# ── S19: three mistakes ──
check('box: not sixteen', runs('RUN_BOX', './box')[0][0] != 'area: 16', True)
check('box fixed: sixteen', (runs('RUN_BOX_FIXED', './box'), 4 * 4), ([['area: 16']], 16))
quiet('RUN_TITLE')
check('title: closes before the text', runs('RUN_TITLE', './title'), [['<title>', '</title>', 'Just Known']])
check('title fixed', runs('RUN_TITLE_FIXED', './title'), [['<title>', 'Just Known', '</title>']])
SCORES_LEAK_ROW = row('RUN_SCORES', 'Direct leak')
check('scores: three ints leaked', (SCORES_LEAK_ROW, 3 * 4), ('Direct leak of 12 byte(s) in 1 object(s) allocated from:', 12))
SCORES_SHORT = trim('RUN_SCORES', ['$ g++', '$ ./scores', 'size: 3', 'ERROR: LeakSanitizer', 'Direct leak', 'Scores::Scores(int)', 'SUMMARY'])
check('scores fixed: no report', runs('RUN_SCORES_FIXED', './scores'), [['size: 3']])
check('scores: one line added', [l for l in src['SCORES_FIXED_CPP'] if l not in src['SCORES_CPP']], ['    ~Scores() { delete[] data_; }'])

# ── S20 to S22: what does this print? ──
check('duo: five lines', runs('RUN_DUO', './duo'), [['Ada: hello', 'Ben: hello', 'duo: ready', 'Ben: goodbye', 'Ada: goodbye']])
check('four', runs('RUN_FOUR', './four'), [['Ada: hello', 'Ben: hello', 'Ben: goodbye', 'Cleo: hello', 'Dan: hello', 'Dan: goodbye', 'Ada: goodbye', 'Cleo: goodbye']])
check('only the static one crosses', crossing(LIFE['FOUR']), [('Ada', 'Cleo')])

# ── the Short ──
SHORT_TOTALS = [int(o[0]) for o in runs('RUN_SHORT_TOTAL', './total')]
check('short: more than a hundred thousand, twice, two numbers', (len(SHORT_TOTALS), all(t > 100_000 for t in SHORT_TOTALS), len(set(SHORT_TOTALS))), (2, True, 2))
SHORT_WARNING_ROWS = [r['text'] for r in ses['RUN_SHORT_WARNINGS'] if ' warning: ' in r['text']]
check('short: the warning', SHORT_WARNING_ROWS[:2], ["total.cpp:5:9: warning: 'Cart::count' will be initialized after [-Wreorder]", "total.cpp:4:9: warning:   'int Cart::total' [-Wreorder]"])
check('short fixed: fifteen', runs('RUN_SHORT_FIXED', './total'), [['15']])
check('short: two lines swapped', (src['TOTAL_CPP'][3:5], src['TOTAL_FIXED_CPP'][3:5]), (['    int total;', '    int count;'], ['    int count;', '    int total;']))

# ── parts of longer files, with their real line numbers ──
CUTS = {
    'NOISY_TYPE': (cut('NOISY_CPP', 4, 11, 'struct Noisy {'), 'S08 (and every scene that shows the type).'),
    'NOISY_MAIN': (cut('NOISY_CPP', 13, 17, 'int main() {'), 'S08.'),
    'CART_STRUCT': (cut('CART_CPP', 3, 8, 'struct Cart {'), 'S06, thumbnail.'),
    'NO_DEFAULT_PART': (cut('NO_DEFAULT_CPP', 3, 13, 'struct Cart {'), 'S03: no constructor that takes nothing.'),
    'DEFAULTS_PART': (cut('DEFAULTS_CPP', 3, 16, 'struct Cart {'), 'S03: = default.'),
    'DELETED_STRUCT': (cut('DELETED_CPP', 3, 9, 'struct Cart {'), 'S03: = delete.'),
    'CAPTAIN_NOISY': (cut('CAPTAIN_BODY_CPP', 4, 12, 'struct Noisy {'), 'S04: Noisy with a default constructor (line 7).'),
    'CAPTAIN_BODY_TEAM': (cut('CAPTAIN_BODY_CPP', 14, 23, 'struct Team {'), 'S04: set in the body.'),
    'CAPTAIN_LIST_TEAM': (cut('CAPTAIN_LIST_CPP', 14, 23, 'struct Team {'), 'S04: set in the list.'),
    'TICKET_STRUCT': (cut('TICKET_CPP', 1, 5, 'struct Ticket {'), 'S05: a const member.'),
    'CAPTAIN_NONE_TEAM': (cut('CAPTAIN_NONE_CPP', 13, 17, 'struct Team {'), 'S05: the same Team, but Noisy has no default constructor.'),
    'CHECKOUT_PART': (cut('CHECKOUT_CPP', 3, 16, 'struct Cart {'), 'S07.'),
    'EXPLICIT_LINE': (cut('CHECKOUT_EXPLICIT_CPP', 7, 7, 'explicit Cart(int n)'), 'S07: one word more.'),
    'SCOPES_MAIN': (cut('SCOPES_CPP', 13, 21, 'int main() {'), 'S09.'),
    'VISIT_PART': (cut('VISIT_CPP', 13, 22, 'void visit(bool in_a_hurry) {'), 'S10.'),
    'TEMPORARY_MAIN': (cut('TEMPORARY_CPP', 13, 16, 'int main() {'), 'S10.'),
    'HOST_PART': (cut('HOST_CPP', 13, 23, 'void greet() {'), 'S11.'),
    'HEAP_MAIN': (cut('HEAP_CPP', 13, 19, 'int main() {'), 'S11.'),
    'HOUSE_PART': (cut('HOUSE_CPP', 13, 24, 'struct House {'), 'S12.'),
    'STOPWATCH_CLASS': (cut('STOPWATCH_CPP', 9, 21, 'class Stopwatch {'), 'S13.'),
    'STOPWATCH_USE': (cut('STOPWATCH_CPP', 23, 35, 'bool contains('), 'S13.'),
    'GUEST_CLASS': (cut('GUESTS_CPP', 3, 11, 'class Guest {'), 'S14.'),
    'GUEST_MAIN': (cut('GUESTS_CPP', 13, 21, 'int main() {'), 'S14.'),
    'DOOR_VISIT': (cut('DOOR_CPP', 8, 13, 'int visit(bool in_a_hurry) {'), 'S15.'),
    'OLDER_CLASS': (cut('OLDER_CPP', 3, 16, 'class Player {'), 'S16: before.'),
    'OLDER_NOW_CLASS': (cut('OLDER_NOW_CPP', 1, 9, 'class Player {'), 'S16: today.'),
    'TAG_MAIN': (cut('TAG_CPP', 15, 23, 'int main() {'), 'S17, S18: how a Tag is used.'),
    'TAG_CLASS': (cut('TAG_CPP', 4, 13, 'class Tag {'), 'S18: the answer.'),
    'BOX_STRUCT': (cut('BOX_CPP', 3, 9, 'struct Box {'), 'S19, one.'),
    'BOX_FIXED_STRUCT': (cut('BOX_FIXED_CPP', 3, 9, 'struct Box {'), 'S19, one, fixed.'),
    'TITLE_MAIN': (cut('TITLE_CPP', 15, 18, 'int main() {'), 'S19, two.'),
    'TITLE_FIXED_MAIN': (cut('TITLE_FIXED_CPP', 15, 18, 'int main() {'), 'S19, two, fixed.'),
    'SCORES_CLASS': (cut('SCORES_CPP', 3, 12, 'class Scores {'), 'S19, three.'),
    'SCORES_FIXED_CLASS': (cut('SCORES_FIXED_CPP', 3, 13, 'class Scores {'), 'S19, three, fixed.'),
    'DUO_PART': (cut('DUO_CPP', 13, 24, 'struct Duo {'), 'S20.'),
    'FOUR_MAIN': (cut('FOUR_CPP', 13, 18, 'int main() {'), 'S21.'),
}

# ── nothing left over from a colored terminal ──
for p in HERE.glob('output_*.txt'):
    check(f'{p.name}: no color codes', '\x1b' in p.read_text(encoding='utf-8'), False)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


note = 'whole rows only; … marks the rows left out'
parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp23-constructors-and-destructors/code/make_cpp23_data.py from the saved\n'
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
    parts.append(ts(k, ses[k], f'code/{v}: the session as typed rows (cmd = after the `$ ` prompt, cont = its next line, out = output).'))
SCENES = {'NOISY': 'S08', 'SCOPES': 'S09', 'VISIT': 'S10', 'TEMPORARY': 'S10', 'HOST': 'S11', 'HEAP': 'S11', 'HOUSE': 'S12', 'TAG': 'S18', 'DUO': 'S21', 'FOUR': 'S22'}
parts += [
    ts('LIFE_CAPTAIN_BODY', LIFE_CAPTAIN_BODY, 'S04, life bars: the program\'s output rows, and a bar per object. `from` / `to`: row numbers from 0. `column` 0 is next to the text. The captain is born blank and ends as Ada.'),
    ts('LIFE_CAPTAIN_LIST', LIFE_CAPTAIN_LIST, 'S04, life bars.'),
    *(ts(f'LIFE_{k}', LIFE[k], f'{s}, life bars: output rows, and a bar per object from hello to goodbye (`to` null: it never closes).') for k, s in SCENES.items()),
    ts('CART_BUILDS', CART_BUILDS, 'The total of cart.cpp in six builds, three runs each (output_cart_builds.txt): what a count without a value did on this machine.'),
    ts('CART_LEFTOVER', LEFTOVER, 'S06: what was in count\'s memory in RUN_CART, calculated back from the total.'),
    ts('CART_CLANG_SHORT', CART_CLANG_SHORT, f'S01: RUN_CART_CLANG_O2, trimmed: {note}. clang++ warns here even without -Wall.'),
    ts('CART_WARNINGS_SHORT', CART_WARNINGS_SHORT, f'S06: RUN_CART_WARNINGS, trimmed: {note}.'),
    ts('NO_DEFAULT_ROW', NO_DEFAULT_ROW, 'S03: the error, whole (g++).'),
    ts('DELETED_ROW', DELETED_ROW, 'S03: the error, whole (g++).'),
    ts('PARENS_ROW', PARENS_ROW, 'Not in a scene (README, cheat sheet): the warning, whole (g++).'),
    ts('TICKET_ROW', TICKET_ROW, 'S05: the error, whole (g++).'),
    ts('CAPTAIN_NONE_ROW', CAPTAIN_NONE_ROW, 'S05: the error, whole (clang++). Long: soft-wrap it, never cut it.'),
    ts('EXPLICIT_ROW', EXPLICIT_ROW, 'S07: the error, whole (g++).'),
    ts('HEAP_LEAK_ROW', HEAP_LEAK_ROW, 'S11: LeakSanitizer\'s row about Ben, whole (output_heap_asan.txt).'),
    ts('STOPWATCH_MS', STOPWATCH_MS, 'S13: the two searches, in milliseconds. They change with every rerun of run.sh.'),
    ts('DOOR_ASM', DOOR_ASM, 'S15: visit(bool), g++ -O1 (output_door_asm.txt), all of it.'),
    ts('DOOR_SHORT', DOOR_SHORT, f'S15: DOOR_ASM, trimmed: {note}.'),
    ts('DOOR_ROWS', DOOR_ROWS, 'S15: where the rows the script names are in DOOR_SHORT (from 0).'),
    ts('DOOR_JUMPS', DOOR_JUMPS, 'S15: the two jumps in DOOR_SHORT, from row to row.'),
    ts('SCORES_LEAK_ROW', SCORES_LEAK_ROW, 'S19: LeakSanitizer\'s row, whole.'),
    ts('SCORES_SHORT', SCORES_SHORT, f'S19: RUN_SCORES, trimmed: {note}.'),
    ts('SHORT_TOTALS', SHORT_TOTALS, 'The Short: the two totals. They change with every rerun of run.sh.'),
    ts('SHORT_WARNING_ROWS', SHORT_WARNING_ROWS, 'The Short: the warning rows, whole (g++ -Wall). S04 shows the first two.'),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(CUTS)} parts, {len(SESSIONS)} sessions; every narrated number checked')
