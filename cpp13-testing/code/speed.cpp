// Two texts of ten million letters, the second one a shuffled copy of the first: how long does is_anagram take?
#include "anagram.hpp"
#include <algorithm>
#include <chrono>
#include <print>
#include <random>
#include <string>

int main() {
    std::mt19937 rng{13};
    std::uniform_int_distribution letter{0, 25};
    std::string a;
    for (int i = 0; i < 10'000'000; ++i) a += static_cast<char>('a' + letter(rng));
    std::string b = a;
    std::ranges::shuffle(b, rng);
    const auto start = std::chrono::steady_clock::now();
    const bool answer = is_anagram(a, b);
    const std::chrono::duration<double> seconds = std::chrono::steady_clock::now() - start;
    std::println("{} {:.3f}", answer, seconds.count());
}
