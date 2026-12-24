#include <print>
#include <vector>

void read_scores(std::vector<int>& out) {
    out.push_back(95);
    out.push_back(80);
}

int main() {
    std::vector<int> scores;
    read_scores(scores);

    std::vector<int> archive;
    archive.swap(scores);
    std::println("archive: {} scores", archive.size());
    std::println("scores: {} left", scores.size());
}
