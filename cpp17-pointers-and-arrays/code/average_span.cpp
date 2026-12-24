#include <array>
#include <print>
#include <span>
#include <vector>

int average(std::span<int> scores) {
    int total = 0;
    for (int score : scores) total += score;
    return total / static_cast<int>(scores.size());
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    std::array<int, 3> team = {70, 80, 90};
    std::vector<int> more = {88, 92};
    std::println("average: {}", average(scores));
    std::println("{}, {}", average(team), average(more));
}
