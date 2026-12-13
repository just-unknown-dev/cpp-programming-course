#include <print>

int main() {
    const int max_score = 100;
    constexpr int seconds_per_day = 24 * 60 * 60;
    std::println("{} {}", max_score, seconds_per_day);
}
