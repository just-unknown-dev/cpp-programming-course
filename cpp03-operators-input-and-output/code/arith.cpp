#include <print>

int main() {
    int a = 17;
    int b = 5;
    std::println("{} {} {}", a + b, a - b, a * b);
    std::println("{} {}", a / b, a % b);
    std::println("{}", 5 / 2);
    std::println("{}", 17.0 / 5);
}
