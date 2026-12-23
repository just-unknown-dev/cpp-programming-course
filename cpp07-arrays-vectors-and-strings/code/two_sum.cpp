#include <print>
#include <vector>

void find_pair(const std::vector<int>& costs, int total) {
    for (std::size_t i = 0; i < costs.size(); ++i) {
        for (std::size_t j = i + 1; j < costs.size(); ++j) {
            if (costs[i] + costs[j] == total) {
                std::println("{} + {}", costs[i], costs[j]);
                return;
            }
        }
    }
    std::println("no pair");
}

int main() {
    find_pair({35, 20, 45, 65, 10}, 100);
    find_pair({35, 20, 45, 65, 10}, 50);
}
