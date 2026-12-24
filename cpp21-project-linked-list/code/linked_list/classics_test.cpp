#include "classics.hpp"
#include <gtest/gtest.h>

TEST(Reverse, Five) {
    Node* head = reverse(make_list({64, 72, 85, 90, 99}));
    EXPECT_EQ(text(head), "99 -> 90 -> 85 -> 72 -> 64");
    clear(head);
}

TEST(Reverse, OneAndNone) {
    Node* head = reverse(make_list({64}));
    EXPECT_EQ(text(head), "64");
    clear(head);
    EXPECT_EQ(reverse(nullptr), nullptr);
}

TEST(Middle, Five) {
    Node* head = make_list({64, 72, 85, 90, 99});
    EXPECT_EQ(middle(head)->value, 85);
    clear(head);
}

TEST(Middle, FourGivesTheSecondOne) {
    Node* head = make_list({64, 72, 85, 90});
    EXPECT_EQ(middle(head)->value, 85);
    clear(head);
}

TEST(HasLoop, No) {
    Node* head = make_list({64, 72, 85, 90, 99});
    EXPECT_FALSE(has_loop(head));
    EXPECT_FALSE(has_loop(nullptr));
    clear(head);
}

TEST(HasLoop, BackToTheMiddle) {
    Node* head = make_list({64, 72, 85, 90, 99});
    Node* last = find(head, 99);
    last->next = find(head, 85);
    EXPECT_TRUE(has_loop(head));
    last->next = nullptr;  // cut it, so that clear can end
    clear(head);
}

TEST(HasLoop, OneNodeToItself) {
    Node* head = make_list({64});
    head->next = head;
    EXPECT_TRUE(has_loop(head));
    head->next = nullptr;
    clear(head);
}

TEST(Merge, TwoSortedLists) {
    Node* a = make_list({64, 85, 99});
    Node* b = make_list({72, 90});
    Node* head = merge(a, b);
    EXPECT_EQ(text(head), "64 -> 72 -> 85 -> 90 -> 99");
    clear(head);
}

TEST(Merge, OneIsEmpty) {
    Node* head = merge(nullptr, make_list({72, 90}));
    EXPECT_EQ(text(head), "72 -> 90");
    clear(head);
}
