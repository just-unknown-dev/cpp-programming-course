#include <print>
#include <vector>

struct Node {
    int value;
    Node* next;
};

int main() {
    std::vector<Node> stops(8);
    for (int i = 0; i < 8; ++i) stops[i].value = i + 1;
    for (int i = 0; i < 7; ++i) stops[i].next = &stops[i + 1];
    stops[7].next = &stops[2];  // from eight, back to three

    const Node* slow = &stops[0];
    const Node* fast = &stops[0];
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
        std::println("slow {}, fast {}", slow->value, fast->value);
        if (slow == fast) {
            std::println("they meet: a loop");
            return 0;
        }
    }
    std::println("the end: no loop");
}
