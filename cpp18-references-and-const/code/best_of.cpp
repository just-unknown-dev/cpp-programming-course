#include <print>
#include <vector>

int& best_of(std::vector<int>& scores) {
    std::size_t best = 0;
    for (std::size_t i = 1; i < scores.size(); ++i) {
        if (scores[i] > scores[best]) best = i;
    }
    return scores[best];
}

int main() {
    std::vector<int> scores = {40, 50, 35};
    best_of(scores) += 5;
    std::println("{}", scores);
}
