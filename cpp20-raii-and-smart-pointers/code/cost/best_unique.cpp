#include <algorithm>
#include <memory>

int best_of(int n) {
    auto scores = std::make_unique<int[]>(n);
    for (int i = 0; i < n; ++i) scores[i] = i % 101;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100) return 100;  // unbeatable
        best = std::max(best, scores[i]);
    }
    return best;
}
