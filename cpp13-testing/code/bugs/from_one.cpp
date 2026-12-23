#include "biggest.hpp"
#include <climits>

int biggest(const std::vector<int>& numbers) {
    int best = INT_MIN;
    for (std::size_t i = 1; i < numbers.size(); ++i) {
        if (numbers[i] > best) best = numbers[i];
    }
    return best;
}
