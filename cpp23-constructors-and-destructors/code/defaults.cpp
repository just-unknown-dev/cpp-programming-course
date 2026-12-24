#include <print>

struct Cart {
    int count = 0;
    int total = 0;

    Cart() = default;
    Cart(int n) : count{n}, total{count * 5} {}
};

int main() {
    Cart empty;
    Cart full{3};
    std::println("empty: {}", empty.total);
    std::println("full:  {}", full.total);
}
