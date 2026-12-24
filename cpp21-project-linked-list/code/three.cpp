#include <print>

struct Node {
    int value;
    Node* next;
};

int main() {
    Node third{90, nullptr};
    Node second{85, &third};
    Node first{72, &second};
    for (Node* p = &first; p != nullptr; p = p->next) {
        std::println("{}", p->value);
    }
}
