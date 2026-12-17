#include <cstdio>
#include <iomanip>
#include <iostream>
#include <print>

int main() {
    double price = 3.5;
    std::printf("%.2f\n", price);
    std::cout << std::fixed << std::setprecision(2) << price << '\n';
    std::println("{:.2f}", price);
    int got = 45;
    std::println("{}", (double)got / 50 * 100);
}
