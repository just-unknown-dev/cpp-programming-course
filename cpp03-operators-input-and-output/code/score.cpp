#include <print>

int main() {
    int got = 45;
    int total = 50;
    int pct = got / total * 100;
    std::println("You scored {}%", pct);
}
