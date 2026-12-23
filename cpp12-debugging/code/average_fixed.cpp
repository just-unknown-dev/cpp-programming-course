#include <print>
#include <vector>

double average(const std::vector<int>& scores) {
    double total = 0;
    for (std::size_t i = 0; i < scores.size(); ++i) {
        total += scores[i];
    }
    return total / scores.size();
}

int main() {
    std::vector<int> scores{72, 85, 90, 64};
    double result = average(scores);
    std::println("average: {}", result);
}
