#include <print>

int average(int* scores, int count) {
    int total = 0;
    for (int i = 0; i < count; ++i) total += scores[i];
    return total / count;
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    std::println("average: {}", average(scores, 5));
    std::println("average: {}", average(scores, 50));
}
