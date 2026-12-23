#include "temperature.hpp"
#include <print>

int main() {
    std::println("{:.1f}", temperature::to_fahrenheit(21.5));
    std::println("{:.1f}", temperature::to_celsius(70.7));
}
