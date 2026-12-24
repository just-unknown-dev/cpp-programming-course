#include <print>

struct Cart {
    int count = 0;
    int total = 0;

    Cart() = delete;
    Cart(int n) : count{n}, total{count * 5} {}
};

int main() {
    Cart empty;
    std::println("empty: {}", empty.total);
}
