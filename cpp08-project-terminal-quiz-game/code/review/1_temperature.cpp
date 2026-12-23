#include <iostream>
#include <print>

int main() {
    std::print("Celsius? ");
    double celsius = 0;
    if (!(std::cin >> celsius)) {
        std::println("That's not a number.");
        return 1;
    }
    std::println("{:.1f} F", celsius * 9 / 5 + 32);
}
