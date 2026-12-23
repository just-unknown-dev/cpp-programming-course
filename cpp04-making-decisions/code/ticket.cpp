#include <iostream>
#include <print>

int main() {
    std::print("Age? ");
    int age = 0;
    std::cin >> age;
    if (age < 12) {
        std::println("Child ticket: $5");
    } else if (age < 65) {
        std::println("Adult ticket: $12");
    } else {
        std::println("Senior ticket: $7");
    }
}
