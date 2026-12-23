#include <iostream>
#include <print>

int main() {
    int pick = 0;
    std::print("Pick 1, 2 or 3: ");
    while (!(std::cin >> pick) || pick < 1 || pick > 3) {
        std::cin.clear();
        std::cin.ignore(1000, '\n');
        std::print("Pick 1, 2 or 3: ");
    }
    std::println("You picked {}.", pick);
}
