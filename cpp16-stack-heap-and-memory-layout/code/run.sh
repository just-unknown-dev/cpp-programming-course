#!/usr/bin/env bash
# CPP16's saved runs. Every command and output on screen in CPP16 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for gdb.) Each program is copied to a scratch folder, /cpp16, and built there, so the
# commands read exactly as on screen. Programs that crash run in a real terminal (a pseudo-terminal, through `script`),
# so the shell's message lands where you'd see it. Addresses change from run to run (the system does that on purpose),
# and so does the exact level where forever.cpp crashes. The timings are in run_speed.sh.
set -u
here=$(pwd)
w=/cpp16
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp quiz/*.cpp "$w"/
mkdir "$w/short"; cp short/*.cpp "$w/short"/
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

# Run a program that crashes in a pseudo-terminal, as your terminal does: what it printed before the crash shows up,
# and then the shell's message.
crash() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

# A debugger session: start it in a pseudo-terminal and type the given commands, one every 0.7 s.
debug() { # command, then the lines to type
    local cmd=$1 l; shift
    printf '$ %s\n' "$cmd"
    { sleep 2
      for l in "$@"; do printf '%s\n' "$l"; sleep 0.7; done; } | TERM=dumb timeout 90 script -qfec "$cmd" /dev/null | tr -d '\r'
}

export UBSAN_OPTIONS=color=never

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    gdb --version | head -1
    script --version
} > "$here/TOOLCHAIN.txt"

GCC='g++ -std=c++23 -Wall'
CLANG='clang++ -std=c++23 -stdlib=libc++ -Wall'
dis() { # object file, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s>:/,/^\$/p"' "$1" "$2"
}

# The cold open: one plus eight plus four is thirteen; sizeof says 24; the same lines in another order, 16.
session "$GCC -o item item.cpp" './item' > "$here/output_item.txt"
session "$GCC -o item item_sorted.cpp" './item' > "$here/output_item_sorted.txt"
{ session "$CLANG -o item item.cpp" './item'; session "$CLANG -o item item_sorted.cpp" './item'; } > "$here/output_item_clang.txt"

# Four addresses, four neighborhoods. This g++ builds programs whose code and globals stay where they are (no -pie);
# clang++ builds one that moves as a whole, as g++ does on many systems (there it's the default).
session "$GCC -o where where.cpp" './where' './where' > "$here/output_where.txt"
session "$CLANG -o where where.cpp" './where' './where' > "$here/output_where_clang.txt"
session 'g++ -std=c++23 -Wall -fPIE -pie -o where where.cpp' './where' './where' > "$here/output_where_pie.txt"

# The stack: one frame per call, 48 bytes apart; and the instruction that makes the room.
session "$GCC -o down down.cpp" './down' > "$here/output_down.txt"
session "$GCC -c down.cpp" "$(dis down.o 'down(int)')" > "$here/output_down_asm.txt"

# The same function without its if: how deep does it get before the 8 MB are full?
{ session 'ulimit -s' "$GCC -o forever forever.cpp"; crash './forever 2>&1 | tail -n 1'; } > "$here/output_forever.txt"
session "$GCC -c forever.cpp" "$(dis forever.o 'down(int)')" > "$here/output_forever_asm.txt"

# A frame that's gone is used again.
session "$GCC -o reuse reuse.cpp" './reuse' > "$here/output_reuse.txt"

# Twelve megabytes of locals in an 8 MB stack, and the same numbers in a vector.
{ session "$GCC -o big big.cpp"; crash ./big; } > "$here/output_big.txt"
session "$GCC -o big big_fixed.cpp" './big' > "$here/output_big_fixed.txt"

# The heap: a vector is 24 bytes, its numbers are somewhere else. gdb shows what's in the 24 bytes: three addresses.
session "$GCC -o scores scores.cpp" './scores' > "$here/output_scores.txt"
{ session 'g++ -std=c++23 -g -o scores scores.cpp'
  debug 'gdb -q scores' 'break 12' run 'x/3xg &scores' 'x/3dw &scores[0]' quit y; } > "$here/output_scores_gdb.txt"

# A short string lives inside itself, a long one on the heap (libstdc++: up to 15 characters; libc++: 22).
session "$GCC -o strings strings.cpp" './strings' > "$here/output_strings.txt"
session "$CLANG -o strings strings.cpp" './strings' > "$here/output_strings_clang.txt"

# A static local: one for the whole program.
session "$GCC -o ticket ticket.cpp" './ticket' > "$here/output_ticket.txt"

# Alignment and padding: the offsets, the 24 real bytes (gdb prints them eight to a row), the compiler's own plan.
session "$GCC -o align align.cpp" './align' > "$here/output_align.txt"
for p in shelves shelves_sorted; do
    session "$GCC -o $p $p.cpp" "./$p" > "$here/output_$p.txt"
    { session "g++ -std=c++23 -g -o $p $p.cpp"
      debug "gdb -q $p" 'break 12' run 'x/24xb &item' quit y; } > "$here/output_${p}_gdb.txt"
done
for p in item item_sorted; do
    session "clang++ -std=c++23 -stdlib=libc++ -fsyntax-only -Xclang -fdump-record-layouts-complete $p.cpp \\
  | grep -A5 'struct Item'"
done > "$here/output_layout.txt"
session 'g++ -std=c++23 -Wpadded -c item.cpp' 'g++ -std=c++23 -Wpadded -c item_sorted.cpp' > "$here/output_wpadded.txt"

# Ten million of each: the bytes in the vector, and the whole program's memory as Linux counts it.
session "$GCC -o millions millions.cpp" './millions' "$GCC -o millions millions_sorted.cpp" './millions' > "$here/output_millions.txt"

# In older code: #pragma pack squeezes it to 13 bytes, and the double lands on an address it shouldn't have.
session "$GCC -o packed packed.cpp" './packed' > "$here/output_packed.txt"
session 'g++ -std=c++23 -Wall -g -fsanitize=undefined -o packed packed.cpp' './packed' > "$here/output_packed_ubsan.txt"

# Problem time.
session "$GCC -o sizes sizes.cpp" './sizes' > "$here/output_quiz_sizes.txt"
session "$CLANG -o sizes sizes.cpp" './sizes' > "$here/output_quiz_sizes_clang.txt"
session "$GCC -o places places.cpp" './places' > "$here/output_quiz_places.txt"

# The Short, with commands short enough for its 36 px terminal.
cd short
session 'g++ -std=c++23 -o item item.cpp' './item' > "$here/output_short_item.txt"
session 'g++ -std=c++23 -o sorted sorted.cpp' './sorted' > "$here/output_short_sorted.txt"

cd /
rm -rf "$w"
