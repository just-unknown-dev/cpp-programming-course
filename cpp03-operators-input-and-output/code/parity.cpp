#include <print>

int main() {
    int a = 7, b = -7;
    std::println("{} {}", a % 2, b % 2);
    std::println("{} {}", a % 2 == 1, b % 2 == 1);
    std::println("{} {}", a % 2 != 0, b % 2 != 0);
    std::println("{} {}", (a & 1) != 0, (b & 1) != 0);
    std::println("{:b}", static_cast<unsigned>(b));
}
