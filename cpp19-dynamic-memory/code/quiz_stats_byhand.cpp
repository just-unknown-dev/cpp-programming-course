#include <algorithm>
#include <fstream>
#include <print>
#include <string>

// How much memory this program uses right now (Linux).
int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

// The best score in a quiz with n players.
int best_of(int n) {
    int* scores = new int[n];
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

int main() {
    std::println("start: {} MB", memory_mb());
    for (int quiz = 1; quiz <= 100'000; ++quiz) {
        int best = best_of(1'000);
        if (quiz % 20'000 != 0) continue;
        std::println("best: {}, {} MB", best, memory_mb());
    }
}
