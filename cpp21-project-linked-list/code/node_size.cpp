#include <print>

struct Node {
    int value;
    Node* next;
};

int main() {
    Node* a = new Node{72, nullptr};
    Node* b = new Node{85, nullptr};
    std::println("a node: {} bytes", sizeof(Node));
    std::println("a: {}", static_cast<const void*>(a));
    std::println("b: {}", static_cast<const void*>(b));
    delete b;
    delete a;
}
