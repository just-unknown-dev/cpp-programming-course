#include "list.hpp"
#include <print>

int main() {
    Node* head = nullptr;
    push_front(head, 90);
    push_front(head, 85);
    push_front(head, 72);
    std::println("{}", text(head));
    push_back(head, 99);
    std::println("{}", text(head));
    std::println("size: {}", size(head));
    std::println("85? {}", find(head, 85) != nullptr);
    std::println("50? {}", find(head, 50) != nullptr);
    clear(head);
    std::println("{}", text(head));
}
