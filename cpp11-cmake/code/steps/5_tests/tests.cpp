#include "mathx.hpp"
#include <gtest/gtest.h>

TEST(Mathx, GcdOf84And126) {
    EXPECT_EQ(mathx::gcd(84, 126), 42);
}

TEST(Mathx, NineIsNotPrime) {
    EXPECT_FALSE(mathx::is_prime(9));
}
