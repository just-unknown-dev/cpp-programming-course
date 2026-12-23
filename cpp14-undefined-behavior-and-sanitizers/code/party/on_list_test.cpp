#include <gtest/gtest.h>

#include "on_list.hpp"

TEST(OnList, LetsGuestsIn) {
    EXPECT_TRUE(on_list(12));
    EXPECT_TRUE(on_list(80));
}

TEST(OnList, KeepsStrangersOut) {
    EXPECT_FALSE(on_list(99));
}
