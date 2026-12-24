#include <print>

struct Cart {
    int count = 0;
    int total = 0;
};

int main() {
    Cart empty();
    std::println("empty: {}", empty.total);
}
