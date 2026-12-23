#include "digits.hpp"
#include <gtest/gtest.h>

TEST(Digits, Zero) {
    const std::vector<int> result = digits(0);
    EXPECT_EQ(result.size(), 1);
    EXPECT_EQ(result[0], 0);
}

TEST(Digits, FourHundredAndSeven) {
    const std::vector<int> result = digits(407);
    ASSERT_EQ(result.size(), 3);
    EXPECT_EQ(result[0], 7);
}
