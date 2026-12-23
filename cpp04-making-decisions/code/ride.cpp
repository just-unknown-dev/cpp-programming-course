#include <print>

int main() {
    int height = 130;  // in cm
    int age = 9;
    bool tall = height >= 120;
    bool old_enough = age >= 10;

    std::println("{}", tall && old_enough);
    std::println("{}", tall || old_enough);
    std::println("{}", !old_enough);
}
