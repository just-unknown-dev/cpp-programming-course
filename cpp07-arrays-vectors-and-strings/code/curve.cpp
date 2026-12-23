#include <print>
#include <vector>

int main() {
    std::vector<int> scores{72, 85, 90, 64, 78};
    for (int s : scores) { s += 5; }
    std::println("{}", scores);
    for (int& s : scores) { s += 5; }
    std::println("{}", scores);
    int total = 0;
    for (const auto& s : scores) { total += s; }
    std::println("total {}", total);
}
