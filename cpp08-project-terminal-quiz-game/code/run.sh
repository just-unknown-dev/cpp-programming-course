#!/usr/bin/env bash
# CPP08's saved runs. Every command and output on screen in CPP08 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`), and the input is typed
# after a short pause, so the saved run shows the prompt, then what was typed, exactly as a terminal does.
# Two runs are different every time you run this file, on purpose: dice.cpp and quiz.cpp ask std::random_device for
# their seed. dice_time.cpp depends on the clock. Everything else has a fixed seed and repeats.
set -u
here=$(pwd)
w=$(mktemp -d)
cp ./*.cpp review/*.cpp "$w"/
cd "$w"

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Run a program in a pseudo-terminal and type the given lines into it. PAUSE is the wait before each line, in seconds
# (default 0.5). The line ^D presses Ctrl+D (byte 4): the end of the input.
typed() { # command, then the lines to type
    local cmd=$1; shift
    printf '$ %s\n' "$cmd"
    { for l in "$@"; do
          sleep "${PAUSE:-0.5}"
          if [ "$l" = '^D' ]; then printf '\004'; else printf '%s\n' "$l"; fi
      done; sleep 0.5; } | script -qfec "$cmd" /dev/null | tr -d '\r'
}

build() { # name -> build it with g++ (the command shows in the session)
    session "g++ -std=c++23 -Wall -o $1 $1.cpp"
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

# The cold open: std::rand without a seed gives the same numbers in every run.
{ build rand; session ./rand ./rand; } > "$here/output_rand.txt"

# Step 1: a Question, and showing one.
{ build step1; session ./step1; } > "$here/output_step1.txt"

# Step 2: episode 5's menu (the same file), with a letter typed in: it never stops. Stopped with Ctrl+C (byte 3) 0.3 s
# later. The prompt has no newline, so it all lands on one long line: only the first 8 prompts of it and the ^C are
# kept, with a line that says how many are left out.
g++ -std=c++23 -Wall -o pick pick.cpp
{ sleep 0.5; printf 'b\n'; sleep 0.3; printf '\003'; sleep 0.3; } | script -qfec ./pick /dev/null | tr -d '\r' > loop.txt
{ echo '$ g++ -std=c++23 -Wall -o pick pick.cpp'; echo '$ ./pick'; python3 - <<'PY'
text = open('loop.txt').read()
first, rest = text.split('\n', 1)
prompt = 'Pick 1, 2 or 3: '
n = rest[:rest.index('^C')].count(prompt)
print(first)
print((prompt * 8).rstrip())
print(f'[... {n - 8} more prompts ...]')
print('^C')
PY
} > "$here/output_pick_loop.txt"

# Step 2, fixed: read a whole line, then check it. Wrong answers, an empty line, then a good one; then Ctrl+D.
{ build step2; typed ./step2 banana 9 '' b; } > "$here/output_step2.txt"
typed ./step2 ^D > "$here/output_step2_eof.txt"

# Step 3: random numbers. A fixed seed repeats; std::random_device doesn't. Then rand() % n against a distribution.
{ build dice_seed; session ./dice_seed ./dice_seed; } > "$here/output_dice_seed.txt"
{ build dice; session ./dice ./dice; } > "$here/output_dice.txt"
{ build modulo; session ./modulo; } > "$here/output_modulo.txt"
{ build fair; session ./fair; } > "$here/output_fair.txt"
# The same seed with g++'s library and with clang's: the engine's own numbers match, the dice don't.
session 'g++ -std=c++23 -Wall -o engine engine.cpp' ./engine \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o engine engine.cpp' ./engine > "$here/output_engine.txt"

# Step 4: ask one question, answers shuffled (the same question twice).
{ build step4; typed ./step4 a c; } > "$here/output_step4.txt"

# Step 5: a game of five with a score and a streak; then the same game with one & missing in ask(): the engine is
# copied into every call, so the right answer is always b. g++ -Wextra and clang++ say nothing.
{ build step5; typed ./step5 b a b a a; } > "$here/output_step5.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -o step5_copy step5_copy.cpp'; typed ./step5_copy b b b b b; } > "$here/output_step5_copy.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o step5_copy step5_copy.cpp' > "$here/output_step5_copy_clang.txt"
session 'diff step5.cpp step5_copy.cpp' > "$here/output_step5_diff.txt"
# How far play()'s engine has moved after the questions are shuffled, then after each of five calls: copied, by reference.
{ build positions; session ./positions; } > "$here/output_positions.txt"

# Step 6: the finished game, with the clock and a random seed. Two starts, no input: just the first question of each.
{ build quiz; session './quiz < /dev/null | head -n 5' './quiz < /dev/null | head -n 5'; } > "$here/output_quiz_first.txt"
# The game played start to finish. For a run that can be repeated, the seed is 231 instead of device() (one line, shown
# by the diff); it's typed by this script, one answer every 2.8 seconds.
mkdir game; sed 's/rng{device()}/rng{231}/' quiz.cpp > game/quiz.cpp
session 'diff quiz.cpp game/quiz.cpp' > "$here/output_quiz_diff.txt"
cd game
{ build quiz; PAUSE=2.8 typed ./quiz b a b a a; } > "$here/output_quiz.txt"
cd ..

# In older code: srand(time(nullptr)) gives the same dice twice within a second (both runs start just after a new
# second begins); std::cin >> with clear() and ignore().
session 'g++ -std=c++23 -Wall -o dice_time dice_time.cpp' > older.txt
s=$(date +%s); while [ "$(date +%s)" = "$s" ]; do :; done
{ cat older.txt; session ./dice_time ./dice_time; } > "$here/output_dice_time.txt"
{ build pick_clear; typed ./pick_clear b 9 2; } > "$here/output_pick_clear.txt"

# Interview corner: 600,000 shuffles of three cards, the naive swap against Fisher-Yates.
{ build shuffles; session ./shuffles; } > "$here/output_shuffles.txt"

# The Short: the cold open and its fix, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o go rand.cpp' ./go ./go > "$here/output_short_rand.txt"
session 'g++ -std=c++23 -o go short_dice.cpp' ./go ./go > "$here/output_short_dice.txt"

# The Act I review set (review/): each solution with an example.
sed 's/rng{device()}/rng{231}/' 7_guess.cpp > 7_guess_seed.cpp
{ for p in 1_temperature 2_coins 3_grade 4_collatz 5_days 6_second; do g++ -std=c++23 -Wall -Wextra -o $p $p.cpp; done
  g++ -std=c++23 -Wall -Wextra -o 7_guess 7_guess_seed.cpp
  typed ./1_temperature 21.5; typed ./1_temperature -40; typed ./2_coins 287
  typed ./3_grade 80; typed ./3_grade twenty; typed ./4_collatz 27
  session ./5_days ./6_second
  typed ./7_guess 50 75 88 81 78 79
} > "$here/output_review.txt" 2>&1

rm -rf "$w"
