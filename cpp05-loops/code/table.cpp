#include <print>

int main() {
    for (int row = 1; row <= 5; ++row) {
        for (int col = 1; col <= 5; ++col) {
            std::print("{:4}", row * col);
        }
        std::println();
    }
}
