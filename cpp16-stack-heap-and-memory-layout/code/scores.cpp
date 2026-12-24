#include <print>
#include <string_view>
#include <vector>

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

int main() {
    std::vector<int> scores = {72, 85, 90};
    std::vector<int> many(1'000'000);
    show("scores", &scores);
    show("scores[0]", &scores[0]);
    std::println("scores: {} bytes", sizeof(scores));
    std::println("many:   {} bytes", sizeof(many));
}
