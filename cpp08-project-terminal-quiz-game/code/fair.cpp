#include <print>
#include <random>

int main() {
    const int n = 1'500'000'000;
    std::mt19937 rng{231};
    std::uniform_int_distribution number{0, n - 1};
    int low = 0;
    for (int i = 0; i < 1'000'000; ++i) {
        if (number(rng) < n / 2) {
            ++low;
        }
    }
    std::println("{:.1f}% in the low half", low / 10'000.0);
}
