#include "biggest.hpp"

int biggest(const std::vector<int>& numbers) {
    int best = numbers[0];
    for (std::size_t i = 1; i < numbers.size() - 1; ++i) {
        if (numbers[i] > best) best = numbers[i];
    }
    return best;
}
