// The terminal quiz game: five random questions from Act I.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <print>
#include <random>
#include <string>
#include <vector>

struct Question {
    std::string text;
    std::vector<std::string> options;  // the first is right
};

std::vector<Question> load_questions() {
    return {
        {"Which function does every program need?",
         {"main", "start", "print"}},
        {"How many bytes is an int here?", {"4", "2", "8"}},
        {"unsigned int u = 0; --u; What is u now?",
         {"4294967295", "-1", "0"}},
        {"What is 7 / 2?", {"3", "3.5", "4"}},
        {"What is 17 % 5?", {"2", "3", "3.4"}},
        {"What does if (x = 7) do?",
         {"puts 7 in x", "compares x with 7", "nothing"}},
        {"How many turns? for (int i = 0; i <= 5; ++i)",
         {"6", "5", "it never ends"}},
        {"Which loop always runs at least once?",
         {"do while", "while", "for"}},
        {"Which parameter can change the caller's x?",
         {"int& x", "int x", "const int& x"}},
        {"A vector has 5 items. What's the last index?",
         {"4", "5", "6"}},
    };
}

// Asks for a letter until it gets one: a is 0, b is 1...
// Returns -1 if the input ended.
int read_choice(int count) {
    std::string line;
    while (true) {
        std::print("Your answer: ");
        if (!std::getline(std::cin, line)) {
            return -1;
        }
        if (line.size() == 1 && line[0] >= 'a' &&
            line[0] < 'a' + count) {
            return line[0] - 'a';
        }
        std::println("Type one of the letters.");
    }
}

// Asks one question. True if the player got it right.
bool ask(const Question& q, std::mt19937& rng) {
    std::vector<std::string> options = q.options;
    std::ranges::shuffle(options, rng);

    std::println("\n{}", q.text);
    char letter = 'a';
    for (const std::string& option : options) {
        std::println("  {}) {}", letter, option);
        ++letter;
    }
    const int pick =
        read_choice(static_cast<int>(options.size()));
    if (pick == -1) {
        return false;
    }
    const bool right = options[pick] == q.options[0];
    if (right) {
        std::println("Right!");
    } else {
        std::println("No, it's {}.", q.options[0]);
    }
    return right;
}

// One game: five questions, a score, a streak and the time.
void play(std::vector<Question> questions,
          std::mt19937& rng) {
    std::ranges::shuffle(questions, rng);
    while (questions.size() > 5) {
        questions.pop_back();
    }

    const auto start = std::chrono::steady_clock::now();
    int score = 0;
    int streak = 0;
    int best = 0;
    for (const Question& q : questions) {
        const bool right = ask(q, rng);
        if (!std::cin) {
            break;
        }
        if (right) {
            ++score;
            ++streak;
            best = std::max(best, streak);
        } else {
            streak = 0;
        }
        if (streak > 1) {
            std::println("{} in a row!", streak);
        }
    }

    const std::chrono::duration<double> time =
        std::chrono::steady_clock::now() - start;
    std::println("\nScore: {} of {}",
                 score, questions.size());
    std::println("Best streak: {}", best);
    std::println("Time: {:.1f} s", time.count());
}

int main() {
    std::random_device device;
    std::mt19937 rng{device()};
    play(load_questions(), rng);
}
