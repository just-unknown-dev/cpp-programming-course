#include <print>
#include <random>

int main() {
    std::random_device device;
    std::mt19937 rng{device()};
    std::uniform_int_distribution
        die{1, 6};
    for (int i = 0; i < 5; ++i) {
        std::print("{} ", die(rng));
    }
    std::println("");
}
