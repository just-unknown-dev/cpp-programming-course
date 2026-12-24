#!/usr/bin/env bash
# CPP20's saved runs. Every command and output on screen in CPP20 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizers.) Each program is copied to a scratch folder, /cpp20, and built there,
# so the commands read exactly as on screen. Programs that crash, or print a sanitizer's report, run in a real terminal
# (a pseudo-terminal, through `script`), so their messages land between the program's own lines, as they do for you.
# kept.cpp and owner.cpp are undefined behavior: another compiler, version or machine can print something else.
# Addresses and process numbers change from run to run, and the megabytes can move by one. The timings are in run_speed.sh.
set -u
here=$(pwd)
w=/cpp20
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp errors/*.cpp cost/*.cpp problems/*.cpp short/*.cpp "$w"/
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

# Run a program in a pseudo-terminal, and keep its exit status in $status. A real terminal shows the reports in color;
# here the colors are off, so the saved text has no color codes in it.
export ASAN_OPTIONS=color=never LSAN_OPTIONS=color=never
status=0
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
    status=${PIPESTATUS[0]}
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev libc6
    script --version
} > "$here/TOOLCHAIN.txt"

CLANG='clang++ -std=c++23 -stdlib=libc++'
GCC='g++ -std=c++23 -Wall -Wextra'
SAN='g++ -std=c++23 -g -fsanitize=address'

# The quiz: the leaking one from CPP19 (the same file), and the new one, with a unique_ptr and no delete anywhere.
session "$GCC -o quiz_stats quiz_stats_raw.cpp" './quiz_stats' > "$here/output_quiz_stats_raw.txt"
session "$GCC -o quiz_stats quiz_stats.cpp" './quiz_stats' 'grep -c delete quiz_stats.cpp' > "$here/output_quiz_stats.txt"
session "$GCC -O2 -o quiz_stats quiz_stats.cpp" './quiz_stats' "$CLANG -Wall -Wextra -o quiz_stats quiz_stats.cpp" './quiz_stats' \
    "$CLANG -Wall -Wextra -O2 -o quiz_stats quiz_stats.cpp" './quiz_stats' > "$here/output_quiz_stats_builds.txt"
# With the address sanitizer: no report, exit code 0. (Its answers go into a file: with the sanitizer in it, a program uses
# much more memory, because blocks that come back stay closed for a while.)
session "$SAN -o quiz_stats quiz_stats.cpp" './quiz_stats > answers.txt' 'echo $?' > "$here/output_quiz_stats_asan.txt"

# The idea: a local's cleanup function runs on every way out.
session "$GCC -o cleanup cleanup.cpp" './cleanup' > "$here/output_cleanup.txt"

# One int, by hand (CPP19's score.cpp) and with a unique_ptr: the same output.
session "$GCC -o score score_by_hand.cpp" './score' > "$here/output_score_by_hand.txt"
session "$GCC -o score score.cpp" './score' > "$here/output_score.txt"

# One owner: it can't be copied (both compilers), but it can be handed over.
session "$GCC -o copy copy.cpp" > "$here/output_copy.txt"
session "$CLANG -o copy copy.cpp" > "$here/output_copy_clang.txt"
session "$GCC -o hand_over hand_over.cpp" './hand_over' > "$here/output_hand_over.txt"

# Into and out of functions. Then an address that was kept too long: a use after free, still possible.
session "$GCC -o functions functions.cpp" './functions' > "$here/output_functions.txt"
session "$GCC -o kept kept.cpp" './kept' > "$here/output_kept.txt"
{ session "$SAN -o kept kept.cpp"; tty_run ./kept; } > "$here/output_kept_asan.txt"

# Several owners: the count goes up and down, and the cleanup runs at zero. The sizes, and how many blocks are asked for.
session "$GCC -o shared shared.cpp" './shared' > "$here/output_shared.txt"
session "$GCC -o sizes sizes.cpp" './sizes' "$CLANG -Wall -Wextra -o sizes sizes.cpp" './sizes' > "$here/output_sizes.txt"
session "$GCC -o allocations allocations.cpp" './allocations' "$CLANG -Wall -Wextra -o allocations allocations.cpp" './allocations' \
    > "$here/output_allocations.txt"

# One owner can become several, later.
session "$GCC -o upgrade upgrade.cpp" './upgrade' > "$here/output_upgrade.txt"

# Two players who own each other are never cleaned up. With a weak_ptr, they are.
session "$GCC -o partners partners.cpp" './partners' > "$here/output_partners.txt"
{ session "$SAN -o partners partners.cpp"; tty_run ./partners; } > "$here/output_partners_asan.txt"
session "$GCC -o partners partners_weak.cpp" './partners' > "$here/output_partners_weak.txt"

# None of the good ones leaks, or uses memory it shouldn't: the sanitizer has nothing to say.
{ for p in cleanup score hand_over functions shared upgrade owner_fixed which; do
      session "$SAN -Wall -Wextra -o $p $p.cpp"; tty_run "./$p"; printf '$ echo $?\n%s\n' "$status"
  done
  session "$SAN -Wall -Wextra -o partners partners_weak.cpp"; tty_run ./partners; printf '$ echo $?\n%s\n' "$status"; } > "$here/output_clean.txt"

# Under the hood: best_of with two deletes by hand, and with a unique_ptr. clang++ -O2 makes the same machine code; g++'s
# two versions differ a little. nm shows what the new one still calls.
{
    session "$CLANG -O2 -c best_by_hand.cpp best_unique.cpp" \
        'objcopy -O binary --only-section=.text best_by_hand.o by_hand.text' \
        'objcopy -O binary --only-section=.text best_unique.o unique.text' \
        'cmp by_hand.text unique.text && echo same machine code' \
        'wc -c < unique.text' 'grep -c delete best_unique.cpp' 'nm -C best_unique.o'
} > "$here/output_cost_clang.txt"
{
    session 'g++ -std=c++23 -O2 -c best_by_hand.cpp best_unique.cpp' \
        'objcopy -O binary --only-section=.text best_by_hand.o by_hand.text' \
        'objcopy -O binary --only-section=.text best_unique.o unique.text' \
        'wc -c < by_hand.text' 'wc -c < unique.text'
} > "$here/output_cost_gcc.txt"

# In older code: auto_ptr. An equals sign that empties the right-hand side; and clang++ in C++23, where it no longer exists.
session 'g++ -std=c++98 -o older older.cpp' './older' > "$here/output_older.txt"
session "$CLANG -o older older.cpp" > "$here/output_older_removed.txt"

# Problem 1: a tiny unique_ptr. Copied, it gives the same block back twice; with = delete, the copy doesn't compile.
{ session "$GCC -o owner owner.cpp"; tty_run ./owner; } > "$here/output_owner.txt"
{ session "$SAN -o owner owner.cpp"; tty_run ./owner; } > "$here/output_owner_asan.txt"
session 'g++ -std=c++23 -o owner owner_copy.cpp' > "$here/output_owner_copy.txt"
session "$GCC -o owner owner_fixed.cpp" './owner' > "$here/output_owner_fixed.txt"

# Problem 2: which one would you use?
session "$GCC -o which which.cpp" './which' > "$here/output_which.txt"

# The Short: first the quiz with a raw pointer (the same file as in CPP19's Short), then the one with a unique_ptr, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -Wall -o quiz quiz_raw.cpp' './quiz' > "$here/output_short_raw.txt"
session 'g++ -std=c++23 -Wall -o quiz quiz.cpp' './quiz' 'grep -c delete quiz.cpp' > "$here/output_short.txt"
session 'g++ -std=c++23 -g -fsanitize=address \
  -o quiz quiz.cpp' './quiz > answers.txt' 'echo $?' > "$here/output_short_asan.txt"

cd /
rm -rf "$w"
