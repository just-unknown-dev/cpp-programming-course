#include <print>
#include <utility>
#include <vector>

std::vector<int> read_scores() {
    std::vector<int> scores;
    scores.push_back(95);
    scores.push_back(80);
    return scores;
}

int main() {
    std::vector<int> scores = read_scores();

    std::vector<int> archive = std::move(scores);
    std::println("archive: {} scores", archive.size());
    std::println("scores: {} left", scores.size());
}
