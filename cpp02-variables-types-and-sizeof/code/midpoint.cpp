#include <numeric>
#include <print>

int main() {
    int low = 2'000'000'000, high = 2'100'000'000;
    std::println("{}", (low + high) / 2);
    std::println("{}", low + (high - low) / 2);
    std::println("{}", std::midpoint(low, high));
}
