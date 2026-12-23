#include "stats.hpp"
#include <gtest/gtest.h>
#include <sstream>

struct Card {
    std::string piece;
    std::string expected;
};

TEST(CleanWord, WholeDeck) {
    const std::vector<Card> cards = {
        {"light", "light"},
        {"Light,", "light"},
        {"light,\"", "light"},
        {"(and)", "and"},
        {"didn't", "didn't"},
        {"--", ""},
        {"", ""},
        {"café.", "café"},
    };
    for (const Card& c : cards) {
        EXPECT_EQ(text::clean_word(c.piece), c.expected);
    }
}

TEST(Add, CountsLikeWc) {
    std::istringstream in{"One light.\nTwo lights.\n"};
    text::Stats stats;
    text::add(stats, in);
    EXPECT_EQ(stats.lines, 2);
    EXPECT_EQ(stats.words, 4);
    EXPECT_EQ(stats.bytes, 23);
}

TEST(Add, NoLineEndAtTheEnd) {
    std::istringstream in{"One light.\nTwo lights."};
    text::Stats stats;
    text::add(stats, in);
    EXPECT_EQ(stats.lines, 2);
    EXPECT_EQ(stats.bytes, 22);
}

TEST(TopWords, FewerThanAsked) {
    std::istringstream in{"light dark light"};
    text::Stats stats;
    text::add(stats, in);
    const auto top = text::top_words(stats, 5);
    ASSERT_EQ(top.size(), 2);
    EXPECT_EQ(top[0].word, "light");
    EXPECT_EQ(top[0].count, 2);
}

TEST(Add, RemembersTheLongestWord) {
    std::istringstream in{"A thunderstorm came in.\n"};
    text::Stats stats;
    text::add(stats, in);
    EXPECT_EQ(stats.longest, "thunderstorm");
}
