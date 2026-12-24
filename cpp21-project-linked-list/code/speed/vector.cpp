#include <chrono>
#include <print>
#include <vector>

int main() {
    std::vector<int> numbers;
    for (int i = 0; i < 10'000'000; ++i) numbers.push_back(i % 100);

    auto start = std::chrono::steady_clock::now();
    long long sum = 0;
    for (int number : numbers) sum += number;
    auto end = std::chrono::steady_clock::now();

    std::chrono::duration<double, std::milli> ms = end - start;
    std::println("vector: {} in {:.1f} ms", sum, ms.count());
}
