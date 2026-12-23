#include "anagram.hpp"
#include <gtest/gtest.h>
#include <string>
#include <vector>

struct Card {
    std::string a;
    std::string b;
    bool expected;
};

TEST(Anagram, WholeDeck) {
    const std::vector<Card> cards = {
        {"listen", "silent", true},
        {"hello", "world", false},
        {"Dormitory", "dirty room", true},
        {"off", "foo", false},
        {"cars", "car", false},
        {"car", "cars", false},
        {"", "", true},
        {"", "z", false},
    };
    for (const Card& card : cards) {
        EXPECT_EQ(is_anagram(card.a, card.b), card.expected)
            << card.a << " / " << card.b;
    }
}
