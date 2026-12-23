#!/usr/bin/env bash
# CPP12's saved runs. Every command and output on screen in CPP12 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The debuggers need the two extra options.)
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# The gdb and lldb sessions are real interactive ones: the commands are typed into a pseudo-terminal (80 columns, no
# colors) one after another, so the saved files show the prompts, the typed commands and the answers as your terminal does.
set -u
here=$(pwd)
w=/cpp12
mkdir -p "$w"
cp ./*.cpp errors/*.cpp short/*.cpp peek.sh "$w"/
cd "$w"
# gdb prints a vector as {72, 85, 90, 64} with a helper that comes with GCC. In this image GCC lives in /usr/local, and
# gdb only loads helpers from folders you trust, so say so (on most Linux systems this already works).
export HOME=$w XDG_CONFIG_HOME=$w/.config
mkdir -p "$w/.config/gdb"
echo 'add-auto-load-safe-path /usr/local' > "$w/.config/gdb/gdbinit"

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Run a program that crashes in a pseudo-terminal, as your terminal does: what it printed before the crash shows up,
# and then the shell's message.
crash() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

# A debugger session: start it in a pseudo-terminal and type the given commands, one every 0.7 s. ^C presses Ctrl+C;
# WAIT only waits.
debug() { # command, then the lines to type
    local cmd=$1 l; shift
    printf '$ %s\n' "$cmd"
    { sleep 2
      for l in "$@"; do
          case $l in
              '^C') printf '\003' ;;
              WAIT) sleep 5 ;;
              *) printf '%s\n' "$l" ;;
          esac
          sleep 0.7
      done; } | TERM=dumb timeout 90 script -qfec "$cmd" /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    gdb --version | head -1
    lldb --version | head -1
    script --version
} > "$here/TOOLCHAIN.txt"

# The cold open: a crash with no clue (built as you'd ship it: optimized, and without one warning), then -g and gdb.
{ session 'g++ -std=c++23 -Wall -Wextra -O2 -o lockers lockers.cpp'; crash ./lockers; } > "$here/output_lockers.txt"
cp lockers without_g
{ session 'g++ -std=c++23 -Wall -Wextra -O2 -g -o lockers lockers.cpp'
  debug 'gdb -q lockers' run bt 'print i' 'print codes' quit y; } > "$here/output_lockers_gdb.txt"
# -g only adds information: the machine code is the same, byte for byte.
for f in without_g lockers; do objcopy -O binary --only-section=.text "$f" "$f.text"; done
session 'cmp without_g.text lockers.text && echo same machine code' > "$here/output_same_code.txt"
# What the crash swallows: with the output sent to a file, the first line never gets there.
{ crash './lockers > out.txt'; session 'wc -c out.txt'; } > "$here/output_lost_line.txt"
# The same program without optimization: the library checks every index and stops at the first bad one.
{ session 'g++ -std=c++23 -Wall -Wextra -g -o lockers lockers.cpp'; crash ./lockers
  debug 'gdb -q lockers' run bt 'up 5' 'print i' 'print codes' quit y; } > "$here/output_lockers_checked.txt"
session 'g++ -std=c++23 -Wall -Wextra -g -o lockers lockers_fixed.cpp' './lockers' > "$here/output_lockers_fixed.txt"

# Compile errors: one missing semicolon, three errors, and none of them on the guilty line.
session 'g++ -std=c++23 -Wall -o total total.cpp' > "$here/output_total.txt"
session 'g++ -std=c++23 -Wall -o total total_fixed.cpp' './total' > "$here/output_total_fixed.txt"
# A template wall: one line of ours, over a thousand lines of errors, and how to find our line in them.
session 'g++ -std=c++23 -o players players.cpp 2> errors.txt' 'wc -l errors.txt' \
    'grep -m 1 -A 1 ^players.cpp errors.txt' 'grep -o "error: .*" errors.txt | sort | uniq -c' \
    > "$here/output_players.txt"
cp errors.txt "$here/output_players_wall.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -o players players.cpp 2> errors.txt' 'wc -l errors.txt' \
    'tail -n 2 errors.txt' > "$here/output_players_clang.txt"
session 'g++ -std=c++23 -Wall -o players players_fixed.cpp' './players' > "$here/output_players_fixed.txt"

# A wrong answer: seen, printed, stepped through, fixed.
session 'g++ -std=c++23 -Wall -Wextra -g -o average average.cpp' './average' > "$here/output_average.txt"
session 'g++ -std=c++23 -Wall -Wextra -o average average_print.cpp' './average' './average > answer.txt' 'cat answer.txt' \
    > "$here/output_average_print.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -g -o average average.cpp'
  debug 'gdb -q average' 'break main' run next step next next 'info locals' 'print scores[i]' \
    'print scores[0]' continue quit; } > "$here/output_average_gdb.txt"
session 'g++ -std=c++23 -Wall -Wextra -g -o average average_fixed.cpp' './average' > "$here/output_average_fixed.txt"

# The watchpoint: a variable that changes behind your back.
session 'g++ -std=c++23 -Wall -Wextra -g -o lives lives.cpp' './lives' > "$here/output_lives.txt"
debug 'gdb -q lives' 'break 14' run 'watch ada.lives' continue bt 'print p' quit y > "$here/output_lives_gdb.txt"
session 'g++ -std=c++23 -Wall -Wextra -g -o lives lives_fixed.cpp' './lives' > "$here/output_lives_fixed.txt"
# Optimized, g++ sees through the calls and warns.
session 'g++ -std=c++23 -Wall -Wextra -O2 -o lives lives.cpp' > "$here/output_lives_warn.txt"

# Under the hood: -g's table (address to line), and the byte that gdb writes. gdb normally takes its breakpoints out of
# memory while the program is stopped; always-inserted leaves them in, so that a second terminal can look (peek.sh).
g++ -std=c++23 -Wall -Wextra -g -o average average.cpp
addr=$(gdb -q -batch -ex 'break average' average | grep -o '0x[0-9a-f]*')
session 'objdump --dwarf=decodedline average | grep "^average.cpp "' > "$here/output_line_table.txt"
session "objdump -d -M intel average | grep ${addr#0x}:" > "$here/output_break_file.txt"
debug 'gdb -q average' 'set breakpoint always-inserted on' 'break average' run WAIT continue quit \
    > "$here/output_break_gdb.txt" &
sleep 6
session "bash peek.sh average $addr" > "$here/output_break_memory.txt"
wait

# assert: the program checks what you believe, and stops where it isn't true. NDEBUG (CMake's Release) turns it off.
{ session 'g++ -std=c++23 -Wall -Wextra -g -o average average_assert.cpp'; crash ./average
  session 'g++ -std=c++23 -Wall -Wextra -DNDEBUG -o average average_assert.cpp' './average'; } > "$here/output_average_assert.txt"

# lldb, with the short commands.
g++ -std=c++23 -Wall -Wextra -g -o average average.cpp
debug 'lldb average' 'b main' run n s n n 'v i total' 'p scores[0]' bt c quit > "$here/output_average_lldb.txt"
g++ -std=c++23 -Wall -Wextra -g -o lives lives.cpp
debug 'lldb lives' 'b 14' run 'watchpoint set variable ada.lives' c quit y > "$here/output_lives_lldb.txt"

# In older code: debug output switched on with -DDEBUG.
session 'g++ -std=c++23 -Wall -o older older.cpp' './older' 'g++ -std=c++23 -Wall -DDEBUG -o older older.cpp' './older' \
    > "$here/output_older.txt"

# Problem time: a warning, an assert, the debugger.
session 'g++ -std=c++23 -o above above.cpp' './above' 'g++ -std=c++23 -Wall -o above above.cpp' > "$here/output_above.txt"
session 'g++ -std=c++23 -Wall -o above above_fixed.cpp' './above' > "$here/output_above_fixed.txt"
session 'g++ -std=c++23 -Wall -Wextra -o coins coins.cpp' './coins' > "$here/output_coins.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -o coins coins_assert.cpp'; crash ./coins; } > "$here/output_coins_assert.txt"
session 'g++ -std=c++23 -Wall -Wextra -o coins coins_fixed.cpp' './coins' > "$here/output_coins_fixed.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -g -o steps steps.cpp'
  debug 'gdb -q steps' run '^C' 'print x' 'break 6 if steps == 10' run y 'print x' quit y; } > "$here/output_steps_gdb.txt"
session 'g++ -std=c++23 -Wall -Wextra -g -o steps steps_fixed.cpp' './steps' > "$here/output_steps_fixed.txt"

# The Short: a crash and the two commands, with lines short enough for its 36 px terminal.
{ session 'g++ -std=c++23 -O2 -o codes codes.cpp'; crash ./codes
  session 'g++ -std=c++23 -O2 -g -o codes codes.cpp'
  debug 'gdb -q codes' run bt 'print i' quit y; } > "$here/output_short_codes.txt"
session 'g++ -std=c++23 -O2 -o codes codes_fixed.cpp' './codes' > "$here/output_short_fixed.txt"

cd "$here" && rm -rf "$w"
