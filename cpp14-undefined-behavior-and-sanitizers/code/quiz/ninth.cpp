#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {72, 85, 90};
    int score = scores.at(9);
    std::println("{}", score);
}
