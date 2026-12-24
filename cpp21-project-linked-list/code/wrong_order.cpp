#include <print>

struct Node { int value; Node* next; };

void push_front(Node*& head, int value) {
    Node* node = new Node{value, nullptr};
    head = node;
    node->next = head;
}

int main() {
    Node* head = new Node{72, nullptr};
    head->next = new Node{85, nullptr};
    head->next->next = new Node{90, nullptr};
    push_front(head, 64);
    std::println("first: {}", head->value);
    std::println("after it: {}", head->next->value);
    delete head;
}
