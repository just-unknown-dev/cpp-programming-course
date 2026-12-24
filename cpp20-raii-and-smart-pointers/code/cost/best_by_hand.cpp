#include <algorithm>

int best_of(int n) {
    int* scores = new int[n]{};
    for (int i = 0; i < n; ++i) scores[i] = i % 101;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100) {
            delete[] scores;
            return 100;  // unbeatable
        }
        best = std::max(best, scores[i]);
    }
    delete[] scores;
    return best;
}
