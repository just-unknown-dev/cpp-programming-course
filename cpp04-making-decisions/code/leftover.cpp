#include <iostream>
#include <print>

int main() {
    std::print("How many people? ");
    int people = 0;
    std::cin >> people;
    if (int left = 12 % people; left == 0) {
        std::println("12 slices split evenly.");
    } else {
        std::println("{} slices left over.", left);
    }
}
