#include <print>

int main() {
    for (int i = 1; i <= 5; ++i) {
        std::print("{} ", i * i);
    }
    std::println();
}
