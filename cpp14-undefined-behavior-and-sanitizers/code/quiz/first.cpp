#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {72, 85, 90};
    int& first = scores[0];
    scores.push_back(64);
    int score = first;
    std::println("{}", score);
}
