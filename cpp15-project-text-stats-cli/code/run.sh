#!/usr/bin/env bash
# CPP15's saved runs. Every command and output on screen in CPP15 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work \
#       justknown/cpp-course:1 bash run.sh
# The project (textstats/) is copied to /textstats (inside the container), and the episode's stages are laid over it:
#   stages/1_first_wash      the first clean_word, which cuts the last letter off café
#   stages/2_before_longest  the project before it knows the longest word
#   stages/3_longest_view    the longest word as a string_view: the planted bug
# then the finished files again. The small programs (first.cpp, args.cpp, read.cpp, older.cpp, go.cpp) are built in there too.
# The timings are in run_speed.sh (they depend on the machine). Ninja runs several steps at once, so the order of its
# numbered lines can change from run to run, and so do the addresses in the sanitizer's report.
set -u
export GTEST_COLOR=no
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

stage() { cp -r "$here/stages/$1/." /textstats/; }

{
    g++ --version | head -1
    clang++ --version | head -1
    cmake --version | head -1
    printf 'ninja %s\n' "$(ninja --version)"
    dpkg-query -W -f='${Package} ${Version}\n' libgtest-dev
    wc --version | head -1
} > "$here/TOOLCHAIN.txt"

rm -rf /textstats
cp -r "$here/textstats" /textstats
cp "$here"/{first,args,read,older,go,short_sum}.cpp /textstats/
cd /textstats

# The cold open: a first version that knows nothing about commas and capitals, then the finished tool. wc agrees with
# the finished tool on the three numbers.
session 'g++ -std=c++23 -Wall -o first first.cpp' './first < stories/lighthouse.txt' > "$here/output_first.txt"
cmake --preset release > /dev/null
cmake --build build/release > /dev/null
session 'build/release/textstats stories/lighthouse.txt' > "$here/output_final_lighthouse.txt"
session 'wc stories/lighthouse.txt' > "$here/output_wc.txt"
session 'build/release/textstats stories' > "$here/output_final_folder.txt"
rm -rf build

# Step 1: what main is handed.
session 'g++ -std=c++23 -Wall -o args args.cpp' './args stories 42 "two words"' './args' > "$here/output_args.txt"

# Step 2: read a file line by line. A file that isn't there: a message on stderr, and exit code 1.
session 'g++ -std=c++23 -Wall -o read read.cpp' './read stories/express.txt | head -n 5' > "$here/output_read.txt"
session './read nowhere.txt' 'echo $?' './read nowhere.txt > lines.txt' 'wc -c lines.txt' \
    './read nowhere.txt && echo "all good"' > "$here/output_missing.txt"

# The project, before it knows the longest word: configure and build.
stage 2_before_longest
session 'cmake --preset debug' 'cmake --build build/debug' > "$here/output_build.txt"
# Step 3: count, and compare with wc. A last line without a line end: wc counts the ends, we count the lines.
session 'wc stories/lighthouse.txt' 'build/debug/textstats stories/lighthouse.txt' > "$here/output_count.txt"
session "printf 'one last line' > note.txt" 'wc note.txt' 'build/debug/textstats note.txt' > "$here/output_no_end.txt"

# Step 4: the cards for clean_word, against the first version (red: café loses a letter), then the fixed one (green).
stage 1_first_wash
session 'cmake --build build/debug' 'build/debug/tests --gtest_brief=1' > "$here/output_wash_red.txt"
cp "$here/stages/2_before_longest/stats.cpp" .
session 'cmake --build build/debug' 'build/debug/tests --gtest_brief=1' > "$here/output_wash_green.txt"
session 'ctest --test-dir build/debug' > "$here/output_ctest.txt"

# Step 7: a whole folder.
session 'ls stories' 'build/debug/textstats stories' 'wc stories/*.txt' > "$here/output_folder.txt"

# Step 8: the longest word, kept as a view: the planted bug. No warnings, and every test passes, with and without the
# sanitizers, because no test asks for the longest word. The program runs in a pseudo-terminal, and the zero bytes it
# prints are left out here, as a terminal does; output_longest_bytes.txt shows them (cat -v writes a zero byte as ^@).
cp "$here"/textstats/{stats.cpp,main.cpp} .
stage 3_longest_view
session 'cmake --build build/debug' 'ctest --test-dir build/debug' > "$here/output_longest_build.txt"
{ echo '$ build/debug/textstats stories'; script -qfec 'build/debug/textstats stories' /dev/null < /dev/null |
    tr -d '\r\000'; } > "$here/output_longest.txt"
session 'build/debug/textstats stories | cat -v' > "$here/output_longest_bytes.txt"
session 'g++ -std=c++23 -Wall -Wextra -I. -c stats.cpp main.cpp' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -I. -c stats.cpp main.cpp' > "$here/output_longest_warnings.txt"
cmake --preset sanitize > /dev/null
session 'cmake --build build/sanitize' 'ctest --test-dir build/sanitize' > "$here/output_sanitize_tests.txt"
session 'build/sanitize/textstats stories' > "$here/output_sanitize.txt"

# The fix: a string of its own, and a test for it. Everything under the sanitizers again, then the Release build.
cp -r "$here/textstats/." .
cmake --build build/sanitize > /dev/null
session 'ctest --test-dir build/sanitize' 'build/sanitize/textstats stories' > "$here/output_fixed.txt"
session 'cmake --preset release' 'cmake --build build/release' 'build/release/textstats stories' > "$here/output_release.txt"
session 'wc -l stats.hpp stats.cpp main.cpp tests/stats_test.cpp CMakeLists.txt' > "$here/output_lines.txt"
# The finished tool with a file that isn't there, and with nothing at all.
session 'build/release/textstats nowhere.txt' 'echo $?' 'build/release/textstats' 'echo $?' > "$here/output_final_missing.txt"

# In older code: char** argv, and C's way to read a file.
session 'g++ -std=c++23 -Wall -o older older.cpp' './older stories/lighthouse.txt' './older nowhere.txt' > "$here/output_older.txt"

# The Short.
session 'g++ -std=c++23 -o go go.cpp' './go hello 42' > "$here/output_short_args.txt"
session './go two words' './go "two words"' > "$here/output_short_quotes.txt"
session 'g++ -std=c++23 -o sum short_sum.cpp' './sum 40 2' './sum 1 2 3 4 5' > "$here/output_short_sum.txt"

# The Act II review set (review/): each problem's program, then its solution.
rm -rf /review
cp -r "$here/review" /review
{
    cd /review/1_link
    session 'g++ -std=c++23 -o day main.cpp minutes.cpp' 'g++ -std=c++23 -c minutes.cpp' 'nm -C minutes.o' \
        'g++ -std=c++23 -o day main.cpp minutes_fixed.cpp' './day'
    cd /review/2_header
    session 'g++ -std=c++23 -o one one_file.cpp' './one'
    cd solution
    session 'g++ -std=c++23 -Wall -o two main.cpp temperature.cpp' './two'
    cp ../../3_cmake/CMakeLists.txt .
    session 'cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > /dev/null' 'cmake --build build' './build/weather'
    cd /review/4_debug
    session 'g++ -std=c++23 -g -o search search.cpp' './search' 'g++ -std=c++23 -g -o search search_fixed.cpp' './search'
    cd /review/5_test
    session 'g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest' './tests --gtest_brief=1'
    cd /review/6_sanitize
    session 'g++ -std=c++23 -O2 -o runs runs.cpp' './runs' 'g++ -std=c++23 -O1 -g -fsanitize=address,undefined -o runs runs.cpp' \
        './runs 2>&1 | grep -E "ERROR|runs.cpp"' \
        'g++ -std=c++23 -O1 -g -fsanitize=address,undefined -o runs runs_fixed.cpp' './runs'
    cd /review/7_find
    session 'g++ -std=c++23 -Wall -o find find.cpp' './find radio /textstats/stories/lighthouse.txt' 'echo $?' \
        './find submarine /textstats/stories/lighthouse.txt' 'echo $?' './find radio nowhere.txt' 'echo $?'
} > "$here/output_review.txt" 2>&1

cd /
rm -rf /textstats /review
