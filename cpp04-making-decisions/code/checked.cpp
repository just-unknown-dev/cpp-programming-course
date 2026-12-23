#include <iostream>
#include <print>

int main() {
    std::print("Age? ");
    int age = 0;
    if (!(std::cin >> age)) {
        std::println("That's not a number.");
        return 1;
    }
    std::println("Next year you'll be {}.", age + 1);
}
