#include "roman.hpp"
#include <gtest/gtest.h>
#include <vector>

struct Card {
    int n;
    std::string expected;
};

TEST(Roman, WholeDeck) {
    const std::vector<Card> cards = {
        {1, "I"},       {3, "III"},    {4, "IV"},
        {9, "IX"},      {14, "XIV"},   {40, "XL"},
        {90, "XC"},     {400, "CD"},   {944, "CMXLIV"},
        {2026, "MMXXVI"}, {3999, "MMMCMXCIX"},
    };
    for (const Card& c : cards) {
        EXPECT_EQ(roman(c.n), c.expected) << c.n;
    }
}
