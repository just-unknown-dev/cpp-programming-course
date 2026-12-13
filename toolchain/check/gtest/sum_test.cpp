#include <gtest/gtest.h>
#include <vector>

int sum(const std::vector<int>& v) {
    int total = 0;
    for (int x : v) total += x;
    return total;
}

TEST(Sum, ThreeScores) { EXPECT_EQ(sum({90, 75, 88}), 253); }
TEST(Sum, Empty) { EXPECT_EQ(sum({}), 0); }
