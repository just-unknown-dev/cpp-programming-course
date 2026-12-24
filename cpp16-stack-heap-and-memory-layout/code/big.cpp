#include <array>
#include <print>

int main() {
    std::println("Let's go!");
    std::array<int, 3'000'000> scores = {};
    scores[0] = 72;
    std::println("first score: {}", scores[0]);
}
