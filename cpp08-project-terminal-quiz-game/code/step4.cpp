#include <algorithm>
#include <iostream>
#include <print>
#include <random>
#include <string>
#include <vector>

struct Question {
    std::string text;
    std::vector<std::string> options;  // the first is right
};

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

int main() {
    std::mt19937 rng{231};
    const Question q{"What is 7 / 2?", {"3", "3.5", "4"}};
    ask(q, rng);
    ask(q, rng);
}
