#include <print>

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    int* p = scores;
    int total = 0;
    for (int i = 0; i <= 5; ++i) {
        total += *p;
        ++p;
    }
    std::println("total: {}", total);
}
