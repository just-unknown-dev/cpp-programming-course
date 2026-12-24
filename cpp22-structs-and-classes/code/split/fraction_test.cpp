#include "fraction.hpp"
#include <gtest/gtest.h>

TEST(Fraction, Adds) {
    const Fraction sum = Fraction{1, 3}.add({1, 6});
    EXPECT_TRUE(sum.equals({1, 2}));
}

TEST(Fraction, Multiplies) {
    const Fraction half = Fraction{3, 4}.multiply({1, 2});
    EXPECT_TRUE(half.equals({3, 8}));
}

TEST(Fraction, IsAlwaysShort) {
    const Fraction two_quarters{2, 4};
    EXPECT_TRUE(two_quarters.equals({1, 2}));
}

TEST(Fraction, KeepsTheMinusOnTop) {
    const Fraction minus{1, -2};
    EXPECT_TRUE(minus.equals({-1, 2}));
}

TEST(FractionDeathTest, RefusesAZeroBottom) {
    EXPECT_DEATH(Fraction(1, 0), "bottom != 0");
}
