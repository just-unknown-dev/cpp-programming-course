#include <print>

int main() {
    int players = 4;
    constexpr int seats = players * 10;
    std::println("{}", seats);
}
