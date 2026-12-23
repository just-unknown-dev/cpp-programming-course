#include "biggest.hpp"
#include <climits>
#include <gtest/gtest.h>
#include <string>

struct Card {
    std::string name;
    std::vector<int> numbers;
    int expected;
};

TEST(Biggest, WholeDeck) {
    const std::vector<Card> cards = {
        {"a normal list", {3, 9, 2}, 9},
        {"one number", {5}, 5},
        {"all the same", {4, 4, 4}, 4},
        {"all negative", {-3, -7, -1}, -1},
        {"biggest first", {9, 5, 1}, 9},
        {"biggest last", {1, 5, 9}, 9},
        {"the smallest int", {INT_MIN}, INT_MIN},
    };
    for (const Card& card : cards) {
        EXPECT_EQ(biggest(card.numbers), card.expected)
            << card.name;
    }
}

TEST(BiggestDeathTest, EmptyList) {
    EXPECT_DEATH(biggest({}), "empty");
}
