#include "list.hpp"

void push_front(Node*& head, int value) {
    Node* node = new Node{value, nullptr};
    node->next = head;
    head = node;
}

int size(const Node* head) {
    int count = 0;
    for (const Node* p = head; p != nullptr; p = p->next) {
        ++count;
    }
    return count;
}

Node* find(Node* head, int value) {
    for (Node* p = head; p != nullptr; p = p->next) {
        if (p->value == value) return p;
    }
    return nullptr;
}

void push_back(Node*& head, int value) {
    if (head == nullptr) {
        push_front(head, value);
        return;
    }
    Node* last = head;
    while (last->next != nullptr) last = last->next;
    last->next = new Node{value, nullptr};
}

bool remove(Node*& head, int value) {
    Node* before = nullptr;
    Node* p = head;
    while (p != nullptr && p->value != value) {
        before = p;
        p = p->next;
    }
    if (p == nullptr) return false;  // not there
    if (before == nullptr) {
        head = p->next;  // it was the first one
    } else {
        before->next = p->next;
    }
    delete p;
    return true;
}

void clear(Node*& head) {
    while (head != nullptr) {
        Node* next = head->next;
        delete head;
        head = next;
    }
}

Node* make_list(const std::vector<int>& values) {
    Node* head = nullptr;
    for (int value : values) push_back(head, value);
    return head;
}

std::string text(const Node* head) {
    if (head == nullptr) return "(empty)";
    std::string result = std::to_string(head->value);
    while (head->next != nullptr) {
        head = head->next;
        result += " -> " + std::to_string(head->value);
    }
    return result;
}
