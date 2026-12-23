#include <print>
#include <string>
#include <vector>

int position(const std::vector<int>& numbers, int wanted) {
    for (std::size_t i = 0; i < numbers.size(); ++i) {
        if (numbers[i] == wanted) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

struct Card {
    std::string name;
    std::vector<int> numbers;
    int wanted;
    int expected;
};

int main() {
    const std::vector<Card> cards = {
        {"in the middle", {4, 8, 15}, 8, 1},
        {"first", {4, 8, 15}, 4, 0},
        {"last", {4, 8, 15}, 15, 2},
        {"not there", {4, 8, 15}, 7, -1},
        {"there twice", {8, 4, 8}, 8, 0},
        {"one number", {8}, 8, 0},
        {"empty", {}, 8, -1},
    };
    int failed = 0;
    for (const Card& card : cards) {
        const int got = position(card.numbers, card.wanted);
        if (got != card.expected) {
            std::println("FAILED: {}", card.name);
            ++failed;
        }
    }
    std::println("{} cards, {} failed", cards.size(), failed);
}
