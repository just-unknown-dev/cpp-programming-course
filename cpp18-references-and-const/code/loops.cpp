#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {40, 50, 35};
    for (auto score : scores) score += 5;
    std::println("{}", scores);
    for (auto& score : scores) score += 5;
    std::println("{}", scores);
    for (const auto& score : scores) {
        std::print("{} ", score);
    }
    std::println("");
}
