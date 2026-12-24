#include <print>
#include <vector>

int main() {
    std::vector<int> costs;
    for (int i = 1; i <= 1000; ++i) costs.push_back(2 * i);
    int total = 1001;  // odd: no pair fits

    int pairs = 0;
    for (int i = 0; i < 1000; ++i) {
        for (int j = i + 1; j < 1000; ++j) {
            ++pairs;
            if (costs[i] + costs[j] == total) return 1;
        }
    }

    int looks = 0;
    int* left = costs.data();
    int* right = left + costs.size() - 1;
    while (left < right) {
        ++looks;
        int sum = *left + *right;
        if (sum == total) return 1;
        if (sum < total) ++left;
        else --right;
    }
    std::println("every pair: {} looks", pairs);
    std::println("two pointers: {} looks", looks);
}
