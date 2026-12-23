#!/usr/bin/env bash
# CPP11's saved runs. Every command and output on screen in CPP11 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# The project is copied to /toolbox (inside the container) and grows there, step by step, as in the episode: each step
# puts another CMakeLists.txt in place (steps/, then toolbox/CMakeLists.txt, the finished one). No network is used: the
# library that FetchContent downloads comes from a Git repository made here, in /srv/git/bars.git.
# The timings are in run_speed.sh (they depend on the machine). Ninja runs several steps at once, so the order of its
# numbered lines can change from run to run; how many there are doesn't.
set -u
here=$(pwd)

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Five runs of one timed command; the session of the middle one (by its `real` time) is kept, so what's on screen is
# neither a lucky nor an unlucky run.
typical() {
    local i d; d=$(mktemp -d)
    for i in 1 2 3 4 5; do session "$1" > "$d/$i"; done
    cat "$d/$(for i in 1 2 3 4 5; do sed -n "s/^real\t0m\(.*\)s$/\1 $i/p" "$d/$i"; done | sort -n | sed -n 3p | cut -d' ' -f2)"
    rm -rf "$d"
}

# A fresh copy of the project in /toolbox.
fresh() {
    cd /
    rm -rf /toolbox
    cp -r "$here/toolbox" /toolbox
    cd /toolbox
}
step() { cp "$here/steps/$1/CMakeLists.txt" /toolbox/CMakeLists.txt; }

{
    g++ --version | head -1
    cmake --version | head -1
    echo "ninja $(ninja --version)"
    make --version | head -1
    git --version
    objdump --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' libgtest-dev
} > "$here/TOOLCHAIN.txt"

# The cold open: one source file, one CMakeLists.txt (steps/2_cxx23, four lines), two builds.
fresh
step 2_cxx23
session 'cmake -B slow -G Ninja' 'cmake --build slow' 'time ./slow/two_sum' > "$here/output_slow.txt"
session 'cmake -B fast -G Ninja -DCMAKE_BUILD_TYPE=Release' 'cmake --build fast' 'time ./fast/two_sum' > "$here/output_fast.txt"
# What the missing word changes: the build type in the cache, and the options in the plan (build.ninja).
session 'grep CMAKE_BUILD_TYPE slow/CMakeCache.txt' 'grep CMAKE_BUILD_TYPE fast/CMakeCache.txt' > "$here/output_build_type.txt"
session 'grep -m1 " FLAGS" slow/build.ninja' 'grep -m1 " FLAGS" fast/build.ninja' > "$here/output_plan_flags.txt"
session "grep 'CXX_FLAGS.*STRING' slow/CMakeCache.txt" > "$here/output_flags.txt"
# Under the hood: the same function, has_pair, in both programs.
dis='objdump -d -C -M intel --no-addresses --no-show-raw-insn'
session "$dis slow/two_sum | sed -n '/^<has_pair/,/^\$/p'" > "$here/output_has_pair_slow.txt"
session "$dis fast/two_sum | sed -n '/^<has_pair/,/^\$/p'" > "$here/output_has_pair_fast.txt"

# The trap: a typing mistake in the build type. CMake accepts any word, and adds no options for one it doesn't know.
session 'cmake -B typo -G Ninja -DCMAKE_BUILD_TYPE=Relase' 'cmake --build typo' 'time ./typo/two_sum' \
    'grep -m1 " FLAGS" typo/build.ninja' > "$here/output_typo.txt"

# By hand: five commands. prime.cpp has a bug first (changes/bug: < instead of <=), so 4, 9 and 25 are called prime.
# Then the bug is fixed in prime.cpp, but only primes is built again: it still links the old library.
fresh
cp "$here/changes/bug/prime.cpp" mathx/prime.cpp
session 'g++ -std=c++23 -c mathx/gcd.cpp mathx/prime.cpp' 'ar rcs libmathx.a gcd.o prime.o' \
    'g++ -std=c++23 -Imathx -o primes primes.cpp libmathx.a' 'g++ -std=c++23 -Imathx -o fraction fraction.cpp libmathx.a' \
    'g++ -std=c++23 -o two_sum two_sum.cpp' './primes' > "$here/output_by_hand.txt"
cp "$here/toolbox/mathx/prime.cpp" mathx/prime.cpp
session 'g++ -std=c++23 -Imathx -o primes primes.cpp libmathx.a' './primes' > "$here/output_stale.txt"
session 'g++ -std=c++23 -c mathx/prime.cpp' 'ar rcs libmathx.a gcd.o prime.o' \
    'g++ -std=c++23 -Imathx -o primes primes.cpp libmathx.a' './primes' > "$here/output_by_hand_fixed.txt"

# The smallest CMakeLists.txt: three lines. println needs C++23, so the build stops; a fourth line asks for it.
fresh
step 1_three_lines
session 'cmake -B build -G Ninja' > "$here/output_configure.txt"
session 'cmake --build build' > "$here/output_println.txt"
step 2_cxx23
session 'cmake --build build' './build/two_sum' > "$here/output_first.txt"
session 'wc -l CMakeLists.txt build/build.ninja' 'ls build' > "$here/output_plan.txt"
session 'rm -rf build' 'cmake -B build -G Ninja' 'cmake --build build' './build/two_sum' > "$here/output_disposable.txt"
session 'cat .gitignore' > "$here/output_gitignore.txt"

# A library target. First nobody says where mathx.hpp is; then only the library itself knows (PRIVATE); then PUBLIC.
step 3_library
session 'cmake --build build' > "$here/output_library.txt"
step 4_private
session 'cmake --build build' > "$here/output_private.txt"
cp "$here/toolbox/CMakeLists.txt" .
session 'cmake --build build' './build/primes' './build/fraction' > "$here/output_public.txt"
session 'wc -l CMakeLists.txt build/build.ninja' > "$here/output_plan_size.txt"
# What travelled along the arrows, read from the plan: the options for prime.cpp (in mathx) and for primes.cpp.
session "grep -A9 'prime.cpp.o:' build/build.ninja | grep -E 'FLAGS|INCLUDES'" \
    "grep -A9 'primes.cpp.o:' build/build.ninja | grep -E 'FLAGS|INCLUDES'" > "$here/output_arrows.txt"

# Build again: nothing changed, one source file changed, a program changed, the header changed.
rm -rf build
cmake -B build -G Ninja > /dev/null
session 'cmake --build build' > "$here/output_build_all.txt"
session 'cmake --build build' > "$here/output_rebuild_none.txt"
cp "$here/changes/prime.cpp" mathx/prime.cpp
session 'cmake --build build' './build/primes' > "$here/output_rebuild_prime.txt"
sed -i 's/{} ", n/{}  ", n/' primes.cpp
session 'cmake --build build' > "$here/output_rebuild_primes.txt"
sed -i '1a // last changed today' mathx/mathx.hpp
session 'cmake --build build' > "$here/output_rebuild_header.txt"
echo "A note." >> README.md
session 'cmake --build build' > "$here/output_rebuild_readme.txt"

# Presets: the build types get names, in a file.
fresh
session 'cmake --list-presets' > "$here/output_presets.txt"
session 'cmake --preset release' 'cmake --build build/release' 'time ./build/release/two_sum' > "$here/output_preset_release.txt"
session 'cmake --preset debug' 'cmake --build build/debug' > "$here/output_preset_debug.txt"
# A misspelled preset is an error, unlike a misspelled build type.
session 'cmake --preset relase' > "$here/output_preset_typo.txt"
rm -rf build

# A library that's already installed: find_package. (The Debian package is 1.16.0; its CMake file says 1.15.0.)
step 5_tests
cp "$here/steps/5_tests/tests.cpp" .
session 'cmake -B build -G Ninja' 'cmake --build build' './build/tests' > "$here/output_tests.txt"
rm -rf build

# A library from a Git repository: FetchContent. The repository is made here, from bars/, with one commit and a tag.
rm -rf /srv/git/bars.git
mkdir -p /srv/git
cp -r "$here/bars" /srv/git/bars.git
(
    cd /srv/git/bars.git || exit 1
    git init -q -b main
    git add .
    git -c user.name=course -c user.email=course@example.com commit -q -m 'bars 1.0'
    git tag v1.0
)
step 6_chart
cp "$here/steps/6_chart/chart.cpp" .
session 'cmake -B build -G Ninja' 'cmake --build build' './build/chart' 'ls build/_deps' > "$here/output_fetch.txt"

# In older code: global settings, a build folder made by hand, and Makefiles (CMake's default on Linux).
fresh
cp "$here/older/CMakeLists.txt" .
session 'mkdir build' 'cd build' 'cmake ..' 'make' './primes' > "$here/output_older.txt"

# Problem 1: eleven programs from episodes 4 to 7, one CMakeLists.txt with a foreach.
rm -rf /problems
cp -r "$here/problems" /problems
cd /problems
session 'ls *.cpp | wc -l' 'cmake -B build -G Ninja' 'cmake --build build' > "$here/output_problems.txt"
session './build/two_sum' './build/gcd' 'echo 97 | ./build/prime' 'echo 4 | ./build/pyramid' > "$here/output_problems_run.txt"

# Interview corner: work inside an assert disappears in a Release build (-DNDEBUG), without a warning.
rm -rf /interview
cp -r "$here/interview" /interview
cd /interview
session 'cmake -B debug -G Ninja -DCMAKE_BUILD_TYPE=Debug' 'cmake --build debug' './debug/saved' \
    'cmake -B release -G Ninja -DCMAKE_BUILD_TYPE=Release' 'cmake --build release' './release/saved' > "$here/output_interview.txt"
# What the preprocessor leaves of line 12 when NDEBUG is defined.
session "g++ -std=c++23 -E saved.cpp | tail -n 5" "g++ -std=c++23 -DNDEBUG -E saved.cpp | tail -n 5" > "$here/output_interview_text.txt"
cp saved_fixed.cpp saved.cpp
session 'cmake --build release' './release/saved' > "$here/output_interview_fixed.txt"

# The Short: the cold open again, with commands short enough for its 36 px terminal (without -G Ninja, so make builds).
fresh
step 2_cxx23
{ session 'cmake -B slow' 'cmake --build slow'; typical 'time ./slow/two_sum'; } > "$here/output_short_slow.txt"
{ session 'cmake -B fast -DCMAKE_BUILD_TYPE=Release' 'cmake --build fast'; typical 'time ./fast/two_sum'; } > "$here/output_short_fast.txt"
session 'cd slow' 'grep BUILD_TYPE: CMakeCache.txt' 'cd ../fast' 'grep BUILD_TYPE: CMakeCache.txt' > "$here/output_short_check.txt"

cd /
rm -rf /toolbox /problems /interview /srv/git/bars.git
