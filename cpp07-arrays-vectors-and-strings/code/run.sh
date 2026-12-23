#!/usr/bin/env bash
# CPP07's saved runs. Every command and output on screen in CPP07 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# Programs that read the keyboard, and programs that crash, run in a real terminal (a pseudo-terminal, through
# `script`), so the saved run shows what was typed and the shell's "Aborted" line, exactly as a terminal does.
# Reading past the end of a vector is undefined behavior: sixth, past, six and dangling can print something else on
# another machine, compiler or day. Nothing here is timed, so there's no run_speed.sh.
set -u
here=$(pwd)
w=$(mktemp -d)
cp ./*.cpp errors/*.cpp "$w"/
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

# Run a program in a pseudo-terminal and type the given lines into it (if any), one every half second.
typed() { # command, then the lines to type
    local cmd=$1; shift
    printf '$ %s\n' "$cmd"
    { for l in "$@"; do sleep 0.5; printf '%s\n' "$l"; done; sleep 0.5; } | script -qfec "$cmd" /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

build() { # name -> a session that builds with g++ and runs it
    session "g++ -std=c++23 -Wall -o $1 $1.cpp" "./$1"
}

# The cold open: the sixth of five scores. Without optimization, g++ switches on the library's own checks and the
# program stops; with -O2 it prints a sixth score. clang++ (libc++) prints one either way.
{ session 'g++ -std=c++23 -Wall -o sixth sixth.cpp'; typed ./sixth; } > "$here/output_sixth_O0.txt"
session 'g++ -std=c++23 -Wall -O2 -o sixth sixth.cpp' './sixth' > "$here/output_sixth_O2.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o sixth sixth.cpp' './sixth' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -O2 -o sixth sixth.cpp' './sixth' > "$here/output_sixth_clang.txt"

# An index counts from zero; a vector grows; a std::array doesn't.
build scores > "$here/output_scores.txt"
build names > "$here/output_names.txt"
build months > "$here/output_months.txt"
session 'g++ -std=c++23 -Wall -o array_push array_push.cpp' > "$here/output_error_array_push.txt"

# range-for by value, by reference, by const reference (both compilers warn about the first loop).
build curve > "$here/output_curve.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o curve curve.cpp' > "$here/output_curve_clang.txt"

# Under the hood: [] and .at() in machine code.
session 'g++ -std=c++23 -O2 -c get.cpp' \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn get.o | sed -n "/<get/,\$p"' > "$here/output_get_O2.txt"

# Past the end: what sits next to five scores (g++ -O2), and .at(), which checks in every build.
session 'g++ -std=c++23 -Wall -O2 -o past past.cpp' './past' > "$here/output_past.txt"
{ session 'g++ -std=c++23 -Wall -O2 -o at at.cpp'; typed ./at; } > "$here/output_at.txt"
{ session 'g++ -std=c++23 -Wall -o at at.cpp'; typed ./at
  session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o at at.cpp'; typed ./at
  session 'clang++ -std=c++23 -stdlib=libc++ -Wall -O2 -o at at.cpp'; typed ./at; } > "$here/output_at_other_builds.txt"

# size() is unsigned: 0 - 1 on an empty vector, and an int index against it (g++ -Wall warns). A const& parameter.
build empty > "$here/output_empty.txt"
session 'g++ -std=c++23 -Wall -o int_index int_index.cpp' './int_index' > "$here/output_int_index.txt"
build average > "$here/output_average.txt"
build grid > "$here/output_grid.txt"

# Under the hood: how a vector grows (libstdc++, then libc++), and with reserve.
build growth > "$here/output_growth.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o growth growth.cpp' './growth' > "$here/output_growth_clang.txt"
build reserve > "$here/output_reserve.txt"

# Strings, and looking at one without copying it. dangling's view outlives its string: clang++ warns, g++ says nothing,
# and the run prints garbage (cat -v shows the unprintable bytes; they change from run to run).
build text > "$here/output_text.txt"
build surprises > "$here/output_surprises.txt"
build split > "$here/output_split.txt"
build view > "$here/output_view.txt"
session 'g++ -std=c++23 -Wall -Wextra -o dangling dangling.cpp' './dangling | cat -v' > "$here/output_dangling.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o dangling dangling.cpp' > "$here/output_dangling_clang.txt"

# In older code: C arrays, C strings and the zero at the end.
build older > "$here/output_older.txt"

# Problem time: reverse a string, a palindrome, two costs that add up.
build reverse > "$here/output_reverse.txt"
{ session 'g++ -std=c++23 -Wall -o palindrome palindrome.cpp'
  typed ./palindrome 'Never odd or even'
  typed ./palindrome 'A man, a plan, a canal: Panama'
  typed ./palindrome 'Almost a palindrome'; } > "$here/output_palindrome.txt"
build two_sum > "$here/output_two_sum.txt"

# Interview corner: how many items move during 1,000 push_backs, doubling, and growing by one each time.
build moves > "$here/output_moves.txt"
build moves_by_one > "$here/output_moves_by_one.txt"

# The Short: the cold open and .at(), with commands short enough for its 36 px terminal. With -Wall, so "no warning" is
# fair. (Copy scores[5] into an int first, and g++ -Wall -O2 does warn: -Warray-bounds.)
session 'g++ -std=c++23 -Wall -O2 -o go six.cpp' './go' > "$here/output_short_six.txt"
{ session 'g++ -std=c++23 -Wall -O2 -o go safe.cpp'; typed ./go; } > "$here/output_short_safe.txt"

rm -rf "$w"
