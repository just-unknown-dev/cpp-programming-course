#include "list.hpp"
#include <gtest/gtest.h>

TEST(Remove, First) {
    Node* head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 72));
    EXPECT_EQ(text(head), "85 -> 90");
    clear(head);
}

TEST(Remove, Middle) {
    Node* head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 85));
    EXPECT_EQ(text(head), "72 -> 90");
    clear(head);
}

TEST(Remove, Last) {
    Node* head = make_list({72, 85, 90});
    EXPECT_TRUE(remove(head, 90));
    EXPECT_EQ(text(head), "72 -> 85");
    clear(head);
}

TEST(Remove, NotThere) {
    Node* head = make_list({72, 85, 90});
    EXPECT_FALSE(remove(head, 50));
    EXPECT_EQ(text(head), "72 -> 85 -> 90");
    clear(head);
}
