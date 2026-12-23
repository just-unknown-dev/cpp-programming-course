#include "biggest.hpp"

int biggest(const std::vector<int>& numbers) {
    int best = numbers[0];
    for (std::size_t i = 1; i < numbers.size(); ++i) {
        if (numbers[i] > numbers[i - 1]) best = numbers[i];
    }
    return best;
}
