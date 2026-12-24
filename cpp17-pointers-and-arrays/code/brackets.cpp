#include <print>

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    int* p = scores;
    std::println("*(p + 3): {}", *(p + 3));
    std::println("p[3]: {}", p[3]);
    std::println("scores[3]: {}", scores[3]);
}
