#include "classics.hpp"

Node* reverse(Node* head) {
    Node* before = nullptr;
    while (head != nullptr) {
        Node* after = head->next;
        head->next = before;
        before = head;
        head = after;
    }
    return before;
}

Node* middle(Node* head) {
    Node* slow = head;
    Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}

bool has_loop(const Node* head) {
    const Node* slow = head;
    const Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;
    }
    return false;
}

Node* merge(Node* a, Node* b) {
    Node start{0, nullptr};  // a stop before the first one
    Node* last = &start;
    while (a != nullptr && b != nullptr) {
        if (a->value <= b->value) {
            last->next = a;
            a = a->next;
        } else {
            last->next = b;
            b = b->next;
        }
        last = last->next;
    }
    last->next = a != nullptr ? a : b;
    return start.next;
}
