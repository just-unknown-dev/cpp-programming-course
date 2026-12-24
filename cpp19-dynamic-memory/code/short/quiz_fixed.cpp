#include <algorithm>
#include <fstream>
#include <print>
#include <string>
#include <vector>

int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

void play(std::vector<int>& scores) {
    int points = 0;
    for (int& s : scores) s = points++ % 101;
}

int best_of(int n) {
    std::vector<int> scores(n);
    play(scores);
    int top = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100)
            return 100;
        top = std::max(top, scores[i]);
    }
    return top;
}

int main() {
    std::println("start: {} MB", memory_mb());
    for (int quiz = 1; quiz <= 100'000; ++quiz) {
        int best = best_of(1'000);
        if (quiz % 25'000 != 0) continue;
        std::println("best: {}, {} MB", best, memory_mb());
    }
}
