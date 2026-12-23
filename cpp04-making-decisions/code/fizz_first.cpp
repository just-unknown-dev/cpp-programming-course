#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    if (n % 3 == 0) {
        std::println("Fizz");
    } else if (n % 5 == 0) {
        std::println("Buzz");
    } else if (n % 15 == 0) {
        std::println("FizzBuzz");
    } else {
        std::println("{}", n);
    }
}
