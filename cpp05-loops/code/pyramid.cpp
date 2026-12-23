#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    for (int row = 1; row <= n; ++row) {
        for (int i = 0; i < n - row; ++i) {
            std::print(" ");
        }
        for (int i = 0; i < 2 * row - 1; ++i) {
            std::print("*");
        }
        std::println();
    }
}
