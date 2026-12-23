#include <print>
#include <string>
#include <vector>

struct Question {
    std::string text;
    std::vector<std::string> options;  // the first is right
};

int main() {
    const Question q{"What is 7 / 2?", {"3", "3.5", "4"}};
    std::println("{}", q.text);
    char letter = 'a';
    for (const std::string& option : q.options) {
        std::println("  {}) {}", letter, option);
        ++letter;
    }
}
