#include <print>
#include <vector>

struct Node { int value; Node* next; };

int main() {
    std::vector<Node> nodes(8);
    for (int i = 0; i < 8; ++i) nodes[i].value = i + 1;
    for (int i = 0; i < 7; ++i) nodes[i].next = &nodes[i + 1];
    nodes[7].next = &nodes[2];
    const Node* p = &nodes[0];
    while (p != nullptr) {
        std::println("{}", p->value);
        p = p->next;
    }
    std::println("the end");
}
