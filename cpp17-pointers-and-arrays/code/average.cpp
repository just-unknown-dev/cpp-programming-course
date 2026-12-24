#include <print>

int average(int scores[]) {
    std::println("in average: {} bytes", sizeof(scores));
    int count = sizeof(scores) / sizeof(int);
    int total = 0;
    for (int i = 0; i < count; ++i) total += scores[i];
    return total / count;
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    std::println("in main: {} bytes", sizeof(scores));
    std::println("average: {}", average(scores));
}
