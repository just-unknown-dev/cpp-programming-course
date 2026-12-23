#include <print>
#include <vector>

int main() {
    std::vector<std::vector<int>> grid{{72, 85, 90},
                                       {64, 78, 81}};
    std::println("row 1, column 2: {}", grid[1][2]);
    for (const auto& row : grid) {
        for (int score : row) { std::print("{:4}", score); }
        std::println("");
    }
}
