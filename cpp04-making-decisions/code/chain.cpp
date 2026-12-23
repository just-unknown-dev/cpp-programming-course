#include <print>

int main() {
    int a = 5, b = 4, c = 3;
    std::println("{}", a > b > c);
    std::println("{}", a > b && b > c);
}
