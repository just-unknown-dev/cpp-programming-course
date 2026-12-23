#include "anagram.hpp"
#include "slow.hpp"
#include <format>
#include <gtest/gtest.h>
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

TEST(Anagram, SameAsTheSlowOne) {
    std::mt19937 rng{13};
    for (int i = 1; i <= 1'000'000; ++i) {
        const std::string a = random_word(rng);
        const std::string b = random_word(rng);
        ASSERT_EQ(is_anagram(a, b), slow_anagram(a, b))
            << std::format("pair {}: '{}' '{}'", i, a, b);
    }
}
