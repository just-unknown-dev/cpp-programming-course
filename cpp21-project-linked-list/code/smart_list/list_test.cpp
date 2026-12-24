#include "list.hpp"
#include <gtest/gtest.h>

TEST(Remove, First) {
    auto head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 72));
    EXPECT_EQ(text(head), "85 -> 90");
}

TEST(Remove, Middle) {
    auto head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 85));
    EXPECT_EQ(text(head), "72 -> 90");
}

TEST(Remove, Last) {
    auto head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 90));
    EXPECT_EQ(text(head), "72 -> 85");
}

TEST(Remove, NotThere) {
    auto head = make_list({72, 85, 90});
    EXPECT_FALSE(remove(head, 50));
    EXPECT_EQ(text(head), "72 -> 85 -> 90");
}
