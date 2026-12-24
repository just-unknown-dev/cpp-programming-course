#!/usr/bin/env bash
# CPP23's saved runs. Every command and output on screen in CPP23 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizer.) Each program is copied to a scratch folder, /cpp23, and built there,
# so the commands read exactly as on screen.
# cart.cpp, quiz/box.cpp and short/total.cpp read a member before it has a value, on purpose: that's undefined
# behavior, so another compiler, option or machine can print something else. The numbers in output_box.txt and
# output_short_total.txt change from run to run, and so do the milliseconds in output_stopwatch.txt.
set -u
export ASAN_OPTIONS=color=never
here=$(pwd)
w=/cpp23
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp errors/*.cpp quiz/*.cpp interview/*.cpp short/*.cpp "$w"/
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

# Run a program in a pseudo-terminal, so its own lines come out before the sanitizer's report, as they do for you.
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

GCC='g++ -std=c++23 -Wall -Wextra'
CLANG='clang++ -std=c++23 -stdlib=libc++'

# Three items, five each: total is made first, from a count that has no value yet. Three builds, three totals; then all
# six builds, three runs each. The warnings, and the version with count declared first.
session 'g++ -std=c++23 -o cart cart.cpp' './cart' > "$here/output_cart.txt"
session 'g++ -std=c++23 -O2 -o cart cart.cpp' './cart' > "$here/output_cart_O2.txt"
session "$CLANG -O2 -o cart cart.cpp" './cart' > "$here/output_cart_clang_O2.txt"
session "$GCC -o cart cart.cpp" > "$here/output_cart_warnings.txt"
for f in cart cart_fixed; do
    for build in 'g++' 'g++ -O1' 'g++ -O2' 'clang++' 'clang++ -O1' 'clang++ -O2'; do
        case $build in clang*) lib='-stdlib=libc++' ;; *) lib='' ;; esac
        $build -std=c++23 $lib -o cart $f.cpp 2>/dev/null
        printf '%s |' "$build"
        for i in 1 2 3; do printf ' %s' "$(./cart | sed -n 's/^total: //p')"; done
        printf '\n'
    done > "$here/output_${f}_builds.txt"
done
session "$GCC -o cart cart_fixed.cpp" './cart' > "$here/output_cart_fixed.txt"

# A cart made from nothing: the constructor that's gone, the one that's back, one that's switched off, and the
# parentheses that declare a function.
session 'g++ -std=c++23 -o cart no_default.cpp' > "$here/output_no_default.txt"
session "$GCC -o cart defaults.cpp" './cart' > "$here/output_defaults.txt"
session 'g++ -std=c++23 -o cart deleted.cpp' > "$here/output_deleted.txt"
session 'g++ -std=c++23 -o cart parens.cpp' > "$here/output_parens.txt"

# The captain, set in the body and set in the list. Two members that can only be set in the list.
session "$GCC -o team captain_body.cpp" './team' > "$here/output_captain_body.txt"
session "$GCC -o team captain_list.cpp" './team' > "$here/output_captain_list.txt"
session 'g++ -std=c++23 -c ticket.cpp' > "$here/output_ticket.txt"
session "$CLANG -c captain_none.cpp" > "$here/output_captain_none.txt"

# A cart made from a plain 15, behind your back; and with explicit.
session "$GCC -o checkout checkout.cpp" './checkout' > "$here/output_checkout.txt"
session 'g++ -std=c++23 -o checkout checkout_explicit.cpp' > "$here/output_checkout_explicit.txt"

# The talking type: locals, a block, two ways out, a temporary, a static local, new and delete, members.
for p in noisy scopes visit temporary host heap house; do
    session "$GCC -o $p $p.cpp" "./$p" > "$here/output_$p.txt"
done
{ session 'g++ -std=c++23 -g -fsanitize=address -o heap heap.cpp'; tty_run ./heap; } > "$here/output_heap_asan.txt"

# A stopwatch that reports on every way out, and a count of the guests who are here.
session "$GCC -o stopwatch stopwatch.cpp" './stopwatch' > "$here/output_stopwatch.txt"
session "$GCC -o guests guests.cpp" './guests' > "$here/output_guests.txt"

# Under the hood: nobody wrote the call to the destructor, but it's there.
session 'g++ -std=c++23 -O1 -o visit door.cpp door_main.cpp' './visit' \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn visit | sed -n "/^<visit(bool)>:/,/^\$/p"' \
    > "$here/output_door_asm.txt"
# The same, with addresses: make_cpp23_data.py uses them to check where the two jumps land.
session 'objdump -d -C -M intel --no-show-raw-insn visit | sed -n "/<visit(bool)>:$/,/^$/p"' \
    > "$here/output_door_addresses.txt"

# In older code: both compile. An empty destructor switches moving off: the text is copied, and stays behind.
session "$GCC -o older older.cpp" "$GCC -o older older_now.cpp" > "$here/output_older.txt"
session "$GCC -o moves older_moves.cpp" './moves' > "$here/output_older_moves.txt"

# Problem time: the tags of a web page; then three small classes with a bug each, and the three fixes.
session "$GCC -o page tag.cpp" './page' > "$here/output_tag.txt"
session 'g++ -std=c++23 -o box box.cpp' './box' > "$here/output_box.txt"
session "$GCC -o box box_fixed.cpp" './box' > "$here/output_box_fixed.txt"
session "$GCC -o title title.cpp" './title' > "$here/output_title.txt"
session "$GCC -o title title_fixed.cpp" './title' > "$here/output_title_fixed.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o scores scores.cpp'; tty_run ./scores; } > "$here/output_scores.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o scores scores_fixed.cpp'; tty_run ./scores; } > "$here/output_scores_fixed.txt"

# The interview corner. (duo.cpp is built without -Wall: the warning would give the answer away.)
session 'g++ -std=c++23 -o duo duo.cpp' './duo' > "$here/output_duo.txt"
session "$GCC -o four four.cpp" './four' > "$here/output_four.txt"

# The Short: the same trap, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o total total.cpp' './total' './total' > "$here/output_short_total.txt"
session 'g++ -std=c++23 -Wall -o total total.cpp' > "$here/output_short_warnings.txt"
session 'g++ -std=c++23 -o total total_fixed.cpp' './total' > "$here/output_short_fixed.txt"

cd /
rm -rf "$w"
