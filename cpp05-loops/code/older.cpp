#include <print>
#include <ranges>

int main() {
    for (int i = 1; i <= 4; i++) {          // older code
        std::print("{} ", i);
    }
    std::println();

    for (int i : std::views::iota(1, 5)) {  // C++20
        std::print("{} ", i);
    }
    std::println();
}
