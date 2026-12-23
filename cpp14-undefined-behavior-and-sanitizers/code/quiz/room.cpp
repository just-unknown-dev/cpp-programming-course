#include <print>
#include <vector>

int main() {
    std::vector<int> scores;
    scores.reserve(10);
    scores[0] = 7;
    std::println("{}", scores[0]);
}
