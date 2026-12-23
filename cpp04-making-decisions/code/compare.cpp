#include <cmath>
#include <print>

int main() {
    int a = 5, b = 3;
    std::println("{} {} {}", a == b, a != b, a < b);
    std::println("{} {} {}", a <= b, a > b, a >= b);

    double x = 0.1 + 0.2;
    std::println("{}", x == 0.3);
    std::println("{:.17f}", x);
    std::println("{}", std::abs(x - 0.3) < 1e-9);
}
