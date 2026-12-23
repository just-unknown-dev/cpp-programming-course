#include <iostream>
#include <print>

int main() {
    std::print("Amount? ");
    int amount = 0;
    if (!(std::cin >> amount) || amount < 0) {
        std::println("Type a whole number, 0 or more.");
        return 1;
    }
    for (int coin : {100, 50, 20, 10, 5, 2, 1}) {
        const int n = amount / coin;
        amount %= coin;
        if (n > 0) {
            std::println("{} x {}", n, coin);
        }
    }
}
