#include <print>

int main() {
    for (int n = 3; n > 0; --n) {
        std::println("{}...", n);
    }
    std::println("Liftoff!");
}
