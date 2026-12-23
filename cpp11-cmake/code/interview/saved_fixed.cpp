#include <cassert>
#include <print>
#include <vector>

bool save(std::vector<int>& scores, int score) {
    scores.push_back(score);
    return true;
}

int main() {
    std::vector<int> scores;
    save(scores, 72);
    save(scores, 85);
    assert(scores.size() == 2);
    std::println("{} scores saved", scores.size());
}
