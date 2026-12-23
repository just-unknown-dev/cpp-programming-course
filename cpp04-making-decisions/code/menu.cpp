#include <iostream>
#include <print>

int main() {
    std::print("1 coffee, 2 tea, 3 water: ");
    int choice = 0;
    std::cin >> choice;
    switch (choice) {
    case 1:
        std::println("Coffee: $3.50");
        break;
    case 2:
        std::println("Tea: $2.75");
        break;
    case 3:
        std::println("Water: free");
        break;
    default:
        std::println("Not on the menu.");
    }
}
