#include <print>

int main() {
    int a = 2'000'000'000;
    int b = 1'000'000'000;
    long long total = a + b;
    std::println("{}", total);
}
