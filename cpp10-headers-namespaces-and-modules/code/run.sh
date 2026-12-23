#!/usr/bin/env bash
# CPP10's saved runs. Every command and output on screen in CPP10 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program (or folder of files) is copied to a scratch folder and built there, so the commands read exactly as on
# screen. A changed version of a file lives in a subfolder under the same name (with_using/counter.cpp is counter.cpp
# with one line added) and replaces the first one before the second run, as if you had edited it.
# The compile times are in run_speed.sh (they depend on the machine).
set -u
here=$(pwd)
w=$(mktemp -d)

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Start in a new scratch folder with copies of the given files (paths from the code folder).
fresh() {
    local d
    d=$(mktemp -d -p "$w")
    (cd "$here" && cp "$@" "$d/")
    cd "$d"
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
} > "$here/TOOLCHAIN.txt"

# The cold open: one line added, and the program's own `count` is ambiguous. clang++ with libc++ accepts the same file.
fresh counter.cpp
session 'g++ -std=c++23 -o counter counter.cpp' './counter' > "$here/output_counter.txt"
fresh with_using/counter.cpp
session 'g++ -std=c++23 -o counter counter.cpp' > "$here/output_counter_using.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o counter counter.cpp' './counter' > "$here/output_counter_clang.txt"

# One file, then three: a source file without the declarations, then the header, built by hand.
fresh one_file.cpp
session 'g++ -std=c++23 -Wall -o one_file one_file.cpp' './one_file' > "$here/output_one_file.txt"
fresh split/no_header/main.cpp
session 'g++ -std=c++23 -c main.cpp' > "$here/output_no_header.txt"
fresh split/mathx.hpp split/mathx.cpp split/main.cpp
session 'g++ -std=c++23 -c mathx.cpp' 'g++ -std=c++23 -c main.cpp' 'g++ -std=c++23 -o app main.o mathx.o' './app' \
    > "$here/output_split.txt"
# The header, pasted: -E stops after the preprocessor, and -P leaves out its line markers.
session 'g++ -std=c++23 -E -P mathx.cpp' > "$here/output_pasted.txt"
session 'g++ -std=c++23 -E -P main.cpp > main.txt' 'head -n 3 main.txt' 'tail -n 3 main.txt' > "$here/output_pasted_main.txt"
# The source file changes and the header doesn't. With its own #include, the compiler catches it; without, everything
# builds and links (calling the function would be undefined behavior, so the program isn't run).
cp "$here/split/changed/mathx.cpp" .
session 'g++ -std=c++23 -c mathx.cpp' > "$here/output_changed.txt"
cp "$here/split/changed_alone/mathx.cpp" .
session 'g++ -std=c++23 -Wall -Wextra -c mathx.cpp' 'g++ -std=c++23 -o app main.o mathx.o' 'echo $?' > "$here/output_changed_alone.txt"

# The same header twice in one file, then #pragma once; then the other header gets it too (every header should).
fresh twice/settings.hpp twice/teams.hpp twice/main.cpp
session 'g++ -std=c++23 -c main.cpp' > "$here/output_twice.txt"
cp "$here/twice/fixed/settings.hpp" .
session 'g++ -std=c++23 -o main main.cpp' './main' > "$here/output_twice_fixed.txt"
cp "$here/twice/fixed/teams.hpp" .
session 'g++ -std=c++23 -o main main.cpp' './main' > "$here/output_twice_every.txt"

# The one-definition rule: a function defined in a header that two files include, then `inline`.
fresh odr/mathx.hpp odr/report.cpp odr/main.cpp
session 'g++ -std=c++23 -c main.cpp' 'g++ -std=c++23 -c report.cpp' 'g++ -std=c++23 -o app main.o report.o' > "$here/output_odr.txt"
session 'nm -C main.o | grep square' 'nm -C report.o | grep square' > "$here/output_odr_nm.txt"
cp "$here/odr/fixed/mathx.hpp" .
session 'g++ -std=c++23 -c main.cpp' 'g++ -std=c++23 -c report.cpp' 'g++ -std=c++23 -o app main.o report.o' './app' > "$here/output_odr_fixed.txt"
session 'nm -C main.o | grep square' 'nm -C report.o | grep square' 'nm -C app | grep square' > "$here/output_odr_fixed_nm.txt"

# Namespaces.
fresh floors.cpp volumes.cpp
session 'g++ -std=c++23 -Wall -o floors floors.cpp' './floors' > "$here/output_floors.txt"
session 'g++ -std=c++23 -Wall -o volumes volumes.cpp' './volumes' > "$here/output_volumes.txt"

# using namespace std in a header reaches everyone who includes it; then the quiet version: 5 letters become 6.
fresh using_header/helpers.hpp using_header/main.cpp
session 'g++ -std=c++23 -c main.cpp' > "$here/output_using_header.txt"
fresh letters.cpp
session 'g++ -std=c++23 -Wall -Wextra -o letters letters.cpp' './letters' > "$here/output_letters.txt"
fresh with_using/letters.cpp
session 'g++ -std=c++23 -Wall -Wextra -o letters letters.cpp' './letters' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o letters letters.cpp' './letters' > "$here/output_letters_using.txt"

# Helpers for one file only: the same name in two files, then an unnamed namespace around each.
fresh unnamed/checks.hpp unnamed/scores.cpp unnamed/ages.cpp unnamed/main.cpp
session 'g++ -std=c++23 -c main.cpp scores.cpp ages.cpp' 'g++ -std=c++23 -o app main.o scores.o ages.o' > "$here/output_helpers.txt"
cp "$here/unnamed/fixed/scores.cpp" "$here/unnamed/fixed/ages.cpp" .
session 'g++ -std=c++23 -c main.cpp scores.cpp ages.cpp' 'g++ -std=c++23 -o app main.o scores.o ages.o' './app' > "$here/output_helpers_fixed.txt"
session 'nm -C scores.o' > "$here/output_helpers_nm.txt"

# Modules: `import std;` with g++ (compile the std module once, then use it), and with clang++ and libc++.
fresh modules/hello.cpp
session 'g++ -std=c++23 -o hello hello.cpp' > "$here/output_import_noflag.txt"
session 'g++ -std=c++23 -fmodules -o hello hello.cpp' > "$here/output_import_nostd.txt"
session 'g++ -std=c++23 -fmodules -c -fsearch-include-path bits/std.cc' 'g++ -std=c++23 -fmodules -o hello hello.cpp' './hello' \
    > "$here/output_import_std.txt"
fresh modules/hello.cpp
session 'g++ -std=c++23 -fmodules --compile-std-module -o hello hello.cpp' './hello' > "$here/output_import_oneflag.txt"
fresh modules/hello.cpp
session 'STD=/usr/lib/llvm-23/share/libc++/v1/std.cppm' \
    'clang++ -std=c++23 -stdlib=libc++ -Wno-reserved-module-identifier --precompile -o std.pcm $STD' \
    'clang++ -std=c++23 -stdlib=libc++ -fmodule-file=std=std.pcm -o hello hello.cpp' './hello' > "$here/output_import_std_clang.txt"
# Your own module: it has to be compiled before the file that imports it, and what isn't exported stays inside.
fresh modules/mathx.cppm modules/main.cpp modules/hidden.cpp
g++ -std=c++23 -fmodules -c -fsearch-include-path bits/std.cc
session 'g++ -std=c++23 -fmodules -c main.cpp' > "$here/output_module_order.txt"
session 'g++ -std=c++23 -fmodules -c mathx.cppm' 'g++ -std=c++23 -fmodules -o app main.cpp mathx.o' './app' > "$here/output_module.txt"
session 'g++ -std=c++23 -fmodules -c hidden.cpp' > "$here/output_module_hidden.txt"
# What GCC 16.2's own manual page says about modules (its raw text: \- is a hyphen, \fB and \fR switch bold on and off).
session "grep -m1 -A1 'modules support' /usr/local/share/man/man1/g++.1" > "$here/output_modules_manual.txt"

# How much text the compiler reads: the same three-line main after the preprocessor.
fresh speed/include_print.cpp speed/include_all.cpp speed/import_std.cpp
session 'g++ -std=c++23 -E include_print.cpp | wc -l' 'g++ -std=c++23 -E include_all.cpp | wc -l' \
    'g++ -std=c++23 -fmodules -E import_std.cpp | wc -l' > "$here/output_lines.txt"

# In older code: an include guard (the header is included twice on purpose) and `static` for this file only.
fresh older/mathx.h older/mathx.cpp older/main.cpp
session 'g++ -std=c++23 -Wall -o app main.cpp mathx.cpp' './app' > "$here/output_older.txt"

# Problem time: header or source file? (Two files include kit.hpp, and it links.) Then the little library.
fresh sorting/kit.hpp sorting/kit.cpp sorting/main.cpp
session 'g++ -std=c++23 -Wall -o app main.cpp kit.cpp' './app' > "$here/output_sorting.txt"
fresh library/mathx.hpp library/gcd.cpp library/prime.cpp library/primes.cpp library/fraction.cpp
session 'g++ -std=c++23 -Wall -c gcd.cpp prime.cpp' 'ar rcs libmathx.a gcd.o prime.o' \
    'g++ -std=c++23 -Wall -o primes primes.cpp libmathx.a' './primes' \
    'g++ -std=c++23 -Wall -o fraction fraction.cpp libmathx.a' './fraction' > "$here/output_library.txt"

# Interview corner: #pragma once, and still a link error; then the two fixes.
fresh interview/greet.hpp interview/party.cpp interview/main.cpp
session 'g++ -std=c++23 -c main.cpp party.cpp' 'g++ -std=c++23 -o app main.o party.o' > "$here/output_interview.txt"
fresh interview/fix_split/greet.hpp interview/fix_split/greet.cpp interview/party.cpp interview/main.cpp
session 'g++ -std=c++23 -c main.cpp party.cpp greet.cpp' 'g++ -std=c++23 -o app main.o party.o greet.o' './app' > "$here/output_interview_split.txt"
fresh interview/fix_inline/greet.hpp interview/party.cpp interview/main.cpp
session 'g++ -std=c++23 -c main.cpp party.cpp' 'g++ -std=c++23 -o app main.o party.o' './app' > "$here/output_interview_inline.txt"

# The Short: the cold open and the quiet version, with commands short enough for its 36 px terminal.
fresh counter.cpp
session 'g++ -std=c++23 -o go counter.cpp' './go' > "$here/output_short_counter.txt"
fresh with_using/counter.cpp
session 'g++ -std=c++23 -o go counter.cpp' > "$here/output_short_using.txt"
fresh letters.cpp
session 'g++ -std=c++23 -Wall -o go letters.cpp' './go' > "$here/output_short_letters.txt"
fresh with_using/letters.cpp
session 'g++ -std=c++23 -Wall -o go letters.cpp' './go' > "$here/output_short_letters_using.txt"

cd "$here"
rm -rf "${w:?}"
