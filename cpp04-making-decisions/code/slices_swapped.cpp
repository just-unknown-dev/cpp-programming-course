#include <iostream>
#include <print>

int main() {
    std::print("How many people? ");
    int people = 0;
    std::cin >> people;
    bool enough = 12 / people >= 3 && people > 0;
    std::println("3 slices each? {}", enough);
}
