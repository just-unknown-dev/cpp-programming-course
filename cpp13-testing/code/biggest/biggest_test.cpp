#include "biggest.hpp"
#include <gtest/gtest.h>

TEST(Biggest, NormalList) {
    EXPECT_EQ(biggest({3, 9, 2}), 9);
}

TEST(Biggest, AllNegative) {
    EXPECT_EQ(biggest({-3, -7, -1}), -1);
}

TEST(Biggest, OneNumber) {
    EXPECT_EQ(biggest({5}), 5);
}
