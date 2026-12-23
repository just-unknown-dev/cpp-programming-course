#include <gtest/gtest.h>
#include <vector>

int biggest(const std::vector<int>& v) {
    int best = v[0];
    for (int n : v) {
        if (n > best) best = n;
    }
    return best;
}

TEST(Biggest, NormalList) {
    EXPECT_EQ(biggest({3, 9, 2}), 9);
}
TEST(Biggest, OneNumber) {
    EXPECT_EQ(biggest({5}), 5);
}
TEST(Biggest, InOrder) {
    EXPECT_EQ(biggest({1, 2, 3}), 3);
}
TEST(Biggest, Negative) {
    EXPECT_EQ(biggest({-3, -7}), -3);
}
