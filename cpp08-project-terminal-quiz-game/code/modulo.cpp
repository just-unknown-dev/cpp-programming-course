#include <cstdlib>
#include <print>

int main() {
    const int n = 1'500'000'000;
    int low = 0;
    for (int i = 0; i < 1'000'000; ++i) {
        if (std::rand() % n < n / 2) {
            ++low;
        }
    }
    std::println("rand() goes up to {}", RAND_MAX);
    std::println("{:.1f}% in the low half", low / 10'000.0);
}
