#include <cstddef>
#include <span>

int by_index(int* scores, std::size_t n) {
    int total = 0;
    for (std::size_t i = 0; i < n; ++i) total += scores[i];
    return total;
}

int by_pointer(int* scores, std::size_t n) {
    int total = 0;
    int* end = scores + n;
    for (int* p = scores; p != end; ++p) total += *p;
    return total;
}

int by_range(std::span<int> scores) {
    int total = 0;
    for (int score : scores) total += score;
    return total;
}
