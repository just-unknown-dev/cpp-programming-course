#include <print>
#include <vector>

int main() {
    std::vector<int> scores{72, 85, 90, 64, 78};
    std::vector<int> pins{4071, 9630, 2558};
    for (int i = 4; i < 9; ++i) {
        std::println("scores[{}] = {}", i, scores[i]);
    }
}
