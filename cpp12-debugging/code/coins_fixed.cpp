#include <cassert>
#include <print>

int main() {
    int left = 87, count = 0;
    for (int coin : {50, 25, 10, 5, 1}) {
        count += left / coin;
        left %= coin;
    }
    assert(left == 0);
    std::println("87 cents: {} coins", count);
}
