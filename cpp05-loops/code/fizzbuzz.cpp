#include <print>

int main() {
    for (int i = 1; i <= 15; ++i) {
        if (i % 15 == 0) {
            std::print("FizzBuzz ");
        } else if (i % 3 == 0) {
            std::print("Fizz ");
        } else if (i % 5 == 0) {
            std::print("Buzz ");
        } else {
            std::print("{} ", i);
        }
    }
    std::println();
}
