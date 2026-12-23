#include <print>

int main() {
    int total = 0;
    for (int score : {72, 85, 90, 64}) {
        total += score;
    }
    std::println("total {}, average {}", total, total / 4.0);
}
