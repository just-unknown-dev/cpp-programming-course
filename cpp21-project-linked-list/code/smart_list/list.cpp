#include "list.hpp"

void push_front(std::unique_ptr<Node>& head, int value) {
    auto node = std::make_unique<Node>(value, nullptr);
    node->next = std::move(head);
    head = std::move(node);
}

int size(const std::unique_ptr<Node>& head) {
    int count = 0;
    const Node* p = head.get();
    while (p != nullptr) {
        ++count;
        p = p->next.get();
    }
    return count;
}

Node* find(const std::unique_ptr<Node>& head, int value) {
    Node* p = head.get();
    while (p != nullptr && p->value != value) p = p->next.get();
    return p;
}

void push_back(std::unique_ptr<Node>& head, int value) {
    if (head == nullptr) {
        push_front(head, value);
        return;
    }
    Node* last = head.get();
    while (last->next != nullptr) last = last->next.get();
    last->next = std::make_unique<Node>(value, nullptr);
}

bool remove(std::unique_ptr<Node>& head, int value) {
    Node* before = nullptr;
    Node* p = head.get();
    while (p != nullptr && p->value != value) {
        before = p;
        p = p->next.get();
    }
    if (p == nullptr) return false;  // not there
    if (before == nullptr) {
        head = std::move(p->next);  // it was the first one
    } else {
        before->next = std::move(p->next);
    }
    return true;
}

// For long lists: one node at a time, not one inside the other.
void clear(std::unique_ptr<Node>& head) {
    while (head != nullptr) head = std::move(head->next);
}

std::unique_ptr<Node> make_list(const std::vector<int>& values) {
    std::unique_ptr<Node> head;
    for (int value : values) push_back(head, value);
    return head;
}

std::string text(const std::unique_ptr<Node>& head) {
    if (head == nullptr) return "(empty)";
    const Node* p = head.get();
    std::string result = std::to_string(p->value);
    while (p->next != nullptr) {
        p = p->next.get();
        result += " -> " + std::to_string(p->value);
    }
    return result;
}
