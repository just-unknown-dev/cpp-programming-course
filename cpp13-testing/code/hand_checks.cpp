#include <print>
#include <vector>

int biggest(const std::vector<int>& numbers) {
    int best = 0;
    for (int n : numbers) {
        if (n > best) best = n;
    }
    return best;
}

int main() {
    std::println("{}", biggest({3, 9, 2}));
    std::println("{}", biggest({5}));
    std::println("{}", biggest({10, 20, 30}));
    std::println("{}", biggest({-3, -7, -1}));
}
