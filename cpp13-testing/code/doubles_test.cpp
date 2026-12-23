#include <gtest/gtest.h>

TEST(Doubles, Exact) {
    EXPECT_EQ(0.1 + 0.2, 0.3);
}

TEST(Doubles, CloseEnough) {
    EXPECT_NEAR(0.1 + 0.2, 0.3, 0.000001);
}
