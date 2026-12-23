#include <print>

double to_fahrenheit(double celsius) {
    return celsius * 9 / 5 + 32;
}

double to_celsius(double fahrenheit) {
    return (fahrenheit - 32) * 5 / 9;
}

int main() {
    std::println("{:.1f}", to_fahrenheit(21.5));
    std::println("{:.1f}", to_celsius(70.7));
}
