#!/usr/bin/env python3
"""CPP04: turn this folder's sources and saved runs into remotion/src/episodes/cpp03/cpp04Data.ts.

Scenes import every line of code, every command and every number from that file and never type them by hand.
Run it after `run.sh` changes a saved output:

    python make_cpp04_data.py

It also checks that the numbers the scripts narrate still match the saved runs, and stops if one moved.
"""
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / 'remotion' / 'src' / 'episodes' / 'cpp04' / 'cpp04Data.ts'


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


def run_outputs(name, command, typed=()):
    """The output lines of every `command` in a session."""
    return [o for c, o in outputs(session(name, typed)) if c == command]


def check(name, got, want):
    if got != want:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts say {want!r}. Update the scripts first.')
    return got


def check_range(name, got, lo, hi):
    if not lo <= got < hi:
        raise SystemExit(f'{name}: the saved run says {got!r}, the scripts assume {lo} to {hi}. Update the scripts first.')
    return got


SOURCES = {
    'GUESS_CPP': 'guess.cpp',
    'GUESS_FIXED_CPP': 'guess_fixed.cpp',
    'TICKET_CPP': 'ticket.cpp',
    'TICKET_ORDER_CPP': 'ticket_order.cpp',
    'COMPARE_CPP': 'compare.cpp',
    'RIDE_CPP': 'ride.cpp',
    'SLICES_CPP': 'slices.cpp',
    'SLICES_SWAPPED_CPP': 'slices_swapped.cpp',
    'LEFTOVER_CPP': 'leftover.cpp',
    'CHECKED_CPP': 'checked.cpp',
    'BRACES_CPP': 'braces.cpp',
    'BRACES_FIXED_CPP': 'braces_fixed.cpp',
    'MENU_CPP': 'menu.cpp',
    'MENU_NOBREAK_CPP': 'menu_nobreak.cpp',
    'VOWEL_CPP': 'vowel.cpp',
    'SWITCH_DOUBLE_CPP': 'errors/switch_double.cpp',
    'TERNARY_CPP': 'ternary.cpp',
    'BIGGER_CPP': 'bigger.cpp',
    'OLDER_CPP': 'older.cpp',
    'YODA_TYPO_CPP': 'errors/yoda_typo.cpp',
    'FIZZ_FIRST_CPP': 'fizz_first.cpp',
    'FIZZBUZZ_CPP': 'fizzbuzz.cpp',
    'LEAP_FIRST_CPP': 'leap_first.cpp',
    'LEAP_CPP': 'leap.cpp',
    'CHAIN_CPP': 'chain.cpp',
}

# name -> (file, the lines typed at the keyboard, in order; see run.sh)
SESSIONS = {
    'RUN_GUESS': ('output_guess.txt', ('3', '100')),
    'RUN_GUESS_WARN': ('output_guess_warn.txt', ()),
    'RUN_GUESS_FIXED': ('output_guess_fixed.txt', ('3', '7')),
    'RUN_TICKET': ('output_ticket.txt', ('8', '30', '70')),
    'RUN_TICKET_ORDER': ('output_ticket_order.txt', ('8',)),
    'RUN_COMPARE': ('output_compare.txt', ()),
    'RUN_RIDE': ('output_ride.txt', ()),
    'RUN_SLICES': ('output_slices.txt', ('4', '0')),
    'RUN_SLICES_SWAPPED': ('output_slices_swapped.txt', ('0',)),
    'RUN_LEFTOVER': ('output_leftover.txt', ('4', '5')),
    'RUN_CHECKED': ('output_checked.txt', ('21', 'twenty')),
    'RUN_BRACES': ('output_braces.txt', ('12', '30')),
    'RUN_BRACES_FIXED': ('output_braces_fixed.txt', ('12', '30')),
    'RUN_MENU': ('output_menu.txt', ('2', '9')),
    'RUN_MENU_NOBREAK': ('output_menu_nobreak.txt', ('1',)),
    'RUN_VOWEL': ('output_vowel.txt', ('e', 'z')),
    'RUN_ERROR_SWITCH_DOUBLE': ('output_error_switch_double.txt', ()),
    'RUN_TERNARY': ('output_ternary.txt', ()),
    'RUN_BIGGER_O0': ('output_bigger_O0.txt', ()),
    'RUN_BIGGER_O2': ('output_bigger_O2.txt', ()),
    'RUN_OLDER': ('output_older.txt', ()),
    'RUN_ERROR_YODA_TYPO': ('output_error_yoda_typo.txt', ()),
    'RUN_FIZZ_FIRST': ('output_fizz_first.txt', ('9', '10', '15')),
    'RUN_FIZZBUZZ': ('output_fizzbuzz.txt', ('15', '9', '10', '7')),
    'RUN_LEAP_FIRST': ('output_leap_first.txt', ('2024', '1900')),
    'RUN_LEAP': ('output_leap.txt', ('2024', '1900', '2000', '2026')),
    'RUN_CHAIN': ('output_chain.txt', ()),
    'RUN_SHORT_GUESS': ('output_short_guess.txt', ('3', '100')),
    'RUN_SHORT_WARN': ('output_short_warn.txt', ()),
    'RUN_SHORT_FIXED': ('output_short_fixed.txt', ('3', '7')),
}

src = {k: lines(v) for k, v in SOURCES.items()}
ses = {k: session(f, t) for k, (f, t) in SESSIONS.items()}


def runs(key, command):
    """The output lines of every `command` in a session."""
    f, t = SESSIONS[key]
    return run_outputs(f, command, t)


def has(key, text):
    """Does any row of a session contain `text`?"""
    return any(text in r['text'] for r in ses[key])


# ── S01 / S09: one equals sign ──
check('guess', runs('RUN_GUESS', './guess'), [['Guess my number: 3', 'You got it!'], ['Guess my number: 100', 'You got it!']])
check('guess: built without warnings, so silent', outputs(ses['RUN_GUESS'])[0], ['g++ -std=c++23 -o guess guess.cpp', []])
check('guess.cpp line 8', src['GUESS_CPP'][7], '    if (guess = 7) {')
check('g++ warns', has('RUN_GUESS_WARN', 'warning: suggest parentheses around assignment used as truth value [-Wparentheses]'), True)
check('clang++ warns', has('RUN_GUESS_WARN', 'warning: using the result of an assignment as a condition without parentheses [-Wparentheses]'), True)
check('clang++ suggests ==', has('RUN_GUESS_WARN', "note: use '==' to turn this assignment into an equality comparison"), True)
check('guess fixed', runs('RUN_GUESS_FIXED', './guess'), [['Guess my number: 3', 'Nope.'], ['Guess my number: 7', 'You got it!']])

# ── S03: if / else if / else, and order ──
check('ticket', runs('RUN_TICKET', './ticket'),
      [['Age? 8', 'Child ticket: $5'], ['Age? 30', 'Adult ticket: $12'], ['Age? 70', 'Senior ticket: $7']])
check('ticket order', runs('RUN_TICKET_ORDER', './ticket_order'), [['Age? 8', 'Adult ticket: $12']])

# ── S04–S05: comparisons; and, or, not ──
COMPARE = runs('RUN_COMPARE', './compare')[-1]
check('compare', COMPARE, ['false true false', 'false true true', 'false', '0.30000000000000004', 'true'])
check('compare: the 17th decimal is a 4', COMPARE[3].split('.')[1][16], '4')
check('ride', runs('RUN_RIDE', './ride')[-1], ['false', 'true', 'true'])
check('ride: 130 cm, 9 years', (src['RIDE_CPP'][3].split('=')[1].split(';')[0].strip(), src['RIDE_CPP'][4].split('=')[1].strip()), ('130', '9;'))

# ── S06: short-circuiting ──
check('slices', runs('RUN_SLICES', './slices'), [['How many people? 4', '3 slices each? true'], ['How many people? 0', '3 slices each? false']])
check('slices swapped', runs('RUN_SLICES_SWAPPED', './slices_swapped'), [['How many people? 0', 'Floating point exception (core dumped)']])

# ── S07: an if with its own variable ──
check('leftover', runs('RUN_LEFTOVER', './leftover'), [['How many people? 4', '12 slices split evenly.'], ['How many people? 5', '2 slices left over.']])
check('12 % 5', 12 % 5, 2)

# ── S08: did the read work? (and episode 3's run it pays off) ──
check('checked', runs('RUN_CHECKED', './checked'), [['Age? 21', "Next year you'll be 22."], ['Age? twenty', "That's not a number."]])
CPP03_GREET = session('../../cpp03-operators-input-and-output/code/output_greet.txt', ('21', 'Ada Lovelace', 'twenty'))
CPP03_GREET_TWENTY = CPP03_GREET[[i for i, r in enumerate(CPP03_GREET) if r['kind'] == 'cmd'][-1]:]
check('episode 3: twenty', [r['text'] for r in CPP03_GREET_TWENTY], ['./greet', 'Age? twenty', "Name? Hi ! Next year you'll be 1."])

# ── S10: braces ──
check('braces', runs('RUN_BRACES', './braces'), [['Age? 12', 'Sorry, adults only.'], ['Age? 30']])
check('braces: g++ warns', has('RUN_BRACES', "warning: this 'if' clause does not guard... [-Wmisleading-indentation]"), True)
check('braces: clang++ warns', has('RUN_BRACES', "warning: misleading indentation; statement is not part of the previous 'if' [-Wmisleading-indentation]"), True)
check('braces fixed', runs('RUN_BRACES_FIXED', './braces'), [['Age? 12', 'Sorry, adults only.'], ['Age? 30', 'Welcome in!']])

# ── S11–S12: switch ──
check('menu', runs('RUN_MENU', './menu'), [['1 coffee, 2 tea, 3 water: 2', 'Tea: $2.75'], ['1 coffee, 2 tea, 3 water: 9', 'Not on the menu.']])
check('menu without a break', runs('RUN_MENU_NOBREAK', './menu'), [['1 coffee, 2 tea, 3 water: 1', 'Coffee: $3.50', 'Tea: $2.75']])
check('-Wextra warns', has('RUN_MENU_NOBREAK', 'warning: this statement may fall through [-Wimplicit-fallthrough=]'), True)
check('vowel', runs('RUN_VOWEL', './vowel'), [['A letter: e', "'e' is a vowel."], ['A letter: z', "'z' is not a vowel."]])
check('switch on a double', has('RUN_ERROR_SWITCH_DOUBLE', 'error: switch quantity not an integer'), True)

# ── S13–S15 ──
check('ternary', runs('RUN_TERNARY', './ternary')[-1], ['7 is odd', 'bigger: 30'])


def asm_funcs(name):
    """objdump's functions → {name: [instructions]}."""
    funcs, cur = {}, None
    for l in lines(name):
        m = re.match(r'^<(.+)>:$', l)
        if m:
            cur = funcs.setdefault(m.group(1), [])
        elif cur is not None and l.startswith(' ') and l.strip():
            cur.append(re.sub(r'\s+', ' ', l.strip()))
    return funcs


BIGGER_O0 = asm_funcs('output_bigger_O0.txt')['bigger(int, int)']
BIGGER_O2 = asm_funcs('output_bigger_O2.txt')['bigger(int, int)']
check('O0: a compare and a jump', [i.split()[0] for i in BIGGER_O0[5:7]], ['cmp', 'jle'])
check('O0: twelve instructions', len(BIGGER_O0), 12)
check('O2: a conditional move, no jump', BIGGER_O2, ['cmp edi,esi', 'mov eax,esi', 'cmovge eax,edi', 'ret'])
check('older', runs('RUN_OLDER', './older')[-1], ['count is not zero', 'You got it!'])
check('yoda typo', has('RUN_ERROR_YODA_TYPO', 'error: lvalue required as left operand of assignment'), True)

# ── S16–S17: problem time ──
check('fizz first', runs('RUN_FIZZ_FIRST', './fizz_first'), [['9', 'Fizz'], ['10', 'Buzz'], ['15', 'Fizz']])
check('fizzbuzz', runs('RUN_FIZZBUZZ', './fizzbuzz'), [['15', 'FizzBuzz'], ['9', 'Fizz'], ['10', 'Buzz'], ['7', '7']])
check('leap first', runs('RUN_LEAP_FIRST', './leap_first'), [['2024', '2024: leap'], ['1900', '1900: leap']])
check('leap', runs('RUN_LEAP', './leap'), [['2024', '2024: leap'], ['1900', '1900: not leap'], ['2000', '2000: leap'], ['2026', '2026: not leap']])
check('1900 was not a leap year (the rule)', (1900 % 4 == 0 and 1900 % 100 != 0) or 1900 % 400 == 0, False)

# ── S18–S19: interview corner ──
check('chain', runs('RUN_CHAIN', './chain'), [['false', 'true']])
check('chain: g++ warns', has('RUN_CHAIN', "warning: comparisons like 'X<=Y<=Z' do not have their mathematical meaning [-Wparentheses]"), True)
check('chain: clang++ 23 stops', has('RUN_CHAIN', "error: chained comparison 'X > Y > Z' does not behave the same as a mathematical expression [-Wparentheses]"), True)
check('(5 > 4) > 3', int(5 > 4) > 3, False)

# ── The Short ──
check('short guess', run_outputs('output_short_guess.txt', './guess', ('3', '100')),
      [['Guess my number: 3', 'You got it!'], ['Guess my number: 100', 'You got it!']])
check('short fixed', run_outputs('output_short_fixed.txt', './guess', ('3', '7')),
      [['Guess my number: 3', 'Nope.'], ['Guess my number: 7', 'You got it!']])
check('short warns', has('RUN_SHORT_WARN', '[-Wparentheses]'), True)
for k in ('GUESS_CPP', 'GUESS_FIXED_CPP'):
    check(f'{k} fits the Short (40 characters)', max(len(l) for l in src[k]) <= 40, True)

TOOLCHAIN = lines('TOOLCHAIN.txt')


def ts(name, value, comment):
    return f'/** {comment} */\nexport const {name} = {json.dumps(value, ensure_ascii=False, indent=1)} as const;\n'


parts = [
    '// GENERATED by series/09-cpp-programming-course/cpp04-making-decisions/code/make_cpp04_data.py from the\n'
    '// saved runs in that folder. Do not edit by hand: change the code or re-run run.sh, then re-run the script.\n',
    ts('TOOLCHAIN', TOOLCHAIN, 'code/TOOLCHAIN.txt: the compiler and library versions of every run.'),
]
for k, v in SOURCES.items():
    parts.append(ts(k, src[k], f'code/{v}, line by line.'))
for k, (f, t) in SESSIONS.items():
    note = ' Rows with `input` were typed at the keyboard from that column on.' if t else ''
    parts.append(ts(k, ses[k], f'code/{f}: the session as typed rows (cmd = after the `$ ` prompt, out = output).{note}'))
parts += [
    ts('COMPARE', COMPARE, "compare.cpp's output (output_compare.txt): the six comparisons of 5 and 3, then 0.1 + 0.2 == 0.3, its 17 decimals, and the tolerance test."),
    ts('BIGGER_O0', BIGGER_O0, "bigger(int, int) at -O0 (output_bigger_O0.txt): 12 instructions, a cmp and a jle."),
    ts('BIGGER_O2', BIGGER_O2, "bigger(int, int) at -O2 (output_bigger_O2.txt): a conditional move, no jump."),
    ts('CPP03_GREET_TWENTY', CPP03_GREET_TWENTY, "Episode 3's saved run of greet with `twenty` typed (cpp03-operators-input-and-output/code/output_greet.txt, its second ./greet), for S07's callback."),
]
OUT.parent.mkdir(parents=True, exist_ok=True)
text = '\n'.join(parts)
assert '\r' not in text
OUT.write_bytes(text.encode('utf-8'))
print(f'wrote {OUT.relative_to(REPO)}: {len(SOURCES)} sources, {len(SESSIONS)} sessions; every narrated number checked')
