#include <print>

struct Cart {
    int count = 0;
    int total = 0;

    explicit Cart(int n) : count{n}, total{n * 5} {}
};

void checkout(Cart cart) {
    std::println("please pay {}", cart.total);
}

int main() {
    checkout(15);
}
