#include <print>

struct Cart {
    int total;
    int count;
    Cart(int n)
        : count{n}, total{count * 5} {}
};
int main() {
    Cart cart{3};
    std::println("{}", cart.total);
}
