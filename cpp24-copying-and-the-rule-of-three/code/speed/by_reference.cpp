#include <chrono>
#include <print>

#include "scores.hpp"

using Clock = std::chrono::steady_clock;
using Ms = std::chrono::duration<double, std::milli>;

int first(const Scores& scores) { return scores.get(0); }

int main() {
    Scores scores{10'000'000};
    scores.set(0, 95);
    long long sum = 0;
    auto start = Clock::now();
    for (int i = 0; i < 100; ++i) sum += first(scores);
    Ms time = Clock::now() - start;
    std::println("sum {}, {:.1f} ms", sum, time.count());
}
