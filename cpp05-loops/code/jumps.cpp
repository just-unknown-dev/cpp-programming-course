#include <print>

int main() {
    for (int n = 50; ; ++n) {
        if (n % 7 == 0) {
            std::println("first multiple of 7: {}", n);
            break;
        }
    }

    for (int i = 1; i <= 10; ++i) {
        if (i % 2 != 0) {
            continue;
        }
        std::print("{} ", i);
    }
    std::println();
}
