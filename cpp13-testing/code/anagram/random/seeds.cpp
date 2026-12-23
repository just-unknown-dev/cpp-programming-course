// How many random pairs does it take to find the bug? The same words as random_test.cpp, for the seeds 1 to 20.
#include "anagram.hpp"
#include "slow.hpp"
#include <print>
#include <random>

std::string random_word(std::mt19937& rng) {
    std::uniform_int_distribution length{0, 3};
    std::uniform_int_distribution letter{0, 25};
    std::string word;
    for (int n = length(rng); n > 0; --n) {
        word += static_cast<char>('a' + letter(rng));
    }
    return word;
}

int main() {
    for (unsigned seed = 1; seed <= 20; ++seed) {
        std::mt19937 rng{seed};
        for (int i = 1; i <= 1'000'000; ++i) {
            const std::string a = random_word(rng);
            const std::string b = random_word(rng);
            if (is_anagram(a, b) != slow_anagram(a, b)) {
                std::println("seed {}: pair {}: \"{}\" / \"{}\"", seed, i, a, b);
                break;
            }
        }
    }
}
