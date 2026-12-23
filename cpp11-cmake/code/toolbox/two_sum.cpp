#include <print>
#include <vector>

bool has_pair(const std::vector<int>& costs, int total) {
    for (std::size_t i = 0; i < costs.size(); ++i) {
        for (std::size_t j = i + 1; j < costs.size(); ++j) {
            if (costs[i] + costs[j] == total) return true;
        }
    }
    return false;
}

int main() {
    std::vector<int> costs;
    for (int i = 0; i < 30'000; ++i) costs.push_back(2 * i);
    std::println("pair found: {}", has_pair(costs, 99'999));
}
