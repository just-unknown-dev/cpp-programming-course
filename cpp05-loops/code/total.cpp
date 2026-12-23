#include <iostream>
#include <print>

int main() {
    int x = 0, count = 0, total = 0;
    while (std::cin >> x) {
        ++count;
        total += x;
    }
    std::println("{} numbers, total {}", count, total);
}
