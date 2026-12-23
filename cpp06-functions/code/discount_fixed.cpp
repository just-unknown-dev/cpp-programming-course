#include <print>

int discount(int age) {
    if (age < 12) return 50;
    if (age >= 65) return 40;
    return 0;
}

int main() {
    std::println("age 8: {}% off", discount(8));
    std::println("age 30: {}% off", discount(30));
}
