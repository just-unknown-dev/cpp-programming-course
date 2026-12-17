#include <print>

int main() {
    int got = 45;
    int total = 50;
    double g = static_cast<double>(got);
    double pct = g / total * 100;
    std::println("You scored {}%", pct);
}
