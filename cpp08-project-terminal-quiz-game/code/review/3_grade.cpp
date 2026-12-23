#include <iostream>
#include <print>

int main() {
    std::print("Score? ");
    int score = 0;
    if (!(std::cin >> score) || score < 0 || score > 100) {
        std::println("A score is a number from 0 to 100.");
        return 1;
    }
    if (score >= 90) {
        std::println("A");
    } else if (score >= 75) {
        std::println("B");
    } else if (score >= 50) {
        std::println("C");
    } else {
        std::println("Try again");
    }
}
