#include <cassert>
#include <print>
#include <vector>

bool save(std::vector<int>& scores, int score) {
    scores.push_back(score);
    return true;
}

int main() {
    std::vector<int> scores;
    assert(save(scores, 72));
    assert(save(scores, 85));
    std::println("{} scores saved", scores.size());
}
