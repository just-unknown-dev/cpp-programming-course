// The same cards as biggest_deck/biggest_test.cpp, one TEST each, so that a card that stops the program can't hide the
// others: run.sh runs them one at a time (--gtest_filter).
#include "biggest.hpp"
#include <climits>
#include <gtest/gtest.h>

TEST(Card, NormalList) { EXPECT_EQ(biggest({3, 9, 2}), 9); }
TEST(Card, OneNumber) { EXPECT_EQ(biggest({5}), 5); }
TEST(Card, AllTheSame) { EXPECT_EQ(biggest({4, 4, 4}), 4); }
TEST(Card, AllNegative) { EXPECT_EQ(biggest({-3, -7, -1}), -1); }
TEST(Card, BiggestFirst) { EXPECT_EQ(biggest({9, 5, 1}), 9); }
TEST(Card, BiggestLast) { EXPECT_EQ(biggest({1, 5, 9}), 9); }
TEST(Card, SmallestInt) { EXPECT_EQ(biggest({INT_MIN}), INT_MIN); }
