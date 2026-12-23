#include <iostream>
#include <print>

int main() {
    std::print("Guess my number: ");
    int guess = 0;
    std::cin >> guess;
    if (guess == 7) {
        std::println("You got it!");
    } else {
        std::println("Nope.");
    }
}
