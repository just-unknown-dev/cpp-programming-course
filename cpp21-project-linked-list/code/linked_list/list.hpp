#pragma once
#include <string>
#include <vector>

struct Node {
    int value;
    Node* next;
};

void push_front(Node*& head, int value);
void push_back(Node*& head, int value);
int size(const Node* head);
Node* find(Node* head, int value);
bool remove(Node*& head, int value);
void clear(Node*& head);

// Make a list, and turn it into text: "72 -> 85 -> 90".
Node* make_list(const std::vector<int>& values);
std::string text(const Node* head);
