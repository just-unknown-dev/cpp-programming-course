#include <iostream>
#include <print>
#include <random>

int main() {
    std::random_device device;
    std::mt19937 rng{device()};
    std::uniform_int_distribution number{1, 100};
    const int secret = number(rng);
    int guess = 0;
    int tries = 0;
    while (guess != secret) {
        std::print("Your guess (1-100): ");
        if (!(std::cin >> guess)) {
            std::println("\nIt was {}.", secret);
            return 1;
        }
        ++tries;
        if (guess < secret) {
            std::println("Higher");
        } else if (guess > secret) {
            std::println("Lower");
        }
    }
    std::println("Got it in {} tries!", tries);
}
