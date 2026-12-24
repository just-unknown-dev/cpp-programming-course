#pragma once
#include <memory>
#include <string>
#include <vector>

struct Node {
    int value;
    std::unique_ptr<Node> next;
};

void push_front(std::unique_ptr<Node>& head, int value);
void push_back(std::unique_ptr<Node>& head, int value);
int size(const std::unique_ptr<Node>& head);
Node* find(const std::unique_ptr<Node>& head, int value);
bool remove(std::unique_ptr<Node>& head, int value);
void clear(std::unique_ptr<Node>& head);

// Make a list, and turn it into text: "72 -> 85 -> 90".
std::unique_ptr<Node> make_list(const std::vector<int>& values);
std::string text(const std::unique_ptr<Node>& head);
