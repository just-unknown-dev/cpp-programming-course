#!/usr/bin/env bash
# CPP21's saved runs. Every command and output on screen in CPP21 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizers and gdb.) Each program is copied to a scratch folder, /cpp21, and built
# there, so the commands read exactly as on screen; the list project has its own folder, /cpp21/list. Programs that crash,
# or print a sanitizer's report, run in a real terminal (a pseudo-terminal, through `script`), so their messages land
# between the program's own lines, as they do for you. In a file or a pipe, a crash can swallow the lines before it.
# Addresses and process numbers change from run to run. The timings are in run_speed.sh.
set -u
here=$(pwd)
w=/cpp21
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp errors/*.cpp short/*.cpp "$w"/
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

# Run a program in a pseudo-terminal, and keep its exit status in $status. A real terminal shows reports and test results
# in color; here the colors are off, so the saved text has no color codes in it.
export ASAN_OPTIONS=color=never LSAN_OPTIONS=color=never GTEST_COLOR=no
status=0
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
    status=${PIPESTATUS[0]}
}
exit_code() { printf '$ echo $?\n%s\n' "$status"; }

{
    g++ --version | head -1
    clang++ --version | head -1
    gdb --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev libc6 libgtest-dev
    script --version
} > "$here/TOOLCHAIN.txt"

CLANG='clang++ -std=c++23 -stdlib=libc++'
GCC='g++ -std=c++23 -Wall -Wextra'
SAN='g++ -std=c++23 -g -fsanitize=address'

# The cold open: a million nodes, a right sum, "done", and then a crash. The same in other builds; fifty thousand are fine.
{ session "$GCC -o million million.cpp"; tty_run ./million; } > "$here/output_million.txt"
{ for build in "$GCC -O2" "$CLANG -Wall -Wextra" "$CLANG -Wall -Wextra -O2"; do
      session "$build -o million million.cpp"; tty_run ./million; exit_code
  done; } > "$here/output_million_builds.txt"
{ session "$GCC -o million fifty_thousand.cpp"; tty_run ./million; exit_code; } > "$here/output_fifty_thousand.txt"
session 'ulimit -s' > "$here/output_stack_limit.txt"
# How deep was it? The last frames of the backtrace, seen from the crash: main has the highest number.
{ session 'g++ -std=c++23 -g -o million million.cpp'
  printf '$ %s\n' "gdb -batch -ex run -ex 'bt -4' ./million"
  gdb -batch -iex 'set auto-load safe-path /' -ex run -ex 'bt -4' ./million 2>&1; } > "$here/output_million_gdb.txt"
# The fix: take the nodes off one at a time.
{ for build in "$GCC" "$GCC -O2" "$CLANG -Wall -Wextra"; do
      session "$build -o million million_fixed.cpp"; tty_run ./million; exit_code
  done; } > "$here/output_million_fixed.txt"

# A node can't contain a node, only a pointer to one. Three nodes by hand, and how big a node is.
session 'g++ -std=c++23 -o inside inside.cpp' > "$here/output_inside.txt"
session "$GCC -o three three.cpp" './three' > "$here/output_three.txt"
session "$GCC -o node_size node_size.cpp" './node_size' > "$here/output_node_size.txt"

# push_front with its last two lines swapped: the rest of the list is lost.
session "$GCC -o wrong_order wrong_order.cpp" './wrong_order' > "$here/output_wrong_order.txt"
{ session "$SAN -o wrong_order wrong_order.cpp"; tty_run ./wrong_order; } > "$here/output_wrong_order_asan.txt"

# The project, stage by stage, always in /cpp21/list. $TESTS builds every .cpp there with GoogleTest.
list() { rm -rf "$w/list"; mkdir "$w/list"; cp "$here/$1"/*.[ch]pp "$w/list"/; cd "$w/list"; }
TESTS='g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest'
TESTS_SAN='g++ -std=c++23 -g -fsanitize=address -o tests *.cpp -lgtest_main -lgtest'

# remove, with its four tests: green. The sanitizer counts the nodes nobody gave back.
list stages/1_no_clear
session "$TESTS" './tests --gtest_brief=1' > "$here/output_remove.txt"
{ session "$TESTS_SAN"; tty_run './tests --gtest_brief=1'; } > "$here/output_no_clear_asan.txt"
# delete, one line too early.
list stages/2_too_early
{ session "$TESTS"; tty_run './tests --gtest_brief=1'; } > "$here/output_too_early.txt"
{ session "$TESTS_SAN"; tty_run './tests --gtest_brief=1'; } > "$here/output_too_early_asan.txt"
# Finished: the demo, all the tests (the four classics too), and the sanitizer has nothing to say.
list linked_list
session "$GCC -o demo demo.cpp list.cpp" './demo' > "$here/output_demo.txt"
rm demo.cpp
{ session "$TESTS_SAN"; tty_run './tests --gtest_brief=1'; exit_code; } > "$here/output_tests.txt"
session './tests' > "$here/output_tests_all.txt"
# With std::unique_ptr: the same four tests, no new, no delete, and nobody calls clear.
list smart_list
{ session "$TESTS_SAN"; tty_run './tests --gtest_brief=1'; exit_code; } > "$here/output_smart.txt"
# Lines with a new or a delete in them: the old list.cpp, and the new one.
list linked_list
cp "$here/smart_list/list.cpp" smart_list.cpp
session "grep -c 'new \|delete ' list.cpp" "grep -c 'new \|delete ' smart_list.cpp" > "$here/output_smart_grep.txt"
cd "$w"

# Two runners on a list that leads back into itself. Then everything in one file, with both compilers and the sanitizer.
session "$GCC -o floyd floyd.cpp" './floyd' > "$here/output_floyd.txt"
{ session "$GCC -o one_file one_file.cpp" './one_file' "$CLANG -Wall -Wextra -O2 -o one_file one_file.cpp" './one_file'
  session "$SAN -o one_file one_file.cpp"; tty_run ./one_file; exit_code; } > "$here/output_one_file.txt"

# How much memory does the processor fetch at once?
session 'getconf LEVEL1_DCACHE_LINESIZE' > "$here/output_cache_line.txt"

# The Short: a list that never ends (cut after 24 numbers), and the two runners.
session 'g++ -std=c++23 -Wall -o walk walk.cpp' './walk | head -n 24 | xargs' > "$here/output_short_walk.txt"
session 'g++ -std=c++23 -Wall -o loop loop.cpp' './loop' > "$here/output_short_loop.txt"

cd /
rm -rf "$w"
