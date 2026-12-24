#include <chrono>
#include <print>

#include "scores.hpp"

using Clock = std::chrono::steady_clock;
using Ms = std::chrono::duration<double, std::milli>;

int main() {
    Scores scores{10'000'000};
    for (int i = 0; i < 10; ++i) scores.set(i, 95);

    auto start = Clock::now();
    Scores archive = std::move(scores);
    Ms time = Clock::now() - start;

    long long total = 0;
    for (int i = 0; i < archive.size(); ++i) {
        total += archive.get(i);
    }
    std::println("total: {}", total);
    std::println("{:.4f} ms", time.count());
}
