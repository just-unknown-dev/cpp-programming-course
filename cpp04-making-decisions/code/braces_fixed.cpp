#include <iostream>
#include <print>

int main() {
    std::print("Age? ");
    int age = 0;
    std::cin >> age;
    if (age < 18) {
        std::println("Sorry, adults only.");
        return 1;
    }
    std::println("Welcome in!");
}
