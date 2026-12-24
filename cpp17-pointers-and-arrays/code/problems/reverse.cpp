#include <print>
#include <span>
#include <utility>

void reverse(std::span<int> scores) {
    if (scores.empty()) return;
    int* left = scores.data();
    int* right = left + scores.size() - 1;
    while (left < right) {
        std::swap(*left, *right);
        ++left;
        --right;
    }
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    reverse(scores);
    std::println("{}", scores);
}
