#!/usr/bin/env bash
# CPP09's saved runs. Every command and output on screen in CPP09 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder (/cpp09, inside the container) and built there, so the commands read exactly
# as on screen. The build-time comparison is in run_speed.sh (it depends on the machine).
# Two things change from run to run: the name of g++'s temporary object file (/tmp/cc......o) and the addresses that ldd
# prints in brackets.
set -u
here=$(pwd)
w=/cpp09
rm -rf "$w"
mkdir "$w"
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

# Forget everything that was built, so each group of sessions starts from the sources.
clean() { rm -f ./*.o ./*.a ./*.so ./*.s ./*.ii app app_static macro half area; }

{
    g++ --version | head -1
    clang++ --version | head -1
    ld --version | head -1
    objdump --version | head -1
    ldd --version 2>&1 | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev binutils
} > "$here/TOOLCHAIN.txt"

# The cold open: not one warning, and the build fails. Both compilers accept the file (-c stops before the link).
session 'g++ -std=c++23 -Wall -Wextra -o app main.cpp' > "$here/output_undefined.txt"
session 'g++ -std=c++23 -Wall -Wextra -c main.cpp' 'echo $?' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -c main.cpp' 'echo $?' > "$here/output_compile_only.txt"

# g++ is a manager: -### prints the commands it would run, without running them. The long lines are kept whole here; the
# second file keeps only the tools' names, in order.
session 'g++ -std=c++23 -### -o app main.cpp' > "$here/output_driver.txt"
session "g++ -std=c++23 -### -o app main.cpp 2>&1 | awk '/^ /{print \$1}' | xargs -n1 basename" > "$here/output_driver_tools.txt"
clean

# 1. Preprocess: #include is copy and paste, and a macro replaces text.
session 'wc -l main.cpp' 'g++ -std=c++23 -E main.cpp | wc -l' "g++ -std=c++23 -E main.cpp | grep -n ' printf ('" \
    'g++ -std=c++23 -E main.cpp | tail -n 6' > "$here/output_preprocess.txt"
session 'g++ -std=c++23 -Wall -Wextra -o macro macro.cpp' './macro' > "$here/output_macro.txt"
session 'g++ -std=c++23 -E macro.cpp | tail -n 3' > "$here/output_macro_text.txt"
session 'g++ -std=c++23 -Wall -Wextra -o macro macro_fixed.cpp' './macro' > "$here/output_macro_fixed.txt"

# 2. Compile: assembly, for a function of one line.
session 'g++ -std=c++23 -O2 -S -masm=intel square.cpp' 'cat square.s' > "$here/output_assembly.txt"

# 3. Assemble: object files, and the holes in them.
session 'g++ -std=c++23 -Wall -c main.cpp square.cpp' 'ls -l main.o square.o' 'file main.o' > "$here/output_objects.txt"
session 'objdump -d -M intel main.o' > "$here/output_main_o.txt"
session 'objdump -dr -M intel main.o' > "$here/output_main_o_notes.txt"

# What a file has (T) and what it needs (U).
session 'nm main.o' 'nm square.o' > "$here/output_nm.txt"
session 'nm -C main.o' 'nm -C square.o' > "$here/output_nm_readable.txt"
session 'c++filt _Z6squarei' 'g++ -std=c++23 -Wall -c overloads.cpp' 'nm overloads.o' 'nm overloads.o | c++filt' \
    > "$here/output_mangling.txt"
session 'g++ -std=c++23 -Wall -c main_println.cpp' 'nm main.o | wc -l' 'nm main_println.o | wc -l' > "$here/output_nm_count.txt"
rm main_println.o overloads.o

# 4. Link: every hole filled. The start-up code (crt1.o) needs main; printf lives in the C library.
session 'g++ -o app main.o square.o' './app' > "$here/output_link.txt"
session 'objdump -d -C -M intel --disassemble=main app' > "$here/output_main_linked.txt"
session 'nm /lib/x86_64-linux-gnu/crt1.o' "nm -D /lib/x86_64-linux-gnu/libc.so.6 | grep ' printf@'" > "$here/output_nm_system.txt"

# Link errors: a hole with no tab, and two tabs for one name.
rm app
session 'g++ -o app main.o' > "$here/output_undefined_o.txt"
clean
session 'g++ -std=c++23 -Wall -g -c main.cpp' 'g++ -o app main.o' > "$here/output_undefined_g.txt"
session 'g++ -std=c++23 -Wall -o app main.cpp square.cpp' './app' > "$here/output_fixed.txt"
clean
session 'g++ -std=c++23 -Wall -c main.cpp square.cpp utils.cpp' 'g++ -o app main.o square.o utils.o' > "$here/output_multiple.txt"
clean

# A static library: a box of object files. The linker takes only the ones that fill a hole.
session 'g++ -std=c++23 -Wall -c main.cpp square.cpp cube.cpp' 'ar rcs libpowers.a square.o cube.o' 'ar t libpowers.a' \
    'g++ -o app main.o -L. -lpowers' './app' > "$here/output_static.txt"
session 'nm -C app | grep square' 'nm -C app | grep cube' > "$here/output_static_nm.txt"
rm app
session 'g++ -o app -L. -lpowers main.o' > "$here/output_library_first.txt"
clean

# A shared library: loaded when the program starts, if the loader can find it.
session 'g++ -std=c++23 -shared -fPIC -o libpowers.so square.cpp cube.cpp' 'g++ -std=c++23 -o app main.cpp -L. -lpowers' \
    './app' 'echo $?' > "$here/output_shared.txt"
session 'ldd app' > "$here/output_ldd.txt"
session 'LD_LIBRARY_PATH=. ./app' > "$here/output_shared_found.txt"
# The other usual fix: write the folder into the program ($ORIGIN = the folder the program itself is in).
session "g++ -std=c++23 -o app main.cpp -L. -lpowers '-Wl,-rpath,\$ORIGIN'" './app' > "$here/output_rpath.txt"
clean
# A new library, the same program: fix a bug without building the program again.
session 'g++ -std=c++23 -shared -fPIC -o libpowers.so square_bug.cpp cube.cpp' 'g++ -std=c++23 -o app main.cpp -L. -lpowers' \
    'LD_LIBRARY_PATH=. ./app' 'g++ -std=c++23 -shared -fPIC -o libpowers.so square.cpp cube.cpp' 'LD_LIBRARY_PATH=. ./app' \
    > "$here/output_swap.txt"
clean
# The same program both ways: the C and C++ libraries loaded at start (the default), or copied in (-static).
session 'g++ -std=c++23 -o app main.cpp square.cpp' 'g++ -std=c++23 -static -o app_static main.cpp square.cpp' \
    './app_static' 'ls -l app app_static' 'ldd app_static' > "$here/output_sizes.txt"
clean

# The trap: the return type isn't part of the name, so a wrong promise links, and prints a leftover from a register.
session 'g++ -std=c++23 -Wall -Wextra -o half half_main.cpp half.cpp' './half' > "$here/output_half.txt"
session 'g++ -std=c++23 -c half.cpp' 'nm half.o' 'objdump -d -C -M intel --disassemble="half(int)" half.o' > "$here/output_half_o.txt"
# main reads the answer from eax (the row after the call); half left it in xmm0.
session 'g++ -std=c++23 -c half_main.cpp' 'objdump -d -C -M intel --disassemble=main half_main.o | grep -m1 -A1 call' > "$here/output_half_main_o.txt"
# Link-time optimization (-flto) looks across files, and it does notice.
session 'g++ -std=c++23 -Wall -flto -o half half_main.cpp half.cpp' > "$here/output_half_lto.txt"
clean

# Problem 1: four broken programs. stage() runs one step after another and says which one failed.
session 'g++ -std=c++23 -Wall -o app typo_include.cpp' > "$here/output_error_typo_include.txt"
session 'g++ -std=c++23 -Wall -o app wrong_type.cpp' > "$here/output_error_wrong_type.txt"
session 'g++ -std=c++23 -Wall -o app no_body.cpp' > "$here/output_error_no_body.txt"
step() { # name, command: prints "name ok" or "name FAILED" (and then stops this program's row)
    if eval "$2" > /dev/null 2>&1; then printf ' %s:ok' "$1"; else printf ' %s:FAILED' "$1"; return 1; fi
}
stages() { # source, libraries, a command to run just before the start
    printf '%s' "$1"
    { step preprocess "g++ -std=c++23 -E -o x.ii $1.cpp" && step compile 'g++ -std=c++23 -S -o x.s x.ii' &&
      step assemble 'g++ -c -o x.o x.s' && step link "g++ -o x x.o $2" && eval "$3" && step start ./x; }
    printf '\n'
    rm -f x x.*
}
g++ -std=c++23 -shared -fPIC -o libpowers.so square.cpp cube.cpp
{ stages typo_include '' true; stages wrong_type '' true; stages no_body '' true
  stages main '-L. -lpowers -Wl,-rpath,.' 'rm libpowers.so'; } > "$here/output_which_stage.txt"
g++ -std=c++23 -shared -fPIC -o libpowers.so square.cpp cube.cpp
g++ -std=c++23 -o app main.cpp -L. -lpowers -Wl,-rpath,.
session './app' 'rm libpowers.so' './app' > "$here/output_deleted_library.txt"
clean

# Problem 2: the function is right there, and the linker can't find it: int promised, double defined.
session 'g++ -std=c++23 -Wall -Wextra -c area_main.cpp area.cpp' 'g++ -o area area_main.o area.o' > "$here/output_area.txt"
session 'nm -C area_main.o | grep area' 'nm -C area.o' > "$here/output_area_nm.txt"
session 'g++ -std=c++23 -Wall -o area area_main_fixed.cpp area.cpp' './area' > "$here/output_area_fixed.txt"
clean

# The Short: the cold open and its fix, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -Wall -c main.cpp' 'g++ -o app main.o' > "$here/output_short_undefined.txt"
session 'g++ -o app main.cpp square.cpp' './app' > "$here/output_short_fixed.txt"

rm -rf "$w"
