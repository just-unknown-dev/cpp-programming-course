#include <print>
#include <random>
#include <string>
#include <utility>
#include <vector>

void naive(std::string& deck, std::mt19937& rng) {
    std::uniform_int_distribution any{0, 2};
    for (int i = 0; i < 3; ++i) {
        std::swap(deck[i], deck[any(rng)]);
    }
}

void fisher_yates(std::string& deck, std::mt19937& rng) {
    for (int i = 2; i > 0; --i) {
        std::uniform_int_distribution up_to_i{0, i};
        std::swap(deck[i], deck[up_to_i(rng)]);
    }
}

int main() {
    std::mt19937 rng{231};
    const std::vector<std::string> orders{
        "ABC", "ACB", "BAC", "BCA", "CAB", "CBA"};
    std::vector<int> a(6);  // six zeros
    std::vector<int> b(6);
    for (int n = 0; n < 600'000; ++n) {
        std::string one = "ABC";
        std::string two = "ABC";
        naive(one, rng);
        fisher_yates(two, rng);
        for (int i = 0; i < 6; ++i) {
            if (one == orders[i]) {
                ++a[i];
            }
            if (two == orders[i]) {
                ++b[i];
            }
        }
    }
    std::println("order   naive  Fisher-Yates");
    for (int i = 0; i < 6; ++i) {
        std::println("{} {:>9} {:>13}",
                     orders[i], a[i], b[i]);
    }
}
