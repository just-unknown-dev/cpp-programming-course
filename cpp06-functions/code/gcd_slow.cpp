#include <print>

int gcd(int a, int b, int& steps) {
    int d = a < b ? a : b;
    while (a % d != 0 || b % d != 0) {
        --d;
        ++steps;
    }
    return d;
}

int main() {
    int steps = 0;
    int d = gcd(48, 36, steps);
    std::println("{} after {} steps", d, steps);
    steps = 0;
    d = gcd(1'836'311'903, 1'134'903'170, steps);
    std::println("{} after {} steps", d, steps);
}
