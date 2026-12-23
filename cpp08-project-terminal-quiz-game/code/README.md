# CPP08 · Project: The Terminal Quiz Game · code

Everything CPP08 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**The game is `quiz.cpp`** (120 lines, one file). Build and play it:

```
g++ -std=c++23 -Wall -o quiz quiz.cpp
./quiz
```

It was built in steps, and every step is a program of its own:

| File | What it is | Saved run |
|---|---|---|
| `rand.cpp` | The cold open: `std::rand` without a seed prints the same dice in every run | `output_rand.txt` |
| `step1.cpp` | Step 1: a `Question` (text and options), printed with letters | `output_step1.txt` |
| `pick.cpp` | Step 2, the problem: episode 5's menu never stops when a letter is typed | `output_pick_loop.txt` (the first prompts; the line in square brackets says how many were left out) |
| `step2.cpp` | Step 2, the fix: `read_choice`, a whole line read and checked | `output_step2.txt`, `output_step2_eof.txt` (Ctrl+D) |
| `dice_seed.cpp`, `dice.cpp` | Step 3: an engine with a fixed seed, and one seeded by `std::random_device` | `output_dice_seed.txt`, `output_dice.txt` |
| `modulo.cpp`, `fair.cpp` | Step 3: `rand() % n` favors small numbers for a big n; a distribution doesn't | `output_modulo.txt`, `output_fair.txt` |
| `engine.cpp` | Step 3: the same seed with g++'s library and with clang's: the same engine, different dice | `output_engine.txt` |
| `step4.cpp` | Step 4: `ask`, with the options shuffled | `output_step4.txt` |
| `step5.cpp` | Step 5: `play`, five questions, a score and a streak | `output_step5.txt` |
| `step5_copy.cpp` | The bug: step 5 with one `&` missing, so with this seed the right answer is always b (another seed may pick another letter, the same one all game) | `output_step5_copy.txt`, `output_step5_copy_clang.txt` (no warnings), `output_step5_diff.txt` |
| `positions.cpp` | Why: how far the engine has moved after each call, copied and by reference | `output_positions.txt` |
| `quiz.cpp` | Step 6: the finished game, with a clock and a random seed | `output_quiz_first.txt` (two starts), `output_quiz.txt` (played start to finish), `output_quiz_diff.txt` |
| `dice_time.cpp`, `pick_clear.cpp` | In older code: `srand(time(nullptr))`; `clear` and `ignore` | `output_dice_time.txt`, `output_pick_clear.txt` |
| `shuffles.cpp` | Interview corner: 600,000 shuffles of three cards, a naive swap against Fisher-Yates | `output_shuffles.txt` |
| `rand.cpp`, `short_dice.cpp`, `dice_seed.cpp` | The Short | `output_short_rand.txt`, `output_short_dice.txt`, `output_dice_seed.txt` |

`make_cpp08_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

## Act I review set

Seven short problems with what you know from episodes 1 to 8. Try each one first; the solutions are in `review/`, and their runs in `output_review.txt`.

1. **Temperature** (`1_temperature.cpp`): read a temperature in Celsius and print it in Fahrenheit with one decimal. 21.5 gives 70.7. Handle input that isn't a number.
2. **Coins** (`2_coins.cpp`): split an amount into as few coins as possible: 100, 50, 20, 10, 5, 2 and 1. 287 gives 2 x 100, then one each of 50, 20, 10, 5 and 2.
3. **Grade** (`3_grade.cpp`): read a score from 0 to 100 and print A (90 or more), B (75), C (50) or "Try again". Turn away anything else.
4. **Collatz** (`4_collatz.cpp`): start with a number. If it's even, halve it; if it's odd, multiply by 3 and add 1. How many steps to reach 1? 27 takes 111.
5. **Days in a month** (`5_days.cpp`): write `days_in_month(year, month)`, leap years included. February 1900 has 28 days, February 2024 has 29.
6. **Second biggest** (`6_second.cpp`): the second-biggest value in a list, in one pass. {72, 85, 90, 90} gives 85.
7. **Guess the number** (`7_guess.cpp`): the computer picks a number from 1 to 100 and answers "Higher" or "Lower". Then work out why you never need more than 7 tries.

## Reproduce

From this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen. Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`) with the input typed in by the script after a short pause, so the saved runs show the prompt and then what was typed, as your terminal does. The clock in `output_quiz.txt` is the script's typing speed: one answer every 2.8 seconds.

Some runs change every time: `dice.cpp`, `short_dice.cpp` and `quiz.cpp` take their seed from `std::random_device`, and `dice_time.cpp` from the clock. Everything else uses the fixed seed 231. The game in `output_quiz.txt` is `quiz.cpp` with that one line changed (`output_quiz_diff.txt`), so you can play the same five questions; with another compiler's library, the same seed gives another game.
