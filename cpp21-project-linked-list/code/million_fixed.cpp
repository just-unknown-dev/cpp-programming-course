#include <memory>
#include <print>

struct Node {
    int value;
    std::unique_ptr<Node> next;
};

void clear(std::unique_ptr<Node>& head) {
    while (head != nullptr) head = std::move(head->next);
}

int main() {
    std::unique_ptr<Node> head;
    for (int i = 1'000'000; i > 0; --i) {
        head = std::make_unique<Node>(i, std::move(head));
    }
    long long sum = 0;
    const Node* p = head.get();
    while (p != nullptr) {
        sum += p->value;
        p = p->next.get();
    }
    std::println("sum: {}", sum);
    clear(head);
    std::println("done");
}
