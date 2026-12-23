#include <print>

int main() {
    int n = 3;
    while (n > 0) {
        std::println("{}...", n);
        --n;
    }
    std::println("Liftoff!");
}
