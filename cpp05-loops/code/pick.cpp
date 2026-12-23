#include <iostream>
#include <print>

int main() {
    int pick = 0;
    do {
        std::print("Pick 1, 2 or 3: ");
        std::cin >> pick;
    } while (pick < 1 || pick > 3);
    std::println("You picked {}.", pick);
}
