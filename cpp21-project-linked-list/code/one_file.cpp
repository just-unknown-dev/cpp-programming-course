// The whole project in one file: paste it into an online compiler and play with it.
#include <print>
#include <string>
#include <vector>

struct Node {
    int value;
    Node* next;
};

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

Node* reverse(Node* head) {
    Node* before = nullptr;
    while (head != nullptr) {
        Node* after = head->next;
        head->next = before;
        before = head;
        head = after;
    }
    return before;
}

Node* middle(Node* head) {
    Node* slow = head;
    Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}

bool has_loop(const Node* head) {
    const Node* slow = head;
    const Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;
    }
    return false;
}

Node* merge(Node* a, Node* b) {
    Node start{0, nullptr};  // a stop before the first one
    Node* last = &start;
    while (a != nullptr && b != nullptr) {
        if (a->value <= b->value) {
            last->next = a;
            a = a->next;
        } else {
            last->next = b;
            b = b->next;
        }
        last = last->next;
    }
    last->next = a != nullptr ? a : b;
    return start.next;
}

int main() {
    Node* head = make_list({64, 72, 85, 90, 99});
    std::println("list:     {}", text(head));
    std::println("middle:   {}", middle(head)->value);
    std::println("loop:     {}", has_loop(head));
    remove(head, 85);
    std::println("no 85:    {}", text(head));
    head = reverse(head);
    std::println("reversed: {}", text(head));
    clear(head);

    Node* a = make_list({64, 85, 99});
    Node* b = make_list({72, 90});
    head = merge(a, b);
    std::println("merged:   {}", text(head));
    clear(head);
}
