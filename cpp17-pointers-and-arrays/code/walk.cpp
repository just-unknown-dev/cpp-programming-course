#include <print>

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    int* p = scores;
    int* end = scores + 5;
    std::println("end - p: {}", end - p);

    int total = 0;
    while (p != end) {
        total += *p;
        ++p;
    }
    std::println("total: {}", total);
    std::println("end - p: {}", end - p);
}
