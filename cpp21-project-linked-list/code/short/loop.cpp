#include <print>
#include <vector>

struct Node { int value; Node* next; };

bool has_loop(const Node* head) {
    const Node* slow = head;
    const Node* fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        std::println("{} {}",
            slow->value, fast->value);
        if (slow == fast) return true;
    }
    return false;
}

int main() {
    std::vector<Node> nodes(8);
    for (int i = 0; i < 8; ++i) nodes[i].value = i + 1;
    for (int i = 0; i < 7; ++i) nodes[i].next = &nodes[i + 1];
    nodes[7].next = &nodes[2];
    std::println("{}", has_loop(&nodes[0]));
}
