#include <print>
#include <vector>

int main() {
    std::vector<int> scores;
    std::println("{}", scores.size());
    std::println("{}", scores.size() - 1);
    std::println("{}", scores.empty());
}
