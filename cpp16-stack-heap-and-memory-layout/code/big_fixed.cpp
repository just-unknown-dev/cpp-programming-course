#include <print>
#include <vector>

int main() {
    std::println("Let's go!");
    std::vector<int> scores(3'000'000);
    scores[0] = 72;
    std::println("first score: {}", scores[0]);
}
