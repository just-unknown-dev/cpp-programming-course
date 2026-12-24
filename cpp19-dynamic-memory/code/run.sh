#!/usr/bin/env bash
# CPP19's saved runs. Every command and output on screen in CPP19 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizers.) Each program is copied to a scratch folder, /cpp19, and built there,
# so the commands read exactly as on screen. Programs that crash, or print a sanitizer's report, run in a real terminal
# (a pseudo-terminal, through `script`), so their messages land between the program's own lines, as they do for you.
# late.cpp, twice.cpp and brackets*.cpp are undefined behavior: another compiler, version or machine can print something
# else. Addresses and process numbers change from run to run, and the megabytes can move by one.
set -u
here=$(pwd)
w=/cpp19
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp problems/*.cpp short/*.cpp "$w"/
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

# Run a program in a pseudo-terminal and type the given lines into it, one every half second.
typed() { # command, then the lines to type
    local cmd=$1; shift
    printf '$ %s\n' "$cmd"
    { for l in "$@"; do sleep 0.5; printf '%s\n' "$l"; done; sleep 0.5; } | script -qfec "$cmd" /dev/null | tr -d '\r'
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

# The quiz: right every time, and its memory grows. No warning, from either compiler, with or without -O2.
session "$GCC -o quiz_stats quiz_stats.cpp" './quiz_stats' > "$here/output_quiz_stats.txt"
session "$GCC -O2 -o quiz_stats quiz_stats.cpp" './quiz_stats' "$CLANG -Wall -Wextra -o quiz_stats quiz_stats.cpp" './quiz_stats' \
    "$CLANG -Wall -Wextra -O2 -o quiz_stats quiz_stats.cpp" './quiz_stats' > "$here/output_quiz_stats_builds.txt"

# new and delete; a value that outlives the function that made it; a whole row, its size typed in.
session "$GCC -o score score.cpp" './score' > "$here/output_score.txt"
session "$GCC -o make_score make_score.cpp" './make_score' > "$here/output_make_score.txt"
{ session "$GCC -o players players.cpp"; typed ./players 30; } > "$here/output_players.txt"
# None of the three leaks, and none uses memory it shouldn't: the sanitizer has nothing to say.
{ session "$SAN -o score score.cpp"; tty_run ./score
  session "$SAN -o make_score make_score.cpp"; tty_run ./make_score
  session "$SAN -o players players.cpp"; typed ./players 30; } > "$here/output_clean.txt"

# The leak: what the sanitizer says when the program ends, and what happens when the memory runs out (about 200 MB,
# in units of 1,024 bytes, for this shell and everything it starts).
{ session "$SAN -o quiz_stats quiz_stats.cpp"; tty_run ./quiz_stats; } > "$here/output_quiz_stats_asan.txt"
{ session "$GCC -o quiz_stats quiz_stats.cpp"
  printf '$ ulimit -v 200000\n'; (ulimit -v 200000; tty_run ./quiz_stats); } > "$here/output_quiz_stats_limit.txt"

# Under the hood: two ints, 32 bytes apart; a block that was given back is handed out again. The memory of ten million
# ints in one block, and one by one.
session "$GCC -o addresses addresses.cpp" './addresses' './addresses' "$CLANG -Wall -Wextra -o addresses addresses.cpp" './addresses' \
    > "$here/output_addresses.txt"
session "$GCC -o one_by_one one_by_one.cpp" './one_by_one' > "$here/output_one_by_one.txt"

# Use after free: no crash, no warning, and the wrong player loses the points. Then ASan's report.
session "$GCC -o late late.cpp" './late' > "$here/output_late.txt"
session "$GCC -O2 -o late late.cpp" './late' "$CLANG -Wall -Wextra -o late late.cpp" './late' > "$here/output_late_builds.txt"
{ session "$SAN -o late late.cpp"; tty_run ./late; } > "$here/output_late_asan.txt"

# Double free: deleting a nullptr does nothing, deleting through the second pointer gives the block back twice.
{ session "$GCC -o twice twice.cpp"; tty_run ./twice; } > "$here/output_twice.txt"
{ session "$GCC -O2 -o twice twice.cpp"; tty_run ./twice
  session "$CLANG -Wall -Wextra -o twice twice.cpp"; tty_run ./twice; } > "$here/output_twice_builds.txt"
{ session "$SAN -o twice twice.cpp"; tty_run ./twice; } > "$here/output_twice_asan.txt"

# new[] with a plain delete: both compilers warn when they see both ends, and (without -O2) say nothing when the delete
# is in another function. With ints it looks fine, with strings it crashes. ASan reports it either way.
{ session "$GCC -o brackets brackets.cpp"; tty_run ./brackets; } > "$here/output_brackets.txt"
session "$CLANG -Wall -Wextra -o brackets brackets.cpp" "$GCC -O2 -o brackets brackets.cpp" './brackets' > "$here/output_brackets_builds.txt"
session "$GCC -o brackets_far brackets_far.cpp" './brackets_far' "$CLANG -Wall -Wextra -o brackets_far brackets_far.cpp" \
    > "$here/output_brackets_far.txt"
# (With -O2, g++ builds the function into main, sees both ends again, and does warn. clang++ still says nothing.)
session "$GCC -O2 -o brackets_far brackets_far.cpp" "$CLANG -Wall -Wextra -O2 -o brackets_far brackets_far.cpp" \
    > "$here/output_brackets_far_builds.txt"
{ session "$SAN -o brackets brackets.cpp"; tty_run ./brackets; } > "$here/output_brackets_asan.txt"
{ session "$SAN -o brackets_far brackets_far.cpp"; tty_run ./brackets_far; } > "$here/output_brackets_far_asan.txt"
{ session "$GCC -o brackets_names brackets_names.cpp"; tty_run ./brackets_names; } > "$here/output_brackets_names.txt"

# In older code: malloc and free. Then the same program with malloc and delete[], and what ASan says about that.
session "$GCC -o older older.cpp" './older' > "$here/output_older.txt"
{ session "$SAN -o older_mixed older_mixed.cpp"; tty_run ./older_mixed; } > "$here/output_older_mixed_asan.txt"

# Problem 1: which of the three functions leak? And the fixes.
session "$GCC -o leaks leaks.cpp" './leaks' > "$here/output_leaks.txt"
{ session "$SAN -o leaks leaks.cpp"; tty_run ./leaks; } > "$here/output_leaks_asan.txt"
{ session "$SAN -Wall -Wextra -o leaks leaks_fixed.cpp"; tty_run ./leaks; } > "$here/output_leaks_fixed.txt"

# Problem 2: the quiz, fixed twice: a second delete[], and a vector.
session "$GCC -o quiz_stats quiz_stats_byhand.cpp" './quiz_stats' > "$here/output_quiz_stats_byhand.txt"
session "$GCC -o quiz_stats quiz_stats_vector.cpp" './quiz_stats' > "$here/output_quiz_stats_vector.txt"
# (Under ASan, both use much more memory: it keeps blocks that were given back closed for a while. No report, exit code 0.)
{ session "$SAN -o quiz_stats quiz_stats_byhand.cpp"; tty_run ./quiz_stats; printf '$ echo $?\n%s\n' "$status"
  session "$SAN -o quiz_stats quiz_stats_vector.cpp"; tty_run ./quiz_stats; printf '$ echo $?\n%s\n' "$status"; } \
    > "$here/output_quiz_stats_fixed_asan.txt"

# The Short: the quiz again, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -Wall -o quiz quiz.cpp' './quiz' > "$here/output_short.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address \
  -o quiz quiz.cpp'; tty_run ./quiz; } > "$here/output_short_asan.txt"
session 'g++ -std=c++23 -Wall -o quiz quiz_fixed.cpp' './quiz' > "$here/output_short_fixed.txt"

cd /
rm -rf "$w"
