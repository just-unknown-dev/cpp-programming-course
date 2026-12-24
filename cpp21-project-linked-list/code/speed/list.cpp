#include <algorithm>
#include <chrono>
#include <print>
#include <random>
#include <vector>

struct Node {
    int value;
    Node* next;
};

// The same list twice: nodes linked in the order they were made (neighbors in memory), or, with any argument, in a random order.
int main(int argc, char**) {
    std::vector<Node*> nodes;
    for (int i = 0; i < 10'000'000; ++i) nodes.push_back(new Node{i % 100, nullptr});
    if (argc > 1) std::ranges::shuffle(nodes, std::mt19937{42});
    for (std::size_t i = 0; i + 1 < nodes.size(); ++i) nodes[i]->next = nodes[i + 1];
    Node* head = nodes[0];

    auto start = std::chrono::steady_clock::now();
    long long sum = 0;
    for (const Node* p = head; p != nullptr; p = p->next) sum += p->value;
    auto end = std::chrono::steady_clock::now();

    std::chrono::duration<double, std::milli> ms = end - start;
    std::println("{}: {} in {:.1f} ms", argc > 1 ? "list, scattered" : "list, in order", sum, ms.count());
    for (Node* node : nodes) delete node;
}
