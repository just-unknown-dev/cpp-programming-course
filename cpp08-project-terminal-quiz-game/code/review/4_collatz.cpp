#include <iostream>
#include <print>

// Even: halve it. Odd: times 3 plus 1. How many steps to 1?
int main() {
    std::print("Start? ");
    long long n = 0;
    if (!(std::cin >> n) || n < 1) {
        std::println("Type a whole number, 1 or more.");
        return 1;
    }
    int steps = 0;
    while (n != 1) {
        n = n % 2 == 0 ? n / 2 : 3 * n + 1;
        ++steps;
    }
    std::println("{} steps", steps);
}
