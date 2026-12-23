#include <print>
#include <random>

int main() {
    std::mt19937 rng{231};
    std::uniform_int_distribution die{1, 6};
    const auto first = rng();
    std::println("engine: {}", first);
    std::print("dice:   ");
    for (int i = 0; i < 5; ++i) {
        std::print("{} ", die(rng));
    }
    std::println("");
}
