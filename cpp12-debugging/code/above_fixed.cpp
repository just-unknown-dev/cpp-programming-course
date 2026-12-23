#include <print>

int main() {
    int count = 0;
    for (int score : {72, 85, 90, 64}) {
        if (score > 80) {
            count += 1;
        }
    }
    std::println("{} scores above 80", count);
}
