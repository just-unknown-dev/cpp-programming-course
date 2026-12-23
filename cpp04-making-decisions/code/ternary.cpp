#include <print>

int main() {
    int n = 7;
    std::println("{} is {}", n, n % 2 == 0 ? "even" : "odd");

    int a = 12, b = 30;
    int bigger = a > b ? a : b;
    std::println("bigger: {}", bigger);
}
