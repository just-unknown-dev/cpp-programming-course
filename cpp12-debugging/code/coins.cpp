#include <print>

int main() {
    int left = 87, count = 0;
    for (int coin : {50, 25, 10, 5}) {
        count += left / coin;
        left %= coin;
    }
    std::println("87 cents: {} coins", count);
}
