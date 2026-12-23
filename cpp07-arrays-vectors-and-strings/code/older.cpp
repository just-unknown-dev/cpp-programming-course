#include <print>

int main() {
    int scores[5] = {72, 85, 90, 64, 78};
    std::println("{}", sizeof(scores) / sizeof(scores[0]));
    char word[] = "cat";
    std::println("{} {}", word, sizeof(word));
    for (char c : word) { std::print("{} ", int{c}); }
    std::println("");
}
