#include <iostream>
#include <print>

int main() {
    std::print("How many people? ");
    int people = 0;
    std::cin >> people;
    std::println("Each slice: {}", 12 / people);
}
