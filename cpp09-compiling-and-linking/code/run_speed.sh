#!/usr/bin/env bash
# CPP09's build times: a project of 21 files, built from scratch, then built again after one file changed. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# The project is made here: part1.cpp to part20.cpp, each with one small function that prints a line, and a main.cpp that
# calls all twenty. "From scratch" compiles every file and links; "one change" edits part7.cpp, compiles only that file and
# links. Each is timed 5 times (elapsed seconds, one compile after another, no parallel build); the median is the one
# shown. output_build.txt is one terminal session; output_build_runs.txt has every run's time. Timings depend on the
# machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=/cpp09
rm -rf "$w"
mkdir "$w"
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
for i in $(seq 1 20); do
    printf '#include <print>\n\nvoid part%d() {\n    std::println("part %d");\n}\n' "$i" "$i" > "part$i.cpp"
done
{
    for i in $(seq 1 20); do echo "void part$i();"; done
    printf '\nint main() {\n'
    for i in $(seq 1 20); do echo "    part$i();"; done
    echo '}'
} > main.cpp

TIMEFORMAT='%R'
{
    for r in 1 2 3 4 5; do
        rm -f ./*.o app
        printf 'scratch %s\n' "$( { time { g++ -std=c++23 -c ./*.cpp && g++ -o app ./*.o; }; } 2>&1 )"
        sed -i "s/part 7.*\"/part 7, change $r\"/" part7.cpp
        printf 'one_change %s\n' "$( { time { g++ -std=c++23 -c part7.cpp && g++ -o app ./*.o; }; } 2>&1 )"
    done
} > "$here/output_build_runs.txt"

unset TIMEFORMAT
rm -f ./*.o app
printf '#include <print>\n\nvoid part7() {\n    std::println("part 7");\n}\n' > part7.cpp
session 'ls *.cpp | wc -l' 'cat part7.cpp' 'time g++ -std=c++23 -c *.cpp' 'g++ -o app *.o' \
    "sed -i 's/part 7/part 7, changed/' part7.cpp" 'time g++ -std=c++23 -c part7.cpp' 'time g++ -o app *.o' \
    './app | grep changed' > "$here/output_build.txt"
rm -rf "$w"
