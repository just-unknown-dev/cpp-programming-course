#include <print>
#include <span>

void find_pair(std::span<int> costs, int total) {
    if (costs.empty()) return;
    int* left = costs.data();
    int* right = left + costs.size() - 1;
    while (left < right) {
        int sum = *left + *right;
        std::println("{} + {} = {}", *left, *right, sum);
        if (sum == total) return;
        if (sum < total) ++left;
        else --right;
    }
    std::println("no pair");
}

int main() {
    int costs[5] = {10, 20, 35, 45, 65};
    find_pair(costs, 100);
}
