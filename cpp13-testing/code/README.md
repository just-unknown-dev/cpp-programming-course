# CPP13 · Testing Your Code · code

Everything CPP13 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, GoogleTest 1.16.0, CMake 3.31.6, Ninja 1.12.1; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23. g++ only: the image's GoogleTest is built for g++'s standard library.

| File | What it is | Saved run |
|---|---|---|
| `hand_checks.cpp` | The cold open: `biggest` passes three checks by hand, then says the biggest of three negative numbers is 0 | `output_hand_checks.txt` |
| `asserts.cpp` | The same checks with `assert`: it stops at the first failure and doesn't say what it got | `output_asserts.txt` |
| `biggest/` | The first GoogleTest: a header, the function (still wrong) and three cards | `output_red.txt`, `output_list.txt` (`--gtest_list_tests`) |
| `biggest_fixed/biggest.cpp` | Start from the first number | `output_green.txt` |
| `biggest_fixed/CMakeLists.txt` | The same tests with CMake and CTest | `output_configure.txt`, `output_ctest.txt`, `output_ctest_red.txt` (with the wrong version put back) |
| `digits/` | `EXPECT_EQ` carries on after a failure, `ASSERT_EQ` leaves the test | `output_expect.txt` (crashes), `output_assert.txt`, `output_digits_fixed.txt` |
| `biggest_deck/` | Seven cards in one table, and a test that expects the program to stop on an empty list | `output_deck.txt` |
| `bugs/` | Wrong versions of `biggest`, and `cards_test.cpp`, one test for each card | `output_grid.txt` (1 = that card caught that bug, 0 = it didn't) |
| `doubles_test.cpp` | `EXPECT_EQ` and `EXPECT_NEAR` with doubles | `output_doubles.txt` |
| `anagram/anagram_test.cpp` | The problem, valid anagram: the seven cards, written first | see the next rows |
| `anagram/1_stub/` | Not written yet: always no | `output_anagram_1_stub.txt` |
| `anagram/2_sorted/` | The solution you can trust: sort the letters | `output_anagram_2_sorted.txt` |
| `anagram/3_count/` | Counting letters, first try | `output_anagram_3_count.txt` |
| `anagram/4_leftovers/` | Counting letters, and checking the leftovers: all green, and still wrong | `output_anagram_4_leftovers.txt`, `output_coverage.txt`, `output_coverage_lines.txt` |
| `anagram/random/` | A million random pairs, compared with the sorted version | `output_random_red.txt`, `output_random_green.txt`, `output_seeds.txt` (the first pair that shows the bug, for the seeds 1 to 20) |
| `anagram/5_fixed/` | The fix, and the new card | `output_anagram_5_red.txt` (the new card, before the fix), `output_anagram_5_fixed.txt` |
| `speed.cpp` | Sorting or counting: two texts of ten million letters | `output_speed_runs.txt` (five runs each) |
| `position_checks.cpp` | The interview answer: a table, a loop and an if, no framework | `output_position.txt` |
| `short/` | The Short | `output_short_three.txt`, `output_short_four.txt`, `output_short_fixed.txt` |

`make_cpp13_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` builds every program in a scratch folder inside the container, so each command reads exactly as on screen. Many of the tests are meant to fail: that's the episode. The milliseconds that GoogleTest and CTest print change from run to run. The random test always uses the seed 13, so with GCC's library it always stops at pair 446. Another compiler's library can turn the same seed into other words, and then it stops at another pair. The timings from `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop that was also busy with other work).

To try the first example with GoogleTest installed (`libgtest-dev` on Debian and Ubuntu), from inside `biggest/`:

```
g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
./tests
```

The other steps replace single files, so put them together the way `run.sh` does: the header, the version of the function you want, and one test file. `hand_checks.cpp`, `asserts.cpp` and `position_checks.cpp` need no framework.
